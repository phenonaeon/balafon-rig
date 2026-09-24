"""Runs the real board/code.py against fake hardware (clock, pods, dial, NVM).

Each scenario scripts dial events against a fake millisecond clock. The loop is stopped by
the fake clock after a set time. Run: python -m unittest discover tests
"""
import builtins
import os
import runpy
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.abspath(os.path.join(HERE, "..", "board"))
FRAME_MS = 20


class Stop(Exception):
    pass


class Rig:
    """Fake hardware. `events` maps a time in ms to a function run at that moment."""

    def __init__(self, end_ms, events=None, pieces=("kpanlogo.txt",), nvm=None):
        self.t = 0
        self.end_ms = end_ms
        self.events = dict(events or {})
        self.frames = []          # (t, [colors]) after every show()
        self.enc_pos = 0
        self.button_down = False
        self.nvm = bytearray(nvm if nvm is not None else b"\x00" * 16)
        self.nvm_writes = 0
        self.pieces = list(pieces)

    # --- fake modules ------------------------------------------------------------------
    def modules(self):
        rig = self

        board = types.ModuleType("board")
        board.D32 = "D32"
        board.STEMMA_I2C = lambda: "i2c"

        class NeoPixel:
            def __init__(self, pin, n, **kw):
                self.px = [(0, 0, 0)] * n

            def __setitem__(self, i, c):
                self.px[i] = tuple(c)

            def show(self):
                rig.frames.append((rig.t, list(self.px)))

        neopixel = types.ModuleType("neopixel")
        neopixel.NeoPixel = NeoPixel

        class NVM(bytearray):
            def __setitem__(self, k, v):
                rig.nvm_writes += 1
                bytearray.__setitem__(self, k, v)

        rig.nvm = NVM(rig.nvm)
        microcontroller = types.ModuleType("microcontroller")
        microcontroller.nvm = rig.nvm

        supervisor = types.ModuleType("supervisor")

        def ticks_ms():
            rig.t += FRAME_MS
            for at in sorted(k for k in rig.events if k <= rig.t):
                rig.events.pop(at)()
            if rig.t > rig.end_ms:
                raise Stop()
            return rig.t

        supervisor.ticks_ms = ticks_ms

        ss_pkg = types.ModuleType("adafruit_seesaw")
        ss_mod = types.ModuleType("adafruit_seesaw.seesaw")
        rot_mod = types.ModuleType("adafruit_seesaw.rotaryio")
        dio_mod = types.ModuleType("adafruit_seesaw.digitalio")

        class Seesaw:
            INPUT_PULLUP = 2

            def __init__(self, i2c, addr):
                pass

            def pin_mode(self, pin, mode):
                pass

        class Encoder:
            def __init__(self, ss):
                pass

            @property
            def position(self):
                return -rig.enc_pos      # the board negates it (DIAL_DIRECTION = -1)

        class Button:
            def __init__(self, ss, pin):
                pass

            @property
            def value(self):
                return not rig.button_down   # pulled up: pressed reads False

        ss_mod.Seesaw = Seesaw
        rot_mod.IncrementalEncoder = Encoder
        dio_mod.DigitalIO = Button
        ss_pkg.seesaw, ss_pkg.rotaryio, ss_pkg.digitalio = ss_mod, rot_mod, dio_mod

        return {
            "board": board, "neopixel": neopixel, "microcontroller": microcontroller,
            "supervisor": supervisor, "adafruit_seesaw": ss_pkg,
            "adafruit_seesaw.seesaw": ss_mod, "adafruit_seesaw.rotaryio": rot_mod,
            "adafruit_seesaw.digitalio": dio_mod,
        }

    # --- dial helpers for scripts ------------------------------------------------------------
    def turn(self, clicks):
        return lambda: setattr(self, "enc_pos", self.enc_pos + clicks)

    def press(self):
        return lambda: setattr(self, "button_down", True)

    def release(self):
        return lambda: setattr(self, "button_down", False)

    # --- run -----------------------------------------------------------------------------
    def run(self):
        real_open, real_listdir = builtins.open, os.listdir
        rig = self

        def fake_open(path, *a, **kw):
            if isinstance(path, str) and path.startswith("/"):
                if path.startswith("/pieces/"):
                    path = "/pieces/kpanlogo.txt"   # every fake piece is Kpanlogo
                path = os.path.join(BOARD, path.lstrip("/"))
            return real_open(path, *a, **kw)

        def fake_listdir(path):
            if path == "/pieces":
                return list(rig.pieces)
            return real_listdir(path)

        saved = {k: sys.modules.get(k) for k in self.modules()}
        mods = self.modules()
        sys.modules.update(mods)
        sys.path.insert(0, BOARD)
        builtins.open, os.listdir = fake_open, fake_listdir
        out = []
        real_print = builtins.print
        builtins.print = lambda *a, **k: out.append(" ".join(str(x) for x in a))
        try:
            runpy.run_path(os.path.join(BOARD, "code.py"), run_name="__main__")
        except Stop:
            pass
        finally:
            builtins.open, os.listdir, builtins.print = real_open, real_listdir, real_print
            sys.path.remove(BOARD)
            for k, v in saved.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
        self.log = out
        return self

    def frame_at(self, t):
        return [f for (ft, f) in self.frames if ft <= t][-1]


def flaring(c):
    """A hit flare: brighter than the lead-in ever gets (LEAD_LEVEL 0.35 -> max ~89)."""
    return max(c) > 150


class TestBoard(unittest.TestCase):
    def test_plays_kpanlogo_at_full_speed(self):
        rig = Rig(end_ms=3000).run()
        self.assertIn("playing kpanlogo.txt at 100 %", rig.log)
        # 100 bpm, 16 cells per 4 beats: the first R stroke (blade 6) lands at cell 3 = 0.45 s
        hits = [t for (t, f) in rig.frames if flaring(f[5])]
        self.assertTrue(hits, "blade 6 never flared white")
        self.assertAlmostEqual(hits[0] / 1000.0, 0.45, delta=0.03)

    def test_turning_changes_speed_and_is_saved_later(self):
        rig = Rig(end_ms=6000)
        rig.events = {500: rig.turn(-4)}           # 4 clicks down = 80%
        rig.run()
        self.assertIn("speed 80 %", rig.log)
        self.assertEqual(rig.nvm[0:3], bytes((0xBA, 0, 80)))
        self.assertEqual(rig.nvm_writes, 1)        # saved once, after the dial went still

    def test_speed_is_clamped(self):
        rig = Rig(end_ms=1500)
        rig.events = {500: rig.turn(-50)}
        rig.run()
        self.assertIn("speed 40 %", rig.log)

    def test_short_press_pauses(self):
        rig = Rig(end_ms=4000)
        rig.events = {200: rig.press(), 300: rig.release()}
        rig.run()
        self.assertIn("paused", rig.log)
        # paused from ~0.3 s: nothing flares after that
        later_hits = [t for (t, f) in rig.frames if t > 400 and any(flaring(c) for c in f)]
        self.assertEqual(later_hits, [])

    def test_long_press_toggles_section_loop(self):
        rig = Rig(end_ms=2000)
        rig.events = {200: rig.press(), 1200: rig.release()}
        rig.run()
        self.assertIn("loop section True", rig.log)

    def test_hold_and_turn_selects_piece(self):
        rig = Rig(end_ms=5000, pieces=("a.txt", "b.txt", "c.txt"))
        rig.events = {200: rig.press(), 300: rig.turn(2), 600: rig.release()}
        rig.run()
        self.assertIn("playing c.txt", rig.log)
        # while held, the pods show piece 3 as a single lit pod on blade 3
        shown = rig.frame_at(500)
        self.assertEqual([i for i, c in enumerate(shown) if c != (0, 0, 0)], [2])
        self.assertEqual(rig.nvm[1], 2)

    def test_saved_state_is_restored(self):
        rig = Rig(end_ms=500, nvm=bytes((0xBA, 0, 60)) + b"\x00" * 13).run()
        self.assertIn("playing kpanlogo.txt at 60 %", rig.log)

    def test_bad_piece_is_skipped_not_fatal(self):
        rig = Rig(end_ms=500, pieces=("kpanlogo.txt", "notes.md"))
        rig.run()
        self.assertIn("loaded kpanlogo.txt", rig.log)
        self.assertFalse(any("notes.md" in line for line in rig.log))


if __name__ == "__main__":
    unittest.main()
