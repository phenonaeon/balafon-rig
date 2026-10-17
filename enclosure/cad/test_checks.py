"""Proof for checks.py: each check catches its defect class on small synthetic geometry and passes clean geometry.

Run:  python -m unittest test_checks      (from enclosure/cad)

The MUTANT tests mirror the 35 planted defects of tasks/acid_checks.md (ids M01..M23d) plus the harness gaps of
tasks/acid_verdict.md B1..B9. Each mutant asserts the INTENDED check names the defect (not caught by accident).
"""
import os
import sys
import time
import unittest

import numpy as np
import manifold3d as mf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks as ck                                                          # noqa: E402
from checks import box, cylinder, union, difference, hull, prism            # noqa: E402

FLIP_X = ck.Rot((1, 0, 0), 180)                    # lid printed top face down
POSTS = [(12, 12), (38, 12), (12, 28), (38, 28)]
HOLD = [(25, 13), (25, 27)]
SOCKET14 = ck.ToolSpec("socket 14 mm OD", "synthetic test spec", od=14.0, length=10.0)
SOCKET13 = ck.ToolSpec("socket 13 mm OD", "synthetic test spec", od=13.0, length=10.0)
LEVER = ck.ToolSpec("lever sweep + finger 18", "synthetic test spec", diameter=18.0, length=18.0)
JACK_PLUG = ck.PlugSpec("jack plug 10 x 10", "synthetic test spec", width=10, height=10, length=20)
TB3M_PLUG = ck.PlugSpec("TA3F plug dia 18", "synthetic test spec", width=18, height=18, length=45)
STEMMA = ck.PlugSpec("JST-SH 4p plug + bend", "synthetic test spec", width=8, height=4, length=6)


def base_params(**kw):
    p = dict(wall=2.0, wall_y1=2.0, floor=2.0, lid_t=2.0, post_top=6.0, hold_gap=0.2, hole_r=3.6, jack_r=3.0,
             jack_z=12.0, jack_x1=66.0, toggle_hole_r=3.6, lip_gap=0.35, stemma=STEMMA, jack_plug=JACK_PLUG,
             hold_posts=True, pegs=True, declare_stemma=True, clip_lid=False)
    p.update(kw)
    return p


def geometry(p):
    W, FL, LT = p["wall"], p["floor"], p["lid_t"]
    g = {}
    tray = difference(box((0, 0, 0), (60, 40, 20)), [box((W, W, FL), (60 - W, 40 - p["wall_y1"], 30))])
    posts = [cylinder((x, y, FL - 0.01), (x, y, p["post_top"]), 2.0) for x, y in POSTS]
    pegs = [cylinder((x, y, p["post_top"] - 0.01), (x, y, 8.4), 1.0) for x, y in POSTS] if p["pegs"] else []
    g["posts"] = posts
    g["tray"] = difference(union([tray] + posts + pegs),
                           [cylinder((56, 20, p["jack_z"]), (62, 20, p["jack_z"]), p["hole_r"])])
    gap = p["lip_gap"]
    ring = difference(box((W + gap, W + gap, 17), (60 - W - gap, 40 - W - gap, 20.01)),
                      [box((W + gap + 1.6, W + gap + 1.6, 16), (60 - W - gap - 1.6, 40 - W - gap - 1.6, 21))])
    lid = [box((0, 0, 20), (60, 40, 20 + LT)), ring]
    if p["hold_posts"]:
        lid += [cylinder((x, y, 7.6 + p["hold_gap"]), (x, y, 20.01), 2.0) for x, y in HOLD]
    g["lid"] = difference(union(lid), [cylinder((45, 20, 19), (45, 20, 23 + LT), p["toggle_hole_r"])])
    g["board"] = difference(box((10, 10, 6), (40, 30, 7.6)), [cylinder((x, y, 5), (x, y, 9), 1.3) for x, y in POSTS])
    g["wires"] = box((41.5, 12, 7.6), (47, 28, 10))
    g["jack"] = cylinder((52, 20, p["jack_z"]), (p["jack_x1"], 20, p["jack_z"]), p["jack_r"])
    g["toggle"] = union([box((41.5, 16.5, 12), (48.5, 23.5, 18.8)), cylinder((45, 20, 18.79), (45, 20, 27), 3.175)])
    return g


def assemble(p, g, asm=None):
    asm = asm or ck.Assembly(floor_z=-3.0)
    jz = p["jack_z"]
    asm.add_printed("tray", g["tray"])
    asm.add_printed("lid", g["lid"], print_matrix=FLIP_X)
    asm.add_part("board", g["board"], connectors=("STEMMA QT",))
    for n in ("wires", "jack", "toggle"):
        asm.add_part(n, g[n])
    seat = union([cylinder((x, y, 5.5), (x, y, 6.5), 3.0) for x, y in POSTS])
    pegz = union([cylinder((x, y, 6.5), (x, y, 9.0), 3.0) for x, y in POSTS])
    asm.contact("board", "tray", seat, "board seats on the 4 post tops")
    asm.clearance_zone("board", "tray", pegz, 0.25, "locating pegs, 0.3/side in the board holes")
    asm.clearance_zone("board", "lid", union([cylinder((x, y, 7.0), (x, y, 9.0), 3.0) for x, y in HOLD]), 0.15,
                       "hold-down post tips, 0.2 play over the board")
    asm.contact("tray", "lid", box((-1, -1, 19.6), (61, 41, 20.4)), "lid seats on the tray rim")
    asm.hole("jack hole", "tray", "jack", origin=(60 - p["wall"], 20, jz), axis=(1, 0, 0), depth=(0, p["wall"]))
    asm.hole("toggle hole", "lid", "toggle", origin=(45, 20, 20), axis=(0, 0, 1), depth=(0, p["lid_t"]))
    asm.allow_overhang("tray", "jack hole roof", box((60 - p["wall"] - 0.5, 20 - p["hole_r"] - 1, jz),
                                                     (60.5, 20 + p["hole_r"] + 1, jz + p["hole_r"] + 0.5)),
                       "round horizontal hole roof, prints as short cantilevers + a closing bridge",
                       cantilever=p["hole_r"], bridge=2 * p["hole_r"])
    asm.add_zone(ck.plug_zone("jack plug", p["jack_plug"], (p["jack_x1"], 20, jz), (1, 0, 0), (0, 0, 1), owners=("jack",)))
    asm.add_zone(ck.socket_zone("jack nut socket", SOCKET14, (60, 20, jz), (1, 0, 0), owners=("jack",)))
    if p["declare_stemma"]:
        asm.connector("board", "STEMMA QT", p["stemma"], (10, 20, 8.6), (-1, 0, 0), (0, 0, 1))
    asm.add_zone(ck.finger_zone("toggle lever", LEVER, (45, 20, 27), (0, 0, 1), owners=("toggle",)))
    asm.add_zone(ck.socket_zone("toggle nut socket", SOCKET13, (45, 20, 20 + p["lid_t"]), (0, 0, 1), owners=("toggle",)))
    asm.retain("board", travel=1.0)
    asm.snap("lid latch", t=1.2, deflection=0.5, length=10.0, source="synthetic")
    asm.path("lid off", ["lid"], [ck.translate((0, 0, 30))])
    asm.path("board out", ["board"], [ck.translate((0, 0, 25))], exclude={"lid": "removed first (path 'lid off')"})
    asm.feature("tray", "post 1", g["posts"][0])
    return asm


def scene(mutate=None, **kw):
    p = base_params(**kw)
    g = geometry(p)
    if mutate:
        mutate(g, p)
    return assemble(p, g)


def add(name, *geoms):
    """mutation: union extra geometry into body `name`."""
    def m(g, p):
        g[name] = union([g[name]] + list(geoms))
    return m


def sub(name, *geoms):
    def m(g, p):
        g[name] = difference(g[name], list(geoms))
    return m


def put(name, geom):
    def m(g, p):
        g[name] = geom
    return m


def mini(printed=None, parts=None, pm=None, **kw):
    a = ck.Assembly(**kw)
    for n, gm in (printed or {}).items():
        a.add_printed(n, gm, print_matrix=(pm or {}).get(n))
    for n, gm in (parts or {}).items():
        a.add_part(n, gm)
    return a


class Base(unittest.TestCase):
    def caught(self, asm, check, *subs):
        f = asm.report.failures(check)
        txt = ["%s: %s" % (e[2], e[3]) for e in f]
        self.assertTrue(f, "%s did not fail; report:\n%s" % (check, asm.report.text()))
        if subs:
            self.assertTrue(any(all(s in t for s in subs) for t in txt), "no %s failure mentions %s:\n%s" % (check, subs, "\n".join(txt)))
        return txt

    def clean(self, asm, check):
        f = asm.report.failures(check)
        self.assertFalse(f, "%s failed on clean geometry:\n%s" % (check, "\n".join("%s: %s" % (e[2], e[3]) for e in f)))


# ================================================================== clean geometry passes everything
class T00Clean(Base):
    def test_clean_box_passes_every_check(self):
        a = scene()
        a.run_all()
        self.assertTrue(a.report.passed, a.report.text())
        self.assertEqual(set(a.report.checks_run), set(ck.CHECK_ORDER))
        self.assertEqual(a.report.exit_code(), 0)
        txt = a.report.text()
        for reason in ("board seats on the 4 post tops", "removed first (path 'lid off')", "round horizontal hole roof"):
            self.assertIn(reason, txt)          # every exemption printed with its reason


# ================================================================== acid families: part vs part / printed (M01-M04, M18, M22, M23)
class T01Interference(Base):
    def test_M01_part_moved_into_part(self):
        a = scene(put("wires", box((38.5, 12, 7.0), (44, 28, 10))))
        a.check_interference()
        self.caught(a, "interference", "board x wires", "part-part CLASH")

    def test_M02_hold_down_into_pcb(self):
        a = scene(hold_gap=-0.25)
        a.check_interference()
        self.caught(a, "interference", "lid x board", "part-printed")

    def test_M03_posts_too_long(self):
        a = scene(post_top=6.5)
        a.check_interference()
        self.caught(a, "interference", "tray x board")

    def test_M04_lid_rib_into_part(self):
        a = scene(add("lid", box((42, 15, 9.6), (46, 17, 20.01))))
        a.check_interference()
        self.caught(a, "interference", "lid x wires")

    def test_M18_keepout_grown_into_neighbour(self):
        a = scene(put("wires", box((41.5, 12, 7.6), (47, 28, 13))))
        a.check_interference()
        self.caught(a, "interference", "wires x toggle")

    def test_M22_dia1_pin_through_board_4_positions_deterministic(self):
        for xy in ((25, 20), (15, 20), (33, 17), (20, 25)):
            a = scene(add("tray", cylinder((xy[0], xy[1], 1.99), (xy[0], xy[1], 9), 0.5, 16)))
            a.check_interference()
            self.caught(a, "interference", "tray x board")

    def test_M22c_06_nub_05_into_board_and_005_sliver(self):
        a = scene(add("tray", box((24.7, 19.7, 1.99), (25.3, 20.3, 6.5))))
        a.check_interference()
        self.caught(a, "interference", "tray x board")
        a = scene(add("tray", box((25, 20, 1.99), (25.05, 20.05, 6.5))))     # 0.05 x 0.05 x 0.5 = 1.25e-3 mm3
        a.check_interference()
        self.caught(a, "interference", "tray x board")

    def test_M23_negative_fit_is_interference(self):
        a = scene(hold_gap=-0.1)
        a.check_interference()
        self.caught(a, "interference", "lid x board")

    def test_declared_interference_only_inside_its_zone(self):
        pin = cylinder((25, 20, 1.99), (25, 20, 9), 0.5, 16)
        a = scene(add("tray", pin))
        a.allow_interference("tray", "board", "press-fit pin (synthetic)", zone=cylinder((25, 20, 0), (25, 20, 10), 1.0))
        a.check_interference()
        self.clean(a, "interference")
        self.assertIn("press-fit pin (synthetic)", a.report.text())
        a = scene(add("tray", pin))
        a.allow_interference("tray", "board", "zone in the wrong place", zone=cylinder((15, 20, 0), (15, 20, 10), 1.0))
        a.check_interference()
        self.caught(a, "interference", "tray x board")


class T02Clearance(Base):
    def test_M23b_zero_gap_fit(self):
        a = scene(hold_gap=0.0)
        a.check_clearance()
        self.caught(a, "clearance", "lid x board", "< 0.15 inside")

    def test_M23c_002_gap_fit(self):
        a = scene(hold_gap=0.02)
        a.check_clearance()
        self.caught(a, "clearance", "lid x board", "gap 0.020")

    def test_M23d_printed_printed_zero_and_02(self):
        for gap in (0.0, 0.2):
            a = scene(lip_gap=gap)
            a.check_clearance()
            self.caught(a, "clearance", "tray x lid", "printed-printed")

    def test_part_to_printed_default_1mm(self):
        a = scene(put("wires", box((41.5, 12, 7.6), (47, 28, 19.5))))       # 0.5 under the lid plate
        a.check_clearance()
        self.caught(a, "clearance", "lid x wires", "part-printed gap 0.500")

    def test_part_to_part_default_1mm(self):
        a = scene(put("wires", box((40.4, 12, 7.6), (47, 28, 10))))
        a.check_clearance()
        self.caught(a, "clearance", "board x wires", "part-part")


# ================================================================== one body / neck (M05, M05b, M05c)
class T03Bodies(Base):
    def test_M05_floating_lip(self):
        a = scene(add("lid", box((20, 5, 15), (30, 6.6, 19.7))))
        a.check_bodies(names=["lid"])
        self.caught(a, "bodies", "lid", "2 separate pieces")

    def test_M05b_lip_on_02_neck(self):
        a = scene(add("lid", box((20, 5, 15), (30, 6.6, 19.7)), box((24.9, 5.7, 19.69), (25.1, 5.9, 20.01))))
        a.check_bodies(names=["lid"])
        self.caught(a, "bodies", "lid", "neck thinner than 0.80")

    def test_M05c_45deg_ridge_rib_on_02_neck(self):
        rib = hull([(x, y, z) for x in (20, 30) for y in (5, 8) for z in (15, 18.2)] + [(x, 6.5, 19.7) for x in (20, 30)])
        a = scene(add("lid", rib, box((24.9, 6.4, 19.69), (25.1, 6.6, 20.01))))
        a.check_bodies(names=["lid"])
        self.caught(a, "bodies", "lid", "neck")

    def test_thick_joint_passes_and_neck_allowance_is_printed(self):
        a = scene(add("lid", box((20, 5, 15), (30, 6.6, 19.7)), box((24, 5, 19.69), (26, 6.6, 20.01))))
        a.check_bodies(names=["lid"])
        self.clean(a, "bodies")
        a = scene(add("lid", box((20, 5, 15), (30, 6.6, 19.7)), box((24.9, 5.7, 19.69), (25.1, 5.9, 20.01))))
        a.allow_neck("lid", box((24.5, 5, 19.5), (25.5, 6.6, 20.2)), "living hinge (synthetic)")
        a.check_bodies(names=["lid"])
        self.clean(a, "bodies")
        self.assertIn("living hinge (synthetic)", a.report.text())


# ================================================================== overhang (M06-M10, B5)
def block_with(*extra):
    return union([box((0, 0, 0), (20, 10, 20))] + list(extra))


class T04Overhang(Base):
    def test_M06_flat_shelf_on_tray_wall(self):
        a = scene(add("tray", box((1.99, 14, 10), (5, 26, 12))))
        a.check_overhangs(names=["tray"])
        self.caught(a, "overhang", "tray", "cantilever not in any allowed zone")

    def test_M07_L_clip_ledge_on_lid(self):
        a = scene(add("lid", box((7, 19, 12), (9, 21, 20.01)), box((8.99, 19, 12), (12, 21, 13.6))))
        a.check_overhangs(names=["lid"])
        self.caught(a, "overhang", "lid", "cantilever not in any allowed zone")

    def test_M08_shelf_collar_on_post(self):
        a = scene(add("tray", cylinder((12, 28, 4), (12, 28, 5), 4.0)))
        a.check_overhangs(names=["tray"])
        self.caught(a, "overhang", "tray", "cantilever not in any allowed zone")

    def test_M09_mislabelled_lip_measured_not_bboxed(self):
        for d, bad in ((0.9, False), (2.1, True)):
            lip = box((20, 0, 10), (20 + d, 10, 11.6))
            a = mini({"blk": block_with(lip)})
            lo, hi = np.array([20, 0, 10]) - 0.05, np.array([20 + d, 10, 11.6]) + 0.05     # zone from the lip's own bounds
            a.allow_overhang("blk", "snap lip", box(lo, hi), "snap lip", cantilever=1.0)
            a.check_overhangs()
            if bad:
                self.caught(a, "overhang", "cantilever exceeds the cantilever limit 1.00 of snap lip", "reach 2.1")
            else:
                self.clean(a, "overhang")

    def test_M10_45deg_V_underside_cantilever(self):
        beam = hull([(x, y, z) for x in (20, 35) for y in (3, 7) for z in (12, 14)] + [(x, 5, 10) for x in (20, 35)])
        a = mini({"blk": block_with(beam)})
        a.check_overhangs()
        t = self.caught(a, "overhang", "cantilever not in any allowed zone")
        self.assertTrue(any("reach 15.0" in s or "reach 14.9" in s for s in t), t)

    def test_45deg_corbel_is_clean(self):
        corbel = hull([(20, y, z) for y in (3, 7) for z in (0, 15)] + [(35, y, 15) for y in (3, 7)] + [(35, y, 16) for y in (3, 7)] +
                      [(20, y, 16) for y in (3, 7)])
        a = mini({"blk": block_with(corbel)})
        a.check_overhangs()
        self.clean(a, "overhang")

    def test_island_under_a_bridge(self):
        parts = [box((0, 0, 0), (4, 6, 10)), box((20, 0, 0), (24, 6, 10)), box((3.99, 0, 8), (20.01, 6, 10)),
                 hull([(12, y, 7) for y in (0, 6)] + [(x, y, 8.01) for x in (11, 13) for y in (0, 6)])]
        a = mini({"br": union(parts)})
        a.allow_overhang("br", "beam", box((3.5, -0.5, 6.5), (20.5, 6.5, 8.5)), "bridge between pillars", bridge=20, cantilever=10)
        a.check_overhangs()
        self.caught(a, "overhang", "island (prints in mid-air)")

    def _tunnel(self, **lim):
        a = mini({"tn": difference(box((0, 0, 0), (20, 20, 10)), [box((-1, 6, -1), (21, 14, 6))])})
        a.allow_overhang("tn", "tunnel roof", box((-0.5, 5.5, 5.5), (20.5, 14.5, 6.5)), "tunnel roof", **lim)
        a.check_overhangs()
        return a

    def test_bridge_measured_and_limit_can_fail(self):
        self.clean(self._tunnel(bridge=10), "overhang")
        self.caught(self._tunnel(bridge=5), "overhang", "bridge exceeds the bridge limit 5.00", "span 8.0")

    def test_bridge_kind_must_match(self):
        self.caught(self._tunnel(cantilever=10), "overhang", "is a bridge but only cantilever")
        lip = box((20, 0, 10), (22, 10, 11.6))                                # shelf anchored on one side only
        a = mini({"blk": block_with(lip)})
        a.allow_overhang("blk", "lip called a bridge", box((19.9, -0.1, 9.9), (22.1, 10.1, 11.7)), "x", bridge=12)
        a.check_overhangs()
        self.caught(a, "overhang", "is a cantilever but only bridge")

    def test_stale_and_partial_allowances(self):
        a = mini({"blk": block_with()})
        a.allow_overhang("blk", "ghost", box((0, 0, 5), (5, 5, 6)), "nothing there", cantilever=1)
        a.check_overhangs()
        self.caught(a, "overhang", "stale allowance ghost")
        a = mini({"blk": block_with(box((20, 0, 10), (22.1, 10, 11.6)))})
        a.allow_overhang("blk", "short", box((19.9, -0.1, 9.9), (21.0, 10.1, 11.7)), "covers half", cantilever=3)
        a.check_overhangs()
        self.caught(a, "overhang", "partly outside short")

    def test_print_orientation_used(self):
        # the same lid ledge is no overhang if the lid is printed plate-down the other way (identity matrix)
        ledge = (box((7, 19, 12), (9, 21, 20.01)), box((8.99, 19, 12), (12, 21, 13.6)))
        p = base_params()
        g = geometry(p)
        a = mini({"lid": union([g["lid"]] + list(ledge))})            # identity: plate at the top, ledge face up
        a.check_overhangs()
        self.caught(a, "overhang", "lid")                              # plate itself overhangs when printed this way
        b = mini({"lid": union([g["lid"]] + list(ledge))}, pm={"lid": FLIP_X})
        b.check_overhangs()
        self.caught(b, "overhang", "cantilever")


# ================================================================== outside / tool / plug zones (M11-M14b, A4, A6, B7)
class T05Zones(Base):
    def test_M11_socket_zone_below_table(self):
        a = scene(jack_z=3.5)
        a.check_zones()
        self.caught(a, "zones", "jack nut socket", "below the floor/table")

    def test_M12_plug_zone_below_table(self):
        a = scene(jack_z=5.5, jack_plug=TB3M_PLUG)
        a.check_zones()
        self.caught(a, "zones", "jack plug", "below the floor/table")

    def test_M13_recess_narrower_than_plug(self):
        ring = difference(cylinder((59.99, 20, 12), (67, 20, 12), 7.5), [cylinder((59, 20, 12), (68, 20, 12), 4.5)])
        a = scene(add("tray", ring))
        a.check_zones()
        self.caught(a, "zones", "jack plug", "tray")

    def test_M14_collar_in_lever_zone(self):
        collar = difference(cylinder((45, 20, 21.99), (45, 20, 28), 6), [cylinder((45, 20, 21), (45, 20, 29), 4)])
        a = scene(add("lid", collar))
        a.check_zones()
        self.caught(a, "zones", "toggle lever", "lid")

    def test_M14b_clipped_feature_is_reported_missing(self):
        collar = difference(cylinder((45, 20, 21.99), (45, 20, 28), 6), [cylinder((45, 20, 21), (45, 20, 29), 4)])

        def clip(g, p):
            g["lid"] = union([g["lid"], collar]) ^ box((-1, -1, -1), (61, 41, 22))   # envelope trim deletes the collar
        a = scene(clip)
        a.feature("lid", "lever guard collar", collar, cuts=[cylinder((45, 20, 19), (45, 20, 30), 3.6)])
        a.check_zones()
        self.clean(a, "zones")                     # the zone alone is fooled (wedge.py failure mode) ...
        a.check_features()
        self.caught(a, "features", "lever guard collar", "missing")   # ... the survival check is not

    def test_A6_board_connector_plug_room_and_inventory(self):
        long_plug = ck.PlugSpec("JST-SH + 15 mm bend room", "synthetic", width=8, height=4, length=6, bend_room=4)
        a = scene(stemma=long_plug)
        a.check_zones()
        self.caught(a, "zones", "board STEMMA QT plug", "tray")
        a = scene(declare_stemma=False)
        a.check_zones()
        self.caught(a, "zones", "board STEMMA QT", "no plug-insertion zone")

    def test_A4_spanner_zone_from_real_tool(self):
        tray = difference(box((0, 0, 0), (40, 40, 30)), [box((2, 2, 2), (38, 38, 40))])
        nut = cylinder((10, 20, 15), (12.3, 20, 15), 8.2, 6)

        def run(head):
            spec = ck.ToolSpec("spanner", "synthetic: head %g" % head, head_width=head, thickness=6, handle_width=14,
                               handle_length=60, swing_deg=30)
            a = mini({"tray": tray}, {"nut": nut})
            a.add_zone(ck.spanner_zone("nut spanner", spec, (11.15, 20, 15), (1, 0, 0), (0, 0, 1), owners=("nut",)))
            a.check_zones()
            return a
        self.caught(run(31.0), "zones", "nut spanner", "tray")     # real 9/16" spanner head
        self.clean(run(20.8), "zones")                              # a zone sized to the room would have passed

    def test_zone_needs_a_spec_with_source(self):
        with self.assertRaises(ValueError):
            ck.ToolSpec("spanner", "", head_width=31)
        with self.assertRaises(ValueError):
            ck.Zone("room", box((0, 0, 0), (1, 1, 1)), spec=None)


# ================================================================== paths (M15-M17, B9)
class T06Paths(Base):
    def test_M15_hold_down_bar_over_board(self):
        a = scene(add("tray", box((1.99, 13, 9), (20, 15, 10))))
        a.check_paths()
        self.caught(a, "paths", "board out", "tray")

    def test_M15b_bar_with_45deg_V_underside(self):
        bar = hull([(x, y, z) for x in (1.99, 20) for y in (13, 15) for z in (10, 10.5)] + [(x, 14, 9) for x in (1.99, 20)])
        a = scene(add("tray", bar))
        a.check_paths()
        self.caught(a, "paths", "board out", "tray")

    def test_M16_lid_tab_in_wall_window(self):
        a = scene(lambda g, p: (sub("tray", box((20, -1, 18), (30, 2.01, 19)))(g, p),
                                add("lid", box((20, 0.8, 18.2), (30, 2.36, 18.8)))(g, p)))
        a.check_interference()
        self.clean(a, "interference")
        a.check_paths()
        self.caught(a, "paths", "lid off", "tray")

    def _hatch(self, gap):
        blk = difference(box((0, 0, 0), (50, 30, 4)), [box((5, 5, 2), (45, 25, 5))])
        hatch = box((5.8, 5 + gap, 2), (44.2, 24.2, 4))
        a = mini({"block": blk, "hatch": hatch})
        a.path("hatch out", ["hatch"], [ck.rotate((0, 5 + gap, 2), (1, 0, 0), 20), ck.translate((0, 0, 10))])
        a.check_paths()
        return a

    def test_M17_rotation_path_gap(self):
        self.clean(self._hatch(0.8), "paths")
        self.caught(self._hatch(0.1), "paths", "hatch out", "block")

    def test_B9_static_set_is_everything_unless_excluded(self):
        a = scene()
        a._paths = []
        a.path("board out", ["board"], [ck.translate((0, 0, 25))])         # forgot the lid comes off first
        a.check_paths()
        self.caught(a, "paths", "board out", "lid")


# ================================================================== thickness (M19-M19d, A12)
class T07Thickness(Base):
    def test_M19_one_wall_06(self):
        a = scene(wall_y1=0.6)
        a.check_thickness(names=["tray"])
        self.caught(a, "thickness", "tray", "0.600 mm thick")

    def test_M19b_all_walls_08(self):
        a = scene(wall=0.8)
        a.check_thickness(names=["tray"])
        self.caught(a, "thickness", "tray", "0.800 mm thick")

    def test_M19c_lid_08(self):
        a = scene(lid_t=0.8)
        a.check_thickness(names=["lid"])
        self.caught(a, "thickness", "lid", "0.800 mm thick")

    def test_M19d_panel_10(self):
        a = scene(lid_t=1.0)
        a.check_thickness(names=["lid"])
        self.caught(a, "thickness", "lid", "1.000 mm thick")

    def test_A12_boss_wall_10(self):
        boss = difference(cylinder((30, 20, 1.99), (30, 20, 10), 3.0), [cylinder((30, 20, 4), (30, 20, 11), 2.0)])
        a = scene(add("tray", boss))
        a.check_thickness(names=["tray"])
        self.caught(a, "thickness", "tray", "0.998 mm thick (need 1.60)")     # 48-gon boss: 3cos(pi/48) - 2

    def test_declared_thin_exception_passes_and_is_printed(self):
        lip = box((20, 0, 10), (21, 10, 11.0))           # 1.0 thick lip
        a = mini({"blk": block_with(lip)})
        a.check_thickness()
        self.caught(a, "thickness", "blk", "1.000 mm thick")
        a = mini({"blk": block_with(lip)})
        a.allow_thin("blk", box((19.5, -0.5, 9.5), (21.5, 10.5, 11.5)), 0.9, "snap lip tip, flexes (synthetic)")
        a.check_thickness()
        self.clean(a, "thickness")
        self.assertIn("snap lip tip, flexes (synthetic)", a.report.text())


# ================================================================== holes (M20, M20b, B1)
def dsec(r=11.28 / 2, flat=10.72 - 11.28 / 2, off=0.0):
    c = mf.CrossSection.circle(r, 96) ^ mf.CrossSection.square((30, 30)).translate((-15, flat - 30))
    return c.offset(off, mf.JoinType.Round, 2.0, 96) if off else c


class T08Holes(Base):
    def test_M20a_toggle_hole_smaller_than_bushing(self):
        a = scene(toggle_hole_r=2.6)
        a.check_holes()
        self.caught(a, "holes", "toggle hole", "overlaps the hole wall")

    def test_M20b_Dhole_without_print_allowance(self):
        for off, bad in ((0.3, False), (0.085, True)):
            plate = difference(box((0, 0, 0), (30, 30, 3)), [prism(dsec(off=off), (15, 15, -1), (15, 15, 4))])
            a = mini({"plate": plate}, {"TB3M": prism(dsec(), (15, 15, -5), (15, 15, 8))})
            a.hole("D-hole", "plate", "TB3M", (15, 15, 0), (0, 0, 1), (0, 3))
            a.check_interference()
            self.clean(a, "interference")            # no clash either way: ONLY the hole check can see this
            a.check_holes()
            (self.caught(a, "holes", "D-hole", "per-side clearance 0.08") if bad else self.clean(a, "holes"))

    def test_M20c_jack_hole_01_per_side(self):
        a = scene(hole_r=3.1)
        a.check_interference()
        self.clean(a, "interference")
        a.check_holes()
        self.caught(a, "holes", "jack hole", "per-side clearance 0.100 < required 0.25")

    def test_M20d_window_deleted(self):
        view = box((11, 11, -3), (29, 19, 6))
        for window in (True, False):
            plate = box((0, 0, 0), (40, 30, 2))
            if window:
                plate = difference(plate, [box((10, 10, -1), (30, 20, 3))])
            a = mini({"panel": plate}, {"OLED view": view})
            a.hole("OLED window", "panel", "OLED view", (20, 15, 0), (0, 0, 1), (0, 2))
            a.check_holes()
            (self.clean(a, "holes") if window else self.caught(a, "holes", "OLED window", "overlaps"))

    def test_M20e_part_modelled_short_of_its_hole(self):
        a = scene(jack_x1=57.95)
        a.check_holes()
        self.caught(a, "holes", "jack hole", "part stops short")

    def test_M20b_shaft_hole_dia4_for_dia6(self):
        plate = difference(box((0, 0, 0), (20, 20, 2)), [cylinder((10, 10, -1), (10, 10, 3), 2.0)])
        a = mini({"panel": plate}, {"shaft": cylinder((10, 10, -5), (10, 10, 8), 3.0)})
        a.hole("shaft hole", "panel", "shaft", (10, 10, 0), (0, 0, 1), (0, 2))
        a.check_interference()
        a.check_holes()
        self.caught(a, "interference", "panel x shaft")
        self.caught(a, "holes", "shaft hole", "overlaps")

    def test_horizontal_hole_needs_roof_allowance(self):
        def run(axis):
            if axis == "x":
                w = difference(box((0, 0, 0), (3, 30, 30)), [cylinder((-1, 15, 15), (4, 15, 15), 3.3, 96)])
                pin = cylinder((-5, 15, 15), (8, 15, 15), 3.0, 96)
                o, ax, d = (0, 15, 15), (1, 0, 0), (0, 3)
            else:
                w = difference(box((0, 0, 0), (30, 30, 3)), [cylinder((15, 15, -1), (15, 15, 4), 3.3, 96)])
                pin = cylinder((15, 15, -5), (15, 15, 8), 3.0, 96)
                o, ax, d = (15, 15, 0), (0, 0, 1), (0, 3)
            a = mini({"wall": w}, {"pin": pin})
            a.hole("pin hole", "wall", "pin", o, ax, d)
            a.check_holes()
            return a
        self.caught(run("x"), "holes", "roof clearance")
        self.clean(run("z"), "holes")


# ================================================================== retention, snaps (M21, A3, B8)
class T09RetentionSnaps(Base):
    def test_M21_hold_downs_deleted(self):
        a = scene(hold_posts=False)
        a.check_retention()
        self.caught(a, "retention", "board", "in +z")

    def test_M21_locating_pegs_deleted(self):
        a = scene(pegs=False)
        a.check_retention()
        self.caught(a, "retention", "board", "in +x")

    def test_free_direction_needs_reason_and_is_printed(self):
        a = scene(hold_posts=False)
        a._retain = []
        a.retain("board", free={"+z": "held by a screw (synthetic)"})
        a.check_retention()
        self.clean(a, "retention")
        self.assertIn("held by a screw (synthetic)", a.report.text())
        with self.assertRaises(ValueError):
            a.retain("board", free={"+z": ""})

    def test_A3_snap_hook_strain(self):
        self.assertAlmostEqual(ck.beam_strain(1.4, 0.5, 4.57), 0.0503, places=3)
        a = ck.Assembly()
        a.snap("PowerBoost hook", t=1.4, deflection=0.5, length=4.57)
        a.snap("Sparkle hook", t=1.4, deflection=0.7, length=8.8)
        a.check_snaps()
        self.caught(a, "snaps", "PowerBoost hook", "strain 5.03 %")
        self.assertFalse([e for e in a.report.failures("snaps") if e[2] == "Sparkle hook"])


# ================================================================== report behaviour (B: fails loud, nonzero)
class T10Report(Base):
    def test_nonzero_exit_on_failure_and_zero_on_pass(self):
        a = scene(hold_gap=0.0)
        a.check_clearance()
        with self.assertRaises(SystemExit) as cm:
            a.report.finish(echo=False)
        self.assertEqual(cm.exception.code, 1)
        b = mini({"blk": block_with()})
        b.check_overhangs()
        self.assertEqual(b.report.finish(echo=False), 0)

    def test_crashing_check_fails_loudly(self):
        a = scene()
        a.path("bad", ["board"], [("spin", 1)])
        a.check_paths()
        self.caught(a, "paths", "check crashed")

    def test_invalid_geometry_and_missing_reasons_raise(self):
        a = ck.Assembly()
        with self.assertRaises(ck.GeometryError):
            a.add_part("empty", mf.Manifold())
        a.add_part("p", box((0, 0, 0), (1, 1, 1)))
        a.add_part("q", box((2, 0, 0), (3, 1, 1)))
        with self.assertRaises(ValueError):
            a.allow_interference("p", "q", "")
        with self.assertRaises(ValueError):
            a.path("x", ["p"], [ck.translate((0, 0, 1))], exclude={"q": " "})


if __name__ == "__main__":
    t0 = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == "clean":
        a = scene()
        a.run_all()
        print(a.report.text())
        print("%.1f s" % (time.time() - t0))
    else:
        unittest.main(verbosity=2, exit=False)
        print("total %.1f s" % (time.time() - t0))
