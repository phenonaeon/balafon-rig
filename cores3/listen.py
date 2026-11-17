# Hears which blade was struck. No hardware here: feed it HOP samples at a time.
# Runs on the CoreS3 with ulab and on the laptop with numpy (the tests), so it uses only what
# both have: array maths, sum, mean, argmax, concatenate and one FFT call (see _magnitudes).
#
# How it works
#   Calibration: each blade is struck once; its spectrum (62 Hz .. 4 kHz) becomes its template.
#   Listening: every hop (32 ms) the spectrum of the last 64 ms is compared with the one
#   before. What was added is explained as a mix of the 12 templates (least squares, so a blade
#   that shares overtones with another is not mistaken for it). Blades with a large enough
#   share were just struck: two can be struck at once, and notes still ringing don't matter.
import math

try:
    from ulab import numpy as np
    ULAB = True
    try:
        from ulab.utils import spectrogram as _spectrogram
    except ImportError:
        _spectrogram = None
except ImportError:
    import numpy as np
    ULAB = False
    _spectrogram = None

RATE = 16000            # samples per second (the CoreS3 mic setup is for this rate)
HOP = 512               # samples per feed() call: 32 ms
WIN = 2 * HOP           # analysis window: 64 ms, 15.6 Hz per bin
BIN_LO, BIN_HI = 4, 260  # bins kept: 62 Hz .. 4 kHz
K = BIN_HI - BIN_LO
HOP_MS = HOP * 1000 // RATE
AGE_MS = 58             # a reported strike happened about this long before feed() returned
                        # (mean over 2000 synthetic strikes; 38..125 ms)
EARLY = 0.5             # step 1 (see feed) triggers at this fraction of the floor
SECOND = 0.25           # a second blade in the same strike must be this strong next to the first
REFRACT = 2             # a reported blade is deaf for this many hops (its sound is still filling the window)
RIDGE = 0.02            # keeps the unmixing stable when two templates are alike
CAL_RMS = 300.0         # calibration: a strike must be at least this loud (of 32768)...
CAL_JUMP = 4.0          # ...and this much more energy than the hop before it
SCALE = 9999            # templates are stored as whole numbers 0..SCALE

_HANN = np.array([0.5 - 0.5 * math.cos(2 * math.pi * i / (WIN - 1)) for i in range(WIN)])


def _magnitudes(x):
    """|FFT| of a WIN-long float array, bins BIN_LO..BIN_HI."""
    if not ULAB:
        return np.abs(np.fft.rfft(x))[BIN_LO:BIN_HI]
    if _spectrogram is not None:
        return _spectrogram(x)[BIN_LO:BIN_HI]
    r = np.fft.fft(x)
    if isinstance(r, tuple):                 # ulab without complex numbers: (real, imaginary)
        re, im = r
    else:
        re, im = np.real(r), np.imag(r)
    return np.sqrt(re * re + im * im)[BIN_LO:BIN_HI]


def _floats(samples):
    """HOP samples (an array of int16, or any sequence) -> float array."""
    try:
        return np.array(np.frombuffer(samples, dtype=np.int16), dtype=_FLOAT)
    except (AttributeError, TypeError, ValueError):
        return np.array(list(samples), dtype=_FLOAT)


try:
    _FLOAT = np.float
except AttributeError:      # numpy 1.24+ has no np.float
    _FLOAT = np.float64


def min_fraction(sensitivity):
    """Sensitivity 1..9 -> the softest strike heard, as a fraction of the calibration strike:
    1 = 0.4, 5 = 0.1, 9 = 0.025."""
    return 0.4 / 2 ** ((max(1, min(9, sensitivity)) - 1) / 2.0)


def invert(m):
    """Inverse of a small square matrix (list of lists), Gauss-Jordan with pivoting."""
    n = len(m)
    a = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        piv = col
        for r in range(col + 1, n):
            if abs(a[r][col]) > abs(a[piv][col]):
                piv = r
        if abs(a[piv][col]) < 1e-12:
            raise ValueError("templates cannot be told apart")
        a[col], a[piv] = a[piv], a[col]
        p = a[col][col]
        a[col] = [v / p for v in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0.0:
                f = a[r][col]
                a[r] = [v - f * w for v, w in zip(a[r], a[col])]
    return [row[n:] for row in a]


class Detector:
    def __init__(self, sensitivity=5):
        self.sensitivity = sensitivity
        self.templates = None    # per blade: unit-length spectrum (array of K)
        self.levels = None       # per blade: how strong the calibration strike was
        self.f0 = None           # per blade: its strongest frequency in Hz
        self.ginv = None
        self.deaf = None
        self.reset()

    def reset(self):
        """Forget the sound so far (call when the mic was off for a while)."""
        self.prev = np.zeros(HOP)
        self.energy = None       # of the last hop (calibration)
        self.armed = False       # calibration: a strike began in the last hop
        self.last = None         # the spectrum one hop ago
        self.back = None         # the spectrum two hops ago
        self.base = None         # step 2 is due: the spectrum from before the strike...
        self.early = None        # ...and each blade's share as seen in step 1
        if self.templates is not None:
            self.deaf = [0] * len(self.templates)

    @property
    def calibrated(self):
        return self.templates is not None

    # --- shared ------------------------------------------------------------------------
    def _spectrum(self, samples):
        x = _floats(samples)
        if len(x) != HOP:
            raise ValueError("feed %d samples at a time" % HOP)
        x = x - np.mean(x)
        s = _magnitudes(np.concatenate((self.prev, x)) * _HANN)
        self.prev = x
        return x, s

    # --- calibration -------------------------------------------------------------------
    def capture(self, samples):
        """Feed hops while one blade is struck. Returns (level, f0, template) one hop after
        the strike began (so the 64 ms window is full of it), else None."""
        x, s = self._spectrum(samples)
        e = float(np.sum(x * x)) / HOP
        was_armed = self.armed
        last = self.energy
        self.energy = e
        self.armed = False
        if was_armed:
            level = math.sqrt(float(np.sum(s * s)))
            if level > 0:
                i = int(np.argmax(s))
                d = 0.0
                if 0 < i < K - 1:            # parabola through the peak and its neighbours
                    a, b, c = float(s[i - 1]), float(s[i]), float(s[i + 1])
                    if a - 2 * b + c != 0:
                        d = 0.5 * (a - c) / (a - 2 * b + c)
                return (level, (BIN_LO + i + d) * RATE / WIN, s / level)
            return None
        if last is not None and e > CAL_RMS * CAL_RMS and e > CAL_JUMP * last:
            self.armed = True
        return None

    def set_templates(self, got):
        """got: [(level, f0, template)] per blade, lowest first. Raises ValueError if two
        blades cannot be told apart."""
        n = len(got)
        temps = [g[2] for g in got]
        gram = [[float(np.sum(temps[i] * temps[j])) + (RIDGE if i == j else 0.0)
                 for j in range(n)] for i in range(n)]
        self.ginv = invert(gram)
        self.templates = temps
        self.levels = [float(g[0]) for g in got]
        self.f0 = [float(g[1]) for g in got]
        self.deaf = [0] * n

    def dump(self):
        """The templates as text: one line per blade, 'level f0 v v v ...'."""
        lines = []
        for b in range(len(self.templates)):
            t = self.templates[b]
            vals = " ".join([str(int(float(t[i]) * SCALE + 0.5)) for i in range(K)])
            lines.append("%.1f %.1f %s" % (self.levels[b], self.f0[b], vals))
        return "\n".join(lines) + "\n"

    def load(self, text, n_blades):
        """True if text held templates for exactly n_blades blades (and they are now in use)."""
        got = []
        try:
            for line in text.split("\n"):
                parts = line.split()
                if not parts:
                    continue
                if len(parts) != K + 2:
                    return False
                t = np.array([int(p) / float(SCALE) for p in parts[2:]])
                norm = math.sqrt(float(np.sum(t * t)))
                if norm <= 0:
                    return False
                got.append((float(parts[0]), float(parts[1]), t / norm))
            if len(got) != n_blades:
                return False
            self.set_templates(got)
        except ValueError:
            return False
        return True

    # --- listening ---------------------------------------------------------------------
    def _shares(self, rise):
        """How much of each blade's template is in a (non-negative) spectrum."""
        n = len(self.templates)
        corr = [float(np.sum(self.templates[b] * rise)) for b in range(n)]
        out = []
        for b in range(n):
            row = self.ginv[b]
            a = 0.0
            for j in range(n):
                a += row[j] * corr[j]
            out.append(a if a > 0.0 else 0.0)
        return out

    def feed(self, samples):
        """HOP samples -> the blades struck (usually [], sometimes one, rarely two).

        Two steps, one hop apart. Step 1: the spectrum grew over the last two hops in a way
        that looks like some blade (even faintly: the strike may have only just entered the
        window). Step 2, one hop later, when the window is full of the new sound: what was
        added since before the strike is split into blades. A blade is reported if it is above
        the floor (in either step) and, in step 2, not dwarfed by another blade."""
        x, s = self._spectrum(samples)
        if self.templates is None:
            return []
        n = len(self.templates)
        frac = min_fraction(self.sensitivity)
        out = []
        if self.base is not None:
            d = s - self.base
            share = self._shares((d + np.sqrt(d * d)) * 0.5)     # the part that grew
            top = 0.0                      # the strongest blade that is free to be reported
            for b in range(n):
                if self.deaf[b] == 0 and share[b] > top:
                    top = share[b]
            for b in range(n):
                floor = frac * self.levels[b]
                if self.deaf[b] == 0 and max(share[b], self.early[b]) > floor \
                        and share[b] > EARLY * floor and share[b] >= SECOND * top:
                    out.append(b)
            self.base = None
            for b in range(n):
                self.deaf[b] = REFRACT if b in out else 0
        else:
            before = self.back if self.back is not None else self.last
            if before is not None:
                d = s - before
                share = self._shares((d + np.sqrt(d * d)) * 0.5)
                for b in range(n):
                    if self.deaf[b] == 0 and share[b] > EARLY * frac * self.levels[b]:
                        self.base = before
                        self.early = share
                        break
            for b in range(n):
                if self.deaf[b] > 0:
                    self.deaf[b] -= 1
        self.back = self.last
        self.last = s
        return out
