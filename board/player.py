# Turns a parsed piece + a play position into 12 pod colours.
# No hardware here, so the laptop simulator and tests use the same code as the board.

# "Sticker" colour per note, after the Boomwhackers colour code (C red, D orange, E yellow,
# F green, G teal, A indigo, B violet). This balafon only has C D F G A.
NOTE_COLORS = {
    "C": (255, 0, 0),
    "D": (255, 100, 0),
    "E": (255, 220, 0),
    "F": (60, 255, 0),
    "G": (0, 200, 120),
    "A": (90, 0, 255),
    "B": (170, 0, 255),
}
# Hand colours for the lead-in and the hit. Neither is a sticker colour.
HAND_COLORS = {"R": (255, 255, 255), "L": (0, 90, 255)}

STICKER_LEVEL = 0.05   # idle glow
LEAD_LEVEL = 0.35      # brightest point of the lead-in, just before the hit
LEAD_BEATS = 1.0       # the lead-in starts this many beats before the hit
FLARE_CELLS = 0.75     # the hit fades out over this many cells

MA_PER_CHANNEL = 20.0  # approx. current of one colour channel at full brightness
MA_LIMIT = 400.0       # total current cap for all pods

# Guide modes, from most help to none. "off" leaves only the sticker glow.
GUIDE_MODES = ("full", "beats", "alternate", "fading", "off")
FADE_LEVELS = (1.0, 0.6, 0.3, 0.0)   # "fading": guide brightness on loop pass 0, 1, 2, 3, then repeats
LOOP_MODES = ("off", "section", "ladder")
LADDER_PASSES = 4      # the ladder speeds up after this many passes...
LADDER_STEP = 5        # ...by this many percent...
LADDER_TOP = 100       # ...until it reaches full speed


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
        self.ladder = False      # with loop_section: speed up every LADDER_PASSES passes
        self.playing = True
        self.mode = GUIDE_MODES[0]
        self.passes = 0          # times pos has wrapped round the loop since the loop last changed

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
        """Move on; returns the beats crossed as [(beat in bar, is downbeat)], for the click."""
        return self.advance_cells(seconds * self.cells_per_second(speed))

    def advance_cells(self, cells):
        """Move on by a number of cells; returns the beats crossed, like advance()."""
        if not self.playing:
            return []
        lo, hi = self.loop_range()
        beats = []
        p = self.pos
        target = p + cells
        while target >= hi:                  # each wrap shortens target by a whole loop, so this ends
            self._beats_in(p, hi, beats)
            target -= hi - lo
            p = lo
            self.passes += 1
        self._beats_in(p, target, beats)
        self.pos = target
        return beats

    def _beats_in(self, a, b, out):
        """Append the beats whose cell lies in [a, b): a beat at exactly `a` counts once."""
        cpb = self.piece.cells_per_beat
        k = -(-a // cpb)                     # first beat at or after a
        while k * cpb < b:
            i = int(k) % self.piece.beats_per_bar
            out.append((i, i == 0))
            k += 1

    def cycle_loop(self):
        """off -> section -> section + ladder -> off. Returns the new mode's name."""
        if not self.loop_section:
            self.loop_section, self.ladder = True, False
        elif not self.ladder:
            self.ladder = True
        else:
            self.loop_section, self.ladder = False, False
        self.passes = 0
        return self.loop_name()

    def loop_name(self):
        if not self.loop_section:
            return LOOP_MODES[0]
        return LOOP_MODES[2] if self.ladder else LOOP_MODES[1]

    def restart(self):
        self.pos = 0.0

    def loop_strokes(self):
        """The strokes of the current loop as [(cell from the loop start, blade, hand)], in time order."""
        lo, hi = self.loop_range()
        out = []
        for k, sec in enumerate(self.piece.sections):
            base = self.starts[k] - lo
            if base < 0 or base >= hi - lo:
                continue
            for s in sec.strokes:
                out.append((base + s.t, s.blade, s.hand))
        out.sort()
        return out

    # --- rendering --------------------------------------------------------------
    def frame(self):
        """Colours for every pod at the current position, in the current guide mode."""
        mode = self.mode
        if mode == "off" or not self.playing:
            return list(self.stickers)
        gain = FADE_LEVELS[self.passes % len(FADE_LEVELS)] if mode == "fading" else 1.0
        best = [0.0] * self.n       # brightest level wanted per blade
        hand = [None] * self.n
        lo, hi = self.loop_range()
        span = hi - lo
        cpb = self.piece.cells_per_beat
        bar = self.piece.cells_per_bar
        lead = LEAD_BEATS * cpb
        p = self.pos - lo
        for k, sec in enumerate(self.piece.sections):
            base = self.starts[k] - lo
            if base < 0 or base >= span:
                continue
            for s in sec.strokes:
                t = base + s.t
                if mode == "beats" and t % cpb:
                    continue
                if mode == "alternate" and (t // bar) % 2:   # bars counted from the loop start
                    continue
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
                level *= gain
                if level > best[s.blade]:
                    best[s.blade] = level
                    hand[s.blade] = s.hand
        out = []
        for b in range(self.n):
            if hand[b] is None or best[b] <= STICKER_LEVEL:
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


def ladder_speed(speed, passes):
    """Speed (percent) after a pass in ladder mode: one step every LADDER_PASSES passes."""
    if passes > 0 and passes % LADDER_PASSES == 0 and speed < LADDER_TOP:
        return min(LADDER_TOP, speed + LADDER_STEP)
    return speed


def bar_display(n, count, color=(40, 40, 40)):
    """Light the first `count` pods: used to show a number (piece N, speed level)."""
    return [color if i < count else (0, 0, 0) for i in range(n)]
