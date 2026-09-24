# Turns a parsed piece + a play position into 12 pod colours.
# No hardware here, so the laptop simulator and tests use the same code as the board.

# "Sticker" colour per note: the Boomwhacker colour convention (C red, D orange, E yellow,
# F green, G teal, A purple, B pink), which is widely used on colour-coded mallet instruments.
NOTE_COLORS = {
    "C": (255, 0, 0),
    "D": (255, 100, 0),
    "E": (255, 220, 0),
    "F": (60, 255, 0),
    "G": (0, 200, 120),
    "A": (140, 0, 255),
    "B": (255, 0, 150),
}
# Hand colours for the lead-in and the hit. Neither is a sticker colour.
HAND_COLORS = {"R": (255, 255, 255), "L": (0, 90, 255)}

STICKER_LEVEL = 0.05   # idle glow
LEAD_LEVEL = 0.35      # brightest point of the lead-in, just before the hit
LEAD_BEATS = 1.0       # the lead-in starts this many beats before the hit
FLARE_CELLS = 0.75     # the hit fades out over this many cells

MA_PER_CHANNEL = 20.0  # approx. current of one colour channel at full brightness
MA_LIMIT = 400.0       # total current cap for all pods


def _scale(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))


class Player:
    def __init__(self, piece, blade_notes):
        """blade_notes: list of note letters per blade, e.g. ['A', 'C', 'D', ...]."""
        self.piece = piece
        self.n = len(blade_notes)
        self.stickers = [_scale(NOTE_COLORS[l], STICKER_LEVEL) for l in blade_notes]
        # Whole-piece timeline: the sections played one after another.
        self.starts = []
        t = 0
        for s in piece.sections:
            self.starts.append(t)
            t += s.length
        self.length = t
        self.pos = 0.0           # in cells, 0 <= pos < self.length
        self.loop_section = False
        self.playing = True

    # --- position ---------------------------------------------------------------
    def section_index(self):
        i = 0
        for k, start in enumerate(self.starts):
            if self.pos >= start:
                i = k
        return i

    def loop_range(self):
        if self.loop_section:
            i = self.section_index()
            return self.starts[i], self.starts[i] + self.piece.sections[i].length
        return 0, self.length

    def cells_per_second(self, speed):
        return self.piece.bpm / 60.0 * self.piece.cells_per_beat * speed

    def advance(self, seconds, speed):
        if not self.playing:
            return
        lo, hi = self.loop_range()
        self.pos += seconds * self.cells_per_second(speed)
        if self.pos >= hi:
            self.pos = lo + (self.pos - lo) % (hi - lo)

    def restart(self):
        self.pos = 0.0

    # --- rendering --------------------------------------------------------------
    def frame(self):
        """Colours for every pod at the current position."""
        best = [0.0] * self.n       # brightest level wanted per blade
        hand = [None] * self.n
        lo, hi = self.loop_range()
        span = hi - lo
        lead = LEAD_BEATS * self.piece.cells_per_beat
        p = self.pos - lo
        for k, sec in enumerate(self.piece.sections):
            base = self.starts[k] - lo
            if base < 0 or base >= span:
                continue
            for s in sec.strokes:
                t = base + s.t
                ahead = (t - p) % span      # cells until this stroke (wraps round the loop)
                if ahead == 0:
                    level = 1.0
                elif ahead <= lead:
                    x = 1.0 - ahead / lead
                    level = LEAD_LEVEL * x * x
                else:
                    age = span - ahead      # cells since this stroke
                    if age >= FLARE_CELLS:
                        continue
                    level = 1.0 - age / FLARE_CELLS
                if level > best[s.blade]:
                    best[s.blade] = level
                    hand[s.blade] = s.hand
        out = []
        for b in range(self.n):
            if hand[b] is None or best[b] <= STICKER_LEVEL or not self.playing:
                out.append(self.stickers[b])
            else:
                out.append(_scale(HAND_COLORS[hand[b]], best[b]))
        return limit_current(out)


def limit_current(colors, limit=MA_LIMIT):
    ma = sum(c[0] + c[1] + c[2] for c in colors) / 255.0 * MA_PER_CHANNEL
    if ma <= limit:
        return colors
    k = limit / ma
    return [_scale(c, k) for c in colors]


def bar_display(n, count, color=(40, 40, 40)):
    """Light the first `count` pods: used to show a number (piece N, speed level)."""
    return [color if i < count else (0, 0, 0) for i in range(n)]
