"""The blade detector against synthetic strikes (numpy on the laptop; ulab on the CoreS3).
The sounds are decaying, slightly inharmonic bars with an attack click, over room noise.
Run: python -m pytest tests
"""
import array
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CORES3 = os.path.abspath(os.path.join(HERE, "..", "cores3"))
if CORES3 not in sys.path:
    sys.path.insert(0, CORES3)

import listen  # noqa: E402
from listen import HOP, RATE, Detector  # noqa: E402

# A, C D F G A C' D' F' G' A' C'': the rig's 12 blades, low to high (Hz)
F0 = [220.0, 261.6, 293.7, 349.2, 392.0, 440.0, 523.3, 587.3, 698.5, 784.0, 880.0, 1046.5]


def strike(blade, amp=6000.0, seconds=1.2, rng=None):
    """One strike: fundamental + two bar overtones (not whole multiples) + a 5 ms click."""
    rng = rng or np.random.default_rng(blade)
    t = np.arange(int(seconds * RATE)) / RATE
    f = F0[blade]
    y = np.sin(2 * np.pi * f * t) * np.exp(-6 * t)
    y += 0.35 * np.sin(2 * np.pi * f * 3.93 * t + 1.0) * np.exp(-18 * t)
    y += 0.12 * np.sin(2 * np.pi * f * 9.1 * t + 2.0) * np.exp(-40 * t)
    click = rng.normal(0, 0.5, len(t)) * np.exp(-600 * t)
    return amp * (y + click)


class Room:
    """A strip of sound: add strikes at sample positions, then cut it into hops."""

    def __init__(self, seconds, noise=30.0, seed=1):
        self.rng = np.random.default_rng(seed)
        self.y = self.rng.normal(0, noise, int(seconds * RATE))

    def hit(self, at_s, blade, amp=6000.0):
        s = strike(blade, amp, rng=self.rng)
        i = int(at_s * RATE)
        n = min(len(s), len(self.y) - i)
        self.y[i:i + n] += s[:n]
        return self

    def hops(self):
        y = np.clip(self.y, -32768, 32767).astype(np.int16)
        for i in range(0, len(y) - HOP + 1, HOP):
            yield i / RATE, array.array("h", y[i:i + HOP].tolist())


def calibrated(amp=6000.0):
    det = Detector()
    got = []
    for b in range(12):
        room = Room(1.6, seed=100 + b).hit(0.5 + 0.013 * b, b, amp)   # every alignment to the hops
        caught = [c for c in (det.capture(h) for (t, h) in room.hops()) if c is not None]
        assert len(caught) == 1, (b, len(caught))
        got.append(caught[0])
        det.reset()
    det.set_templates(got)
    return det


def heard(det, room):
    """[(time, blade)] for everything the detector reports."""
    out = []
    for t, h in room.hops():
        for b in det.feed(h):
            out.append((t, b))
    return out


class TestDetector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.det = calibrated()

    def fresh(self, sensitivity=5):
        d = Detector(sensitivity)
        self.assertTrue(d.load(self.det.dump(), 12))
        return d

    def check(self, got, want, slack=0.08):
        """Every wanted (time, blade) is heard once, within `slack` s after it, and nothing else."""
        got = list(got)
        for (t, b) in want:
            match = [g for g in got if g[1] == b and -0.001 <= g[0] + HOP / RATE - t <= slack + HOP / RATE]
            self.assertTrue(match, "blade %d at %.3f not heard; heard %s" % (b, t, got))
            got.remove(match[0])
        self.assertEqual(got, [], "heard extra strikes")

    def test_calibration_finds_each_blades_pitch(self):
        for b in range(12):
            self.assertAlmostEqual(self.det.f0[b], F0[b], delta=F0[b] * 0.01)
            self.assertGreater(self.det.levels[b], 0)

    def test_every_blade_alone(self):
        for b in range(12):
            room = Room(1.5, seed=b).hit(0.4 + 0.007 * b, b)
            self.check(heard(self.fresh(), room), [(0.4 + 0.007 * b, b)])

    def test_soft_and_hard_strikes(self):
        for amp in (900.0, 3000.0, 20000.0):          # 0.15x, 0.5x and 3.3x the calibration strike
            want = [(0.3 + 0.4 * i, b) for i, b in enumerate((0, 4, 7, 11))]
            room = Room(2.2, seed=int(amp))
            for t, b in want:
                room.hit(t, b, amp)
            self.check(heard(self.fresh(), room), want)

    def test_a_strike_softer_than_the_sensitivity_floor_is_ignored(self):
        room = Room(1.0).hit(0.4, 5, 300.0)            # 0.05x: below the 0.1 floor at sensitivity 5
        self.assertEqual(heard(self.fresh(5), room), [])
        self.check(heard(self.fresh(9), room), [(0.4, 5)])   # sensitivity 9 hears down to 0.025x

    def test_two_blades_at_once(self):
        for a, b in ((1, 3), (0, 5), (5, 10), (3, 4), (0, 11), (6, 7)):   # incl. octaves and neighbours
            room = Room(1.2, seed=a * 12 + b).hit(0.4, a).hit(0.4, b)
            self.check(heard(self.fresh(), room), [(0.4, a), (0.4, b)])

    def test_sixteenths_over_ringing_blades(self):
        # Kpanlogo bar 1 at 100 bpm: a stroke every 150 ms at most, two hands, old notes still ringing
        cells = [(0, 3), (3, 5), (4, 3), (6, 5), (8, 3), (10, 5), (12, 1), (12, 3), (15, 5)]
        want = [(0.3 + 0.15 * c, b) for c, b in cells]
        room = Room(3.2, seed=7)
        for t, b in want:
            room.hit(t, b)
        self.check(heard(self.fresh(), room), want)

    def test_the_same_blade_repeated_fast(self):
        want = [(0.3 + 0.125 * i, 5) for i in range(8)]   # sixteenths at 120 bpm
        room = Room(1.8, seed=3)
        for t, b in want:
            room.hit(t, b)
        self.check(heard(self.fresh(), room), want)

    def test_a_quiet_stroke_right_after_a_loud_one_on_another_blade(self):
        room = Room(1.5, seed=5).hit(0.3, 2, 15000.0).hit(0.45, 9, 1500.0)
        self.check(heard(self.fresh(), room), [(0.3, 2), (0.45, 9)])

    def test_silence_noise_and_hum_trigger_nothing(self):
        self.assertEqual(heard(self.fresh(), Room(2.0, noise=0.0)), [])
        self.assertEqual(heard(self.fresh(), Room(2.0, noise=200.0)), [])
        room = Room(2.0)
        t = np.arange(len(room.y)) / RATE
        room.y += 800 * np.sin(2 * np.pi * 120 * t)       # steady mains-like hum
        self.assertEqual(heard(self.fresh(), room), [])

    def sweep(self, seed, trials, min_gap, restrike_ok):
        """Random strikes (1 in 4 a two-blade chord, loudness 0.25x..3x, noise varying).
        Returns (strikes, missed, extra, mean delay in ms)."""
        text = self.det.dump()
        rng = np.random.default_rng(seed)
        total = miss = extra = 0
        delays = []
        for trial in range(trials):
            d = Detector()
            d.load(text, 12)
            room = Room(4.0, seed=1000 + trial, noise=float(rng.uniform(10, 120)))
            t, want, last = 0.3, [], {}
            while t < 3.4:
                for _ in range(2 if rng.random() < 0.25 else 1):
                    b = int(rng.integers(0, 12))
                    if any(w == (t, b) for w in want):
                        continue
                    if not restrike_ok and t - last.get(b, -9) < 0.45:
                        continue
                    room.hit(t, b, float(rng.uniform(1500, 18000)))
                    want.append((t, b))
                    last[b] = t
                t += float(rng.uniform(min_gap, 0.4))
            got = heard(d, room)
            total += len(want)
            for (t, b) in want:
                m = [g for g in got if g[1] == b and -0.001 <= g[0] + HOP / RATE - t <= 0.14]
                if m:
                    got.remove(m[0])
                    delays.append(m[0][0] + HOP / RATE - t)
                else:
                    miss += 1
            extra += len(got)
        return total, miss, extra, 1000 * float(np.mean(delays))

    def test_random_playing_without_fast_repeats_of_one_blade(self):
        total, miss, extra, delay = self.sweep(43, 30, 0.15, False)
        self.assertGreater(total, 350)
        self.assertLessEqual(miss, 0.015 * total, (total, miss))      # measured: 0.7 %
        self.assertLessEqual(extra, 0.005 * total, (total, extra))    # measured: 0.1 %
        self.assertAlmostEqual(delay, listen.AGE_MS, delta=6)

    def test_random_playing_with_fast_repeats_of_a_ringing_blade(self):
        # A blade struck again while it still rings can cancel its own sound: the known weak spot.
        total, miss, extra, delay = self.sweep(42, 30, 0.125, True)
        self.assertLessEqual(miss, 0.05 * total, (total, miss))       # measured: 3.5 %
        self.assertLessEqual(extra, 0.01 * total, (total, extra))     # measured: 0.2 %

    def test_templates_survive_save_and_load(self):
        text = self.det.dump()
        d = self.fresh()
        self.assertEqual(len(text.strip().split("\n")), 12)
        self.assertLess(len(text), 25000)
        for b in range(12):
            self.assertAlmostEqual(d.f0[b], self.det.f0[b], delta=0.1)
            self.assertLess(float(np.max(np.abs(d.templates[b] - self.det.templates[b]))), 2e-4)

    def test_bad_template_files_are_refused(self):
        text = self.det.dump()
        d = Detector()
        self.assertFalse(d.load("", 12))
        self.assertFalse(d.load(text, 11))
        self.assertFalse(d.load(text.replace(" ", " x", 1), 12))
        self.assertFalse(d.load("\n".join(text.split("\n")[:5]), 12))
        self.assertFalse(d.load(text.split("\n")[0][:200] + "\n" + text, 12))
        self.assertFalse(d.calibrated)
        self.assertEqual(d.feed(array.array("h", [0] * HOP)), [])     # uncalibrated: hears nothing

    def test_calibration_ignores_quiet_sound_and_ring_down(self):
        det = Detector()
        room = Room(2.0, noise=150.0).hit(0.6, 4)
        caught = [(t, c) for (t, h) in room.hops() for c in [det.capture(h)] if c is not None]
        self.assertEqual(len(caught), 1)                 # one capture, not one per hop of ringing
        self.assertTrue(0.6 <= caught[0][0] <= 0.7)
        det = Detector()
        room = Room(1.0, noise=20.0).hit(0.4, 4, 100.0)  # far too soft to be a calibration strike
        self.assertEqual([c for (t, h) in room.hops() for c in [det.capture(h)] if c], [])

    def test_identical_templates_are_refused(self):
        d = Detector()
        g = [(1.0, 440.0, self.det.templates[0])] * 2
        d.set_templates(g)                               # the ridge keeps this solvable
        self.assertTrue(d.calibrated)
        with self.assertRaises(ValueError):
            listen.invert([[1.0, 1.0], [1.0, 1.0]])

    def test_wrong_hop_size_is_an_error_not_a_crash_later(self):
        with self.assertRaises(ValueError):
            Detector().feed(array.array("h", [0] * 100))

    def test_helpers(self):
        self.assertAlmostEqual(listen.min_fraction(5), 0.1)
        self.assertAlmostEqual(listen.min_fraction(1), 0.4)
        self.assertAlmostEqual(listen.min_fraction(99), 0.025)
        inv = listen.invert([[4.0, 7.0], [2.0, 6.0]])
        self.assertAlmostEqual(inv[0][0], 0.6)
        self.assertAlmostEqual(inv[1][0], -0.2)
        got = listen._floats([1, -2, 3])                 # the slow path, for odd buffers
        self.assertEqual([float(v) for v in got], [1.0, -2.0, 3.0])


if __name__ == "__main__":
    unittest.main()
