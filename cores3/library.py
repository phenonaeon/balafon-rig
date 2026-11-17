# The piece library, settings and practice log on the CoreS3's own flash drive.
# (The microSD can't be used from CircuitPython on a CoreS3: its MISO pin is also the display's
# D/C pin. See NOTES.md.) No hardware here: `root` is a folder, so the tests use a temp dir.
import json
import os

from piece import PieceError, parse_piece

NAME_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_"
NAME_MAX = 40
TEXT_MAX = 20000        # bytes in one piece file
LOG_MAX = 60000         # the log starts over (keeping its newest half) beyond this many bytes
READ_ONLY = "storage is read-only (USB edit mode is on)"


def clean_name(name):
    """A safe piece name (it becomes a file name), or None."""
    if not isinstance(name, str):
        return None
    name = name.strip()
    if name.lower().endswith(".txt"):
        name = name[:-4].strip()
    if not name or len(name) > NAME_MAX:
        return None
    for ch in name:
        if ch not in NAME_CHARS:
            return None
    return name


class Library:
    def __init__(self, root, blade_of):
        self.root = root.rstrip("/")
        self.blade_of = blade_of
        self.dir = self.root + "/pieces"

    def _path(self, name):
        return self.dir + "/" + name + ".txt"

    def names(self):
        try:
            files = os.listdir(self.dir)
        except OSError:
            return []
        out = []
        for f in files:
            if f.endswith(".txt") and clean_name(f) is not None:
                out.append(f[:-4])
        out.sort()
        return out

    def read(self, name):
        """The piece's text, or None if there is no such piece."""
        name = clean_name(name)
        if name is None:
            return None
        try:
            with open(self._path(name)) as f:
                return f.read()
        except OSError:
            return None

    def check(self, text):
        """-> (piece, errors): piece is None when there are errors."""
        if not isinstance(text, str) or len(text) > TEXT_MAX:
            return None, ["the piece is longer than %d characters" % TEXT_MAX]
        try:
            return parse_piece(text, self.blade_of), []
        except PieceError as e:
            return None, list(e.errors)

    def write(self, name, text):
        """Save a piece after checking it. Returns a list of errors (empty = saved)."""
        clean = clean_name(name)
        if clean is None:
            return ["name: 1-%d letters, digits, spaces, - or _" % NAME_MAX]
        piece, errors = self.check(text)
        if errors:
            return errors
        tmp = self.dir + "/_new.tmp"
        try:
            try:
                os.mkdir(self.dir)
            except OSError:
                pass   # it is already there
            with open(tmp, "w") as f:
                f.write(text)
            try:
                os.remove(self._path(clean))
            except OSError:
                pass
            os.rename(tmp, self._path(clean))
        except OSError:
            return [READ_ONLY]
        return []

    def delete(self, name):
        """-> error text, or "" when the piece is gone."""
        name = clean_name(name)
        if name is None:
            return "no such piece"
        try:
            os.remove(self._path(name))
        except OSError:
            return "no such piece, or " + READ_ONLY
        return ""

    # --- settings ----------------------------------------------------------------------
    def load_settings(self, defaults):
        out = dict(defaults)
        try:
            with open(self.root + "/settings.json") as f:
                saved = json.load(f)
            for key in defaults:
                if key in saved and isinstance(saved[key], type(defaults[key])):
                    out[key] = saved[key]
        except (OSError, ValueError):
            pass
        return out

    def save_settings(self, settings):
        try:
            with open(self.root + "/settings.json", "w") as f:
                json.dump(settings, f)
            return True
        except OSError:
            return False

    # --- blade templates (from calibration; see listen.py) ---------------------------------
    def load_text(self, filename):
        try:
            with open(self.root + "/" + filename) as f:
                return f.read()
        except OSError:
            return None

    def save_text(self, filename, text):
        try:
            with open(self.root + "/" + filename, "w") as f:
                f.write(text)
            return True
        except OSError:
            return False

    # --- practice log ------------------------------------------------------------------
    def log(self, line):
        path = self.root + "/log.csv"
        try:
            try:
                size = os.stat(path)[6]
            except OSError:
                size = 0
            if size > LOG_MAX:
                with open(path) as f:
                    rows = f.read().split("\n")
                with open(path, "w") as f:
                    f.write("\n".join(rows[len(rows) // 2:]))
            with open(path, "a") as f:
                f.write(line + "\n")
            return True
        except OSError:
            return False

    def read_log(self):
        return self.load_text("log.csv") or ""
