"""The whole rig on the laptop, in real time: the real Sparkle program (fake pods, dial and
UART), the real CoreS3 hub and library, and the real web page.

    python tools/simulate_rig.py            ->  open http://localhost:8080
    python tools/simulate_rig.py --port 9000 --seconds 60 --perfect

--perfect adds a pretend player who strikes every blade the pods ask for (for wait mode).
The library lives in a temp folder seeded with board/pieces; nothing in the repo is changed.
Needs: pip install adafruit-circuitpython-httpserver
"""
import argparse
import os
import shutil
import socket
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
for p in ("board", "cores3", "tests"):
    sys.path.insert(0, os.path.join(ROOT, p))

import web  # noqa: E402
from library import Library  # noqa: E402
from test_board_smoke import FRAME_MS  # noqa: E402
from test_hub import BLADE_OF, Wire  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--seconds", type=float, default=0, help="stop after this long (0 = until Ctrl-C)")
    ap.add_argument("--perfect", action="store_true")
    a = ap.parse_args()

    root = os.path.realpath(tempfile.mkdtemp(prefix="balafon-sim-"))
    lib = Library(root, BLADE_OF)
    for name in sorted(os.listdir(os.path.join(ROOT, "board", "pieces"))):
        if name.endswith(".txt"):
            with open(os.path.join(ROOT, "board", "pieces", name), encoding="utf-8") as f:
                lib.write(name[:-4], f.read())
    end_ms = int(a.seconds * 1000) if a.seconds else 10 ** 12
    w = Wire(lib, end_ms=end_ms)
    server = web.make_server(socket, w.hub, lib, os.path.join(ROOT, "cores3", "www"), lambda: w.rig.t)
    server.start("0.0.0.0", a.port)
    sys.stdout.write("http://localhost:%d  (library in %s)\n" % (a.port, root))
    sys.stdout.flush()
    t0 = time.monotonic()
    tick = w._tick

    def every():
        tick()
        w.snaps.clear()                                  # (Wire keeps them for tests; not needed here)
        if a.perfect and w.rig.frames:
            for b, c in enumerate(w.rig.frames[-1][1]):
                if c in ((255, 255, 255), (0, 90, 255)):
                    w.hub.hit(b, 0)
        del w.rig.frames[:-1], w.rig.raw[:-1], w.rig.rx[:], w.sent[:]
        server.poll()
        ahead = w.rig.t / 1000.0 - (time.monotonic() - t0)
        if ahead > 0:
            time.sleep(min(ahead, FRAME_MS / 1000.0))    # the fake clock keeps to real time
    w.rig.every = every
    try:
        w.run({}, lost_ok=True)
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
