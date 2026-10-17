"""Survey: where can a panel-mount 3.5 mm headphone jack go in the control box? (facts only, no design change)

Run from this folder:  python survey_jack.py   (about 7 min; prints Markdown)
      python survey_jack.py parts   (the two real Switchcraft jacks from tasks/survey_jack.md only)
It runs box_sketch.py (draft 5) in a scratch folder, so the repo's STL / GLB / fit report are not rewritten,
takes its globals and scans every wall of both halves for spots where the jack envelope fits.

Jack envelope (a range, the part is not chosen yet; edit ENV below):
  hole            dia 6.0-6.5 through the wall; nut 9.5 AF + washer dia ~11 outside
  boss            printed disc dia 16 inside, thickening the wall from 2.2 to 3.0 (0.8 mm proud)
  body            14 wide x 12 tall x 18 deep behind the boss, plus 4 mm wire room behind it (both rotations tried)
  outside         plug + fingers dia 14 x 25 long, square out of the wall
Acceptance per spot:
  - body + wire room + boss clear every part, printed feature, magnet + magnet-slot insertion run, the lid's
    lip / bridge ring and the (assumed) pod-lead path by >= CLEAR (closed box);
  - body + boss inside the cavity with >= WALL_GAP to the floor, ceiling and the side walls;
  - the boss disc (dia 16) clears every other opening on the same wall by >= CLEAR;
  - the nut (dia 11) sits on the flat part of the face (corner radius 4) and the boss stays in one half
    (tray: top of boss <= split; lid: bottom of boss >= split);
  - the plug cylinder stays above the table (z >= 0) and clears the outside keep-outs (pod lead, piezo
    sound holes, charge cable, slider finger, thumb-notch finger) by >= CLEAR.
Clearances are measured to surface samples of every obstacle (about 0.2 mm apart), on a 0.25 mm occupancy grid
for the scan (conservative by up to one voxel) and exactly (point-to-box / point-to-disc) for the reported spots.
"""
import contextlib
import io
import os
import runpy
import shutil
import sys
import tempfile
import time

import numpy as np
import trimesh
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = ("box_sketch.py", "sparkle.stl", "powerboost.stl", "encoder.3mf", "oled938.stl")
t0 = time.time()

ENV = dict(boss_r=8.0, boss_t=0.8, body_w=14.0, body_h=12.0, body_d=18.0, wire_d=4.0,
           nut_r=5.5, hole_r=3.25, plug_r=7.0, plug_len=25.0)
CLEAR = 1.5          # to parts / printed features / other openings / outside keep-outs
WALL_GAP = 0.5       # to the floor, ceiling and side walls of the cavity
RES = 0.25           # occupancy grid
STEP = 0.5           # scan step along the wall and in z


def run_sketch():
    tmp = tempfile.mkdtemp(prefix="survey_jack_")
    for f in INPUTS:
        shutil.copy(os.path.join(HERE, f), tmp)
    cwd = os.getcwd()
    os.chdir(tmp)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            g = runpy.run_path("box_sketch.py")
    finally:
        os.chdir(cwd)
        shutil.rmtree(tmp, ignore_errors=True)
    return g


g = run_sketch()
L, W, H = g["L"], g["W"], g["H"]
WALL, FLOOR, SPLIT, RADIUS = g["WALL"], g["FLOOR"], g["SPLIT"], g["RADIUS"]
CEIL = H - FLOOR
box = g["box"]


def out(s=""):
    print(s)


# ---- obstacles (closed box) ------------------------------------------------------------------------
obst = []                                         # (name, mesh)
for n, m in g["parts"].items():
    obst.append((n, m))
for n, m in g["magnets"].items():
    obst.append(("magnet", m))
tf = g["tray_feats"]
names_t = []
for c in g["CORNERS"]:
    names_t += ["%s magnet column (tray)" % c, "%s column cone" % c]
names_t += ["Sparkle pin/post"] * len(g["SP_PEGS"]) + ["PowerBoost pin/post"] * len(g["PB_PEGS"])
for h in g["HOOKS"]:
    names_t += ["hook " + h[0]] * 2
names_t += ["holder rail (back)", "holder end stop (left)", "holder end stop (right)"]
names_t += ["switch block", "switch cheek", "switch cheek", "zip-tie anchor", "piezo saddle"]
assert len(names_t) == len(tf), (len(names_t), len(tf))
obst += list(zip(names_t, tf))
lf = g["lid_feats"]
names_l = []
for c in g["CORNERS"]:
    names_l += ["%s magnet column (lid)" % c] * 2
names_l += ["encoder post"] * len(g["ENC_HOLES"]) + ["OLED post"] * len(g["OLED_HOLES"])
assert len(names_l) == len(lf), (len(names_l), len(lf))
obst += list(zip(names_l, lf))
obst.append(("lid lip / bridge ring", g["lip"]))
run = g["MAG_COL_R"] + g["MAG_D"] + 0.5
for half in ("tray", "lid"):
    for i, (mx, my) in enumerate(g["MAGS"]):
        obst.append(("%s %s magnet slot + insertion run" % (g["CORNERS"][i], half),
                     g["channel"](mx, my, g["SLOT_DIRS"][half][i], g["SLOT_Z"][half], run)))
# pod lead inside (not modelled in box_sketch): from the wall hole past the zip anchor to the Sparkle terminals
SP_M = g["SP_M"]
tb = g["place"](box([23.0, 2.9, 1.6], [30.6, 16.9, 12.4 - 2.55]), SP_M).bounds
LEAD_Y, LEAD_Z = g["LEAD_Y"], g["LEAD_Z"]
lead_path = box([WALL, min(LEAD_Y - 4, tb[0][1]), FLOOR], [tb[0][0] + 1.0, max(LEAD_Y + 4, tb[1][1]), max(LEAD_Z + 4, tb[1][2])])
obst.append(("pod-lead path (assumed)", lead_path))

names = sorted(set(n for n, _ in obst))
# things that leave with the lid (not in the way when soldering / fitting the jack into the open tray)
LID_SIDE = set(names_l) | {"lid lip / bridge ring", "Rotary encoder", "OLED 1.3in"} | {n for n in names if n.endswith("lid magnet slot + insertion run")}
nid = {n: i for i, n in enumerate(names)}
P, LAB = [], []
rng = np.random.default_rng(1)
for n, m in obst:
    cnt = int(np.clip(m.area * 25, 500, 400000))
    p, _ = trimesh.sample.sample_surface(m, cnt, seed=int(rng.integers(1 << 30)))
    P.append(np.vstack([p, m.vertices]))
    LAB.append(np.full(len(P[-1]), nid[n]))
P, LAB = np.vstack(P), np.concatenate(LAB)

# occupancy grid + 3D prefix sums: "is any obstacle sample inside this box?" in O(1)
ORG = np.array([-1.0, -1.0, -1.0])
NG = np.ceil((np.array([L, W, H]) + 2 - ORG - 1) / RES).astype(int) + 1
idx = np.floor((P - ORG) / RES).astype(int)
ok = ((idx >= 0) & (idx < NG)).all(1)
occ = np.zeros(NG, np.int32)
np.add.at(occ, tuple(idx[ok].T), 1)
occ = (occ > 0).astype(np.int32)
S = np.zeros(NG + 1, np.int32)
S[1:, 1:, 1:] = occ.cumsum(0).cumsum(1).cumsum(2)


def any_in(lo, hi):
    i0 = np.clip(np.floor((np.asarray(lo) - ORG) / RES).astype(int), 0, NG - 1)
    i1 = np.clip(np.floor((np.asarray(hi) - ORG) / RES).astype(int), 0, NG - 1) + 1
    a, b, c = i0
    x, y, z = i1
    return (S[x, y, z] - S[a, y, z] - S[x, b, z] - S[x, y, c] + S[a, b, z] + S[a, y, c] + S[x, b, c] - S[a, b, c]) > 0


# ---- walls -----------------------------------------------------------------------------------------
# local (u along the wall, z up, d into the box from the inner face) -> world
WALLS = {
    "front (y=0)":        dict(len=L, f=lambda u, z, d: np.stack(np.broadcast_arrays(u, WALL + d, z), -1), nax=1, sgn=+1, outer=0.0),
    "back (y=W)":         dict(len=L, f=lambda u, z, d: np.stack(np.broadcast_arrays(u, W - WALL - d, z), -1), nax=1, sgn=-1, outer=W),
    "lead end (x=0)":     dict(len=W, f=lambda u, z, d: np.stack(np.broadcast_arrays(WALL + d, u, z), -1), nax=0, sgn=+1, outer=0.0),
    "charge end (x=L)":   dict(len=W, f=lambda u, z, d: np.stack(np.broadcast_arrays(L - WALL - d, u, z), -1), nax=0, sgn=-1, outer=L),
}


def wbox(wl, u0, u1, z0, z1, d0, d1):
    c = wl["f"](np.array([u0, u1]), np.array([z0, z1]), np.array([d0, d1]))
    return c.min(0), c.max(0)


# openings, assigned to the wall whose outer face they cross; projected to (u, z) rectangles
cuts = dict(g["cut_named"])
for i, v in enumerate(g["VENTS"]):
    cuts["lid vent %d" % (i + 1)] = v
OPEN = {k: [] for k in WALLS}
for n, m in cuts.items():
    lo, hi = m.bounds
    for k, wl in WALLS.items():
        a, o = wl["nax"], wl["outer"]
        if lo[a] <= o + 0.01 and hi[a] >= o - 0.01 and (hi[a] - lo[a]) < 15:
            ua = 1 - a
            OPEN[k].append((n, lo[ua], hi[ua], lo[2], hi[2]))

# outside keep-outs (world boxes) for the plug + fingers
PB_USB_Y, PB_Z, SW_Y, SW_Z = g["PB_USB_Y"], g["PB_Z"], g["SW_Y"], g["SW_Z"]
PZ_Y, PZ_Z = g["PZ_Y"], g["PZ_Z"]
OUTK = [("pod lead + bend (outside)", [-60, LEAD_Y - 6, max(0, LEAD_Z - 6)], [0, LEAD_Y + 6, LEAD_Z + 6]),
        ("piezo sound holes (outside)", [-10, PZ_Y - 6, PZ_Z - 6], [0, PZ_Y + 6, PZ_Z + 6]),
        ("micro-USB plug + cable", [L, PB_USB_Y - 6, PB_Z - 1], [L + 40, PB_USB_Y + 6, PB_Z + 7.5]),
        ("slider finger", [L, SW_Y - 8, max(0, SW_Z - 8)], [L + 15, SW_Y + 8, SW_Z + 8]),
        ("thumb-notch finger", [L / 2 - 12, -15, 24], [L / 2 + 12, 0, 40])]
th = np.linspace(0, 2 * np.pi, 48, endpoint=False)
rr = np.concatenate([np.full(48, 1.0), np.full(48, 0.5), [0.0]])
tt = np.concatenate([th, th, [0.0]])


def plug_pts(wl, u, z):
    """Points on the plug cylinder (and its end cap), world."""
    s = np.linspace(0, ENV["plug_len"], 11)
    cu = u + ENV["plug_r"] * rr[None, :] * np.cos(tt)[None, :] + 0 * s[:, None]
    cz = z + ENV["plug_r"] * rr[None, :] * np.sin(tt)[None, :] + 0 * s[:, None]
    ss = np.broadcast_to(s[:, None], cu.shape)
    a = wl["nax"]
    p = np.zeros(cu.shape + (3,))
    p[..., 1 - a], p[..., 2] = cu, cz
    p[..., a] = wl["outer"] - wl["sgn"] * ss
    return p.reshape(-1, 3)


def box_dist(p, lo, hi):
    return np.linalg.norm(np.maximum(np.maximum(np.asarray(lo) - p, p - np.asarray(hi)), 0), axis=-1)


def rect_dist(u, z, r):
    _, u0, u1, z0, z1 = r
    return np.hypot(max(u0 - u, 0, u - u1), max(z0 - z, 0, z - z1))


def envelope(wl, u, z, rot):
    bw, bh = (ENV["body_w"], ENV["body_h"]) if rot == 0 else (ENV["body_h"], ENV["body_w"])
    d0, d1 = ENV["boss_t"], ENV["boss_t"] + ENV["body_d"] + ENV["wire_d"]
    return bw, bh, d0, d1


def checks(k, wl, u, z, rot, grow):
    """Cheap pass/fail of everything at clearance `grow` (to parts/features); returns failing reason or None."""
    bw, bh, d0, d1 = envelope(wl, u, z, rot)
    Lu = wl["len"]
    # cavity
    if z - bh / 2 < FLOOR + WALL_GAP or z + bh / 2 > CEIL - WALL_GAP:
        return "cavity z"
    if u - bw / 2 < WALL + WALL_GAP or u + bw / 2 > Lu - WALL - WALL_GAP:
        return "cavity side"
    # one half; nut on the flat face; table
    rf = max(ENV["boss_r"], ENV["nut_r"])              # face footprint: boss inside or nut outside, whichever is bigger
    tray = z + rf <= SPLIT
    lid = z - rf >= SPLIT and z + rf <= CEIL
    if not (tray or lid):
        return "split"
    if u - ENV["nut_r"] < RADIUS or u + ENV["nut_r"] > Lu - RADIUS:
        return "nut off flat"
    if z - ENV["plug_r"] < 0:
        return "table"
    # inside envelope vs obstacles (inflated boxes)
    lo, hi = wbox(wl, u - bw / 2 - grow, u + bw / 2 + grow, z - bh / 2 - grow, z + bh / 2 + grow, d0 - grow, d1 + grow)
    if any_in(lo, hi):
        return "body"
    r = ENV["boss_r"] + grow
    # disc: test boxes inscribed in the inflated disc's square, stepping in z (conservative-enough slices)
    for zz in np.arange(-r, r + 1e-9, RES):
        half = np.sqrt(max(r * r - zz * zz, 0))
        lo, hi = wbox(wl, u - half, u + half, z + zz - RES / 2, z + zz + RES / 2, 0.0, ENV["boss_t"] + grow)
        if any_in(lo, hi):
            return "boss"
    for o in OPEN[k]:
        if rect_dist(u, z, o) - rf < CLEAR:
            return "opening " + o[0]
    pp = plug_pts(wl, u, z)
    for n, lo, hi in OUTK:
        if box_dist(pp, lo, hi).min() < CLEAR:
            return "outside " + n
    return None


tree = cKDTree(P)


def exact(k, wl, u, z, rot, access=True):
    """Exact clearances of the inside envelope to every obstacle (nearest 4), plus other numbers."""
    bw, bh, d0, d1 = envelope(wl, u, z, rot)
    lo, hi = wbox(wl, u - bw / 2, u + bw / 2, z - bh / 2, z + bh / 2, d0, d1)
    c = (lo + hi) / 2
    near = tree.query_ball_point(c, np.linalg.norm(hi - lo) / 2 + 12)
    p, lab = P[near], LAB[near]
    db = box_dist(p, lo, hi)
    # boss disc: centre on the inner face, axis = wall normal
    a = wl["nax"]
    ctr = wl["f"](np.array(u), np.array(z), np.array(0.0))
    n = np.zeros(3)
    n[a] = wl["sgn"]
    rel = p - ctr
    ax = rel @ n
    rad = np.linalg.norm(rel - ax[:, None] * n[None, :], axis=1)
    dd = np.hypot(np.maximum(rad - ENV["boss_r"], 0), np.maximum(np.maximum(-ax, ax - ENV["boss_t"]), 0))
    dmin = np.minimum(db, dd)
    per = {}
    for i in np.unique(lab):
        per[names[i]] = dmin[lab == i].min()
    nearest = sorted(per.items(), key=lambda t: t[1])[:4]
    op = sorted([(o[0], rect_dist(u, z, o) - max(ENV["boss_r"], ENV["nut_r"])) for o in OPEN[k]], key=lambda t: t[1])
    pp = plug_pts(wl, u, z)
    ok_ = sorted([(nm, box_dist(pp, l_, h_).min()) for nm, l_, h_ in OUTK], key=lambda t: t[1])
    # wire to the Sparkle: from the lug end (back of the 18 mm body) to the Sparkle PCB top, nearest point,
    # and to its front / back long edges (D27's exact pad is not in the CAD)
    lug = wl["f"](np.array(u), np.array(z), np.array(ENV["boss_t"] + ENV["body_d"]))
    x0, y0, x1, y1 = g["SP_PCB"]
    ztop = g["SP_Z"] + g["SP_T"]
    def man(q):
        return np.abs(lug - q).sum()
    edge_f = np.array([np.clip(lug[0], x0, x1), y0, ztop])
    edge_b = np.array([np.clip(lug[0], x0, x1), y1, ztop])
    # solder / install access: obstacles above the envelope footprint up to the split (fixed ones only; boards lift out)
    if not access:
        above = []
    elif z < SPLIT:
        lo2, hi2 = lo.copy(), hi.copy()
        lo2[2], hi2[2] = hi[2], SPLIT
        sel = (P >= lo2).all(1) & (P <= hi2).all(1)
        above = sorted(set(names[i] for i in LAB[sel]) - LID_SIDE)
    else:
        above = ["(lid)"]
    # nut / wrench room on the outer face: distance from the hole centre to the face's flat edges and openings
    Lu = wl["len"]
    face = min(u - RADIUS, Lu - RADIUS - u, z - 0.0, (SPLIT - z) if z < SPLIT else (H - z))
    face_o = min([face] + [rect_dist(u, z, o) for o in OPEN[k]])
    return dict(all=sorted(per.items(), key=lambda t: t[1]), nearest=nearest, openings=op[:2], outside=ok_[:2], wire_front=man(edge_f), wire_back=man(edge_b),
                wire_line=np.linalg.norm(lug - edge_f), above=above, wrench_r=face_o, clear=min(per.values()) if per else 99)


# ---- real parts (python survey_jack.py parts) ------------------------------------------------------
# Coaxial envelopes for the two Switchcraft jacks in tasks/survey_jack.md. Each inside envelope is a stack of
# cylinders on the hole axis, (radius, d0, d1), d measured into the box from the wall's inner face (d < 0 = inside
# the wall). Face footprints: `pad` = printed pad / pocket radius on the inside face (it must stay in one half and clear
# the other openings), `nut` = nut / washer / spot-face radius on the outside face, `wrench` = (radius, depth) tool zone.
def part_a(pad, wire):
    t = 0.8 if pad else 0.0                  # 3.0 mm pad: inner panel face 0.8 proud of the 2.2 wall
    segs = [(9.0, 0.0, t)] if pad else []
    segs += [(8.35, t, t + 4.0),             # anti-rotation ribs: ~2 mm round the dia-12.7 flange, 4 mm tall
             (6.35, t, t + 1.8),             # flange
             (4.2, t + 1.8, t + 14.5),       # dia-8.4 body
             (6.35, t + 14.5, t + 27.0),     # solder lugs, inside dia 12.7
             (6.35, t + 27.0, t + 27.0 + wire)]
    return dict(segs=segs, pad=9.0 if pad else 6.35 + 2.0, nut=7.35, wrench=(10.0, 8.0), lug=t + 27.0)


def part_b(side, wire):
    # wall thinned to ~1.35 mm in a dia-14 spot: from the outside (inner face stays flush) or from the inside
    # (pocket 0.85 deep, so the panel's inner face sits at d = -0.85)
    d0 = 0.0 if side == "outside" else -0.85
    segs = [(5.0, d0, d0 + 22.6), (5.0, d0 + 22.6, d0 + 22.6 + wire)]   # assumed dia-10 body / lug envelope
    return dict(segs=segs, pad=7.0 if side == "inside" else 5.0, nut=7.0 if side == "outside" else 4.75, wrench=None, lug=d0 + 22.6)


VARIANTS = [("A 35RM3LS, 3.0 pad, wire 4", part_a(True, 4.0)), ("A 35RM3LS, 3.0 pad, wire 2", part_a(True, 2.0)),
            ("A 35RM3LS, plain 2.2, wire 4", part_a(False, 4.0)), ("A 35RM3LS, plain 2.2, wire 2", part_a(False, 2.0)),
            ("B 35PRM3, thinned inside, wire 4", part_b("inside", 4.0)), ("B 35PRM3, thinned inside, wire 2", part_b("inside", 2.0)),
            ("B 35PRM3, thinned outside, wire 4", part_b("outside", 4.0)), ("B 35PRM3, thinned outside, wire 2", part_b("outside", 2.0))]

INV = {"front (y=0)": lambda p: (p[:, 0], p[:, 2], p[:, 1] - WALL),
       "back (y=W)": lambda p: (p[:, 0], p[:, 2], W - WALL - p[:, 1]),
       "lead end (x=0)": lambda p: (p[:, 1], p[:, 2], p[:, 0] - WALL),
       "charge end (x=L)": lambda p: (p[:, 1], p[:, 2], L - WALL - p[:, 0])}


def cyl_pts(wl, u, z, r, length):
    s = np.linspace(0, length, max(3, int(length / 2.5) + 1))
    cu = u + r * rr[None, :] * np.cos(tt)[None, :] + 0 * s[:, None]
    cz = z + r * rr[None, :] * np.sin(tt)[None, :] + 0 * s[:, None]
    a = wl["nax"]
    p = np.zeros(cu.shape + (3,))
    p[..., 1 - a], p[..., 2] = cu, cz
    p[..., a] = wl["outer"] - wl["sgn"] * np.broadcast_to(s[:, None], cu.shape)
    return p.reshape(-1, 3)


def parts_scan(env, keep_mask):
    """Per wall: every (u, z) on a 1 x 0.5 mm grid in the tray. Returns {wall: list of spot dicts}."""
    res = {}
    segs = env["segs"]
    rmax = max(s[0] for s in segs)
    dlo, dhi = min(s[1] for s in segs), max(s[2] for s in segs)
    face = max(env["pad"], env["nut"])
    for k, wl in WALLS.items():
        pu, pz, pd = INV[k](P)
        sel = keep_mask & (pd > dlo - CLEAR - 0.5) & (pd < dhi + CLEAR + 0.5)
        lu, lz, ld, ll = pu[sel], pz[sel], pd[sel], LAB[sel]
        t2 = cKDTree(np.c_[lu, lz])
        spots = []
        for u in np.arange(0, wl["len"] + 1e-9, 1.0):
            for z in np.arange(0, SPLIT + 1e-9, 0.5):
                # frame: one half (pad inside and nut / spot-face outside below the split), cavity, flat face, table
                if z + face > SPLIT or z - 7.0 < 0:
                    continue
                if z - rmax < FLOOR + WALL_GAP or u - rmax < WALL + WALL_GAP or u + rmax > wl["len"] - WALL - WALL_GAP:
                    continue
                if u - env["nut"] < RADIUS or u + env["nut"] > wl["len"] - RADIUS:
                    continue
                opn = min([rect_dist(u, z, o) - face for o in OPEN[k]] + [99.0])
                pp = plug_pts(wl, u, z)
                outk = {n: box_dist(pp, lo_, hi_).min() for n, lo_, hi_ in OUTK}
                if env["wrench"]:
                    wp = cyl_pts(wl, u, z, *env["wrench"])
                    for n, lo_, hi_ in OUTK:
                        outk[n] = min(outk[n], box_dist(wp, lo_, hi_).min())
                idx = t2.query_ball_point([u, z], rmax + 6.0)
                per = {}
                if idx:
                    idx = np.asarray(idx)
                    rho = np.hypot(lu[idx] - u, lz[idx] - z)
                    dd = np.full(len(idx), np.inf)
                    for (r, a0, a1) in segs:
                        dd = np.minimum(dd, np.hypot(np.maximum(rho - r, 0), np.maximum(np.maximum(a0 - ld[idx], ld[idx] - a1), 0)))
                    for i in np.unique(ll[idx]):
                        per[names[i]] = float(dd[ll[idx] == i].min())
                clear = min(per.values()) if per else 99.0
                spots.append(dict(u=u, z=z, clear=clear, per=per, opn=opn, out=min(outk.values()), outk=outk,
                                  ok=clear >= CLEAR and opn >= CLEAR and min(outk.values()) >= CLEAR))
        res[k] = spots
    return res


def lug_wire(k, u, z, lug):
    wl = WALLS[k]
    p = wl["f"](np.array(u), np.array(z), np.array(lug))
    x0, y0, x1, y1 = g["SP_PCB"]
    zt = g["SP_Z"] + g["SP_T"]
    ef = np.array([np.clip(p[0], x0, x1), y0, zt])
    eb = np.array([np.clip(p[0], x0, x1), y1, zt])
    return np.abs(p - ef).sum(), np.abs(p - eb).sum()


def margin(s):
    return min(s["clear"], s["opn"], s["out"])


def run_parts():
    out("# Real-part jack survey (box_sketch.py draft 5, `python survey_jack.py parts`)")
    out()
    out("Part A Switchcraft 35RM3LS: hole dia 10.1; inside ribs zone dia 16.7 x 4, flange dia 12.7 x 1.8, body dia 8.4, lugs dia 12.7 to 27 behind the "
        "panel, + wire room; pad dia 18 x 0.8 (wall 3.0) or plain 2.2; outside nut ~14.7 across corners, socket zone dia 20 x 8, plug dia 14 x 25.")
    out("Part B Switchcraft 35PRM3: hole dia 6.2, wall thinned to ~1.35 in a dia-14 spot from inside (pocket) or outside (spot-face); dia-10 body/lugs "
        "22.6 behind the panel + wire room; knurled nut dia 9.5 outside; plug dia 14 x 25.")
    out("Rules as before: %.1f mm to parts / features / slots + runs / lid lip / assumed pod-lead path / other openings / outside keep-outs, %.1f to the "
        "cavity, pad or nut fully below the split, plug above the table. Grid 1 mm along the wall x 0.5 mm in z; distances exact to the samples." % (CLEAR, WALL_GAP))
    out()
    out("Lid: the lid cavity is 11.8 mm tall; A needs 12.7 + 2 x 1.5 and B needs 10 + 2 x 1.5, and the lip / bridge ring lines the wall at z 30..33.6. No lid spot.")
    out()
    runs = np.array(["insertion run" in names[i] for i in LAB])
    MODES = [("runs counted", np.ones(len(P), bool)), ("magnets first (runs ignored)", ~runs)]
    ALL = {}
    for vn, env in VARIANTS:
        for mn, mask in MODES:
            ALL[(vn, mn)] = (env, parts_scan(env, mask))
    out("## Fit per variant and wall")
    out()
    out("| variant | slot runs | wall | fitting spots | u range | z range | best (u, z) | margin at best | nearest at best / nearest miss |")
    out("|---|---|---|---|---|---|---|---|---|")
    for (vn, mn), (env, res) in ALL.items():
        for k, spots in res.items():
            okk = [s for s in spots if s["ok"]]
            if not okk:
                if spots:
                    b = max(spots, key=margin)
                    items = sorted(list(b["per"].items()) + [("opening", b["opn"]), ("outside " + min(b["outk"], key=b["outk"].get), b["out"])], key=lambda t: t[1])[:3]
                    out("| %s | %s | %s | 0 | - | - | miss (%.0f, %.1f) | %.2f | %s |" % (vn, mn, k, b["u"], b["z"], margin(b), ", ".join("%s %.2f" % t for t in items)))
                else:
                    out("| %s | %s | %s | 0 | - | - | - | - | no frame-valid spot |" % (vn, mn, k))
                continue
            um = np.mean([q["u"] for q in okk])
            b = max(okk, key=lambda s: (round(margin(s), 2), -abs(s["u"] - um)))
            out("| %s | %s | %s | %d | %.0f..%.0f | %.1f..%.1f | (%.0f, %.1f) | %.2f | %s |" % (
                vn, mn, k, len(okk), min(s["u"] for s in okk), max(s["u"] for s in okk), min(s["z"] for s in okk), max(s["z"] for s in okk),
                b["u"], b["z"], margin(b), ", ".join("%s %.2f" % t for t in sorted(b["per"].items(), key=lambda t: t[1])[:3])))
    out()
    out("## Detail of the fitting spots")
    out()
    for (vn, mn), (env, res) in ALL.items():
        for k, spots in res.items():
            okk = [s for s in spots if s["ok"]]
            if not okk:
                continue
            out("### %s, %s, %s" % (vn, k, mn))
            for z in sorted(set(s["z"] for s in okk)):
                row = [s for s in okk if s["z"] == z]
                out("- z %.1f: %s" % (z, "; ".join("u %.0f %.2f" % (s["u"], margin(s)) for s in row)))
            um = np.mean([q["u"] for q in okk])
            b = max(okk, key=lambda s: (round(margin(s), 2), -abs(s["u"] - um)))
            wf, wb = lug_wire(k, b["u"], b["z"], env["lug"])
            out("- best (u %.0f, z %.1f): nearest %s; openings %.2f; outside %s; wire Manhattan to Sparkle front/back edge %.0f/%.0f" % (
                b["u"], b["z"], ", ".join("%s %.2f" % t for t in sorted(b["per"].items(), key=lambda t: t[1])[:4]), b["opn"],
                ", ".join("%s %.1f" % t for t in sorted(b["outk"].items(), key=lambda t: t[1])[:2]), wf, wb))
            out()
    # one-thing moves: frame-valid spots blocked by exactly one obstacle name, deficit <= 3 mm (Part A only)
    out("## Part A: spots blocked by exactly ONE thing, deficit <= 3 mm")
    out()
    out("Deficit = 1.5 - clearance: how far that one thing must move away from the jack (or be trimmed). Openings and outside keep-outs already pass there.")
    out()
    for vn in [v for v, _ in VARIANTS if v.startswith("A")]:
        for mn, _ in MODES:
            env, res = ALL[(vn, mn)]
            found = {}
            for k, spots in res.items():
                for s in spots:
                    if s["ok"] or s["opn"] < CLEAR or s["out"] < CLEAR:
                        continue
                    bl = [(n, d) for n, d in s["per"].items() if d < CLEAR]
                    if len(bl) == 1 and CLEAR - bl[0][1] <= 3.0:
                        key = (k, bl[0][0])
                        rest = min([d for n, d in s["per"].items() if n != bl[0][0]] + [99.0])
                        f = found.get(key)
                        if f is None or (CLEAR - bl[0][1], -rest) < (CLEAR - f["clear"], -f["rest"]):
                            found[key] = dict(u=s["u"], z=s["z"], clear=bl[0][1], rest=rest, n=(f["n"] if f else 0))
                        found[key]["n"] += 1
            out("### %s, %s" % (vn, mn))
            if not found:
                out("- none")
            for (k, n), f in sorted(found.items(), key=lambda t: CLEAR - t[1]["clear"]):
                wf, wb = lug_wire(k, f["u"], f["z"], env["lug"])
                out("- %s: move **%s** by %.2f mm -> fits at (u %.0f, z %.1f), next nearest %.2f; %d spots blocked by it alone; wire %.0f/%.0f" % (
                    k, n, CLEAR - f["clear"], f["u"], f["z"], f["rest"], f["n"], wf, wb))
            out()
    # what limited the earlier no-boss charge-end spot (y 28, z 22.5) past 17 mm deep, magnets first
    out("## Charge end, earlier no-boss 14 x 12 box envelope at (y 28, z 22.5), magnets first: what stops it past 17 mm")
    out()
    k = "charge end (x=L)"
    wl = WALLS[k]
    keep = ~runs
    for dep in (17.0, 18.0, 20.0, 22.0, 27.0):
        lo, hi = wbox(wl, 28 - 7, 28 + 7, 22.5 - 6, 22.5 + 6, 0.0, dep)
        sel = keep & (P >= lo - 3).all(1) & (P <= hi + 3).all(1)
        d = box_dist(P[sel], lo, hi)
        per = {}
        for i in np.unique(LAB[sel]):
            per[names[i]] = d[LAB[sel] == i].min()
        out("- depth %g (reaches x %.1f): %s" % (dep, L - WALL - dep, ", ".join("%s %.2f" % t for t in sorted(per.items(), key=lambda t: t[1])[:4])))
    out()


if sys.argv[1:] == ["parts"]:
    run_parts()
    out("(survey_jack.py parts ran in %.0f s)" % (time.time() - t0))
    raise SystemExit(0)

# ---- scan ------------------------------------------------------------------------------------------
GROWS = (CLEAR, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0)


def scan(k, rot):
    wl = WALLS[k]
    us = np.arange(0, wl["len"] + 1e-9, STEP)
    zs = np.arange(0, H + 1e-9, STEP)
    best = np.zeros((len(us), len(zs)))          # largest grow that passes (0 = fails at CLEAR)
    why = {}
    for i, u in enumerate(us):
        for j, z in enumerate(zs):
            r = checks(k, wl, u, z, rot, CLEAR)
            if r:
                why[r] = why.get(r, 0) + 1
                continue
            gbest = CLEAR
            for gg in GROWS[1:]:
                if checks(k, wl, u, z, rot, gg) is None:
                    gbest = gg
                else:
                    break
            best[i, j] = gbest
    return us, zs, best, why


def regions(us, zs, best):
    feas = best > 0
    lab, nreg = ndimage.label(feas)
    rs = []
    for r in range(1, nreg + 1):
        m = lab == r
        ii, jj = np.nonzero(m)
        b = np.where(m, best, -1)
        cand = np.argwhere(b == b.max())
        cu, cz = ii.mean(), jj.mean()
        bi, bj = min(cand, key=lambda t: (t[0] - cu) ** 2 + (t[1] - cz) ** 2)
        rs.append((r, us[ii.min()], us[ii.max()], zs[jj.min()], zs[jj.max()], int(m.sum()), us[bi], zs[bj], b.max()))
    return rs


results = {(k, rot): scan(k, rot) for k in WALLS for rot in (0, 90)}

# depth room: at every position that passes the frame rules (cavity height, one half, flat face, table) and whose
# boss, openings and outside keep-outs pass, how deep can a 14 x 12 (or 12 x 14) body go behind the boss before it
# comes within CLEAR of something? (1 mm steps)
def free_depth(k, wl, u, z, rot):
    bw, bh, d0, _ = envelope(wl, u, z, rot)
    for dd in np.arange(1.0, 40.01, 1.0):
        lo, hi = wbox(wl, u - bw / 2 - CLEAR, u + bw / 2 + CLEAR, z - bh / 2 - CLEAR, z + bh / 2 + CLEAR, d0 - CLEAR, d0 + dd + CLEAR)
        if any_in(lo, hi):
            return dd - 1.0
    return 40.0


FULL_D, FULL_W = ENV["body_d"], ENV["wire_d"]
DEPTH = {}
for k, wl in WALLS.items():
    for rot in (0, 90):
        ENV["body_d"], ENV["wire_d"] = 0.01, 0.0            # checks() with a near-zero body = frame + boss + openings + outside
        us = np.arange(0, wl["len"] + 1e-9, STEP)
        zs = np.arange(0, H + 1e-9, STEP)
        dep = np.full((len(us), len(zs)), -1.0)
        why = {}
        for i, u in enumerate(us):
            for j, z in enumerate(zs):
                r = checks(k, wl, u, z, rot, CLEAR)
                if r:
                    why[r] = why.get(r, 0) + 1
                    continue
                dep[i, j] = free_depth(k, wl, u, z, rot)
        DEPTH[(k, rot)] = (us, zs, dep, why)
ENV["body_d"], ENV["wire_d"] = FULL_D, FULL_W

# ---- report ----------------------------------------------------------------------------------------
out("# Jack survey output (box_sketch.py draft 5, enclosure/cad/survey_jack.py)")
out()
out("Envelope: hole r %.2f, nut/washer r %.1f outside, boss r %.1f x %.1f proud inside, body %g x %g x %g + %g wire, "
    "plug r %.1f x %g. Clearance %.1f to parts / features / openings / outside keep-outs, %.1f to cavity walls. Scan step %.1f mm, grid %.2f mm."
    % (ENV["hole_r"], ENV["nut_r"], ENV["boss_r"], ENV["boss_t"], ENV["body_w"], ENV["body_h"], ENV["body_d"], ENV["wire_d"],
       ENV["plug_r"], ENV["plug_len"], CLEAR, WALL_GAP, STEP, RES))
out()
out("Lid, by arithmetic: lid cavity z %.1f..%.1f is %.1f mm tall; a 12 mm body needs 12 + 2 x %.1f, and the dia-16 boss needs 16 "
    "between the split and the ceiling. The lid's lip / bridge ring also lines the wall from z %.1f to %.1f."
    % (SPLIT, CEIL, CEIL - SPLIT, WALL_GAP, SPLIT - g["LIP_H"], SPLIT + g["BRIDGE_H"]))
out()
out("Openings per wall (u along the wall, z):")
for k in WALLS:
    out("- %s: %s" % (k, "; ".join("%s u %.1f..%.1f z %.1f..%.1f" % o for o in OPEN[k]) or "none"))
out()
rows = []
for (k, rot), (us, zs, best, why) in results.items():
    wl = WALLS[k]
    feas = best > 0
    out("## %s, body %s" % (k, "14 wide x 12 tall" if rot == 0 else "12 wide x 14 tall (turned 90)"))
    out()
    out("First failing check over the scan (count of positions): " + ", ".join("%s %d" % t for t in sorted(why.items(), key=lambda t: -t[1])))
    out()
    if not feas.any():
        out("**No position fits.**")
        out()
        continue
    out("| region | u range | z range | positions | best (u, z) | grid margin at best |")
    out("|---|---|---|---|---|---|")
    for (r, u0, u1, z0, z1, n, u, z, m) in regions(us, zs, best):
        out("| %d | %.1f..%.1f | %.1f..%.1f | %d | (%.1f, %.1f) | >= %.1f |" % (r, u0, u1, z0, z1, n, u, z, m))
        rows.append((k, rot, r, u0, u1, z0, z1, n, u, z))
    out()

out("## Exact numbers at each region's best spot")
out()
for (k, rot, r, u0, u1, z0, z1, n, u, z) in rows:
    e = exact(k, WALLS[k], u, z, rot)
    out("### %s, rot %d, region %d: centre (u %.1f, z %.1f); world %s" % (
        k, rot, r, u, z, np.round(WALLS[k]["f"](np.array(u), np.array(z), np.array(0.0)), 1).tolist()))
    out("- inside clearance %.2f; nearest: %s" % (e["clear"], ", ".join("%s %.2f" % t for t in e["nearest"])))
    out("- boss to nearest openings on this wall: %s" % (", ".join("%s %.2f" % t for t in e["openings"]) or "none on this wall"))
    out("- plug to outside keep-outs: %s" % ", ".join("%s %.2f" % t for t in e["outside"]))
    out("- wire, lug end to Sparkle PCB top (Manhattan): front edge %.0f, back edge %.0f (straight line to nearest edge point %.0f)" % (
        e["wire_front"], e["wire_back"], e["wire_line"]))
    out("- fixed things above the envelope up to the split (solder / install access): %s" % (", ".join(e["above"]) or "none (open sky)"))
    out("- free radius round the hole on the outer face (to the face's flat edge, the split or the table, and openings): %.1f" % e["wrench_r"])
    out()
# a few extra sample spots across each region (so the ranked table can quote clearances along the range)
out("## Clearance along each region (exact, every 4 mm in u at the region's best z)")
out()
for (k, rot, r, u0, u1, z0, z1, n, u, z) in rows:
    us, zs, best, _ = results[(k, rot)]
    j = int(round(z / STEP))
    line = []
    for uu in np.arange(u0, u1 + 1e-9, 4.0):
        i = int(round(uu / STEP))
        if best[i, j] > 0:
            line.append("u %.0f: %.2f" % (uu, exact(k, WALLS[k], uu, z, rot)["clear"]))
    out("- %s rot %d region %d (z %.1f): %s" % (k, rot, r, z, "; ".join(line)))
out()
out("## Depth room per wall (body section only; boss, openings, outside keep-outs, one half, table all pass)")
out()
out("Max depth behind the boss (body + wire room) before the body comes within %.1f of anything; full envelope needs %g." % (CLEAR, FULL_D + FULL_W))
out()
out("| wall | body | positions passing frame + boss | max depth | at (u, z) | positions with depth >= 10 / 14 / 18 / 22 | boss-stage failures |")
out("|---|---|---|---|---|---|---|")
for (k, rot), (us, zs, dep, why) in DEPTH.items():
    okp = dep >= 0
    if okp.any():
        i, j = np.unravel_index(np.argmax(dep), dep.shape)
        cnt = " / ".join(str(int((dep >= t).sum())) for t in (10, 14, 18, 22))
        out("| %s | %s | %d | %.0f | (%.1f, %.1f) | %s | %s |" % (k, "14w x 12h" if rot == 0 else "12w x 14h", okp.sum(), dep[i, j], us[i], zs[j], cnt,
            ", ".join("%s %d" % t for t in sorted(why.items(), key=lambda t: -t[1])[:4])))
    else:
        out("| %s | %s | 0 | - | - | - | %s |" % (k, "14w x 12h" if rot == 0 else "12w x 14h", ", ".join("%s %d" % t for t in sorted(why.items(), key=lambda t: -t[1])[:5])))
out()
out("## What blocks the full envelope at each wall's deepest spot (exact; 0.00 = overlap)")
out()
for (k, rot), (us, zs, dep, why) in DEPTH.items():
    if (dep >= 0).any():
        i, j = np.unravel_index(np.argmax(dep), dep.shape)
        e = exact(k, WALLS[k], us[i], zs[j], rot)
        out("- %s rot %d at (u %.1f, z %.1f), depth room %.0f: %s; wire Manhattan to Sparkle front/back edge %.0f/%.0f" % (
            k, rot, us[i], zs[j], dep[i, j], ", ".join("%s %.2f" % q for q in e["nearest"]), e["wire_front"], e["wire_back"]))
out()
# blockers: at every frame-valid position (cavity height, one half, nut on the flat face, table) on a 2 mm grid, which
# obstacles / openings / outside keep-outs come within CLEAR of the full envelope (exact), and the least-blocked spot
out("## Blockers per wall at frame-valid positions (full envelope, 14w x 12h, exact, 2 mm grid)")
out()
out("Share of frame-valid positions each thing blocks (within %.1f mm), and the least-blocked spot." % CLEAR)
out()
for k, wl in WALLS.items():
    hits, tot, least = {}, 0, None
    for u in np.arange(0, wl["len"] + 1e-9, 2.0):
        for z in np.arange(0, SPLIT + 1e-9, 2.0):
            r = checks(k, wl, u, z, 0, CLEAR)
            if r and (r.startswith("cavity") or r in ("split", "nut off flat", "table")):
                continue
            tot += 1
            e = exact(k, wl, u, z, 0, access=False)
            bl = [nm for nm, d in e["all"] if d < CLEAR]
            bl += ["opening " + nm for nm, d in e["openings"] if d < CLEAR]
            bl += ["outside " + nm for nm, d in e["outside"] if d < CLEAR]
            for nm in bl:
                hits[nm] = hits.get(nm, 0) + 1
            if least is None or (len(bl), -e["clear"]) < (len(least[2]), -least[3]):
                least = (u, z, bl, e["clear"], e["nearest"])
    out("- **%s** (%d positions): %s" % (k, tot, ", ".join("%s %d%%" % (nm, round(100.0 * n / tot)) for nm, n in sorted(hits.items(), key=lambda t: -t[1])) or "none"))
    if least:
        out("  - least blocked: (u %.0f, z %.0f) by %s; nearest: %s" % (least[0], least[1], ", ".join(least[2]) or "nothing", ", ".join("%s %.2f" % q for q in least[4])))
out()
# variants: a smaller boss or none (the jack's own panel-thickness range decides), and shorter bodies, on the walls
# where the full envelope finds nothing
out("## Variants on the walls with no full-envelope spot (smaller / no boss, shorter body)")
out()
out("Boss r 6.5 = dia 13 boss; 'no boss' = plain 2.2 mm wall, the nut's dia 11 is the face footprint. Depth = body + wire room.")
out()
out("| variant | wall | body | regions (u range, z range, positions, best u/z, grid margin) |")
out("|---|---|---|---|")
SAVE = dict(ENV)
VARS = [("boss dia 13, depth 22", 6.5, 0.8, 22.0), ("boss dia 13, depth 14", 6.5, 0.8, 14.0),
        ("no boss, depth 14", 0.0, 0.0, 14.0), ("no boss, depth 10", 0.0, 0.0, 10.0)]
VAR_ROWS = []
for vn, br, bt, dep in VARS:
    ENV.update(boss_r=br, boss_t=bt, body_d=dep, wire_d=0.0)
    for k in ("front (y=0)", "lead end (x=0)", "charge end (x=L)"):
        for rot in (0, 90):
            us, zs, best, why = scan(k, rot)
            rs = regions(us, zs, best)
            out("| %s | %s | %s | %s |" % (vn, k, "14w x 12h" if rot == 0 else "12w x 14h",
                "; ".join("u %.1f..%.1f z %.1f..%.1f n %d best (%.1f, %.1f) >= %.1f" % t[1:] for t in rs) or "none (first fails: %s)" % ", ".join(
                    "%s %d" % t for t in sorted(why.items(), key=lambda t: -t[1])[:3] if not t[0].startswith("cavity") and t[0] != "split")))
            for t in rs:
                VAR_ROWS.append((vn, k, rot, t, exact(k, WALLS[k], t[6], t[7], rot)))
ENV.clear()
ENV.update(SAVE)
out()
for vn, k, rot, t, e in VAR_ROWS:
    out("- %s, %s rot %d at (u %.1f, z %.1f): clearance %.2f (%s); openings %s; outside %s; wire Manhattan front/back %.0f/%.0f; above: %s; face radius %.1f" % (
        vn, k, rot, t[6], t[7], e["clear"], ", ".join("%s %.2f" % q for q in e["nearest"][:3]), ", ".join("%s %.2f" % q for q in e["openings"]) or "-",
        ", ".join("%s %.2f" % q for q in e["outside"]), e["wire_front"], e["wire_back"], ", ".join(e["above"]) or "open sky", e["wrench_r"]))
out()
# charge-end near miss: the insertion runs only matter while the magnets go in. If the magnets are fitted before the
# jack (the README already says magnets first), drop the runs and see how deep a body fits at the charge end.
out("## Charge end with the magnet insertion runs ignored (magnets fitted before the jack), exact, 1 mm / 0.5 mm grid")
out()
keep = np.array(["insertion run" not in names[i] for i in LAB])
P_all, LAB_all, tree_all = P, LAB, tree
P, LAB = P_all[keep], LAB_all[keep]
tree = cKDTree(P)
k = "charge end (x=L)"
for br, bt in ((8.0, 0.8), (6.5, 0.8), (0.0, 0.0)):
    for rot in (0, 90):
        best = None
        bh = ENV["body_h"] if rot == 0 else ENV["body_w"]
        for u in np.arange(20.0, 34.01, 1.0):
            for z in np.arange(18.0, 26.01, 0.5):
                ENV.update(boss_r=br, boss_t=bt, wire_d=0.0, body_d=0.01)
                if z + max(br, ENV["nut_r"]) > SPLIT or z - ENV["plug_r"] < 0 or z - bh / 2 < FLOOR + WALL_GAP:
                    continue
                e = exact(k, WALLS[k], u, z, rot, access=False)
                if e["clear"] < CLEAR or (e["openings"] and e["openings"][0][1] < CLEAR) or e["outside"][0][1] < CLEAR:
                    continue
                dep = 0
                for d in range(1, 31):
                    ENV.update(body_d=float(d))
                    if exact(k, WALLS[k], u, z, rot, access=False)["clear"] < CLEAR:
                        break
                    dep = d
                if best is None or dep > best[0]:
                    ENV.update(body_d=float(dep))
                    best = (dep, u, z, exact(k, WALLS[k], u, z, rot))
        if best:
            e = best[3]
            out("- boss r %.1f, %s: max depth %d mm (body + wire) at (u %.0f, z %.1f); nearest %s; outside %s; opening %s; wire Manhattan %.0f/%.0f; above: %s" % (
                br, "14w x 12h" if rot == 0 else "12w x 14h", best[0], best[1], best[2], ", ".join("%s %.2f" % q for q in e["nearest"][:3]),
                ", ".join("%s %.2f" % q for q in e["outside"]), ", ".join("%s %.2f" % q for q in e["openings"][:1]), e["wire_front"], e["wire_back"], ", ".join(e["above"]) or "open sky"))
        else:
            out("- boss r %.1f, %s: nothing fits" % (br, "14w x 12h" if rot == 0 else "12w x 14h"))
ENV.clear()
ENV.update(SAVE)
P, LAB, tree = P_all, LAB_all, tree_all
out()
out("(survey_jack.py ran in %.0f s)" % (time.time() - t0))
