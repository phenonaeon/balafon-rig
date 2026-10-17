"""Watch a piece play in the terminal, using the board's own player code.

    python tools/simulate.py board/pieces/kpanlogo.txt [--speed 60] [--loop-section] [--seconds 20]
                             [--mode full|beats|alternate|fading|off] [--click]

--click prints a line for every beat the board would beep on in the earbud (ACCENT = beat 1).

Each coloured block is one pod, blade 1 (lowest) on the left, whatever the `chain:` order in
balafon.txt (that only changes the order the board sends the colours down the pod lead). Needs a terminal with 24-bit colour
(Windows Terminal, VS Code, most macOS/Linux terminals). Ctrl+C to stop.
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "board")
sys.path.insert(0, BOARD)

from piece import blade_count, parse_blade_map, parse_piece  # noqa: E402
from player import GUIDE_MODES, Player  # noqa: E402

FPS = 30


def block(c):
    # brighten for the screen: LED levels look much brighter in real life than on a monitor
    r, g, b = (min(255, int(v * 3)) for v in c)
    return "\x1b[48;2;%d;%d;%dm    \x1b[0m" % (r, g, b)


def load(path):
    with open(os.path.join(BOARD, "balafon.txt"), encoding="utf-8") as f:
        blade_of = parse_blade_map(f.read())
    notes = [None] * blade_count(blade_of)
    for (letter, _o), i in blade_of.items():
        notes[i] = letter
    with open(path, encoding="utf-8") as f:
        return Player(parse_piece(f.read(), blade_of), notes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("piece")
    ap.add_argument("--speed", type=int, default=100, help="percent, like the dial (40-120)")
    ap.add_argument("--loop-section", action="store_true")
    ap.add_argument("--mode", choices=GUIDE_MODES, default=GUIDE_MODES[0], help="guide mode")
    ap.add_argument("--click", action="store_true", help="print the beat events (the earbud clicks)")
    ap.add_argument("--seconds", type=float, default=0, help="stop after this long (0 = run until Ctrl+C)")
    a = ap.parse_args()

    player = load(a.piece)
    player.loop_section = a.loop_section
    player.mode = a.mode
    if os.name == "nt":
        os.system("")  # enables ANSI colour codes in the Windows console
    labels = "".join("%-4d" % (i + 1) for i in range(player.n))
    print("blade " + labels)
    start = last = time.monotonic()
    try:
        while not a.seconds or time.monotonic() - start < a.seconds:
            now = time.monotonic()
            beats = player.advance(now - last, a.speed / 100.0)
            last = now
            if a.click:
                for beat, down in beats:
                    sys.stdout.write("\r\x1b[K      click beat %d%s\n" % (beat + 1, "  ACCENT" if down else ""))
            sec = player.piece.sections[player.section_index()]
            cell = int(player.pos) - player.starts[player.section_index()]
            beat = cell // player.piece.cells_per_beat % player.piece.beats_per_bar + 1
            sys.stdout.write("\r      " + "".join(block(c) for c in player.frame())
                             + "  %-12s beat %d  pass %d " % (sec.name[:12], beat, player.passes))
            sys.stdout.flush()
            time.sleep(1.0 / FPS)
    except KeyboardInterrupt:
        pass
    print()


if __name__ == "__main__":
    main()
