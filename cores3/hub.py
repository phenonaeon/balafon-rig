# The CoreS3's command layer. The touch screen, the web page and the forwarded dial all act
# through Hub.command(); only the hub talks to the Sparkle (link.py). No hardware here:
# `write` sends bytes to the UART and every method takes the time in ms (never wrapping).
import link

HELLO_MS = 500           # hello repeats this often until the Sparkle answers
PING_MS = 1000           # heartbeat (the Sparkle drops the link after 3 s of silence)
LINK_TIMEOUT_MS = 2500   # nothing from the Sparkle for this long: the link is down
RESEND_MS = 400          # a piece line without an ack is sent again after this
MAX_TRIES = 8
WANT_MS = 1000           # how often a setting the Sparkle lost is sent again
SPEED_MIN, SPEED_MAX, SPEED_STEP = 40, 120, 5
GUIDE_MODES = ("full", "beats", "alternate", "fading", "off")
LOOP_MODES = ("off", "section", "ladder")
LISTEN_MODES = ("off", "score", "wait")
CAL_ARM_MS = 700         # after a calibration strike, the next one is ignored for this long
BEEP_HI, BEEP_LO, BEEP_MS = 1760, 880, 60   # count-in: beat 1 high, the rest low
LOG_MIN_MS = 20000       # a run shorter than this is not written to the practice log
NO_LINK = "no link to the player"

DEFAULTS = {
    "piece": "",          # the selected library piece
    "count_in": True,     # beeps for one bar before play starts
    "listen": 0,          # 0 off, 1 score, 2 wait
    "sensitivity": 5,     # 1 (deaf) .. 9 (hears everything)
    "latency_ms": 40,     # added to every hit's age: mic buffering not seen by the detector
    "rotation": 180,      # the CoreS3 sits upside-down in the hood
    "uart_swap": False,   # True if the two UART wires turned out crossed
    "wifi": False,        # start WiFi at power-on
}


def _int(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return int(v)
    if isinstance(v, str):
        try:
            return int(v.strip())
        except ValueError:
            return None
    return None


class Hub:
    def __init__(self, write, library, n_blades, settings, clock=None):
        self.write = write
        self.lib = library
        self.n_blades = n_blades
        self.settings = settings
        self.clock = clock            # () -> "YYYY-MM-DD,HH:MM" or "" when the clock isn't set
        self.dec = link.Decoder()
        self.up = False
        self.heard_at = 0
        self.hello_at = None
        self.ping_at = 0
        self.want_at = 0
        self.st = None                # the Sparkle's last state (link.parse_state)
        self.info = (0, 0)            # its loop rate (Hz) and worst pass gap (ms)
        self.pieces = library.names()
        self.piece_name = ""
        self.piece = None
        self.lines = None
        self.upload = None            # {"i", "at", "tries"} while a piece is being sent
        self.error = ""
        self.notice = ""
        self.events = []              # for the glue: see take_events()
        self.cal = None               # {"i", "arm_at", "got"} during the calibration walk
        self.calibrated = False       # set by the glue once blade templates exist
        self.count = None             # {"t0", "gap", "n", "next"} during the count-in
        self.hear = False             # play each stroke as a tone (mic off meanwhile)
        self.grab = False             # the dial scrolls a CoreS3 list
        self.dirty = False            # settings changed and need saving
        self.run = self._new_run()
        self.play_ms = 0
        self.last_s_at = None
        if settings.get("piece"):
            self._choose(settings["piece"])

    # --- small helpers -----------------------------------------------------------------
    def _new_run(self):
        return {"ok": 0, "miss": 0, "wrong": 0, "streak": 0, "best": 0, "late": 0}

    def _send(self, body):
        try:
            self.write(link.encode(body))
        except Exception as e:   # a failed write must not stop the UI
            self.error = "link write failed: %s" % e

    def _set(self, key, value):
        if self.settings.get(key) != value:
            self.settings[key] = value
            self.dirty = True

    def take_events(self):
        """Events for the glue, oldest first:
        ("beep", hz, ms)  ("tone", blade)  ("dial", clicks)  ("press",)  ("cal_done", [templates])"""
        out = self.events
        self.events = []
        return out

    def listen(self):
        """The listen mode actually wanted now (hear-it and calibration switch it off)."""
        if self.hear or self.cal is not None:
            return 0
        return self.settings["listen"]

    def speaker_wanted(self):
        return self.hear or self.count is not None

    def mic_wanted(self):
        if self.speaker_wanted():
            return False
        if self.cal is not None:
            return True
        return bool(self.up and self.st and self.st["play"] and self.listen() and self.calibrated)

    def playing_selected(self):
        return bool(self.st and self.piece_name and self.st["name"] == "link:" + self.piece_name)

    # --- link --------------------------------------------------------------------------
    def tick(self, now):
        if not self.up:
            if self.hello_at is None or now - self.hello_at >= HELLO_MS:
                self.hello_at = now
                self._send("HI %d" % link.PROTO)
        elif now - self.heard_at > LINK_TIMEOUT_MS:
            self._down(now)
        elif now - self.ping_at >= PING_MS:
            self.ping_at = now
            self._send("Z")
        if self.up and self.upload is not None and now - self.upload["at"] >= RESEND_MS:
            self.upload["tries"] += 1
            if self.upload["tries"] > MAX_TRIES:
                self.upload = None
                self.error = "the player did not take the piece"
            else:
                self._send_stage(now)
        if self.count is not None:
            c = self.count
            if not self.up:
                self.count = None
            else:
                while self.count is not None and now >= c["t0"] + c["next"] * c["gap"]:
                    if c["next"] < c["n"]:
                        self.events.append(("beep", BEEP_HI if c["next"] == 0 else BEEP_LO, BEEP_MS))
                        c["next"] += 1
                    else:
                        self.count = None
                        self._send("P 1")

    def _down(self, now):
        self.up = False
        self.hello_at = None
        self.upload = None
        self.count = None
        self.cal = None
        self._end_run()
        self.st = None
        self.last_s_at = None

    def _on_up(self, now):
        """The Sparkle just (re)started talking: give it everything it doesn't remember."""
        self._send_wants()
        self.want_at = now
        if self.piece_name and self.lines is not None:
            self._start_upload(now)

    def _send_wants(self):
        self._send("W %d" % self.listen())
        self._send("G %d" % int(self.grab))
        self._send("B %d" % int(self.hear))

    def feed(self, data, now):
        for body in self.dec.feed(data):
            self.heard_at = now
            cmd, arg = link.split(body)
            if cmd == "HI":
                v = link.ints(arg, 2)
                if v is None or v[0] != link.PROTO:
                    self.error = "the player speaks another link version: update both boards"
                    continue
                self.n_blades = v[1]
                self.up = True
                self.ping_at = now
                self._on_up(now)
            elif not self.up:
                continue            # no hello yet: its other lines mean nothing to us
            elif cmd == "S":
                self._state(link.parse_state(arg), now)
            elif cmd == "A":
                v = link.ints(arg, 1)
                if v and self.upload is not None and v[0] == self.upload["i"]:
                    self.upload["i"] += 1
                    self.upload["tries"] = 0
                    self._send_stage(now)
            elif cmd == "LK":
                if self.upload is not None:
                    self.upload = None
                    self.notice = "loaded " + self.piece_name
            elif cmd == "LE":
                if self.upload is not None:
                    self.upload = None
                    self.error = "the player refused the piece: " + arg
            elif cmd == "J":
                self._judged(arg)
            elif cmd == "N":
                v = link.ints(arg, 1)
                if v and self.hear and 0 <= v[0] < self.n_blades:
                    self.events.append(("tone", v[0]))
            elif cmd == "DL":
                v = link.ints(arg, 1)
                if v:
                    self.events.append(("dial", v[0]))
            elif cmd == "DP":
                self.events.append(("press",))
            elif cmd == "I":
                v = link.ints(arg, 2)
                if v:
                    self.info = (v[0], v[1])

    def _state(self, st, now):
        if st is None:
            return
        old = self.st
        if old is not None and st["seq"] < old["seq"] and old["seq"] - st["seq"] < 5000:
            self.st = st           # its counter went back: the Sparkle restarted
            self._on_up(now)
            old = None
        self.st = st
        if st["play"]:
            if old is None or not old["play"]:
                self.run = self._new_run()
                self.play_ms = 0
            elif self.last_s_at is not None:
                self.play_ms += now - self.last_s_at
        elif old is not None and old["play"]:
            self._end_run()
        self.last_s_at = now
        # It forgot a setting (it restarted, or dropped the link for a moment): say it again.
        if (st["listen"] != self.listen() or st["grab"] != int(self.grab)) \
                and self.cal is None and now - self.want_at >= WANT_MS:
            self.want_at = now
            self._send_wants()

    def _judged(self, arg):
        parts = arg.split()
        if len(parts) < 3:
            return
        r = self.run
        if parts[1] == "ok":
            r["ok"] += 1
            r["streak"] += 1
            if r["streak"] > r["best"]:
                r["best"] = r["streak"]
            try:
                r["late"] += int(parts[2])
            except ValueError:
                pass
        elif parts[1] in ("miss", "wrong"):
            r[parts[1]] += 1
            r["streak"] = 0

    def _end_run(self):
        """Play stopped: one line in the practice log if the run was long enough."""
        if self.play_ms >= LOG_MIN_MS and self.st is not None:
            r = self.run
            name = self.st["name"]
            if name.startswith("link:"):
                name = name[5:]
            stamp = self.clock() if self.clock else ""
            self.lib.log("%s,%s,%d,%d,%s,%d,%d,%d" % (
                stamp or ",", name.replace(",", " "), self.play_ms // 1000, self.st["speed"],
                LISTEN_MODES[self.st["listen"]] if 0 <= self.st["listen"] < 3 else "?",
                r["ok"], r["miss"], r["wrong"]))
        self.play_ms = 0

    # --- pieces ------------------------------------------------------------------------
    def refresh(self):
        self.pieces = self.lib.names()

    def forget(self, name):
        """A library piece was deleted: if it was the selected one, nothing is selected now.
        (The player keeps its copy until another piece is chosen.)"""
        if name and name == self.piece_name:
            self.piece_name = ""
            self.piece = None
            self.lines = None
            self.upload = None
            self._set("piece", "")

    def _choose(self, name):
        """Make a library piece the selected one. Returns an error text or ""."""
        text = self.lib.read(name)
        if text is None:
            return "no piece called %s" % name
        piece, errors = self.lib.check(text)
        if errors:
            return errors[0]
        lines = link.piece_lines(text)
        if len(lines) > link.MAX_PIECE_LINES:
            return "the piece has more than %d lines" % link.MAX_PIECE_LINES
        for i, line in enumerate(lines):
            if len(("D %d %s" % (i, line)).encode("utf-8")) > link.MAX_BODY:
                return "line %d of the piece is too long to send" % (i + 1)
        self.piece_name = name
        self.piece = piece
        self.lines = lines
        return ""

    def _start_upload(self, now):
        self.upload = {"i": 0, "at": now, "tries": 0}
        self._send_stage(now)

    def _send_stage(self, now):
        u = self.upload
        u["at"] = now
        n = len(self.lines)
        if u["i"] == 0:
            self._send("L %d %s" % (n, self.piece_name))
        if u["i"] < n:
            self._send("D %d %s" % (u["i"], self.lines[u["i"]]))
        else:
            self._send("E")

    # --- commands (touch, web and dial all come through here) ------------------------------
    def command(self, c, v=None, now=0):
        """Returns "" or the reason it could not be done (also kept in self.error)."""
        self.notice = ""
        err = self._command(c, v, now)
        self.error = err
        return err

    def _command(self, c, v, now):
        n = _int(v)
        st = self.st
        # --- things that work without the player ---
        if c == "select":
            if not isinstance(v, str):
                return "which piece?"
            err = self._choose(v)
            if err:
                return err
            self._set("piece", self.piece_name)
            if self.up:
                self._start_upload(now)
            return ""
        if c == "count_in":
            self._set("count_in", bool(n))
            return ""
        if c == "sensitivity":
            if n is None:
                return "sensitivity is 1 to 9"
            self._set("sensitivity", max(1, min(9, n)))
            return ""
        if c == "clear":
            return ""
        # --- the rest needs the Sparkle ---
        if not self.up or st is None:
            return NO_LINK
        if c == "speed" or c == "nudge":
            if n is None:
                return "speed is a number"
            if c == "nudge":
                n = st["speed"] + n * SPEED_STEP
            self._send("T %d" % max(SPEED_MIN, min(SPEED_MAX, n)))
        elif c == "play" or c == "toggle":
            on = (not st["play"]) if c == "toggle" else bool(n)
            if self.count is not None:      # a second press during the count-in cancels it
                self.count = None
                if on and c == "toggle":
                    return ""
            if on and not st["play"] and self.settings["count_in"] and self.playing_selected() \
                    and self.cal is None:
                gap = 60000.0 / (self.piece.bpm * st["speed"] / 100.0)
                self.count = {"t0": now, "gap": gap, "n": self.piece.beats_per_bar, "next": 0}
            else:
                self._send("P %d" % int(on))
        elif c == "restart":
            self._send("R")
        elif c == "mode" or c == "mode_next":
            n = (st["mode"] + 1) % len(GUIDE_MODES) if c == "mode_next" else n
            if n is None or not 0 <= n < len(GUIDE_MODES):
                return "no such guide mode"
            self._send("M %d" % n)
        elif c == "loop" or c == "loop_next":
            n = (st["loop"] + 1) % len(LOOP_MODES) if c == "loop_next" else n
            if n is None or not 0 <= n < len(LOOP_MODES):
                return "no such loop mode"
            self._send("O %d" % n)
        elif c == "click" or c == "click_toggle":
            self._send("K %d" % (int(not st["click"]) if c == "click_toggle" else int(bool(n))))
        elif c == "listen" or c == "listen_next":
            n = (self.settings["listen"] + 1) % len(LISTEN_MODES) if c == "listen_next" else n
            if n is None or not 0 <= n < len(LISTEN_MODES):
                return "no such listen mode"
            if n and not self.calibrated:
                return "calibrate first (Setup): the rig has not heard the blades yet"
            self._set("listen", n)
            if n:
                self.hear = False
            self._send_wants()
        elif c == "hear":
            self.hear = bool(n)
            self._send_wants()
        elif c == "grab":
            if self.grab != bool(n):
                self.grab = bool(n)
                self._send("G %d" % int(self.grab))
        elif c == "cal_start":
            self.count = None
            self.hear = False
            self._send("P 0")
            self.cal = {"i": 0, "arm_at": now + CAL_ARM_MS, "got": []}
            self._send("W 0")
            self._send("C 0")
        elif c == "cal_redo":
            if self.cal is None:
                return "not calibrating"
            if self.cal["i"] > 0:
                self.cal["i"] -= 1
                self.cal["got"].pop()
            self.cal["arm_at"] = now + CAL_ARM_MS
            self._send("C %d" % self.cal["i"])
        elif c == "cal_cancel":
            if self.cal is not None:
                self.cal = None
                self._send("C -1")
                self._send_wants()
        else:
            return "unknown command %s" % c
        return ""

    # --- listening ---------------------------------------------------------------------
    def hit(self, blade, age_ms):
        """The detector heard a blade."""
        if self.up and self.listen() and 0 <= blade < self.n_blades:
            self._send("H %d %d" % (blade, int(age_ms) + self.settings["latency_ms"]))

    def cal_armed(self, now):
        return self.cal is not None and now >= self.cal["arm_at"]

    def cal_capture(self, template, now):
        """The detector caught the strike for the blade now lit."""
        if not self.cal_armed(now):
            return
        c = self.cal
        c["got"].append(template)
        c["i"] += 1
        c["arm_at"] = now + CAL_ARM_MS
        if c["i"] >= self.n_blades:
            self.cal = None
            self.events.append(("cal_done", c["got"]))
            self._send("C -1")
            self._send_wants()
        else:
            self._send("C %d" % c["i"])

    # --- for the screens and the web page ---------------------------------------------------
    def snapshot(self):
        st = self.st or {}
        out = {"up": self.up, "selected": self.piece_name, "pieces": self.pieces,
               "error": self.error, "notice": self.notice, "uploading": self.upload is not None,
               "counting": self.count is not None, "hear": self.hear,
               "calibrated": self.calibrated, "run": self.run,
               "cal": None if self.cal is None else [self.cal["i"], self.n_blades],
               "info": [self.info[0], self.info[1], self.dec.bad],
               "count_in": self.settings["count_in"], "sensitivity": self.settings["sensitivity"],
               "want_listen": self.settings["listen"]}
        for key in link.STATE_FIELDS:
            out[key] = st.get(key, 0)
        out["name"] = st.get("name", "")
        return out
