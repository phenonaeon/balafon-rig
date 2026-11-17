# Sparkle <-> CoreS3 link: text lines over the 3-wire UART (115200 baud).
# The same file runs on both boards and on the laptop (tests), so no hardware is touched here.
#
# One message per line:  <body>*<XX>\n   XX = sum of the body's bytes, modulo 256, in hex.
# A line with a wrong checksum, a missing "*" or more than MAX_BODY bytes is dropped and counted.
#
# CoreS3 -> Sparkle                          Sparkle -> CoreS3
#   HI <proto>          hello                  HI <proto> <blades>   hello reply (a snapshot S follows)
#   Z                   heartbeat (1 Hz)       S <fields>            state, 10 Hz and after any change
#   T <percent>         speed                  A <i>                 piece line i received
#   P <0|1>             pause / play           LK                    piece accepted
#   R                   back to the start      LE <text>             piece refused, with the reason
#   M <i>               guide mode             J <blade> <r> <ms>    judgement: r = ok / wrong / miss,
#   O <i>               loop mode                                    ms = how late the hit was (ok only)
#   K <0|1>             earbud click           N <blade>             a stroke is due now (if B is on)
#   W <0|1|2>           listen: off/score/wait DL <n>, DP            dial turned / pressed (if G is on)
#   H <blade> <age_ms>  a blade was struck     I <hz> <worst_ms>     loop rate and worst pass gap, per 5 s
#   C <blade>           light one blade (-1 = off): calibration
#   G <0|1>             dial events go to the CoreS3 instead of the player
#   B <0|1>             send N lines (for "hear it")
#   L <n> <name>, D <i> <text>, E    load a piece: n lines, each acked with A <i>, then LK or LE
#
# S fields: seq play speed mode loop click listen low grab bar beat bars passes piece-name...
#   bar and beat count from 1; piece-name is the rest of the line ("link:" + name for a loaded piece).

PROTO = 1
MAX_BODY = 200          # bytes in one message body
MAX_PIECE_LINES = 400   # a loaded piece may not be longer than this


def checksum(data):
    total = 0
    for b in data:
        total += b
    return total & 0xFF


def encode(body):
    """str -> the bytes to send (body, checksum, newline)."""
    data = body.encode("utf-8")
    if len(data) > MAX_BODY or b"\n" in data or b"\r" in data:
        raise ValueError("message too long or contains a line break")
    return data + b"*" + ("%02X" % checksum(data)).encode("utf-8") + b"\n"


class Decoder:
    """Feed it whatever bytes arrived; it returns the complete, valid message bodies (as str)."""

    def __init__(self):
        self.buf = b""
        self.skipping = False   # inside an over-long line: drop bytes until its newline
        self.bad = 0            # dropped lines (checksum, format, length, encoding)

    def feed(self, data):
        out = []
        self.buf += data
        while True:
            i = self.buf.find(b"\n")
            if i < 0:
                if len(self.buf) > MAX_BODY + 8:
                    self.buf = b""
                    if not self.skipping:
                        self.skipping = True
                        self.bad += 1
                return out
            line = self.buf[:i]
            self.buf = self.buf[i + 1:]
            if self.skipping:
                self.skipping = False
                continue
            if line.endswith(b"\r"):
                line = line[:-1]
            if not line:
                continue
            body = self._check(line)
            if body is None:
                self.bad += 1
            else:
                out.append(body)

    def _check(self, line):
        if len(line) < 4 or len(line) > MAX_BODY + 3 or line[-3:-2] != b"*":
            return None
        data = line[:-3]
        try:
            if int(line[-2:].decode("utf-8"), 16) != checksum(data):
                return None
            return data.decode("utf-8")
        except (ValueError, UnicodeError):
            return None


def clip(text, limit):
    """text cut so that it is at most `limit` bytes of UTF-8."""
    while len(text.encode("utf-8")) > limit:
        text = text[:-1]
    return text


def split(body):
    """'T 105' -> ('T', '105'); 'R' -> ('R', '')."""
    i = body.find(" ")
    if i < 0:
        return body, ""
    return body[:i], body[i + 1:]


def ints(text, n):
    """The first n space-separated whole numbers of text, or None if they aren't all there."""
    parts = text.split()
    if len(parts) < n:
        return None
    try:
        return [int(p) for p in parts[:n]]
    except ValueError:
        return None


STATE_FIELDS = ("seq", "play", "speed", "mode", "loop", "click", "listen", "low", "grab",
                "bar", "beat", "bars", "passes")


def state_line(values, name):
    """values: the STATE_FIELDS numbers in order; name: the piece name."""
    return "S " + " ".join([str(int(v)) for v in values]) + " " + name


def parse_state(text):
    """The text after 'S ' -> dict with the STATE_FIELDS and 'name', or None if malformed."""
    n = len(STATE_FIELDS)
    parts = text.split(" ", n)
    if len(parts) < n:
        return None
    try:
        out = {}
        for key, p in zip(STATE_FIELDS, parts[:n]):
            out[key] = int(p)
    except ValueError:
        return None
    out["name"] = parts[n] if len(parts) > n else ""
    return out


def piece_lines(text):
    """A piece file -> the lines to send: comments stripped, blank lines kept (they end bars),
    leading and trailing blank lines dropped."""
    out = []
    for raw in text.replace("\r", "").split("\n"):
        i = raw.find("#")
        if i >= 0:
            raw = raw[:i]
        out.append(raw.strip())
    while out and not out[0]:
        out.pop(0)
    while out and not out[-1]:
        out.pop()
    return out


class Loader:
    """Sparkle side of a piece load. Lines must arrive in order; a repeat of the last line is
    acked again (its ack was lost); anything else out of order is ignored (the sender resends)."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.name = None
        self.count = 0
        self.lines = []

    def begin(self, text):
        """'<n> <name>' -> True if a load started."""
        self.reset()
        head, name = split(text)
        try:
            n = int(head)
        except ValueError:
            return False
        if n < 1 or n > MAX_PIECE_LINES or not name:
            return False
        self.name = name
        self.count = n
        return True

    def data(self, text):
        """'<i> <line>' -> the index to ack, or None."""
        if self.name is None:
            return None
        head, line = split(text)
        try:
            i = int(head)
        except ValueError:
            return None
        if i == len(self.lines) and i < self.count:
            self.lines.append(line)
            return i
        if i == len(self.lines) - 1 and self.lines[i] == line:
            return i
        return None

    def end(self):
        """-> (name, text) if every line arrived, else None. Always ends the load."""
        ok = self.name is not None and len(self.lines) == self.count
        result = (self.name, "\n".join(self.lines)) if ok else None
        self.reset()
        return result
