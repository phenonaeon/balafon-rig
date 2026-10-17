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

    def __init__(self, end_ms, events=None, pieces=("kpanlogo.txt",), nvm=None,
                 dial=True, oled=True, missing=(), bad_pins=()):
        self.t = 0
        self.end_ms = end_ms
        self.events = dict(events or {})
        self.frames = []          # (t, [colors]) after every show()
        self.enc_pos = 0
        self.button_down = False
        self.nvm = bytearray(nvm if nvm is not None else b"\x00" * 16)
        self.nvm_writes = 0
        self.pieces = list(pieces)
        self.dial = dial          # False: no seesaw answers on the bus
        self.oled = oled          # False: no display at 0x3C/0x3D
        self.missing = set(missing)   # modules left out entirely (import raises ImportError)
        self.bad_pins = set(bad_pins)   # PWMOut on these pins raises (e.g. no free LEDC timer)
        self.pwm_log = []         # (t, pin, frequency, duty_cycle) on every duty change
        self.lbo_low = False
        self.wifi_enabled = True
        self.screen = None        # the fake SSD1306, once code.py opens it

    # --- fake modules ------------------------------------------------------------------
    def modules(self):
        rig = self

        class I2C:
            def try_lock(self):
                return True

            def unlock(self):
                pass

            def scan(self):
                return ([0x36] if rig.dial else []) + ([0x3D] if rig.oled else [])

        i2c = I2C()
        board = types.ModuleType("board")
        board.D32, board.D33, board.D14, board.D27 = "D32", "D33", "D14", "D27"
        board.STEMMA_I2C = lambda: i2c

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
                if not rig.dial:
                    raise ValueError("No I2C device at address: 0x%x" % addr)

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

        # --- piezo (pwmio on D33) and earbud (pwmio on D27) ------------------------------
        class PWMOut:
            def __init__(self, pin, frequency=500, duty_cycle=0, variable_frequency=False):
                assert pin in ("D33", "D27") and variable_frequency
                if pin in rig.bad_pins:
                    raise ValueError("All timers in use")
                self.pin = pin
                self.frequency = frequency
                self._duty = duty_cycle

            @property
            def duty_cycle(self):
                return self._duty

            @duty_cycle.setter
            def duty_cycle(self, v):
                self._duty = v
                rig.pwm_log.append((rig.t, self.pin, self.frequency, v))

        pwmio = types.ModuleType("pwmio")
        pwmio.PWMOut = PWMOut

        # --- PowerBoost LBO (digitalio on D14) ---------------------------------------------
        digitalio = types.ModuleType("digitalio")

        class Pull:
            UP, DOWN = "up", "down"

        class DigitalInOut:
            def __init__(self, pin):
                assert pin == "D14"
                self.pull = None

            def switch_to_input(self, pull=None):
                self.pull = pull

            @property
            def value(self):
                assert self.pull == Pull.UP
                return not rig.lbo_low

        digitalio.Pull, digitalio.DigitalInOut = Pull, DigitalInOut

        # --- wifi --------------------------------------------------------------------------
        class Radio:
            @property
            def enabled(self):
                return rig.wifi_enabled

            @enabled.setter
            def enabled(self, v):
                rig.wifi_enabled = v

        wifi = types.ModuleType("wifi")
        wifi.radio = Radio()

        # --- OLED (displayio + SSD1306 driver + text labels) -------------------------------
        displayio = types.ModuleType("displayio")
        displayio.release_displays = lambda: None
        displayio.Group = type("Group", (list,), {})

        class I2CDisplayBus:
            def __init__(self, bus, device_address):
                assert rig.oled and device_address == 0x3D

        i2cdisplaybus = types.ModuleType("i2cdisplaybus")
        i2cdisplaybus.I2CDisplayBus = I2CDisplayBus

        class SSD1306:
            def __init__(self, bus, width, height, auto_refresh=True):
                assert (width, height, auto_refresh) == (128, 64, False)
                self.brightness = 1.0
                self.root_group = None
                self.refreshes = 0
                rig.screen = self

            def refresh(self):
                self.refreshes += 1

            def lines(self):
                return [lb.text for lb in self.root_group]

        ssd = types.ModuleType("adafruit_displayio_ssd1306")
        ssd.SSD1306 = SSD1306
        terminalio = types.ModuleType("terminalio")
        terminalio.FONT = "font"

        class Label:
            def __init__(self, font, text="", x=0, y=0):
                self.text = text

        dt_pkg = types.ModuleType("adafruit_display_text")
        dt_label = types.ModuleType("adafruit_display_text.label")
        dt_label.Label = Label
        dt_pkg.label = dt_label

        mods = {
            "board": board, "neopixel": neopixel, "microcontroller": microcontroller,
            "supervisor": supervisor, "adafruit_seesaw": ss_pkg,
            "adafruit_seesaw.seesaw": ss_mod, "adafruit_seesaw.rotaryio": rot_mod,
            "adafruit_seesaw.digitalio": dio_mod,
            "pwmio": pwmio, "digitalio": digitalio, "wifi": wifi, "displayio": displayio,
            "i2cdisplaybus": i2cdisplaybus, "adafruit_displayio_ssd1306": ssd,
            "terminalio": terminalio, "adafruit_display_text": dt_pkg,
            "adafruit_display_text.label": dt_label,
        }
        for name in rig.missing:
            mods[name] = None     # None in sys.modules makes `import name` raise ImportError
        return mods

    # --- dial helpers for scripts ------------------------------------------------------------
    def turn(self, clicks):
        return lambda: setattr(self, "enc_pos", self.enc_pos + clicks)

    def press(self):
        return lambda: setattr(self, "button_down", True)

    def release(self):
        return lambda: setattr(self, "button_down", False)

    def battery_low(self):
        return lambda: setattr(self, "lbo_low", True)

    def clicks(self, pin="D33"):
        """[(t, frequency)] for every beep start on that pin (D33 piezo, D27 earbud)."""
        return [(t, f) for (t, p, f, d) in self.pwm_log if d and p == pin]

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

        mods = self.modules()
        # board modules too, so each run imports a fresh ui/player against these fakes
        saved = {k: sys.modules.get(k) for k in list(mods) + ["ui", "player", "piece"]}
        for k in ("ui", "player", "piece"):
            sys.modules.pop(k, None)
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
        # a single press is decided 300 ms after release (it might be a double): paused from ~0.6 s
        later_hits = [t for (t, f) in rig.frames if t > 700 and any(flaring(c) for c in f)]
        self.assertEqual(later_hits, [])

    def test_long_presses_cycle_the_loop(self):
        rig = Rig(end_ms=3000)
        rig.events = {200: rig.press(), 1200: rig.release(), 1600: rig.press(), 2600: rig.release()}
        rig.run()
        self.assertIn("loop section", rig.log)
        self.assertIn("loop ladder", rig.log)
        self.assertNotIn("paused", rig.log)
        self.assertEqual(rig.screen.lines()[3], "click: piezo  ladder")   # fits 21 characters

    def test_ladder_raises_speed_every_4_passes(self):
        rig = Rig(end_ms=26000, nvm=bytes((0xBA, 0, 80)) + b"\x00" * 13)
        rig.events = {200: rig.press(), 1200: rig.release(), 1600: rig.press(), 2600: rig.release()}
        rig.run()
        # 32-cell section at 80 % of 100 bpm = 6 s a pass; the 4th wrap is at 24 s
        self.assertIn("ladder speed 85 %", rig.log)
        self.assertNotIn("ladder speed 90 %", rig.log)

    def test_click_beeps_on_every_beat_with_an_accent(self):
        rig = Rig(end_ms=2600).run()
        clicks = rig.clicks()
        self.assertEqual([f for _, f in clicks], [4000, 2700, 2700, 2700, 4000])
        for (t, _), want in zip(clicks, (40, 620, 1220, 1820, 2420)):
            self.assertAlmostEqual(t, want, delta=FRAME_MS)
        # each beep stops on the next pass (>= 15 ms)
        for i, (t, p, f, d) in enumerate(rig.pwm_log):
            if d:
                self.assertEqual(d, 32768)               # piezo: 50 % square
                self.assertEqual((rig.pwm_log[i + 1][1], rig.pwm_log[i + 1][3]), (p, 0))
                self.assertEqual(rig.pwm_log[i + 1][0] - t, FRAME_MS)
        self.assertEqual(rig.clicks("D27"), [])          # only the selected output sounds

    def test_very_long_press_moves_the_click_to_the_earbud_and_saves_it(self):
        rig = Rig(end_ms=7000)
        rig.events = {200: rig.press(), 2600: rig.release()}
        rig.run()
        self.assertIn("click earbud", rig.log)
        self.assertNotIn("paused", rig.log)
        self.assertEqual([t for t, _ in rig.clicks("D33") if t > 2300], [])
        earbud = rig.clicks("D27")
        self.assertTrue(earbud and earbud[0][0] > 2200)
        self.assertEqual(rig.nvm[4], 2)
        self.assertEqual(rig.screen.lines()[3], "click: earbud")
        # 2 pods for "earbud", shown briefly like the other settings
        shown = rig.frame_at(2400)
        self.assertEqual([i for i, c in enumerate(shown) if c != (0, 0, 0)], [0, 1])

    def test_earbud_beeps_quieter_with_the_same_tones(self):
        rig = Rig(end_ms=2600, nvm=bytes((0xBA, 0, 100, 0, 2)) + b"\x00" * 11).run()
        self.assertEqual(rig.clicks("D33"), [])
        self.assertEqual([f for _, f in rig.clicks("D27")], [4000, 2700, 2700, 2700, 4000])
        for i, (t, p, f, d) in enumerate(rig.pwm_log):
            self.assertEqual(p, "D27")
            if d:
                self.assertEqual(d, int(0.15 * 65535))   # EARBUD_DUTY
                self.assertEqual(rig.pwm_log[i + 1][3], 0)
                self.assertEqual(rig.pwm_log[i + 1][0] - t, FRAME_MS)

    def test_very_long_presses_cycle_piezo_earbud_off_piezo(self):
        seen = []
        rig = Rig(end_ms=15000)
        rig.events = {200: rig.press(), 2600: rig.release(),
                      3000: rig.press(), 5400: rig.release(),
                      8800: lambda: seen.append(rig.screen.lines()[3]),
                      9000: rig.press(), 11400: rig.release()}
        rig.run()
        self.assertEqual([x for x in rig.log if x.startswith("click ")],
                         ["click earbud", "click off", "click piezo"])
        self.assertEqual(seen, ["click: off"])
        self.assertEqual([t for t, _ in rig.clicks("D33") if 2300 < t < 11000], [])
        self.assertEqual([t for t, _ in rig.clicks("D27") if t > 5300], [])
        self.assertTrue([t for t, _ in rig.clicks("D33") if t > 11300])
        self.assertEqual(rig.nvm[4], 0)
        self.assertEqual(rig.screen.lines()[3], "click: piezo")

    def test_click_off_shows_no_pods_briefly_and_saves_as_muted(self):
        rig = Rig(end_ms=6000, nvm=bytes((0xBA, 0, 100, 0, 2)) + b"\x00" * 11)
        rig.events = {200: rig.press(), 2600: rig.release()}
        rig.run()
        self.assertIn("click off", rig.log)
        shown = rig.frame_at(2400)
        self.assertEqual(shown, [(0, 0, 0)] * len(shown))
        self.assertEqual(rig.nvm[4], 1)         # the old "muted" value

    def test_double_press_changes_guide_mode_and_saves_it(self):
        rig = Rig(end_ms=4500)
        rig.events = {200: rig.press(), 280: rig.release(), 400: rig.press(), 480: rig.release()}
        rig.run()
        self.assertIn("guide beats", rig.log)
        self.assertNotIn("paused", rig.log)
        self.assertEqual(rig.nvm[3], 1)
        self.assertEqual(rig.screen.lines()[2], "guide: beats")

    def test_guide_mode_and_mute_are_restored(self):
        rig = Rig(end_ms=1500, nvm=bytes((0xBA, 0, 100, 4, 1)) + b"\x00" * 11).run()
        self.assertEqual(rig.screen.lines()[2], "guide: off")
        self.assertEqual(rig.clicks(), [])
        self.assertFalse(any(flaring(c) for _, f in rig.frames for c in f))

    def test_blank_nvm_bytes_mean_full_guide_and_click_on(self):
        rig = Rig(end_ms=500, nvm=bytes((0xBA, 0, 60, 0xFF, 0xFF)) + b"\x00" * 11).run()
        self.assertEqual(rig.screen.lines()[2], "guide: full")
        self.assertEqual(rig.screen.lines()[3], "click: piezo")
        self.assertTrue(rig.clicks())

    def test_nvm_click_byte_is_backward_compatible(self):
        for byte, want in ((0x00, "piezo"), (0xFF, "piezo"), (1, "off"), (2, "earbud")):
            rig = Rig(end_ms=700, nvm=bytes((0xBA, 0, 100, 0, byte)) + b"\x00" * 11).run()
            self.assertEqual(rig.screen.lines()[3], "click: " + want, byte)
            self.assertEqual(bool(rig.clicks("D33")), want == "piezo", byte)
            self.assertEqual(bool(rig.clicks("D27")), want == "earbud", byte)

    def test_missing_earbud_output_falls_back_to_piezo(self):
        rig = Rig(end_ms=4000, nvm=bytes((0xBA, 0, 100, 0, 2)) + b"\x00" * 11, bad_pins=("D27",))
        rig.events = {200: rig.press(), 2600: rig.release()}   # piezo -> (no earbud) -> off
        rig.run()
        self.assertTrue(any(x.startswith("no earbud") for x in rig.log))
        self.assertTrue(any(x.startswith("click piezo instead of earbud") for x in rig.log))
        self.assertTrue([t for t, _ in rig.clicks("D33") if t < 2300])
        self.assertIn("click off", rig.log)
        self.assertEqual([t for t, _ in rig.clicks("D33") if t > 2300], [])

    def test_missing_piezo_output_falls_back_to_earbud(self):
        rig = Rig(end_ms=1500, bad_pins=("D33",)).run()
        self.assertTrue(any(x.startswith("no piezo") for x in rig.log))
        self.assertEqual(rig.screen.lines()[3], "click: earbud")
        self.assertTrue(rig.clicks("D27"))

    def test_no_click_outputs_still_plays(self):
        rig = Rig(end_ms=2000, bad_pins=("D33", "D27")).run()
        self.assertEqual(rig.screen.lines()[3], "click: off")
        self.assertEqual(rig.pwm_log, [])
        self.assertTrue(any(flaring(f[5]) for _, f in rig.frames))

    def test_low_battery(self):
        rig = Rig(end_ms=5000)
        rig.events = {500: rig.battery_low()}
        rig.run()
        self.assertIn("LOW BATTERY", rig.log)
        self.assertFalse(rig.wifi_enabled)
        self.assertEqual(rig.screen.lines()[3], "LOW BATTERY")
        # sticker glow only once LBO has been low for 2 s
        self.assertFalse(any(flaring(c) for (t, f) in rig.frames if t > 2600 for c in f))
        self.assertTrue(any(flaring(c) for (t, f) in rig.frames if t < 2400 for c in f))

    def test_brief_lbo_dip_is_ignored(self):
        rig = Rig(end_ms=3000)
        rig.events = {500: rig.battery_low(), 1500: lambda: setattr(rig, "lbo_low", False)}
        rig.run()
        self.assertNotIn("LOW BATTERY", rig.log)
        self.assertTrue(rig.wifi_enabled)

    def test_wifi_turns_off_after_10_minutes(self):
        seen = []
        rig = Rig(end_ms=601000)
        rig.events = {599000: lambda: seen.append(rig.wifi_enabled)}
        rig.run()
        self.assertEqual(seen, [True])
        self.assertFalse(rig.wifi_enabled)
        self.assertTrue(any(line.startswith("wifi off") for line in rig.log))

    def test_oled_shows_status_and_refreshes_only_on_change(self):
        rig = Rig(end_ms=2000)
        rig.events = {1000: rig.turn(-2)}
        rig.run()
        self.assertEqual(rig.screen.lines(), ["Kpanlogo", "100 bpm x 90%", "guide: full", "click: piezo"])
        self.assertEqual(rig.screen.refreshes, 2)   # boot, then the speed change

    def test_oled_dims_when_idle_and_wakes_on_dial(self):
        seen = []
        rig = Rig(end_ms=63000)
        rig.events = {61500: lambda: seen.append(rig.screen.brightness), 62000: rig.turn(1),
                      62500: lambda: seen.append(rig.screen.brightness)}
        rig.run()
        self.assertEqual(seen, [0.05, 1.0])

    def test_plays_without_oled_or_dial(self):
        rig = Rig(end_ms=2000, dial=False, oled=False).run()
        self.assertIn("playing kpanlogo.txt at 100 %", rig.log)
        self.assertIsNone(rig.screen)
        self.assertTrue(any(flaring(f[5]) for _, f in rig.frames))
        self.assertTrue(rig.clicks())

    def test_plays_without_any_optional_module(self):
        missing = ("pwmio", "digitalio", "wifi", "displayio", "adafruit_seesaw")
        rig = Rig(end_ms=2000, missing=missing).run()
        self.assertIn("playing kpanlogo.txt at 100 %", rig.log)
        self.assertTrue(any(flaring(f[5]) for _, f in rig.frames))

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
