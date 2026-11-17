"""The Sparkle <-> CoreS3 link: the line codec, the piece loader, the judge, and the real
board/code.py driven over a fake UART by a scripted CoreS3. Run: python -m pytest tests
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.abspath(os.path.join(HERE, "..", "board"))
sys.path.insert(0, BOARD)
sys.path.insert(0, HERE)

import link  # noqa: E402
from judge import Judge  # noqa: E402
from test_board_smoke import Rig  # noqa: E402

HAND_FULL = ((255, 255, 255), (0, 90, 255))   # a pod at full hand colour: the stroke being waited for


class TestCodec(unittest.TestCase):
    def test_round_trip(self):
        d = link.Decoder()
        self.assertEqual(d.feed(link.encode("T 105") + link.encode("R")), ["T 105", "R"])
        self.assertEqual(d.bad, 0)

    def test_split_across_reads_and_crlf(self):
        d = link.Decoder()
        data = link.encode("S 1 2 3")[:-1] + b"\r\n"
        self.assertEqual(d.feed(data[:3]), [])
        self.assertEqual(d.feed(data[3:]), ["S 1 2 3"])

    def test_bad_lines_are_dropped_and_counted(self):
        d = link.Decoder()
        good = link.encode("P 1")
        flipped = b"P 0" + good[3:]                      # body changed, checksum not
        self.assertEqual(d.feed(flipped + b"junk\n" + b"*ZZ\n" + b"\n" + good), ["P 1"])
        self.assertEqual(d.bad, 3)                       # the empty line is not an error

    def test_overlong_line_is_skipped_then_recovers(self):
        d = link.Decoder()
        self.assertEqual(d.feed(b"x" * 500), [])
        self.assertEqual(d.feed(b"x" * 500 + b"\n" + link.encode("Z")), ["Z"])
        self.assertEqual(d.bad, 1)

    def test_every_single_byte_corruption_is_caught_or_harmless(self):
        line = link.encode("H 7 40")
        for i in range(len(line) - 1):
            for flip in (1, 0x20, 0x80):
                bad = bytearray(line)
                bad[i] ^= flip
                got = link.Decoder().feed(bytes(bad))
                self.assertIn(got, ([], ["H 7 40"]), (i, flip, got))

    def test_utf8_and_limits(self):
        d = link.Decoder()
        self.assertEqual(d.feed(link.encode("D 0 title: Djolé")), ["D 0 title: Djolé"])
        with self.assertRaises(ValueError):
            link.encode("x" * (link.MAX_BODY + 1))
        with self.assertRaises(ValueError):
            link.encode("a\nb")
        self.assertEqual(link.clip("é" * 10, 7), "é" * 3)

    def test_state_round_trip(self):
        body = link.state_line((7, True, 105, 1, 2, False, 2, 0, 1, 3, 4, 8, 5), "link:Kpan logo")
        s = link.parse_state(link.split(body)[1])
        self.assertEqual((s["seq"], s["play"], s["speed"], s["listen"], s["bar"], s["passes"]),
                         (7, 1, 105, 2, 3, 5))
        self.assertEqual(s["name"], "link:Kpan logo")
        self.assertIsNone(link.parse_state("1 2 3"))
        self.assertIsNone(link.parse_state("a b c d e f g h i j k l m n"))

    def test_piece_lines_strip_comments_keep_bar_breaks(self):
        text = "# top\n\ntitle: X  # note\nR: A . . .\n\nR: . A . .\n\n\n"
        self.assertEqual(link.piece_lines(text), ["title: X", "R: A . . .", "", "R: . A . ."])


class TestLoader(unittest.TestCase):
    def test_in_order_with_a_repeated_line(self):
        ld = link.Loader()
        self.assertTrue(ld.begin("3 my piece"))
        self.assertEqual(ld.data("0 title: X"), 0)
        self.assertEqual(ld.data("0 title: X"), 0)      # ack lost: the sender repeats it
        self.assertIsNone(ld.data("2 skipped ahead"))
        self.assertEqual(ld.data("1 "), 1)              # an empty line
        self.assertEqual(ld.data("2 R: A"), 2)
        self.assertIsNone(ld.data("3 one too many"))
        self.assertEqual(ld.end(), ("my piece", "title: X\n\nR: A"))

    def test_refusals(self):
        ld = link.Loader()
        self.assertFalse(ld.begin("0 x"))
        self.assertFalse(ld.begin("abc x"))
        self.assertFalse(ld.begin("5"))
        self.assertFalse(ld.begin("%d x" % (link.MAX_PIECE_LINES + 1)))
        self.assertIsNone(ld.data("0 no load running"))
        self.assertTrue(ld.begin("2 x"))
        ld.data("0 a")
        self.assertIsNone(ld.end())                     # one line short
        self.assertIsNone(ld.data("1 b"))               # and the load is over


class TestJudge(unittest.TestCase):
    def make(self):
        # a 16-cell loop: blade 3 at 0, 5 at 3, 3 at 4, blades 1 and 3 together at 12
        j = Judge([(0, 3, "L"), (3, 5, "R"), (4, 3, "L"), (12, 1, "R"), (12, 3, "L")], 16)
        j.start(0.0)
        return j

    def test_reached_reports_each_occurrence_once_across_loops(self):
        j = self.make()
        self.assertEqual([j.blade(k) for k in j.reached(0.0)], [3])
        self.assertEqual(j.reached(2.9), [])
        self.assertEqual([j.blade(k) for k in j.reached(12.0)], [5, 3, 1, 3])
        self.assertEqual([(j.time(k), j.blade(k)) for k in j.reached(19.5)], [(16, 3), (19, 5)])

    def test_start_mid_loop_keeps_a_stroke_exactly_at_pos(self):
        j = Judge([(0, 3, "L"), (4, 2, "R")], 8)
        j.start(20.0)                                    # loop 2, cell 4
        self.assertEqual([(j.time(k), j.blade(k)) for k in j.reached(24.0)], [(20, 2), (24, 3)])

    def test_wait_holds_until_every_blade_of_a_chord_is_hit(self):
        j = self.make()
        self.assertEqual(j.hold(1.0), 0)
        j.reached(0.0)
        self.assertEqual([j.blade(k) for k in j.pending()], [3])
        self.assertFalse(j.hit_wait(5, 0.0, 1.0))        # wrong blade (5 is due at 3, too far ahead)
        self.assertTrue(j.hit_wait(3, 0.0, 1.0))
        self.assertEqual(j.pending(), [])
        self.assertEqual(j.hold(2.0), None)
        self.assertEqual(j.hold(13.0), 3)
        j.reached(3.0)
        self.assertTrue(j.hit_wait(5, 3.0, 1.0))
        self.assertTrue(j.hit_wait(3, 3.0, 1.0))         # the stroke at 4, struck a little early
        self.assertEqual(j.hold(13.0), 12)
        j.reached(12.0)
        self.assertTrue(j.hit_wait(1, 12.0, 1.0))
        self.assertEqual(j.hold(13.0), 12)               # blade 3 of the chord still due
        self.assertEqual([j.blade(k) for k in j.pending()], [3])
        self.assertTrue(j.hit_wait(3, 12.0, 1.0))
        self.assertEqual(j.hold(15.9), None)
        self.assertEqual(j.hold(16.5), 16)               # next pass
        self.assertFalse(j.hit_wait(1, 12.0, 1.0))       # nothing left for blade 1 in reach

    def test_score_takes_the_nearest_and_reports_lateness(self):
        j = self.make()
        j.reached(4.5)
        self.assertAlmostEqual(j.hit_timed(3, 4.3, 1.0), 0.3)    # the 4, not the 0 (too far)
        self.assertIsNone(j.hit_timed(3, 4.4, 1.0))              # already taken
        self.assertAlmostEqual(j.hit_timed(5, 2.5, 1.0), -0.5)   # early
        self.assertIsNone(j.hit_timed(9, 3.0, 1.0))              # a blade the pattern never uses
        self.assertEqual(j.misses(4.5, 1.0), [3])                # the stroke at 0 went unhit
        self.assertEqual(j.misses(13.5, 1.0), [1, 3])
        self.assertEqual(j.misses(14.0, 1.0), [])

    def test_forget_drops_pending_strokes(self):
        j = self.make()
        j.reached(5.0)
        j.forget()
        self.assertEqual(j.misses(5.5, 0.4), [])              # 0, 3 and 4 are forgotten, not missed
        self.assertEqual(j.pending(), [])

    def test_no_strokes_never_loops_forever(self):
        j = Judge([], 16)
        j.start(3.0)
        self.assertEqual(j.reached(1000.0), [])
        self.assertIsNone(j.hold(1000.0))
        self.assertEqual(j.misses(1000.0, 1.0), [])
        self.assertFalse(j.hit_wait(1, 5.0, 1.0))
        self.assertIsNone(j.hit_timed(1, 5.0, 1.0))


def beat(rig, every=1000, until=60000):
    """Heartbeats so the link stays up for the whole run."""
    return {t: rig.say("Z") for t in range(every, until, every)}


def states(rig):
    return [link.parse_state(link.split(b)[1]) for b in rig.got("S")]


def lit(frame):
    """Blades shown at a full hand colour."""
    return [i for i, c in enumerate(frame) if c in HAND_FULL]


class TestBoardLink(unittest.TestCase):
    def run_rig(self, end_ms, events, **kw):
        rig = Rig(end_ms=end_ms, link=True, **kw)
        ev = beat(rig, until=end_ms)
        for t, fn in events(rig).items():
            assert t not in ev, t
            ev[t] = fn
        rig.events = ev
        rig.run()
        self.assertEqual(rig.rx_bad, 0)
        self.assertEqual([x for x in rig.log if x.startswith("link:") or x.startswith("link ")], [])
        return rig

    def test_silent_until_hello_then_state_at_10_hz(self):
        rig = self.run_rig(3000, lambda r: {500: r.say("HI 1")})
        self.assertEqual(rig.got("HI"), ["HI 1 12"])
        self.assertTrue(all(t >= 500 for (t, b) in rig.rx))
        st = states(rig)
        self.assertTrue(22 <= len(st) <= 27, len(st))            # 2.5 s at 10 Hz
        self.assertNotIn(None, st)
        self.assertEqual([s["seq"] for s in st], list(range(1, len(st) + 1)))
        s = st[-1]
        self.assertEqual((s["play"], s["speed"], s["mode"], s["loop"], s["click"], s["listen"],
                          s["low"], s["grab"], s["bars"], s["name"]),
                         (1, 100, 0, 0, 1, 0, 0, 0, 4, "kpanlogo.txt"))
        self.assertEqual((s["bar"], s["beat"]), (2, 1))          # 3 s at 100 bpm: 5 beats in

    def test_no_link_hardware_plays_on(self):
        rig = Rig(end_ms=2000).run()
        self.assertTrue(any(x.startswith("no link") for x in rig.log))
        self.assertIn("playing kpanlogo.txt at 100 %", rig.log)

    def test_commands_set_what_the_dial_sets(self):
        rig = self.run_rig(9000, lambda r: {
            300: r.say("HI 1"), 500: r.say("T 85"), 700: r.say("M 2"), 900: r.say("O 2"),
            1100: r.say("K 0"), 1300: r.say("P 0"), 1500: r.say("T 300"), 1700: r.say("W 1")})
        s = states(rig)[-1]
        self.assertEqual((s["play"], s["speed"], s["mode"], s["loop"], s["click"], s["listen"]),
                         (0, 120, 2, 2, 0, 1))
        self.assertEqual(rig.nvm[2], 120)                        # saved like a dial change
        self.assertEqual(rig.nvm[3], 2)

    def test_a_change_is_reported_at_once(self):
        rig = self.run_rig(2000, lambda r: {300: r.say("HI 1"), 1010: r.say("P 0")})
        t_paused = [t for (t, b) in rig.rx if b.startswith("S ")
                    and link.parse_state(link.split(b)[1])["play"] == 0][0]
        self.assertLessEqual(t_paused, 1060)

    def test_bad_arguments_and_noise_change_nothing(self):
        def ev(r):
            def noise():
                r.to_board += b"\xff\x00garbage*00\n" + link.encode("T abc") + link.encode("M 99") \
                    + link.encode("H x y") + link.encode("H 99 0") + link.encode("W 7") \
                    + link.encode("C 40") + link.encode("D 0 stray") + link.encode("??") \
                    + link.encode("O -1") + link.encode("T")
            return {300: r.say("HI 1"), 600: noise}
        rig = self.run_rig(2500, ev)
        s = states(rig)[-1]
        self.assertEqual((s["play"], s["speed"], s["mode"], s["loop"], s["listen"]), (1, 100, 0, 0, 0))
        self.assertGreater(len(states(rig)), 15)                 # still running

    def test_link_loss_drops_wait_mode_and_the_rig_plays_on(self):
        rig = Rig(end_ms=9000, link=True)
        rig.events = {300: rig.say("HI 1", "W 2", "G 1"), 1000: rig.say("Z"), 5500: rig.turn(-2)}
        rig.run()
        self.assertIn("link lost", rig.log)
        last_s = max(t for (t, b) in rig.rx if b.startswith("S "))
        self.assertTrue(3900 <= last_s <= 4200, last_s)          # 3 s after the last heartbeat
        self.assertEqual(lit(rig.frame_at(3500)), [5])           # held at the stroke at cell 3...
        hits5 = [t for (t, f) in rig.frames if t > 4200 and max(f[5]) > 150]
        self.assertTrue(hits5)                                   # ...then playing again
        self.assertIn("speed 90 %", rig.log)                     # and the dial is the player's again

    def test_wait_mode_holds_at_each_stroke_until_it_is_hit(self):
        rig = self.run_rig(6000, lambda r: {
            300: r.say("HI 1", "W 2"),
            2010: r.say("H 9 0"),          # wrong blade
            2510: r.say("H 5 0"),          # the stroke at cell 3 (right hand, blade 5)
            4010: r.say("H 3 0"),          # the stroke at cell 4 (left hand, blade 3)
        })
        # wait mode began at 300 ms, after the stroke at cell 0: the first hold is cell 3
        self.assertEqual(lit(rig.frame_at(2000)), [5])
        self.assertEqual(rig.frame_at(2000)[5], (255, 255, 255))  # right-hand colour
        self.assertEqual(rig.frame_at(2040)[9], (160, 0, 0))     # wrong: red on the struck blade
        self.assertEqual(lit(rig.frame_at(2400)), [5])           # still waiting
        self.assertEqual(rig.frame_at(2560)[5], (0, 160, 0))     # hit: green
        self.assertEqual(lit(rig.frame_at(3900)), [3])           # now held at cell 4
        self.assertEqual(rig.frame_at(3900)[3], (0, 90, 255))    # left-hand colour
        self.assertEqual(lit(rig.frame_at(5900)), [5])           # then at cell 6
        self.assertEqual(rig.got("J"), ["J 9 wrong 0", "J 5 ok 0", "J 3 ok 0"])
        s = states(rig)[-1]
        self.assertEqual((s["bar"], s["beat"], s["listen"]), (1, 2, 2))
        self.assertEqual(rig.screen.lines()[3], "wait ok2 x1")
        # no click while the clock is held (the last beat crossed was beat 2, at cell 4)
        self.assertEqual([t for (t, f) in rig.clicks() if t > 4800], [])

    def test_wait_mode_takes_a_slightly_early_strike(self):
        # held at cell 3; once it is hit, cell 4 is 150 ms away: strike blade 3 100 ms early
        rig = self.run_rig(3000, lambda r: {300: r.say("HI 1", "W 2"), 1010: r.say("H 5 0"),
                                            1070: r.say("H 3 0")})
        self.assertEqual(rig.got("J"), ["J 5 ok 0", "J 3 ok 0"])
        self.assertEqual(lit(rig.frame_at(2900)), [5])           # sailed past cell 4, held at cell 6

    def test_wait_mode_with_the_guide_off_shows_no_hint(self):
        rig = self.run_rig(2000, lambda r: {300: r.say("HI 1", "M 4", "W 2")})
        self.assertEqual(lit(rig.frame_at(1900)), [])

    def test_score_mode_judges_timing_and_misses(self):
        # strokes: blade 3 at 0 ms, blade 5 at 450 ms, blade 3 at 600 ms, blade 5 at 900 ms (from ~40 ms)
        rig = self.run_rig(2500, lambda r: {
            20: r.say("HI 1", "W 1"),
            510: r.say("H 5 0"),           # about 20-40 ms late
            650: r.say("H 3 60"),          # struck 60 ms before it was reported: about on time
            700: r.say("H 9 0"),           # a blade with nothing due
        })
        j = rig.got("J")
        self.assertEqual(j[0], "J 3 miss 0")                     # the stroke at 0 ms: nobody hit it
        ok5 = [x for x in j if x.startswith("J 5 ok")][0]
        self.assertTrue(0 <= int(ok5.split()[3]) <= 80, ok5)
        ok3 = [x for x in j if x.startswith("J 3 ok")][0]
        self.assertTrue(-60 <= int(ok3.split()[3]) <= 40, ok3)
        self.assertIn("J 9 wrong 0", j)
        self.assertIn("J 5 miss 0", j)                           # the stroke at 900 ms
        self.assertEqual(rig.screen.lines()[3].split()[0], "score")

    def test_hits_are_ignored_when_listening_is_off_or_paused(self):
        rig = self.run_rig(2000, lambda r: {300: r.say("HI 1"), 500: r.say("H 3 0"),
                                            700: r.say("P 0", "W 1"), 900: r.say("H 3 0")})
        self.assertEqual(rig.got("J"), [])

    def test_strokes_are_announced_when_asked(self):
        rig = self.run_rig(1500, lambda r: {20: r.say("HI 1", "B 1")})
        got = [(t, b) for (t, b) in rig.rx if b.startswith("N ")]
        self.assertEqual([b for (t, b) in got], ["N 3", "N 5", "N 3", "N 5", "N 3"])   # cells 0 3 4 6 8
        self.assertTrue(abs(got[1][0] - got[0][0] - 450) <= 40, got)

    def test_dial_grab_sends_the_dial_to_the_cores3(self):
        def ev(r):
            return {300: r.say("HI 1", "G 1"), 600: r.turn(3), 900: r.press(), 1040: r.release(),
                    2400: r.say("G 0"), 2700: r.turn(1),
                    3200: r.say("G 1"), 3400: r.press(), 3600: r.turn(2), 3900: r.release()}
        rig = self.run_rig(4500, ev)
        self.assertEqual(rig.got("DL"), ["DL 3"])
        self.assertEqual(rig.got("DP"), ["DP"])
        self.assertNotIn("paused", rig.log)
        self.assertNotIn("speed 115 %", rig.log)
        self.assertIn("speed 105 %", rig.log)                    # after the grab ended
        self.assertEqual(states(rig)[-1]["speed"], 105)          # hold + turn while grabbed: nothing

    def test_calibration_lights_one_blade(self):
        rig = self.run_rig(2000, lambda r: {300: r.say("HI 1", "P 0", "C 7"), 1200: r.say("C -1")})
        f = rig.frame_at(1000)
        self.assertEqual([i for i, c in enumerate(f) if c != (0, 0, 0)], [7])
        self.assertTrue(all(c != (0, 0, 0) for c in rig.frame_at(1900)))   # sticker glow again

    def load(self, r, name, text, start, step=40):
        lines = link.piece_lines(text)
        ev = {start: r.say("L %d %s" % (len(lines), name))}
        for i, line in enumerate(lines):
            ev[start + step * (i + 1)] = r.say("D %d %s" % (i, line))
        ev[start + step * (len(lines) + 1)] = r.say("E")
        return ev

    PIECE = "title: Two\nbpm: 120\nR: A' . . . | . . . . | A' . . . | . . . .\nL: . . . . | C . . . | . . . . | C . . ."

    def test_a_loaded_piece_starts_on_the_next_bar(self):
        def ev(r):
            e = self.load(r, "two", self.PIECE, 420)
            e[300] = r.say("HI 1")
            return e
        rig = self.run_rig(5000, ev)
        self.assertEqual(rig.got("A"), ["A 0", "A 1", "A 2", "A 3"])
        self.assertEqual(rig.got("LK"), ["LK"])
        self.assertIn("playing link piece two", rig.log)
        names = [(t, link.parse_state(link.split(b)[1])["name"]) for (t, b) in rig.rx if b.startswith("S ")]
        switch = [t for (t, n) in names if n == "link:two"][0]
        self.assertTrue(2400 <= switch <= 2560, switch)          # bar 2 of Kpanlogo starts at 2.4 s
        s = states(rig)[-1]
        self.assertEqual((s["bars"], s["play"]), (1, 1))
        self.assertEqual(rig.screen.lines()[0], "Two")
        self.assertEqual(rig.screen.lines()[1], "120 bpm x 100%")
        hi_a = [t for (t, f) in rig.frames if t > switch and max(f[10]) > 150]   # A' = blade 10
        self.assertTrue(hi_a)

    def test_a_loaded_piece_starts_at_once_when_paused_and_the_dial_returns_to_local(self):
        def ev(r):
            e = self.load(r, "two", self.PIECE, 600)
            e[300] = r.say("HI 1", "P 0")
            e[2100] = r.press()
            e[2300] = r.turn(1)
            e[2600] = r.release()
            return e
        rig = self.run_rig(3500, ev)
        names = [(t, link.parse_state(link.split(b)[1])["name"]) for (t, b) in rig.rx if b.startswith("S ")]
        self.assertTrue([t for (t, n) in names if n == "link:two"][0] <= 900)
        self.assertEqual(names[-1][1], "kpanlogo.txt")

    def test_a_bad_piece_is_refused_with_the_reason(self):
        def ev(r):
            e = self.load(r, "bad", "R: A . . .\nL: H . . .", 420)
            e[300] = r.say("HI 1")
            e[1500] = r.say("L 3 short", "D 0 title: x", "E")
            e[1800] = r.say("L 0 none")
            return e
        rig = self.run_rig(2500, ev)
        le = rig.got("LE")
        self.assertEqual(len(le), 3)
        self.assertIn("expected 16", le[0])
        self.assertEqual(le[1:], ["LE lines missing", "LE bad load request"])
        self.assertEqual(states(rig)[-1]["name"], "kpanlogo.txt")

    def test_loop_figures_every_5_s(self):
        rig = self.run_rig(11000, lambda r: {300: r.say("HI 1")})
        info = [link.ints(link.split(b)[1], 2) for b in rig.got("I")]
        self.assertEqual(len(info), 2)
        self.assertEqual(info[1], [50, 20])                      # the fake clock: 20 ms a pass

    def bot(self, rig, start, end, sloppy=False):
        """A player who strikes whatever blade is lit for waiting (and, if sloppy, a wrong one too)."""
        def strike():
            if not rig.frames:
                return
            for b in lit(rig.frames[-1][1]):
                rig.to_board += link.encode("H %d 0" % b)
                if sloppy:
                    rig.to_board += link.encode("H 11 0")
        return {t: strike for t in range(start, end, 60)}

    def test_ladder_speeds_up_after_a_clean_pass_only(self):
        for sloppy, expect in ((False, True), (True, False)):
            rig = Rig(end_ms=14000, link=True, nvm=bytes((0xBA, 0, 80)) + b"\x00" * 13)
            ev = {300: rig.say("HI 1", "O 2", "W 2")}
            ev.update({t: rig.say("Z") for t in range(1000, 14000, 1000)})
            ev.update(self.bot(rig, 430, 14000, sloppy))
            rig.events = ev
            rig.run()
            self.assertEqual("ladder speed 85 %" in rig.log, expect, sloppy)
            self.assertGreaterEqual(states(rig)[-1]["passes"], 1)


if __name__ == "__main__":
    unittest.main()
