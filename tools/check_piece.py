"""Check a piece file before uploading it, using the same parser as the board.

    python tools/check_piece.py board/pieces/kpanlogo.txt [more files...]

Prints every error with its line number, or a preview showing which blade each note lands on.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "board")
sys.path.insert(0, BOARD)

from piece import PieceError, blade_count, parse_blade_map, parse_piece  # noqa: E402


def preview(piece, n_blades):
    lines = []
    for sec in piece.sections:
        lines.append("  section: %s  (%d bars)" % (sec.name or "-", sec.length // piece.cells_per_bar))
        for bar_start in range(0, sec.length, piece.cells_per_bar):
            for hand in ("R", "L"):
                cells = ["."] * piece.cells_per_bar
                for s in sec.strokes:
                    if s.hand == hand and bar_start <= s.t < bar_start + piece.cells_per_bar:
                        cells[s.t - bar_start] = str(s.blade + 1)
                beats = [" ".join("%2s" % c for c in cells[i:i + piece.cells_per_beat])
                         for i in range(0, piece.cells_per_bar, piece.cells_per_beat)]
                lines.append("    %s: %s" % (hand, " | ".join(beats)))
            lines.append("")
    used = sorted({s.blade + 1 for sec in piece.sections for s in sec.strokes})
    lines.append("  blades used: %s  (of %d)" % (" ".join(map(str, used)), n_blades))
    return "\n".join(lines)


def main(paths):
    with open(os.path.join(BOARD, "balafon.txt"), encoding="utf-8") as f:
        blade_of = parse_blade_map(f.read())
    n = blade_count(blade_of)
    ok = True
    for path in paths:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        try:
            piece = parse_piece(text, blade_of)
        except PieceError as e:
            ok = False
            print("FAIL %s" % path)
            for err in e.errors:
                print("  " + err)
            continue
        print("OK   %s  \"%s\"  %g bpm, %d beats x %d boxes per bar" % (
            path, piece.title, piece.bpm, piece.beats_per_bar, piece.cells_per_beat))
        print("     numbers below are blade numbers (1 = lowest)")
        print(preview(piece, n))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
