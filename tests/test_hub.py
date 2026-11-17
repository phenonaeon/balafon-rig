"""The CoreS3 hub and library, alone and wired to the real board/code.py over the fake UART
(both ends of the link are the shipped code). Run: python -m pytest tests
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.abspath(os.path.join(HERE, "..", "board"))
CORES3 = os.path.abspath(os.path.join(HERE, "..", "cores3"))
for p in (BOARD, CORES3, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import link  # noqa: E402
from hub import DEFAULTS, Hub  # noqa: E402
from library import Library, clean_name  # noqa: E402
from piece import parse_balafon  # noqa: E402
from test_board_smoke import Rig  # noqa: E402

with open(os.path.join(BOARD, "balafon.txt")) as f:
    BLADE_OF = parse_balafon(f.read())[0]
with open(os.path.join(BOARD, "pieces", "kpanlogo.txt")) as f:
    KPANLOGO = f.read()
TWO = "title: Two\nbpm: 120\nR: A' . . . | . . . . | A' . . . | . . . .\nL: . . . . | C . . . | . . . . | C . . ."


class Tmp(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.lib = Library(self.root, BLADE_OF)
        self.assertEqual(self.lib.write("kpanlogo", KPANLOGO), [])
        self.assertEqual(self.lib.write("two", TWO), [])

    def tearDown(self):
        shutil.rmtree(self.root)


class TestLibrary(Tmp):
    def test_names_are_made_safe(self):
        self.assertEqual(clean_name(" My piece-2.txt "), "My piece-2")
        for bad in ("", "../x", "a/b", "a\\b", ".hidden", "x" * 41, "café", None, 5, "a\nb", "a.b"):
            self.assertIsNone(clean_name(bad), bad)

    def test_write_read_list_delete(self):
        self.assertEqual(self.lib.names(), ["kpanlogo", "two"])
        self.assertEqual(self.lib.read("two"), TWO)
        self.assertEqual(self.lib.write("two", TWO + "\n"), [])          # overwrite
        self.assertEqual(self.lib.read("two"), TWO + "\n")
        self.assertEqual(self.lib.delete("two"), "")
        self.assertEqual(self.lib.names(), ["kpanlogo"])
        self.assertIsNone(self.lib.read("two"))
        self.assertTrue(self.lib.delete("two"))
        self.assertEqual(os.listdir(os.path.join(self.root, "pieces")), ["kpanlogo.txt"])   # no temp file left

    def test_a_bad_piece_or_name_is_not_saved(self):
        errors = self.lib.write("bad", "R: A . .\n")
        self.assertIn("expected 16", errors[0])
        self.assertTrue(self.lib.write("../escape", TWO))
        self.assertTrue(self.lib.write("big", "# " + "x" * 30000))
        self.assertEqual(self.lib.names(), ["kpanlogo", "two"])
        self.assertFalse(os.path.exists(os.path.join(self.root, "escape.txt")))
        self.assertIsNone(self.lib.read("../settings"))

    def test_read_only_storage_is_reported_not_raised(self):
        os.chmod(os.path.join(self.root, "pieces"), 0o555)
        try:
            if os.access(os.path.join(self.root, "pieces"), os.W_OK):
                self.skipTest("running as root: cannot make a folder read-only")
            self.assertEqual(self.lib.write("new", TWO), ["storage is read-only (USB edit mode is on)"])
        finally:
            os.chmod(os.path.join(self.root, "pieces"), 0o755)

    def test_settings_keep_only_known_keys_of_the_right_type(self):
        self.assertEqual(self.lib.load_settings(DEFAULTS), DEFAULTS)
        with open(os.path.join(self.root, "settings.json"), "w") as f:
            f.write('{"piece": "two", "listen": "loud", "count_in": false, "extra": 1}')
        s = self.lib.load_settings(DEFAULTS)
        self.assertEqual((s["piece"], s["listen"], s["count_in"]), ("two", 0, False))
        self.assertNotIn("extra", s)
        with open(os.path.join(self.root, "settings.json"), "w") as f:
            f.write("{broken")
        self.assertEqual(self.lib.load_settings(DEFAULTS), DEFAULTS)
        self.assertTrue(self.lib.save_settings(s))
        self.assertEqual(self.lib.load_settings(DEFAULTS), s)

    def test_log_appends_and_trims(self):
        for i in range(3):
            self.assertTrue(self.lib.log("row %d" % i))
        self.assertEqual(self.lib.read_log(), "row 0\nrow 1\nrow 2\n")
        with open(os.path.join(self.root, "log.csv"), "w") as f:
            f.write("".join("old %05d\n" % i for i in range(8000)))        # 80 kB
        self.lib.log("newest")
        rows = self.lib.read_log().split("\n")
        self.assertTrue(3900 < len(rows) < 4100)
        self.assertEqual(rows[-2], "newest")


class Wire:
    """A hub and the real Sparkle program joined by the fake UART."""

    def __init__(self, lib, end_ms, settings=None, drop=None, start_ms=0, **rig_kw):
        self.rig = Rig(end_ms=end_ms, link=True, **rig_kw)
        self.sent = []                      # every body the hub wrote
        self.drop = drop                    # fn(direction, body) -> True to lose that line
        self.to_hub_dec = link.Decoder()
        s = dict(DEFAULTS)
        s.update(settings or {})
        self.hub = Hub(self._to_board, lib, 12, s, clock=lambda: "2026-11-17,10:30")
        self.hub.calibrated = True
        self.start_ms = start_ms
        self.events = []                    # every hub event, in order
        self.rig.on_write = self._to_hub
        self.rig.every = self._tick
        self.snaps = []                     # (t, snapshot) once per tick

    def _to_board(self, data):
        body = link.Decoder().feed(data)[0]
        self.sent.append((self.rig.t, body))
        if self.drop and self.drop("to_board", body):
            return
        self.rig.to_board += data

    def _to_hub(self, data):
        for body in self.to_hub_dec.feed(data):
            if self.drop and self.drop("to_hub", body):
                continue
            self.hub.feed(link.encode(body), self.rig.t)

    def _tick(self):
        if self.rig.t >= self.start_ms:
            self.hub.tick(self.rig.t)
        assert not (self.hub.mic_wanted() and self.hub.speaker_wanted())   # they share clock pins
        self.events += self.hub.take_events()
        self.snaps.append((self.rig.t, self.hub.snapshot()))

    def cmd(self, c, v=None):
        return lambda: self.hub.command(c, v, self.rig.t)

    def snap_at(self, t):
        return [s for (st, s) in self.snaps if st <= t][-1]

    def run(self, events, lost_ok=False):
        self.rig.events = events
        self.rig.run()
        assert self.rig.rx_bad == 0
        bad = [x for x in self.rig.log if x.startswith("link:") or x.startswith("link ")]
        if lost_ok:
            bad = [x for x in bad if x != "link lost"]
        assert not bad, bad
        return self


class TestHubWithBoard(Tmp):
    def test_link_comes_up_and_state_is_mirrored(self):
        w = Wire(self.lib, 3000).run({})
        s = w.snap_at(3000)
        self.assertTrue(s["up"])
        self.assertEqual((s["play"], s["speed"], s["name"], s["bars"]), (1, 100, "kpanlogo.txt", 4))
        self.assertEqual(w.hub.n_blades, 12)
        self.assertEqual(w.hub.dec.bad, 0)
        self.assertEqual([b for (t, b) in w.sent if b.startswith("HI")], ["HI 1"])
        self.assertTrue(2 <= len([b for (t, b) in w.sent if b == "Z"]) <= 3)   # 1 Hz heartbeat
        self.assertNotIn("link lost", w.rig.log)

    def test_every_control_reaches_the_player(self):
        w = Wire(self.lib, 4000)
        w.run({500: w.cmd("nudge", -3), 700: w.cmd("mode_next"), 900: w.cmd("loop", 2),
               1100: w.cmd("click_toggle"), 1300: w.cmd("toggle"), 1500: w.cmd("speed", 999)})
        s = w.snap_at(4000)
        self.assertEqual((s["play"], s["speed"], s["mode"], s["loop"], s["click"]), (0, 120, 1, 2, 0))
        self.assertEqual(w.snap_at(1280)["speed"], 85)
        self.assertEqual(w.hub.error, "")

    def test_bad_commands_are_refused_with_a_reason(self):
        w = Wire(self.lib, 2000)
        out = []
        for i, (c, v) in enumerate((("mode", 9), ("loop", "x"), ("speed", None), ("fly", 1),
                                    ("select", "nope"), ("select", 5), ("cal_redo", None),
                                    ("sensitivity", "loud"))):
            w_cmd = w.cmd(c, v)
            w.rig.events[600 + 20 * i] = (lambda f=w_cmd: out.append(f()))
        ev = dict(w.rig.events)
        w.run(ev)
        self.assertTrue(all(out), out)
        self.assertEqual(len(out), 8)
        s = w.snap_at(2000)
        self.assertEqual((s["play"], s["speed"], s["mode"], s["loop"]), (1, 100, 0, 0))

    def test_commands_before_the_link_is_up_say_so(self):
        hub = Hub(lambda data: None, self.lib, 12, dict(DEFAULTS))
        self.assertEqual(hub.command("toggle", None, 0), "no link to the player")
        self.assertEqual(hub.command("select", "two", 0), "")       # remembered for later
        self.assertEqual(hub.piece_name, "two")
        self.assertTrue(hub.dirty)

    def test_selecting_a_piece_loads_it_into_the_player(self):
        w = Wire(self.lib, 5000)
        w.run({1000: w.cmd("select", "two")})
        s = w.snap_at(5000)
        self.assertEqual((s["name"], s["selected"], s["bars"], s["uploading"]), ("link:two", "two", 1, False))
        self.assertEqual(w.hub.notice, "loaded two")
        self.assertEqual(w.hub.settings["piece"], "two")
        self.assertEqual(w.rig.screen.lines()[0], "Two")
        self.assertIn("playing link piece two", w.rig.log)

    def test_the_selected_piece_is_sent_again_at_every_link_up(self):
        w = Wire(self.lib, 4000, settings={"piece": "two"}).run({})
        self.assertEqual(w.snap_at(4000)["name"], "link:two")

    def test_a_load_survives_lost_lines_in_both_directions(self):
        seen = {}

        def drop(direction, body):
            key = (direction, body.split(" ")[0] + (" " + body.split(" ")[1] if body[0] in "DA" else ""))
            if body[0] in "LDEA" or body == "LK":
                seen[key] = seen.get(key, 0) + 1
                return seen[key] == 1          # the first copy of every load line is lost
            return False
        w = Wire(self.lib, 9000, drop=drop)
        w.run({1000: w.cmd("select", "two")})
        self.assertEqual(w.snap_at(9000)["name"], "link:two")
        self.assertEqual(w.hub.error, "")
        self.assertEqual(w.hub.notice, "loaded two")

    def test_a_dead_player_fails_the_load_with_a_message(self):
        w = Wire(self.lib, 9000, drop=lambda d, body: d == "to_hub" and body.startswith("A "))
        w.run({1000: w.cmd("select", "two")})
        self.assertEqual(w.hub.error, "the player did not take the piece")
        self.assertFalse(w.snap_at(9000)["uploading"])

    def test_count_in_beeps_one_bar_then_play_starts(self):
        w = Wire(self.lib, 9000, settings={"piece": "two"})
        w.run({3000: w.cmd("toggle"), 3500: w.cmd("nudge", -4), 4000: w.cmd("toggle")})
        beeps = [e for e in w.events if e[0] == "beep"]
        self.assertEqual([e[1] for e in beeps], [1760, 880, 880, 880])          # 4/4: one bar
        self.assertTrue(w.snap_at(4100)["counting"])
        self.assertEqual(w.snap_at(4100)["play"], 0)
        # 120 bpm at 80 % = 96 bpm = 625 ms a beat: play starts 4 beats after the press
        start = [t for (t, s) in w.snaps if t > 4000 and s["play"]][0]
        self.assertTrue(6500 <= start <= 6600, start)
        self.assertFalse(w.snap_at(start)["counting"])

    def test_a_second_press_cancels_the_count_in(self):
        w = Wire(self.lib, 6000, settings={"piece": "two"})
        w.run({3000: w.cmd("toggle"), 3500: w.cmd("toggle"), 4200: w.cmd("toggle")})
        self.assertEqual(w.snap_at(6000)["play"], 0)
        self.assertEqual(len([e for e in w.events if e[0] == "beep"]), 2)

    def test_no_count_in_when_switched_off_or_for_a_piece_of_the_players_own(self):
        w = Wire(self.lib, 3000, settings={"piece": "two", "count_in": False})
        w.run({2000: w.cmd("toggle"), 2300: w.cmd("toggle")})
        self.assertEqual(w.snap_at(3000)["play"], 1)
        w = Wire(self.lib, 3000)                    # nothing selected: Kpanlogo from the Sparkle
        w.run({1000: w.cmd("toggle"), 1300: w.cmd("toggle")})
        self.assertEqual(w.snap_at(3000)["play"], 1)
        self.assertEqual([e for e in w.events if e[0] == "beep"], [])

    def perfect(self, w, start, end, sloppy=0):
        """The 'detector': reports whatever blade the pods show as waited for."""
        def strike():
            if w.rig.frames:
                for b, c in enumerate(w.rig.frames[-1][1]):
                    if c in ((255, 255, 255), (0, 90, 255)):
                        w.hub.hit(b, 0)
        return {t: strike for t in range(start, end, 60)}

    def test_wait_mode_with_a_player_who_hits_every_lit_blade(self):
        w = Wire(self.lib, 12000, settings={"listen": 2})
        ev = self.perfect(w, 1000, 12000)
        w.run(ev)
        s = w.snap_at(12000)
        self.assertEqual(s["listen"], 2)
        self.assertGreater(s["run"]["ok"], 30)
        self.assertEqual((s["run"]["miss"], s["run"]["wrong"]), (0, 0))
        self.assertEqual(s["run"]["streak"], s["run"]["ok"])
        self.assertGreaterEqual(s["passes"], 1)

    def test_listening_needs_calibration_first(self):
        w = Wire(self.lib, 1500)
        w.hub.calibrated = False
        w.run({1000: w.cmd("listen", 2)})
        self.assertIn("calibrate first", w.hub.error)
        self.assertEqual(w.snap_at(1500)["listen"], 0)
        self.assertFalse(w.hub.mic_wanted())

    def test_mic_and_speaker_are_never_wanted_together(self):
        w = Wire(self.lib, 4000, settings={"listen": 1})
        w.run({2000: w.cmd("hear", 1)})
        self.assertTrue(w.hub.speaker_wanted() and not w.hub.mic_wanted())
        self.assertEqual(w.snap_at(4000)["listen"], 0)                # the mic is off while it plays
        tones = [e for e in w.events if e[0] == "tone"]
        self.assertGreater(len(tones), 5)
        self.assertEqual(tones[0][1] in (3, 5), True)

    def test_hear_off_restores_listening(self):
        w = Wire(self.lib, 5000, settings={"listen": 1})
        w.run({1000: w.cmd("hear", 1), 3000: w.cmd("hear", 0)})
        self.assertEqual(w.snap_at(2500)["listen"], 0)
        self.assertEqual(w.snap_at(5000)["listen"], 1)
        self.assertTrue(w.hub.mic_wanted())

    def test_calibration_walks_every_blade(self):
        w = Wire(self.lib, 16000, settings={"listen": 2})
        ev = {1000: w.cmd("cal_start")}
        lit_log = []

        def strike():
            f = w.rig.frames[-1][1]
            on = [i for i, c in enumerate(f) if c != (0, 0, 0)]
            lit_log.append(on)
            w.hub.cal_capture("T%d" % on[0], w.rig.t)
        for i in range(12):
            ev[2000 + 1000 * i] = strike
        ev[2100] = lambda: w.hub.cal_capture("too soon", w.rig.t)      # still ringing: ignored
        w.run(ev)
        self.assertEqual(lit_log, [[i] for i in range(12)])
        done = [e for e in w.events if e[0] == "cal_done"]
        self.assertEqual(done, [("cal_done", ["T%d" % i for i in range(12)])])
        self.assertEqual(w.snap_at(1500)["play"], 0)                  # paused for the walk
        self.assertEqual(w.snap_at(1500)["cal"], [0, 12])
        self.assertIsNone(w.snap_at(16000)["cal"])
        self.assertEqual(w.snap_at(16000)["listen"], 2)               # listening is back afterwards
        self.assertTrue(all(c != (0, 0, 0) for c in w.rig.frame_at(15900)))

    def test_calibration_redo_and_cancel(self):
        w = Wire(self.lib, 6000)
        w.run({1000: w.cmd("cal_start"), 2000: lambda: w.hub.cal_capture("a", w.rig.t),
               3000: lambda: w.hub.cal_capture("b", w.rig.t), 3500: w.cmd("cal_redo"),
               5000: w.cmd("cal_cancel")})
        self.assertEqual(w.snap_at(3400)["cal"], [2, 12])
        self.assertEqual(w.snap_at(4000)["cal"], [1, 12])
        self.assertEqual([i for i, c in enumerate(w.rig.frame_at(4500)) if c != (0, 0, 0)], [1])
        self.assertIsNone(w.snap_at(6000)["cal"])
        self.assertEqual([e for e in w.events if e[0] == "cal_done"], [])

    def test_dial_grab_turns_the_dial_into_events(self):
        w = Wire(self.lib, 3500)
        w.run({1000: w.cmd("grab", 1), 1500: w.rig.turn(2), 2000: w.rig.press(), 2100: w.rig.release(),
               3000: w.cmd("grab", 0)})
        self.assertEqual([e for e in w.events if e[0] in ("dial", "press")], [("dial", 2), ("press",)])
        self.assertEqual(w.snap_at(3500)["speed"], 100)
        self.assertEqual(w.snap_at(3500)["grab"], 0)

    def test_the_hub_notices_a_dead_player_and_recovers(self):
        gone = {"on": False}
        w = Wire(self.lib, 12000, settings={"listen": 2, "piece": "two"},
                 drop=lambda d, body: gone["on"])
        w.run({3000: lambda: gone.update(on=True), 8000: lambda: gone.update(on=False)}, lost_ok=True)
        self.assertFalse(w.snap_at(7000)["up"])
        self.assertEqual(w.snap_at(7000)["name"], "")
        s = w.snap_at(12000)
        self.assertTrue(s["up"])
        self.assertEqual((s["listen"], s["name"]), (2, "link:two"))   # everything was given again
        self.assertIn("link lost", w.rig.log)

    def test_a_player_restart_is_noticed_from_its_counter(self):
        w = Wire(self.lib, 1000, settings={"listen": 1, "piece": "two"}).run({})
        hub = w.hub
        n = len(w.sent)
        st = dict(hub.st)
        st.update(seq=1, listen=0, name="kpanlogo.txt")
        body = link.state_line([st[k] for k in link.STATE_FIELDS], st["name"])
        hub.feed(link.encode(body), 1100)
        again = [b for (t, b) in w.sent[n:]]
        self.assertIn("W 1", again)
        self.assertTrue(any(b.startswith("L ") for b in again))

    def test_a_run_goes_into_the_practice_log(self):
        w = Wire(self.lib, 30000, settings={"listen": 2, "count_in": False})
        ev = self.perfect(w, 1000, 26000)
        ev[26000] = w.cmd("toggle")
        ev[27000] = w.cmd("toggle")          # a 2 s run after this: too short to log
        ev[29000] = w.cmd("toggle")
        w.run(ev)
        rows = self.lib.read_log().strip().split("\n")
        self.assertEqual(len(rows), 1)
        f = rows[0].split(",")
        self.assertEqual(f[:3], ["2026-11-17", "10:30", "kpanlogo.txt"])
        self.assertTrue(24 <= int(f[3]) <= 26, f)
        self.assertEqual((f[4], f[5]), ("100", "wait"))
        self.assertGreater(int(f[6]), 60)
        self.assertEqual(f[7:], ["0", "0"])

    def test_wrong_protocol_version_is_reported(self):
        hub = Hub(lambda data: None, self.lib, 12, dict(DEFAULTS))
        hub.feed(link.encode("HI 2 12"), 0)
        self.assertFalse(hub.up)
        self.assertIn("another link version", hub.error)

    def test_garbage_and_strays_do_not_break_the_hub(self):
        hub = Hub(lambda data: None, self.lib, 12, dict(DEFAULTS))
        hub.feed(b"\xff\xfe\n" + link.encode("S 1 2") + link.encode("A 3") + link.encode("LK"), 0)
        hub.feed(link.encode("HI 1 12"), 10)
        for body in ("S junk", "A x", "J", "J 1", "N 99", "DL x", "I 1", "LE", "??", "A 7", "LK", "N 3"):
            hub.feed(link.encode(body), 20)
        self.assertTrue(hub.up)
        self.assertEqual(hub.take_events(), [])
        self.assertIsNone(hub.st)
        self.assertEqual(hub.snapshot()["speed"], 0)


if __name__ == "__main__":
    unittest.main()
