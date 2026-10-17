# Parser for balafon pieces and the blade map.
# Runs unchanged on the laptop (CPython 3) and on the board (CircuitPython 10), so it
# avoids dataclasses, typing and `re`.

LETTERS = "CDEFGAB"
HANDS = ("R", "L")


class PieceError(Exception):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


class Stroke:
    def __init__(self, t, blade, hand):
        self.t = t          # time in cells (sixteenths), from the start of its section
        self.blade = blade  # 0-based blade index, 0 = lowest
        self.hand = hand    # "R" or "L"

    def __repr__(self):
        return "Stroke(%d, %d, %s)" % (self.t, self.blade, self.hand)


class Section:
    def __init__(self, name):
        self.name = name
        self.length = 0     # in cells
        self.strokes = []


class Piece:
    def __init__(self):
        self.title = ""
        self.bpm = 90
        self.beats_per_bar = 4
        self.cells_per_beat = 4
        self.sections = []

    @property
    def cells_per_bar(self):
        return self.beats_per_bar * self.cells_per_beat


def parse_note(token):
    """'A' -> ('A', 0), 'A,' -> ('A', -1), "C''" -> ('C', 2). Raises ValueError."""
    if not token or token[0] not in LETTERS:
        raise ValueError("unknown note %r (use capital C D E F G A B)" % token)
    octave = 0
    for ch in token[1:]:
        if ch == ",":
            octave -= 1
        elif ch == "'":
            octave += 1
        else:
            raise ValueError("bad octave mark in %r (use , for down, ' for up)" % token)
    return (token[0], octave)


def _strip(line):
    i = line.find("#")
    if i >= 0:
        line = line[:i]
    return line.strip()


def _key_value(line):
    i = line.find(":")
    if i < 0:
        return None, None
    return line[:i].strip().lower(), line[i + 1:].strip()


CHAINS = ("low-first", "high-first")   # which blade the first pod on the data line sits under


def parse_balafon(text):
    """Returns (blade_of, chain) from balafon.txt.

    blade_of: {('A', -1): 0, ('C', 0): 1, ...} from the 'blades: ...' line (0 = lowest blade).
    chain:    the optional 'chain:' line, "low-first" (the default) or "high-first".
    Collects every error before raising PieceError."""
    blade_of = None
    chain = None
    errors = []
    for n, raw in enumerate(text.split("\n"), 1):
        key, value = _key_value(_strip(raw))
        if key == "blades" and blade_of is None:
            blade_of = {}
            for i, token in enumerate(value.split()):
                try:
                    note = parse_note(token)
                except ValueError as e:
                    errors.append("balafon line %d: %s" % (n, e))
                    continue
                if note in blade_of:
                    errors.append("balafon line %d: %s appears twice" % (n, token))
                blade_of[note] = i
            if not blade_of and not errors:
                errors.append("balafon line %d: no blades listed" % n)
        elif key == "chain":
            if chain is not None:
                errors.append("balafon line %d: a second 'chain:' line" % n)
            elif value.lower() not in CHAINS:
                errors.append("balafon line %d: chain must be low-first or high-first, not %r" % (n, value))
            else:
                chain = value.lower()
    if blade_of is None:
        errors.append("balafon: no 'blades:' line found")
    if errors:
        raise PieceError(errors)
    return blade_of, chain or CHAINS[0]


def parse_blade_map(text):
    """Just the blade map from balafon.txt (see parse_balafon)."""
    return parse_balafon(text)[0]


def pod_blades(n, chain):
    """The blade each pod shows, in data-line order: pod_blades(n, chain)[pod] = blade index."""
    if chain == "low-first":
        return list(range(n))
    if chain == "high-first":
        return list(range(n - 1, -1, -1))
    raise ValueError("unknown chain order %r" % chain)


def blade_count(blade_of):
    return max(blade_of.values()) + 1


def parse_piece(text, blade_of):
    """Parse a piece. Collects every error before raising PieceError."""
    piece = Piece()
    errors = []
    section = None
    bar_rows = {}      # hand -> (line number, cells) for the bar being read

    def end_bar():
        if not bar_rows:
            return
        start = section.length
        for hand in HANDS:
            if hand in bar_rows:
                n, cells = bar_rows[hand]
                for i, token in enumerate(cells):
                    if token == ".":
                        continue
                    try:
                        note = parse_note(token)
                    except ValueError as e:
                        errors.append("line %d, box %d: %s" % (n, i + 1, e))
                        continue
                    if note not in blade_of:
                        errors.append("line %d, box %d: %s is not a blade on this balafon" % (n, i + 1, token))
                        continue
                    section.strokes.append(Stroke(start + i, blade_of[note], hand))
        section.length += piece.cells_per_bar
        bar_rows.clear()

    for n, raw in enumerate(text.split("\n"), 1):
        line = _strip(raw)
        if not line:
            if section is not None:
                end_bar()
            continue
        key, value = _key_value(line)
        if key is None:
            errors.append("line %d: expected 'name: value' or an R:/L: row" % n)
            continue
        if key in ("r", "l"):
            hand = key.upper()
            if section is None:
                section = Section("")
                piece.sections.append(section)
            if hand in bar_rows:
                end_bar()   # a second R (or L) row with no blank line starts a new bar
            cells = [c for c in value.split() if c != "|"]
            if len(cells) != piece.cells_per_bar:
                errors.append("line %d: %s row has %d boxes, expected %d" % (n, hand, len(cells), piece.cells_per_bar))
                continue
            bar_rows[hand] = (n, cells)
            continue
        if section is not None:
            end_bar()
        if key == "title":
            piece.title = value
        elif key == "section":
            section = Section(value)
            piece.sections.append(section)
        elif key == "bpm":
            try:
                piece.bpm = float(value)
                if piece.bpm <= 0:
                    raise ValueError
            except ValueError:
                errors.append("line %d: bpm must be a positive number" % n)
        elif key == "meter":
            parts = value.split("/")
            try:
                piece.beats_per_bar = int(parts[0])
            except (ValueError, IndexError):
                errors.append("line %d: meter should look like 4/4" % n)
        elif key == "cells_per_beat":
            try:
                piece.cells_per_beat = int(value)
            except ValueError:
                errors.append("line %d: cells_per_beat must be a whole number" % n)
        else:
            errors.append("line %d: unknown setting %r" % (n, key))
    if section is not None:
        end_bar()

    piece.sections = [s for s in piece.sections if s.length > 0]
    if not piece.sections and not errors:
        errors.append("no R:/L: rows found")
    if errors:
        raise PieceError(errors)
    return piece
