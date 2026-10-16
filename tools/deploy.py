"""Copy board/ onto the Sparkle Motion over WiFi (CircuitPython Web Workflow REST API).

    python tools/deploy.py              # libraries (first time) + all board files
    python tools/deploy.py --no-libs    # just our files
    python tools/deploy.py board/pieces/new.txt   # one or more specific files

Uses board/.host and board/.webpass written by setup_board.py.
"""
import argparse
import base64
import os
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.abspath(os.path.join(HERE, "..", "board"))
SKIP = {"settings.toml.example", ".host", ".webpass", "__pycache__"}
LIBS = ["neopixel", "adafruit_seesaw", "adafruit_displayio_ssd1306", "adafruit_display_text"]


def secret(name):
    try:
        with open(os.path.join(BOARD, name)) as f:
            return f.read().strip()
    except FileNotFoundError:
        sys.exit("board/%s missing: run tools/setup_board.py first" % name)


def put(host, pw, path, data=b""):
    req = urllib.request.Request("http://%s/fs%s" % (host, path), data=data, method="PUT")
    req.add_header("Authorization", "Basic " + base64.b64encode((":" + pw).encode()).decode())
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        hints = {401: "wrong web password", 403: "no web password set on the board",
                 409: "board's filesystem is busy (USB?)"}
        sys.exit("PUT %s failed: %d %s" % (path, e.code, hints.get(e.code, "")))


def board_files():
    out = []
    for root, dirs, files in os.walk(BOARD):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in files:
            if name not in SKIP:
                out.append(os.path.join(root, name))
    # code.py last: every upload makes the board reload, so the final reload runs the full set
    return sorted(out, key=lambda p: (os.path.basename(p) == "code.py", p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--no-libs", action="store_true")
    a = ap.parse_args()
    host, pw = secret(".host"), secret(".webpass")

    if not a.files and not a.no_libs:
        print("Installing libraries with circup:", ", ".join(LIBS))
        env = dict(os.environ, CIRCUP_WEBWORKFLOW_PASSWORD=pw)
        cmd = [sys.executable, "-c", "from circup import main; main()", "--host", host, "install"] + LIBS
        if subprocess.call(cmd, env=env) != 0:
            sys.exit("circup failed")

    files = [os.path.abspath(f) for f in a.files] or board_files()
    made = set()
    for path in files:
        rel = "/" + os.path.relpath(path, BOARD).replace(os.sep, "/")
        if rel.startswith("/.."):
            sys.exit("%s is not inside board/" % path)
        folder = rel.rsplit("/", 1)[0]
        if folder and folder not in made:
            put(host, pw, folder + "/")
            made.add(folder)
        with open(path, "rb") as f:
            status = put(host, pw, rel, f.read())
        print("  %s  %s" % (status, rel))
    print("Done. The board reloads itself and starts playing.")


if __name__ == "__main__":
    main()
