"""Tests for the parser and player. Run: python -m unittest discover tests"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "board")
sys.path.insert(0, BOARD)

from piece import (PieceError, blade_count, parse_balafon, parse_blade_map, parse_note,  # noqa: E402
                   parse_piece, pod_blades)
import player as pl  # noqa: E402


def read(*parts):
    with open(os.path.join(BOARD, *parts), encoding="utf-8") as f:
        return f.read()


BLADES = parse_blade_map(read("balafon.txt"))
NOTES = [None] * blade_count(BLADES)
for (letter, _o), i in BLADES.items():
    NOTES[i] = letter

ONE_BAR = """bpm: 60
R: A . . . | . . . . | . . . . | . . . .
L: . . . . | . . . . | D . . . | . . . .
"""


class TestNotes(unittest.TestCase):
    def test_octave_marks(self):
        self.assertEqual(parse_note("A"), ("A", 0))
        self.assertEqual(parse_note("A,"), ("A", -1))
        self.assertEqual(parse_note("C''"), ("C", 2))

    def test_bad_notes(self):
        for bad in ("a", "H", "A;", ""):
            with self.assertRaises(ValueError):
                parse_note(bad)


class TestBladeMap(unittest.TestCase):
    def test_this_balafon(self):
        # lowest blade is A (user, 2026-09-23): A, C D F G A C' D' F' G' A' C''
        self.assertEqual(blade_count(BLADES), 12)
        self.assertEqual(BLADES[("A", -1)], 0)
        self.assertEqual(BLADES[("C", 0)], 1)
        self.assertEqual(BLADES[("A", 0)], 5)
        self.assertEqual(BLADES[("C", 2)], 11)
        self.assertEqual(NOTES, list("ACDFGACDFGAC"))

    def test_duplicate_blade_is_an_error(self):
        with self.assertRaises(PieceError):
            parse_blade_map("blades: A C A")


class TestChain(unittest.TestCase):
    """The pods' daisy-chain order: which blade the first pod on the data line sits under."""

    def test_no_chain_line_means_low_first(self):
        blade_of, chain = parse_balafon("blades: A C D")
        self.assertEqual(chain, "low-first")
        self.assertEqual(blade_of, parse_blade_map("blades: A C D"))

    def test_high_first(self):
        blade_of, chain = parse_balafon("blades: A C D\nchain: high-first\n")
        self.assertEqual(chain, "high-first")
        self.assertEqual(blade_of[("A", 0)], 0)      # blade numbers still count from the lowest

    def test_chain_line_anywhere_with_comment_and_any_case(self):
        _, chain = parse_balafon("# pods\nchain:  High-First   # pod 1 = blade 12\nblades: A C D")
        self.assertEqual(chain, "high-first")
        _, chain = parse_balafon("blades: A C D\nchain: low-first")
        self.assertEqual(chain, "low-first")

    def test_bad_chain_value_is_an_error(self):
        for bad in ("high", "", "reversed", "high-first low-first"):
            with self.assertRaises(PieceError, msg=bad) as cm:
                parse_balafon("blades: A C D\nchain: " + bad)
            self.assertIn("line 2", cm.exception.errors[0])
            with self.assertRaises(PieceError, msg=bad):
                parse_blade_map("blades: A C D\nchain: " + bad)   # the tools see it too

    def test_two_chain_lines_is_an_error(self):
        with self.assertRaises(PieceError):
            parse_balafon("blades: A C D\nchain: low-first\nchain: high-first")

    def test_bad_chain_and_bad_blade_reported_together(self):
        with self.assertRaises(PieceError) as cm:
            parse_balafon("blades: A H D\nchain: sideways")
        self.assertEqual(len(cm.exception.errors), 2)

    def test_this_balafon_starts_at_the_highest_blade(self):
        # the pod lead reaches the instrument's right end first (2026-10-16)
        self.assertEqual(parse_balafon(read("balafon.txt"))[1], "high-first")

    def test_pod_blades_low_first(self):
        self.assertEqual(pod_blades(12, "low-first"), list(range(12)))

    def test_pod_blades_high_first(self):
        order = pod_blades(12, "high-first")
        self.assertEqual(order[0], 11)                # pod 1 = blade 12, the smallest
        self.assertEqual(order[11], 0)                # last pod = blade 1, the lowest
        self.assertEqual(sorted(order), list(range(12)))

    def test_pod_blades_rejects_unknown_order(self):
        with self.assertRaises(ValueError):
            pod_blades(12, "sideways")


class TestKpanlogo(unittest.TestCase):
    def setUp(self):
        self.piece = parse_piece(read("pieces", "kpanlogo.txt"), BLADES)

    def test_structure(self):
        p = self.piece
        self.assertEqual(p.title, "Kpanlogo")
        self.assertEqual([s.name for s in p.sections], ["Pattern 1", "Pattern 1B"])
        self.assertEqual([s.length for s in p.sections], [32, 32])

    def test_left_hand_keeps_the_beat(self):
        for sec in self.piece.sections:
            left = [s.t for s in sec.strokes if s.hand == "L"]
            self.assertEqual(sorted(left), list(range(0, 32, 4)))

    def test_underlined_a_is_lowest_blade(self):
        first = [s for s in self.piece.sections[1].strokes if s.t == 0 and s.hand == "L"][0]
        self.assertEqual(first.blade, 0)

    def test_corrected_bar_1b(self):
        # re-read from the cleaned photo: D . D G | . . G . | . . G . | A . G .
        r = sorted((s.t, s.blade) for s in self.piece.sections[1].strokes if s.hand == "R" and s.t < 16)
        self.assertEqual(r, [(0, 2), (2, 2), (3, 4), (6, 4), (10, 4), (12, 5), (14, 4)])


class TestErrors(unittest.TestCase):
    def check(self, text, fragment):
        with self.assertRaises(PieceError) as cm:
            parse_piece(text, BLADES)
        self.assertTrue(any(fragment in e for e in cm.exception.errors), cm.exception.errors)

    def test_short_row(self):
        self.check("R: A . . .\n", "has 4 boxes, expected 16")

    def test_note_not_on_instrument(self):
        self.check("R: E . . . | . . . . | . . . . | . . . .\n", "not a blade")

    def test_unknown_setting(self):
        self.check("tempo: 90\n" + ONE_BAR, "unknown setting")

    def test_all_errors_reported_at_once(self):
        with self.assertRaises(PieceError) as cm:
            parse_piece("R: E . . .\nL: H . . . | . . . . | . . . . | . . . .\n", BLADES)
        self.assertEqual(len(cm.exception.errors), 2)


class TestPlayer(unittest.TestCase):
    def setUp(self):
        self.p = pl.Player(parse_piece(ONE_BAR, BLADES), NOTES)

    def test_hit_is_full_hand_colour(self):
        # pos 0 = the R stroke on blade 6 (A)
        self.assertEqual(self.p.frame()[5], pl.HAND_COLORS["R"])

    def test_idle_pods_show_sticker_colour(self):
        self.assertEqual(self.p.frame()[0], self.p.stickers[0])

    def test_lead_in_rises_before_the_hit(self):
        # L stroke on D (blade 3) at cell 8; lead-in covers cells 4..8
        levels = []
        for pos in (5.0, 6.0, 7.0, 7.9):
            self.p.pos = pos
            levels.append(self.p.frame()[2][2])   # blue channel = left-hand colour
        self.assertEqual(levels, sorted(levels))
        self.assertGreater(levels[-1], levels[0])

    def test_flare_fades_after_the_hit(self):
        self.p.pos = 8.2
        just_after = self.p.frame()[2][2]
        self.p.pos = 8.7
        later = self.p.frame()[2][2]
        self.assertGreater(just_after, later)

    def test_lead_in_wraps_round_the_loop(self):
        # the R stroke at cell 0 should be leading in near the end of the bar
        self.p.pos = 15.5
        self.assertNotEqual(self.p.frame()[5], self.p.stickers[5])

    def test_tempo_and_speed(self):
        # 60 bpm, 4 cells per beat = 4 cells/s; at 50% speed, 1 s = 2 cells
        self.p.advance(1.0, 0.5)
        self.assertAlmostEqual(self.p.pos, 2.0)

    def test_wraps_at_end(self):
        self.p.advance(4.5, 1.0)   # 18 cells into a 16-cell piece
        self.assertAlmostEqual(self.p.pos, 2.0)

    def test_pause(self):
        self.p.playing = False
        self.p.advance(1.0, 1.0)
        self.assertEqual(self.p.pos, 0.0)
        self.assertEqual(self.p.frame(), self.p.stickers)

    def test_loop_section(self):
        piece = parse_piece(read("pieces", "kpanlogo.txt"), BLADES)
        p = pl.Player(piece, NOTES)
        p.pos = 40.0           # inside Pattern 1B (cells 32..64)
        p.loop_section = True
        p.advance(6.0, 1.0)    # 100 bpm -> ~6.67 cells/s -> +40 cells, must stay in 1B
        self.assertGreaterEqual(p.pos, 32.0)
        self.assertLess(p.pos, 64.0)

    def test_current_cap(self):
        hot = [(255, 255, 255)] * 12      # 12 x 60 mA = 720 mA
        capped = pl.limit_current(hot)
        ma = sum(sum(c) for c in capped) / 255.0 * pl.MA_PER_CHANNEL
        self.assertLessEqual(ma, pl.MA_LIMIT + 1)


# Bar 1: A on the beat (cell 0), C off the beat (cell 6). Bar 2: D on beat 2 (cell 20).
TWO_BARS = """bpm: 60
R: A . . . | . . C . | . . . . | . . . .

R: . . . . | D . . . | . . . . | . . . .
"""
WHITE = pl.HAND_COLORS["R"]


class TestBeats(unittest.TestCase):
    """advance() returns the beats it crossed (beat in bar, is downbeat) and counts passes."""

    def setUp(self):
        self.p = pl.Player(parse_piece(ONE_BAR, BLADES), NOTES)   # 60 bpm: 1 beat = 4 cells = 1 s

    def test_first_downbeat_at_start(self):
        self.assertEqual(self.p.advance(0.1, 1.0), [(0, True)])
        self.assertEqual(self.p.advance(0.1, 1.0), [])

    def test_beat_two(self):
        self.p.advance(0.1, 1.0)
        self.assertEqual(self.p.advance(1.0, 1.0), [(1, False)])

    def test_wrap_gives_downbeat_and_counts_a_pass(self):
        self.p.pos = 15.5
        self.assertEqual(self.p.passes, 0)
        self.assertEqual(self.p.advance(0.25, 1.0), [(0, True)])
        self.assertEqual(self.p.passes, 1)

    def test_long_step_crosses_every_beat(self):
        beats = self.p.advance(8.0, 1.0)          # two whole bars
        self.assertEqual(beats, [(0, True), (1, False), (2, False), (3, False)] * 2)
        self.assertEqual(self.p.passes, 2)

    def test_paused_has_no_beats(self):
        self.p.playing = False
        self.assertEqual(self.p.advance(2.0, 1.0), [])

    def test_section_loop_counts_section_passes(self):
        p = pl.Player(parse_piece(read("pieces", "kpanlogo.txt"), BLADES), NOTES)
        p.pos = 40.0
        p.cycle_loop()                             # -> section
        p.advance(6.0, 1.0)                        # +40 cells in a 32-cell section
        self.assertEqual(p.passes, 1)
        self.assertGreaterEqual(p.pos, 32.0)


class TestLoopAndLadder(unittest.TestCase):
    def test_cycle(self):
        p = pl.Player(parse_piece(ONE_BAR, BLADES), NOTES)
        p.passes = 7
        names = [p.cycle_loop() for _ in range(4)]
        self.assertEqual(names, ["section", "ladder", "off", "section"])
        self.assertEqual(p.passes, 0)            # each change starts counting again
        self.assertTrue(p.loop_section)
        self.assertFalse(p.ladder)

    def test_ladder_speed(self):
        self.assertEqual(pl.ladder_speed(80, 3), 80)     # not yet
        self.assertEqual(pl.ladder_speed(80, 4), 85)     # +5 every 4 passes
        self.assertEqual(pl.ladder_speed(80, 8), 85)     # one step per call, from the current speed
        self.assertEqual(pl.ladder_speed(98, 4), 100)    # capped at 100
        self.assertEqual(pl.ladder_speed(100, 4), 100)
        self.assertEqual(pl.ladder_speed(110, 4), 110)   # never slows a fast setting down
        self.assertEqual(pl.ladder_speed(80, 0), 80)


class TestGuideModes(unittest.TestCase):
    def setUp(self):
        self.p = pl.Player(parse_piece(TWO_BARS, BLADES), NOTES)

    def at(self, pos, mode, passes=0):
        self.p.pos, self.p.mode, self.p.passes = pos, mode, passes
        return self.p.frame()

    def test_full_shows_every_stroke(self):
        self.assertEqual(self.at(6.0, "full")[1], WHITE)

    def test_beats_hides_offbeat_strokes(self):
        self.assertEqual(self.at(6.0, "beats")[1], self.p.stickers[1])
        self.assertEqual(self.at(0.0, "beats")[5], WHITE)
        self.assertEqual(self.at(20.0, "beats")[2], WHITE)

    def test_alternate_darkens_odd_bars(self):
        self.assertEqual(self.at(0.0, "alternate")[5], WHITE)
        self.assertEqual(self.at(20.0, "alternate")[2], self.p.stickers[2])
        self.assertEqual(self.at(19.5, "alternate")[2], self.p.stickers[2])   # no lead-in either

    def test_fading_by_pass(self):
        levels = [self.at(0.0, "fading", n)[5] for n in range(5)]
        self.assertEqual(levels[0], WHITE)
        self.assertEqual(levels[1], (153, 153, 153))
        self.assertEqual(levels[2], (76, 76, 76))
        self.assertEqual(levels[3], self.p.stickers[5])
        self.assertEqual(levels[4], WHITE)      # repeats every 4 passes

    def test_off_is_sticker_glow_only(self):
        self.assertEqual(self.at(0.0, "off"), self.p.stickers)
        self.assertEqual(self.at(6.0, "off"), self.p.stickers)

    def test_default_mode_is_full(self):
        self.assertEqual(self.p.mode, pl.GUIDE_MODES[0])
        self.assertEqual(pl.GUIDE_MODES, ("full", "beats", "alternate", "fading", "off"))


if __name__ == "__main__":
    unittest.main()
