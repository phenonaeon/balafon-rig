"""Tests for the dial gesture decoder and the screen's refresh/dim logic (no hardware).
Run: python -m unittest discover tests"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "board"))

import ui  # noqa: E402

STEP = 20   # ms between samples, about one main-loop pass


class Script:
    """Feeds a Gestures decoder samples every STEP ms. `presses` is [(down_ms, up_ms)]."""

    def __init__(self, presses=(), turns=None, end=3000):
        self.g = ui.Gestures(double_ms=300, long_ms=800, very_long_ms=2000)
        self.events = []      # (t, event)
        turns = dict(turns or {})
        for t in range(0, end + 1, STEP):
            down = any(a <= t < b for a, b in presses)
            for e in self.g.update(t, down, turns.get(t, 0)):
                self.events.append((t, e))

    def names(self):
        return [e[0] for _, e in self.events]


class TestGestures(unittest.TestCase):
    def test_turn_is_speed(self):
        s = Script(turns={100: 2, 200: -1})
        self.assertEqual([e for _, e in s.events], [("speed", 2), ("speed", -1)])

    def test_single_press_waits_for_double_window(self):
        s = Script(presses=[(100, 200)])
        self.assertEqual(s.names(), ["toggle"])
        self.assertGreaterEqual(s.events[0][0], 500)    # released at 200, + 300 ms
        self.assertLessEqual(s.events[0][0], 520)

    def test_double_press(self):
        s = Script(presses=[(100, 200), (360, 440)])
        self.assertEqual(s.names(), ["mode"])

    def test_two_slow_presses_are_two_singles(self):
        s = Script(presses=[(100, 200), (700, 800)])
        self.assertEqual(s.names(), ["toggle", "toggle"])

    def test_long_press_is_loop(self):
        s = Script(presses=[(100, 1300)])
        self.assertEqual(s.names(), ["loop"])
        self.assertEqual(s.events[0][0], 1300)          # decided on release, no double wait

    def test_very_long_press_is_click_while_held(self):
        s = Script(presses=[(100, 3000)], end=3500)
        self.assertEqual(s.names(), ["click"])
        self.assertLess(s.events[0][0], 3000)           # fires at 2 s, before release
        self.assertGreaterEqual(s.events[0][0], 2100)

    def test_hold_and_turn_chooses_piece(self):
        s = Script(presses=[(100, 600)], turns={300: 1, 400: 1})
        self.assertEqual([e for _, e in s.events], [("piece", 1), ("piece", 1), ("piece_done",)])

    def test_choosing_flag(self):
        g = ui.Gestures(300, 800, 2000)
        g.update(0, True, 0)
        self.assertFalse(g.choosing)
        g.update(20, True, 1)
        self.assertTrue(g.choosing)
        g.update(40, False, 0)
        self.assertFalse(g.choosing)

    def test_long_hold_and_turn_is_not_click(self):
        s = Script(presses=[(100, 2600)], turns={300: 1}, end=3000)
        self.assertEqual(s.names(), ["piece", "piece_done"])


class FakeDisplay:
    def __init__(self):
        self.refreshes = 0
        self.brightness = 1.0

    def refresh(self):
        self.refreshes += 1


class FakeLabel:
    text = ""


class TestScreen(unittest.TestCase):
    def setUp(self):
        self.d = FakeDisplay()
        self.labels = [FakeLabel() for _ in range(4)]
        self.s = ui.Screen(self.d, self.labels, dim_ms=60000, now=0)

    def test_refresh_only_when_text_changes(self):
        self.s.show(("a", "b", "c", "d"))
        self.s.show(("a", "b", "c", "d"))
        self.assertEqual(self.d.refreshes, 1)
        self.assertEqual([l.text for l in self.labels], ["a", "b", "c", "d"])
        self.s.show(("a", "b", "c", "e"))
        self.assertEqual(self.d.refreshes, 2)

    def test_dims_when_idle_and_wakes(self):
        self.s.tick(59000)
        self.assertEqual(self.d.brightness, 1.0)
        self.s.tick(61000)
        self.assertEqual(self.d.brightness, ui.DIM_LEVEL)
        self.s.wake(62000)
        self.assertEqual(self.d.brightness, 1.0)
        self.s.tick(100000)
        self.assertEqual(self.d.brightness, 1.0)       # idle timer restarted at the wake


if __name__ == "__main__":
    unittest.main()
