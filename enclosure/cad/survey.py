"""Survey of box_sketch.py's geometry: facts a designer needs before editing the box (no design changes).
Written against draft 4 (commit ece1f21); draft 5 renamed some globals, so update it before reusing.

Run from this folder:  python survey.py  (about 1-2 min; prints Markdown tables)
It runs box_sketch.py in a scratch folder (so the repo's STL/GLB/fit_report are not rewritten), takes its
globals (parts, tray features, shell, lip, SPLIT, MAGS, ...) and measures:
  1. PCB thickness of each board (vertical rays on bare PCB next to each hole)
  2. every mounting hole in world coords + free radius to the nearest part above / below the board (0..3 mm)
  3. snap-hook spots along the Sparkle / PowerBoost edges (exact triangle-box tests)
  4. lid boards: PCB faces and room above the split; what lies under each lid-board hole
  5. piezo (11.9 x 6.53) spots against each tray wall, with and without a 3 mm saddle, holder shift 0..+3 mm
  6. magnet-slot channel directions per corner column (15 deg steps), column / cone heights
  7. extras (parts overhanging board edges, etc.)
Board meshes are used at full resolution (holes vanish when decimated).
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
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = ("box_sketch.py", "sparkle.stl", "powerboost.stl", "encoder.3mf", "oled938.stl")
t_start = time.time()


def run_sketch():
    tmp = tempfile.mkdtemp(prefix="survey_")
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
WALL, FLOOR, SPLIT = g["WALL"], g["FLOOR"], g["SPLIT"]
parts = g["parts"]
MAGS = g["MAGS"]
MAG_COL_R = g["MAG_COL_R"]
U, D = trimesh.boolean.union, trimesh.boolean.difference


def out(s=""):
    print(s)
    sys.stdout.flush()


def f2(v):
    return "%.2f" % v


def table(head, rows):
    out("| " + " | ".join(head) + " |")
    out("|" + "|".join("---" for _ in head) + "|")
    for r in rows:
        out("| " + " | ".join(str(c) for c in r) + " |")
    out()


# ---- named obstacles ------------------------------------------------------------------------
CORNER = ["front-left", "front-right", "back-left", "back-right"]      # MAGS order (front = y 0, holder side)
tf = g["tray_feats"]
tray_named = {}
k = 0
for i in range(4):
    tray_named["column %s" % CORNER[i]] = tf[k]
    tray_named["cone %s" % CORNER[i]] = tf[k + 1]
    k += 2
for j in range(len(g["SP_PEGS"])):
    tray_named["Sparkle post %d" % (j + 1)] = tf[k]; k += 1
for j in range(len(g["PB_PEGS"])):
    tray_named["PowerBoost post %d" % (j + 1)] = tf[k]; k += 1
for nm in ("holder rail (behind)", "holder end stop (left)", "holder end stop (right)",
           "switch block", "switch cheek 1", "switch cheek 2", "zip-tie anchor"):
    tray_named[nm] = tf[k]; k += 1
assert k == len(tf), "tray_feats layout changed in box_sketch.py (%d vs %d)" % (k, len(tf))
lf = g["lid_feats"]
lid_named = {}
k = 0
for i in range(4):
    lid_named["lid column %s" % CORNER[i]] = U([lf[k], lf[k + 1]]); k += 2
for j in range(4):
    lid_named["encoder post %d" % (j + 1)] = lf[k]; k += 1
for j in range(4):
    lid_named["OLED post %d" % (j + 1)] = lf[k]; k += 1
assert k == len(lf), "lid_feats layout changed in box_sketch.py"
lid_named["lid lip + bridge ring"] = g["lip"]
walls = D([g["outer"], g["inner"]])                    # walls + floor + lid top, before the cuts
CUT_NAMES = ["shaft hole", "OLED window", "thumb notch", "micro-USB cut", "slider slot", "pod-lead hole"]
cuts_named = dict(zip(CUT_NAMES, g["cuts"]))

# ---- boards ---------------------------------------------------------------------------------
ENC_M = T([g["ENC_X"], g["ENC_Y"] + 25.4, g["ENC_Z"]]) @ R(np.pi, [1, 0, 0])
BOARDS = {
    "Sparkle": dict(file="sparkle.stl", M=g["SP_M"], part="Sparkle Motion Mini",
                    holes=[(2.54, 2.54, 2.5), (2.54, 17.15, 2.5), (27.94, 2.67, 2.5), (27.94, 17.08, 2.5)]),
    "PowerBoost": dict(file="powerboost.stl", M=g["PB_M"], part="PowerBoost 1000C",
                       holes=[(2.53, 2.57, 2.5), (2.53, 20.35, 2.5), (33.9, 5.13, 2.3), (33.9, 18.27, 2.3)]),
    "Encoder": dict(file="encoder.3mf", M=ENC_M, part="Rotary encoder",
                    holes=[(a, b, 2.5) for a in (2.54, 22.86) for b in (2.54, 22.86)]),
    "OLED": dict(file="oled938.stl", M=g["OLED_M"], part="OLED 1.3in",
                 holes=[(a, b, 2.5) for a in (2.54, 33.02) for b in (2.54, 30.48)]),
}


def apply(M, pts):
    pts = np.atleast_2d(np.asarray(pts, float))
    return (np.c_[pts, np.ones(len(pts))] @ M.T)[:, :3]


def zhits(mesh, x, y):
    loc, _, _ = mesh.ray.intersects_location([[x, y, 100.0]], [[0, 0, -1.0]])
    return sorted(set(np.round(loc[:, 2], 3).tolist())) if len(loc) else []


for nm, b in BOARDS.items():
    raw = trimesh.load(os.path.join(HERE, b["file"]), force="mesh")       # full resolution, frame coords
    b["raw"] = raw
    th = []
    for (hx, hy, _) in b["holes"]:                    # bare PCB 2 mm from the hole centre: exactly 2 hits
        for a in np.radians([0, 90, 180, 270]):
            z = zhits(raw, hx + 2.0 * np.cos(a), hy + 2.0 * np.sin(a))
            if len(z) == 2:
                th.append(z)
    th = np.array(th)
    b["zb"], b["zt"] = np.median(th[:, 0]), np.median(th[:, 1])        # frame faces of the PCB
    b["t_spread"] = np.ptp(th[:, 1] - th[:, 0])
    b["t_n"] = len(th)
    # PCB outline (frame): rays on rows/columns, PCB present where both PCB faces are hit
    lo, hi = raw.bounds[0], raw.bounds[1]

    def pcb_at(xs, ys):
        o = np.c_[xs, ys, np.full(len(xs), 100.0)]
        loc, idx, _ = raw.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(xs), 1)))
        bot = np.zeros(len(xs), bool); top = np.zeros(len(xs), bool)
        bot[idx[np.abs(loc[:, 2] - b["zb"]) < 0.005]] = True
        top[idx[np.abs(loc[:, 2] - b["zt"]) < 0.005]] = True
        return bot & top
    ext = []
    for yy in np.linspace(lo[1] + 4, hi[1] - 4, 5):
        xs = np.arange(lo[0] - 0.5, hi[0] + 0.5, 0.02)
        p = pcb_at(xs, np.full(len(xs), yy))
        ext.append(("x", xs[p].min(), xs[p].max()))
    for xx in np.linspace(lo[0] + 4, hi[0] - 4, 5):
        ys = np.arange(lo[1] - 0.5, hi[1] + 0.5, 0.02)
        p = pcb_at(np.full(len(ys), xx), ys)
        ext.append(("y", ys[p].min(), ys[p].max()))
    xe = [(e[1], e[2]) for e in ext if e[0] == "x"]
    ye = [(e[1], e[2]) for e in ext if e[0] == "y"]
    b["frame_rect"] = (min(e[0] for e in xe), min(e[0] for e in ye), max(e[1] for e in xe), max(e[1] for e in ye))
    b["frame_rect_inner"] = (max(e[0] for e in xe), max(e[0] for e in ye), min(e[1] for e in xe), min(e[1] for e in ye))
    fx0, fy0, fx1, fy1 = b["frame_rect"]
    cw = apply(b["M"], [[fx0, fy0, 0], [fx1, fy1, 0], [fx0, fy1, 0], [fx1, fy0, 0]])
    b["rect"] = (cw[:, 0].min(), cw[:, 1].min(), cw[:, 0].max(), cw[:, 1].max())
    zw = apply(b["M"], [[0, 0, b["zb"]], [0, 0, b["zt"]]])[:, 2]
    b["z_lo"], b["z_hi"] = zw.min(), zw.max()                         # world lower / upper PCB face
    b["holes_w"] = [(tuple(apply(b["M"], [[hx, hy, 0]])[0, :2]), d, (hx, hy)) for hx, hy, d in b["holes"]]
    b["world"] = parts[b["part"]]

out("# Box survey (box_sketch.py draft as committed; generated by enclosure/cad/survey.py)")
out()
out("World axes: x 0..%.0f (left end = pod-lead wall, right end = switch / micro-USB wall), "
    "y 0..%.0f (front = holder side), z 0..%.0f; floor top z=%.1f, split z=%.1f, lid inner face z=%.1f." % (
        L, W, H, FLOOR, SPLIT, H - FLOOR))
out()

# ---- 1. PCB thickness ----------------------------------------------------------------------
out("## 1. PCB thickness and faces")
out()
rows = []
for nm, b in BOARDS.items():
    rows.append([nm, f2(b["zt"] - b["zb"]), "%d rays, spread %.3f" % (b["t_n"], b["t_spread"]),
                 "%.2f..%.2f" % (b["zb"], b["zt"]), f2(b["z_lo"]), f2(b["z_hi"]),
                 "x %.2f..%.2f, y %.2f..%.2f" % (b["frame_rect"][0], b["frame_rect"][2], b["frame_rect"][1], b["frame_rect"][3]),
                 "x %.2f..%.2f, y %.2f..%.2f" % (b["rect"][0], b["rect"][2], b["rect"][1], b["rect"][3])])
table(["board", "PCB t (mm)", "measured", "frame z faces", "world lower face z", "world upper face z",
       "PCB outline (frame)", "PCB outline (world)"], rows)
out("box_sketch.py uses PCB_T = %.2f for every peg." % g["PCB_T"])
out()

# ---- 2. holes + free radius ------------------------------------------------------------------
out("## 2. Mounting holes: world position and free radius")
out()
out("Free radius = horizontal distance from the hole centre to the nearest part (any part in `parts`, incl. the "
    "board's own components, excl. its PCB slab) within 0.05..3 mm above the upper PCB face (`up`) or below "
    "the lower face (`down`). Copper/silk thinner than 0.05 mm is ignored. `edge` = distance to the nearest PCB edge.")
out()


def band_tris(mesh, z0, z1, cx, cy, reach=15.0):
    """Triangles of mesh clipped to z0..z1, near (cx, cy)."""
    tr = mesh.triangles
    mn, mx = tr.min(1), tr.max(1)
    keep = (mx[:, 2] >= z0) & (mn[:, 2] <= z1) & (mx[:, 0] >= cx - reach) & (mn[:, 0] <= cx + reach) \
        & (mx[:, 1] >= cy - reach) & (mn[:, 1] <= cy + reach)
    if not keep.any():
        return np.zeros((0, 3, 3))
    v, f = tr[keep].reshape(-1, 3), np.arange(keep.sum() * 3).reshape(-1, 3)
    for n, o in (([0, 0, 1], [0, 0, z0]), ([0, 0, -1], [0, 0, z1])):
        v, f = trimesh.intersections.slice_faces_plane(v, f, np.array(n, float), np.array(o, float))[:2]
        if not len(f):
            return np.zeros((0, 3, 3))
    return v[f]


def free_radius(cx, cy, z0, z1, reach=15.0):
    best = (np.inf, "-")
    for pn, pm in parts.items():
        tr = band_tris(pm, z0, z1, cx, cy, reach)
        if not len(tr):
            continue
        tr = tr.copy(); tr[:, :, 2] = 0
        cp = trimesh.triangles.closest_point(tr, np.tile([cx, cy, 0.0], (len(tr), 1)))
        d = np.hypot(cp[:, 0] - cx, cp[:, 1] - cy).min()
        if d < best[0]:
            best = (d, pn)
    return best


hole_rows = []
for nm, b in BOARDS.items():
    x0, y0, x1, y1 = b["rect"]
    for (wx, wy), dia, (fx, fy) in b["holes_w"]:
        up = free_radius(wx, wy, b["z_hi"] + 0.05, b["z_hi"] + 3.0)
        dn = free_radius(wx, wy, b["z_lo"] - 3.0, b["z_lo"] - 0.05)
        edge = min(wx - x0, x1 - wx, wy - y0, y1 - wy)
        b.setdefault("hole_free", []).append((up, dn))
        hole_rows.append([nm, "(%.2f, %.2f)" % (fx, fy), "(%.2f, %.2f)" % (wx, wy), dia, f2(edge),
                          "%.2f (%s)" % up if np.isfinite(up[0]) else ">15", "%.2f (%s)" % dn if np.isfinite(dn[0]) else ">15"])
table(["board", "hole (frame)", "hole (world x, y)", "dia", "edge", "free r up (nearest)", "free r down (nearest)"], hole_rows)
out("(_t %.0f s_)" % (time.time() - t_start))
out()
# ---- exact triangle / box overlap ------------------------------------------------------------
def tri_box_hits(tris, lo, hi):
    """Boolean mask: triangles that overlap the axis-aligned box lo..hi (separating-axis test)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c, h = (lo + hi) / 2, (hi - lo) / 2
    v = tris - c
    mask = ((v.min(1) <= h) & (v.max(1) >= -h)).all(1)
    idx = np.nonzero(mask)[0]
    if not len(idx):
        return mask
    v = v[idx]
    e = [v[:, 1] - v[:, 0], v[:, 2] - v[:, 1], v[:, 0] - v[:, 2]]
    ok = np.ones(len(v), bool)
    for ei in e:
        for a in np.eye(3):
            ax = np.cross(np.broadcast_to(a, ei.shape), ei)
            p = np.einsum("nij,nj->ni", v, ax)
            r = (np.abs(ax) * h).sum(1)
            ok &= ~((p.min(1) > r + 1e-9) | (p.max(1) < -r - 1e-9))
    nrm = np.cross(e[0], e[1])
    ok &= np.abs(np.einsum("nj,nj->n", nrm, v[:, 0])) <= (np.abs(nrm) * h).sum(1) + 1e-9
    mask[idx] = ok
    return mask


class Obstacle:
    def __init__(self, name, mesh):
        self.name, self.mesh = name, mesh
        self.tris = mesh.triangles
        self.lo, self.hi = mesh.bounds
        self.solid = mesh.is_watertight

    def hits_box(self, lo, hi):
        if (np.asarray(hi) < self.lo).any() or (np.asarray(lo) > self.hi).any():
            return False
        if tri_box_hits(self.tris, lo, hi).any():
            return True
        return bool(self.solid and self.mesh.contains([(np.asarray(lo) + np.asarray(hi)) / 2])[0])


# ---- 3. snap hooks ---------------------------------------------------------------------------
HOOK_T, HOOK_GAP, HOOK_RISE, HOOK_LIP, HOOK_W, STEP = 1.4, 0.2, 1.5, 0.7, 5.0, 0.5
out("## 3. Snap-hook spots (Sparkle, PowerBoost)")
out()
out("Hook = beam %.1f mm thick standing %.1f mm outside the PCB edge, from the floor (z %.2f) to %.1f mm above the "
    "PCB top, plus a lip from the beam %.1f mm in over the PCB top (z top+0.05..top+%.1f), %.0f mm wide. "
    "Segments slid along each edge in %.1f mm steps; a segment is free when no triangle of any part, tray feature "
    "or wall/floor touches the beam or lip box (exact separating-axis test, plus inside-solid check)." % (
        HOOK_T, HOOK_GAP, FLOOR + 0.05, HOOK_RISE, HOOK_LIP, HOOK_RISE, HOOK_W, STEP))
out()
hook_obst = [Obstacle(n, m) for n, m in parts.items()] + [Obstacle(n, m) for n, m in tray_named.items()] \
    + [Obstacle("wall/floor", walls)]


def intervals(starts, free, w):
    """Merge free segment starts into [a, b] intervals covering the free segments."""
    res, cur = [], None
    for s, f in zip(starts, free):
        if f:
            cur = [s, s + w] if cur is None else [cur[0], s + w]
        elif cur is not None:
            res.append(cur); cur = None
    if cur is not None:
        res.append(cur)
    return res


hook_rows, hook_block_rows, hook_flex_rows = [], [], []
for nm in ("Sparkle", "PowerBoost"):
    b = BOARDS[nm]
    x0, y0, x1, y1 = b["rect"]
    top = b["z_hi"]
    near = [o for o in hook_obst if (o.hi >= [x0 - 8, y0 - 8, FLOOR]).all() and (o.lo <= [x1 + 8, y1 + 8, top + 2]).all()]
    edges = {"front (y-)": ("y", y0, -1, x0, x1), "back (y+)": ("y", y1, +1, x0, x1),
             "left (x-)": ("x", x0, -1, y0, y1), "right (x+)": ("x", x1, +1, y0, y1)}
    for en, (ax, e, sgn, a0, a1) in edges.items():
        starts = np.round(np.arange(a0, a1 - HOOK_W + 1e-6, STEP), 3)
        free, free_np, free_beam, blk, flex = [], [], [], {}, []
        for s in starts:
            # normal-direction ranges (outward sign sgn)
            beam_n = sorted([e + sgn * HOOK_GAP, e + sgn * (HOOK_GAP + HOOK_T)])
            lip_n = sorted([e - sgn * HOOK_LIP, e + sgn * HOOK_GAP])
            boxes = []
            for (n0, n1), z0, z1 in ((beam_n, FLOOR + 0.05, top + HOOK_RISE), (lip_n, top + 0.05, top + HOOK_RISE)):
                if ax == "y":
                    boxes.append(([s, n0, z0], [s + HOOK_W, n1, z1]))
                else:
                    boxes.append(([n0, s, z0], [n1, s + HOOK_W, z1]))
            hit = [o.name for o in near if any(o.hits_box(lo, hi) for lo, hi in boxes)]
            free_beam.append(not [o.name for o in near if o.hits_box(*boxes[0])])
            free.append(not hit)
            free_np.append(not [h for h in hit if not h.startswith(nm + " post")])
            for h in hit:
                blk.setdefault(h, []).append(s)
            if not hit:                                # room behind the beam for it to flex out (binary search, 5 mm cap)
                outer = e + sgn * (HOOK_GAP + HOOK_T)
                lo_r, hi_r = 0.0, 5.0

                def blocked(r):
                    n0, n1 = sorted([outer + sgn * 0.001, outer + sgn * r])
                    bl, bh = ([s, n0, FLOOR + 0.05], [s + HOOK_W, n1, top + HOOK_RISE]) if ax == "y" else                         ([n0, s, FLOOR + 0.05], [n1, s + HOOK_W, top + HOOK_RISE])
                    return [o.name for o in near if o.hits_box(bl, bh)]
                if blocked(hi_r):
                    for _ in range(9):
                        mid = (lo_r + hi_r) / 2
                        lo_r, hi_r = (lo_r, mid) if blocked(mid) else (mid, hi_r)
                    flex.append((s, lo_r, blocked(hi_r)[0]))
                else:
                    flex.append((s, 5.0, "-"))
        iv = intervals(starts, free, HOOK_W)
        iv2 = intervals(starts, free_np, HOOK_W)
        iv3 = intervals(starts, free_beam, HOOK_W)
        coord = "x" if ax == "y" else "y"
        hook_rows.append([nm, en, "%s = %.2f" % ("y" if ax == "y" else "x", e), "%s %.2f..%.2f" % (coord, a0, a1),
                          ", ".join("%s %.1f..%.1f" % (coord, a, bb) for a, bb in iv) or "none",
                          ", ".join("%s %.1f..%.1f" % (coord, a, bb) for a, bb in iv2) or "none",
                          ", ".join("%s %.1f..%.1f" % (coord, a, bb) for a, bb in iv3) or "none"])
        for h, ss in blk.items():
            hook_block_rows.append([nm, en, h, "%s %.1f..%.1f" % (coord, min(ss), max(ss) + HOOK_W)])
        for a, bb in iv:
            fl = [f for f in flex if a - 1e-6 <= f[0] <= bb - HOOK_W + 1e-6]
            best_f = max(fl, key=lambda f: f[1])
            worst_f = min(fl, key=lambda f: f[1])
            hook_flex_rows.append([nm, en, "%s %.1f..%.1f" % (coord, a, bb), "%.2f (%s)" % (worst_f[1], worst_f[2]),
                                   "%.2f at %s %.1f..%.1f" % (best_f[1], coord, best_f[0], best_f[0] + HOOK_W)])
table(["board", "edge", "edge line", "edge span", "free hook intervals (5 mm hook fits anywhere inside)",
       "free if the board's own posts are ignored", "beam alone free (no lip)"], hook_rows)
out("What blocks each edge (span of blocked segment positions, segment start..start+5):")
out()
table(["board", "edge", "blocker", "blocked span"], hook_block_rows)
out("Room behind the beam (outward from its outer face, over its full height) for it to flex while the board goes "
    "in; the lip needs about %.1f mm (5 mm = capped):" % (HOOK_LIP + HOOK_GAP))
out()
table(["board", "edge", "free interval", "least room in the interval (what)", "most room (segment)"], hook_flex_rows)
out("(_t %.0f s_)" % (time.time() - t_start))
out()

# ---- 4. lid boards ---------------------------------------------------------------------------
out("## 4. Lid boards (encoder, OLED)")
out()
tray_mesh = g["tray"]


def first_below(x, y, z, meshes):
    """Highest surface of any mesh straight below (x, y, z): (z_hit, name)."""
    best = (-np.inf, "-")
    for n, m in meshes.items():
        if not (m.bounds[0][0] <= x <= m.bounds[1][0] and m.bounds[0][1] <= y <= m.bounds[1][1]):
            continue
        loc, _, _ = m.ray.intersects_location([[x, y, z]], [[0, 0, -1.0]])
        if len(loc) and loc[:, 2].max() > best[0]:
            best = (loc[:, 2].max(), n)
    return best


below_meshes = dict(parts)
below_meshes["tray (any feature)"] = tray_mesh
lid_rows, lid_hole_rows = [], []
STAKES = (1.4, 1.5)
for nm in ("Encoder", "OLED"):
    b = BOARDS[nm]
    own_lo = b["world"].bounds[0][2]
    pegtip = b["z_hi"] - g["PCB_T"] - g["STAKE"]                      # box_sketch: peg tip = upper face - PCB_T - STAKE
    lid_rows.append([nm, f2(b["z_hi"]), f2(b["z_lo"]), f2(b["z_lo"] - SPLIT),
                     ", ".join("%.2f" % (b["z_lo"] - s - SPLIT) for s in STAKES), f2(pegtip), f2(own_lo), f2(own_lo - SPLIT)])
    for (wx, wy), dia, (fx, fy) in b["holes_w"]:
        # highest obstacle under a 2.5 mm radius stake head (grid of rays), and straight under the centre
        hi = (-np.inf, "-")
        for r in np.arange(0, 2.51, 0.25):
            for a in np.radians(np.arange(0, 360, 30 if r else 360)):
                zz, n = first_below(wx + r * np.cos(a), wy + r * np.sin(a), b["z_lo"] - 0.06, below_meshes)
                if zz > hi[0]:
                    hi = (zz, n)
        c = first_below(wx, wy, b["z_lo"] - 0.06, below_meshes)
        lid_hole_rows.append([nm, "(%.2f, %.2f)" % (wx, wy), "%.2f (%s)" % c, "%.2f (%s)" % hi, f2(b["z_lo"] - hi[0])])
table(["board", "upper face z", "lower face z", "lower face - split", "room below a stake of 1.4 / 1.5 mm, to split",
       "draft-4 peg tip z", "lowest point of the board's parts z", "lowest point - split"], lid_rows)
out("What lies below each lid-board hole (ray straight down from just under the lower face; `r<=2.5` = highest hit "
    "of rays within 2.5 mm of the hole centre):")
out()
table(["board", "hole (world)", "below centre: z (what)", "below r<=2.5: highest z (what)", "vertical room (mm)"], lid_hole_rows)
rows = []
for nm in ("Encoder", "OLED"):
    b = BOARDS[nm]
    x0, y0, x1, y1 = b["rect"]
    for pn, pm in list(parts.items()) + list(tray_named.items()):
        if pn == b["part"] or pn.startswith(("column", "cone")):     # columns: see the plan clearance in section 7
            continue
        v = np.vstack([pm.vertices, pm.sample(20000)])
        m = (v[:, 0] >= x0) & (v[:, 0] <= x1) & (v[:, 1] >= y0) & (v[:, 1] <= y1) & (v[:, 2] < b["z_lo"])
        if m.any():
            rows.append([nm, pn, f2(v[m, 2].max()), f2(b["z_lo"] - v[m, 2].max())])
out("Other things under each lid board's PCB outline:")
out()
table(["lid board", "thing under its footprint", "its top z (sampled)", "gap to lower face"], rows)
out("(_t %.0f s_)" % (time.time() - t_start))
out()

# ---- point clouds for sections 5 and 6 ---------------------------------------------------------
rng = np.random.default_rng(1)
DENS = 16.0                                            # surface points per mm^2 (about 0.25 mm spacing)


def cloud(mesh, volume=True):
    n = int(max(2000, mesh.area * DENS))
    pts, _ = trimesh.sample.sample_surface(mesh, n, seed=int(rng.integers(1 << 30)))
    pts = [pts, mesh.vertices]
    if volume and len(mesh.faces) < 5000 and mesh.is_watertight and mesh.volume > 1:   # interior points too, so a
        lo, hi = mesh.bounds                                                            # body inside a solid is caught
        q = rng.uniform(lo, hi, (int(np.prod(hi - lo) / 2) + 100, 3))
        pts.append(q[mesh.contains(q)])
    return np.vstack(pts)


CL = {}
for n, m in parts.items():
    CL[n] = cloud(m)
for n, m in tray_named.items():
    CL[n] = cloud(m)
for n, m in lid_named.items():
    CL[n] = cloud(m, volume=(n != "lid lip + bridge ring"))
CL["wall/floor"] = cloud(walls, volume=False)
CUT_CL = {n: cloud(m) for n, m in cuts_named.items()}
out("_(point clouds: %d points, %.0f s)_" % (sum(len(v) for v in CL.values()), time.time() - t_start))
out()

# ---- 5. piezo spots --------------------------------------------------------------------------
PZ_R, PZ_L, SADDLE, BACK = 11.9 / 2, 6.53, 3.0, 1.5
RES = 0.1
out("## 5. Piezo (11.9 dia x 6.53) on its side, face against a tray wall")
out()
out("Body = cylinder r %.2f, axis normal to the wall, from 0.05 to %.2f mm in from the inner wall face; must miss "
    "everything (parts, tray features, other walls / corner rounds, lid lip). Saddle envelope = r %.2f, 0.05..%.2f mm "
    "in (3 mm round, %.1f mm behind), clipped at the floor; must miss parts, tray features (posts, cones, columns, "
    "rails, anchor, switch pocket) and the lid; it may fuse with walls / floor. Face = the r %.2f disc on the wall "
    "where sound holes go; it must miss the wall cut-outs (lead hole, thumb notch, micro-USB, slider). "
    "Grid %.1f mm; `u` = x along front/back walls, y along end walls; `dz` = piezo bottom above the floor top." % (
        PZ_R, PZ_L, PZ_R + SADDLE, PZ_L + BACK, BACK, PZ_R, RES))
out()
WALLS_DEF = {   # name: (u axis, d(p) = depth in from the inner face, u span)
    "front (y=2.2)": (0, lambda p: p[:, 1] - WALL, L),
    "back (y=49.8)": (0, lambda p: W - WALL - p[:, 1], L),
    "left end (x=2.2)": (1, lambda p: p[:, 0] - WALL, W),
    "right end (x=115.8)": (1, lambda p: L - WALL - p[:, 0], W),
}
HOLDER_SET = ("18650 in holder", "holder rail (behind)", "holder end stop (left)", "holder end stop (right)")
zs = np.arange(FLOOR, SPLIT + RES / 2, RES)


def occ_grid(pts, ui, dfun, d0, d1, ulen):
    us = np.arange(0, ulen + RES / 2, RES)
    occ = np.zeros((len(us), len(zs)), bool)
    if len(pts):
        d = dfun(pts)
        q = pts[(d > d0) & (d < d1)]
        iu = np.clip(np.round(q[:, ui] / RES).astype(int), 0, len(us) - 1)
        iz = np.round((q[:, 2] - FLOOR) / RES).astype(int)
        ok = (iz >= 0) & (iz < len(zs))
        occ[iu[ok], iz[ok]] = True
        # anything above the split counts too (clamped to the top row) so the piezo stays below it
        occ[iu[iz >= len(zs)], len(zs) - 1] = True
    return us, occ


def dist_to(occ):
    return ndimage.distance_transform_edt(~occ) * RES if occ.any() else np.full(occ.shape, np.inf)


def piezo_maps(shift):
    res = {}
    for wn, (ui, dfun, ulen) in WALLS_DEF.items():
        body_pts, env_pts = [], []
        for n, p in CL.items():
            if n in HOLDER_SET:
                p = p + [shift, 0, 0]
            body_pts.append(p if n != "wall/floor" else p[p[:, 2] > FLOOR + 0.01])
            if n != "wall/floor":
                env_pts.append(p)
        us, ob = occ_grid(np.vstack(body_pts), ui, dfun, 0.05, PZ_L, ulen)
        _, oe = occ_grid(np.vstack(env_pts), ui, dfun, 0.05, PZ_L + BACK, ulen)
        _, oc = occ_grid(np.vstack(list(CUT_CL.values())), ui, dfun, -WALL - 0.01, 0.01, ulen)
        db, de, dc = dist_to(ob), dist_to(oe), dist_to(oc)
        zc = zs[None, :] + 0 * us[:, None]
        body_ok = (db >= PZ_R) & (zc >= FLOOR + PZ_R - 1e-6) & (zc + PZ_R <= SPLIT)
        full_ok = body_ok & (de >= PZ_R + SADDLE) & (dc >= PZ_R)
        res[wn] = dict(us=us, db=db, de=de, dc=dc, body=body_ok, full=full_ok)
    return res


def runs(us, mask):
    """[(u0, u1)] runs of True."""
    r, cur = [], None
    for u, m in zip(us, mask):
        if m:
            cur = [u, u] if cur is None else [cur[0], u]
        elif cur is not None:
            r.append(cur); cur = None
    if cur is not None:
        r.append(cur)
    return r


DZS = (0.0, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0)
pz = {sh: piezo_maps(sh) for sh in (0.0, 1.0, 2.0, 3.0)}
rows = []
for wn in WALLS_DEF:
    m = pz[0.0][wn]
    for dz in DZS:
        iz = int(round((PZ_R + dz) / RES))
        if iz >= len(zs):
            continue
        rb = runs(m["us"], m["body"][:, iz])
        rf = runs(m["us"], m["full"][:, iz])
        rows.append([wn, f2(dz), f2(FLOOR + dz + PZ_R),
                     ", ".join("%.1f..%.1f" % tuple(r) for r in rb) or "none",
                     ", ".join("%.1f..%.1f" % tuple(r) for r in rf) or "none"])
table(["wall", "dz", "centre z", "body fits, centre u in", "body + saddle + sound holes fit, centre u in"], rows)

out("Holder moved +x (holder, its stubs, rail and end stops together): centre positions it frees or loses, "
    "compared with no shift:")
out()
rows = []
for sh in (1.0, 2.0, 3.0):
    for wn in WALLS_DEF:
        for dz in DZS:
            iz = int(round((PZ_R + dz) / RES))
            if iz >= len(zs):
                continue
            for kind in ("body", "full"):
                new = pz[sh][wn][kind][:, iz] & ~pz[0.0][wn][kind][:, iz]
                lost = pz[0.0][wn][kind][:, iz] & ~pz[sh][wn][kind][:, iz]
                if new.any() or lost.any():
                    rows.append(["+%.0f" % sh, wn, f2(dz), {"body": "body only", "full": "body + saddle + holes"}[kind],
                                 ", ".join("%.1f..%.1f" % tuple(r) for r in runs(pz[sh][wn]["us"], new)) or "-",
                                 ", ".join("%.1f..%.1f" % tuple(r) for r in runs(pz[sh][wn]["us"], lost)) or "-"])
table(["holder shift", "wall", "dz", "check", "newly free centre u", "no longer free"],
      rows or [["-", "-", "-", "-", "nothing changes", "-"]])
hold_boxes = [g["holder"].bounds] + [s.bounds for s in g["stubs"]] + [tray_named[n].bounds for n in HOLDER_SET[1:]]
others = [o for o in hook_obst if o.name not in HOLDER_SET] + [Obstacle(n, m) for n, m in lid_named.items()]
rows = []
for sh in (1.0, 2.0, 3.0):
    hit = sorted({o.name for lo, hi in hold_boxes for o in others if o.hits_box(lo + [sh, 0, 0.06], hi + [sh, 0, 0])})
    rows.append(["+%.0f" % sh, ", ".join(hit) or "nothing"])
table(["holder shift", "shifted holder / stubs / rails then touch"], rows)

cands = []
for sh in (0.0, 3.0):
    for wn in WALLS_DEF:
        m = pz[sh][wn]
        for iz in range(len(zs)):
            dz = zs[iz] - FLOOR - PZ_R
            if dz < -1e-6:
                continue
            for u0, u1 in runs(m["us"], m["full"][:, iz]):
                i0, i1 = int(round(u0 / RES)), int(round(u1 / RES))
                marg = np.minimum(m["de"][i0:i1 + 1, iz] - PZ_R - SADDLE, m["db"][i0:i1 + 1, iz] - PZ_R)
                ib = i0 + int(np.argmax(marg))
                cands.append((sh, wn, round(dz, 2), u0, u1, m["us"][ib], m["db"][ib, iz] - PZ_R,
                              m["de"][ib, iz] - PZ_R - SADDLE, m["dc"][ib, iz] - PZ_R))
best = {}
for c in cands:                                        # lowest dz per (shift, wall, ~4 mm u region)
    key = (c[0], c[1], int(c[5] // 4))
    if key not in best or c[2] < best[key][2]:
        best[key] = c
ranked = sorted(best.values(), key=lambda c: (c[0], c[2], -min(c[6], c[7])))
rows, seen = [], set()
for c in ranked:
    k2 = (c[0], c[1], round(c[3]), round(c[4]))
    if k2 in seen:
        continue
    seen.add(k2)
    rows.append(["+%.0f" % c[0], c[1], f2(c[2]), "%.1f..%.1f" % (c[3], c[4]), f2(c[5]), f2(FLOOR + c[2] + PZ_R),
                 f2(c[6]), f2(c[7]), f2(c[8])])
out("Ranked candidates (lowest dz first, then margin; margins are extra clearance beyond the body / saddle / face radius):")
out()
table(["holder shift", "wall", "lowest dz", "centre u run at that dz", "best u", "centre z", "body margin",
       "saddle margin", "sound-face margin to cut-outs"], rows[:40])
out("(_t %.0f s_)" % (time.time() - t_start))
out()

# ---- 6. magnet columns -----------------------------------------------------------------------
SKIN, SLOT_H, CH_W = 1.5, 5.2, 10.3
BANDS = {"tray": (SPLIT - SKIN - SLOT_H, SPLIT - SKIN), "lid": (SPLIT + SKIN, SPLIT + SKIN + SLOT_H)}
out("## 6. Magnet columns and slot channels")
out()
col_z0, col_z1 = g["col_z0"], g["col_z1"]
rows = []
for i, (mx, my) in enumerate(MAGS):
    cone = tray_named["cone %s" % CORNER[i]]
    rows.append([CORNER[i], "(%.2f, %.2f)" % (mx, my), f2(MAG_COL_R), f2(col_z0), f2(col_z1), f2(cone.bounds[0][2]),
                 "%.2f..%.2f" % tuple(BANDS["tray"]), f2(BANDS["tray"][0] - col_z0), "%.2f..%.2f" % tuple(BANDS["lid"]),
                 f2(H - FLOOR)])
table(["corner", "centre (x, y)", "column r", "column bottom z (tray)", "column top z (draft 4)", "cone tip z",
       "tray slot z", "column floor under the tray slot", "lid slot z", "lid column runs up to z"], rows)
out("The tray slot needs the column bottom at or below z %.2f for the same 0.9 mm under it, or %.2f for 1.5 mm." % (
    col_z0, BANDS["tray"][0] - 1.5))
out()
out("Channel = %.1f mm wide, %.1f mm tall, from the column centre along the direction (0 deg = +x, 90 deg = +y), "
    "in each slot band. `exit` = where the channel leaves the column (own column / cone / lid column material); "
    "`walls` = the channel inside the column reaches a wall (or the corner round); `cut` = something else inside "
    "the channel rectangle before the exit; `room` = free run beyond the exit before the first obstacle (printed: "
    "tray / lid features, lip / bridge ring, walls; parts: boards, holder...), measured on the channel's full width "
    "and the slot's height. One-body check = the "
    "half (draft-4 shell without pockets) minus the slot (r %.2f disc + channel to exit + 0.5) is still one piece." % (
        CH_W, SLOT_H, CH_W / 2))
out()
place, box, cyl = g["place"], g["box"], g["cyl"]
shell_c = g["shell"]
split_lo = g["split_lo"]
tray0 = trimesh.boolean.intersection([shell_c, split_lo])
lid0 = U([D([shell_c, split_lo]), g["lip"]])


def corridor(pts, c, th, band):
    q = pts[(pts[:, 2] >= band[0]) & (pts[:, 2] <= band[1])]
    dv = q[:, :2] - c
    a = dv @ [np.cos(th), np.sin(th)]
    p = dv @ [-np.sin(th), np.cos(th)]
    m = (np.abs(p) <= CH_W / 2) & (a >= 0)
    return a[m]


PRINTED = set(tray_named) | set(lid_named) | {"wall/floor"}
mag_rows = []
for i, (mx, my) in enumerate(MAGS):
    own = {"column %s" % CORNER[i], "cone %s" % CORNER[i], "lid column %s" % CORNER[i]}
    for half, band in BANDS.items():
        half_mesh = tray0 if half == "tray" else lid0
        for deg in range(0, 360, 15):
            th = np.radians(deg)
            ao = np.concatenate([corridor(CL[n], (mx, my), th, band) for n in own])
            d_exit = ao.max() if len(ao) else 0.0
            aw = corridor(CL["wall/floor"], (mx, my), th, band)
            walls_hit = bool(len(aw) and aw.min() <= d_exit + 0.3)
            cut_pr, cut_pa, first_pr, first_all = [], [], (np.inf, "-"), (np.inf, "-")
            for n, p in CL.items():
                if n in own:
                    continue
                a = corridor(p, (mx, my), th, band)
                if not len(a):
                    continue
                if n != "wall/floor" and a.min() < d_exit:
                    (cut_pr if n in PRINTED else cut_pa).append(n)
                bb = a[a >= d_exit]
                if len(bb) and bb.min() < first_all[0]:
                    first_all = (bb.min(), n)
                if n in PRINTED and len(bb) and bb.min() < first_pr[0]:
                    first_pr = (bb.min(), n)
            ok = not walls_hit and not cut_pr
            body = "-"
            if ok:
                slot = U([cyl(CH_W / 2, SLOT_H, mx, my, band[0]),
                          place(box([0, -CH_W / 2, band[0]], [d_exit + 0.5, CH_W / 2, band[1]]),
                                R(th, [0, 0, 1]), T([mx, my, 0]))])
                nb = len(D([half_mesh, slot]).split(only_watertight=False))
                body = "1 body" if nb == 1 else "%d PIECES" % nb
                ok = nb == 1
            mag_rows.append(dict(corner=CORNER[i], half=half, deg=deg, exit=d_exit, walls=walls_hit, cut_pr=cut_pr,
                                 cut_pa=cut_pa, room_pr=first_pr[0] - d_exit, by_pr=first_pr[1],
                                 room=max(0.0, first_all[0] - d_exit) if not cut_pa else 0.0,
                                 by=(cut_pa[0] if cut_pa else first_all[1]), body=body, ok=ok))
rows = []
for r in mag_rows:
    if r["walls"]:
        continue
    rows.append([r["corner"], r["half"], r["deg"], f2(r["exit"]), ", ".join(r["cut_pr"]) or "-",
                 "%.1f (%s)" % (r["room_pr"], r["by_pr"]), "%.1f (%s)" % (r["room"], r["by"]), r["body"],
                 "OK" if r["ok"] else "no"])
out("Directions whose channel stays clear of the walls (every other 15-deg direction runs into a wall or the "
    "corner round inside the column):")
out()
table(["corner", "half", "dir (deg)", "exit (mm)", "printed feature cut", "room beyond exit, printed only (first)",
       "room incl. parts (first)", "one body", "usable"], rows)
out("Summary. `room` = free run past the column on the full channel width and slot height; a magnet (10 mm) "
    "laid in front of the mouth needs about 10.3 mm. Printed-only room applies if magnets go in before the boards.")
out()
rows = []
for cn in CORNER:
    for half in BANDS:
        sel = [r for r in mag_rows if r["corner"] == cn and r["half"] == half]
        ok = [r for r in sel if r["ok"]]
        rows.append([cn, half,
                     ", ".join("%d" % r["deg"] for r in ok) or "none",
                     ", ".join("%d" % r["deg"] for r in ok if r["room_pr"] >= CH_W) or "none",
                     ", ".join("%d" % r["deg"] for r in ok if r["room"] >= CH_W) or "none",
                     ", ".join("%d" % r["deg"] for r in sel if r["walls"])])
table(["corner", "half", "usable (no wall / printed cut, one body)", "...with >= 10.3 mm printed-only room",
       "...with >= 10.3 mm room incl. parts", "directions that hit a wall"], rows)
out("(_t %.0f s_)" % (time.time() - t_start))
out()

# ---- 7. extras -------------------------------------------------------------------------------
out("## 7. Other facts")
out()
out("Parts of each board that reach past its PCB outline (vertices more than 0.05 mm outside; world coords):")
out()
rows = []
for nm, b in BOARDS.items():
    x0, y0, x1, y1 = b["rect"]
    v = b["world"].vertices
    for side, over, along in (("x-", x0 - v[:, 0], 1), ("x+", v[:, 0] - x1, 1), ("y-", y0 - v[:, 1], 0), ("y+", v[:, 1] - y1, 0)):
        m = over > 0.05
        if m.any():
            rows.append([nm, side, f2(over[m].max()), "%s %.2f..%.2f" % ("xy"[along], v[m, along].min(), v[m, along].max()),
                         "%.2f..%.2f" % (v[m, 2].min(), v[m, 2].max())])
table(["board", "side", "max overhang", "along", "z range"], rows)
out("Peg length vs real PCB thickness (box_sketch uses PCB_T = %.2f, STAKE = %.2f):" % (g["PCB_T"], g["STAKE"]))
out()
rows = []
for (x, y, h, r, st) in g["SP_PEGS"]:
    rows.append(["Sparkle", "(%.2f, %.2f)" % (x, y), f2(g["PCB_T"] + st - (BOARDS["Sparkle"]["zt"] - BOARDS["Sparkle"]["zb"])), f2(r)])
for (x, y, h) in g["PB_PEGS"]:
    rows.append(["PowerBoost", "(%.2f, %.2f)" % (x, y), f2(g["PCB_T"] + g["STAKE"] - (BOARDS["PowerBoost"]["zt"] - BOARDS["PowerBoost"]["zb"])), f2(g["POST_R"])])
for nm in ("Encoder", "OLED"):
    b = BOARDS[nm]
    rows.append([nm, "all 4", f2(g["PCB_T"] + g["STAKE"] - (b["zt"] - b["zb"])), "2.6" if nm == "Encoder" else "2.2"])
table(["board", "peg at", "peg sticks out past the far PCB face (mm)", "post r"], rows)
enc = parts["Rotary encoder"]
v = enc.vertices[enc.vertices[:, 2] < BOARDS["Encoder"]["z_lo"] - 0.05]
out("- Encoder parts below its PCB: z %.2f..%.2f, x %.2f..%.2f, y %.2f..%.2f (the lowest %.2f mm hang below the split)." % (
    v[:, 2].min(), v[:, 2].max(), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), SPLIT - v[:, 2].min()))
for nm in ("Sparkle", "PowerBoost"):
    b = BOARDS[nm]
    v = b["world"].vertices
    out("- %s: highest part z %.2f (%.2f above the PCB top), lowest z %.2f (%.2f below the PCB bottom; floor top %.2f)." % (
        nm, v[:, 2].max(), v[:, 2].max() - b["z_hi"], v[:, 2].min(), b["z_lo"] - v[:, 2].min(), FLOOR))
for nm in ("Encoder", "OLED"):
    b = BOARDS[nm]
    v = b["world"].vertices
    v = v[(v[:, 2] > b["z_lo"] - 0.1) & (v[:, 2] < b["z_hi"] + 0.1)]
    d = [(np.hypot(v[:, 0] - mx, v[:, 1] - my).min() - MAG_COL_R, CORNER[i]) for i, (mx, my) in enumerate(MAGS)]
    dmin = min(d)
    out("- %s PCB (rounded corner) in plan is %.2f mm from the %s magnet column (r %.2f); the column runs past "
        "the board's z." % (nm, dmin[0], dmin[1], MAG_COL_R))
o = BOARDS["OLED"]
out("- OLED PCB outline (frame) starts at y %.2f although the model starts at y %.2f (the model has a sliver there; the PCB also has a flex-cable notch in that edge, frame x ~5..30.5, up to y ~5.1); holes at "
    "frame y 2.54 are therefore %.2f mm from that PCB edge." % (o["frame_rect"][1], o["raw"].bounds[0][1], 2.54 - o["frame_rect"][1]))
out("- Pod-lead hole: left wall, y %.1f, z %.1f, r 2.6. Zip-tie anchor x %.1f..%.1f, y %.1f..%.1f, z up to %.1f." % (
    g["LEAD_Y"], g["LEAD_Z"], WALL + 2, WALL + 7, g["LEAD_Y"] - 5.5, g["LEAD_Y"] + 5.5, FLOOR + 5))
hb = g["holder"].bounds
out("- Holder box x %.2f..%.2f, y %.2f..%.2f, z %.2f..%.2f; lead stubs x %.2f..%.2f and %.2f..%.2f." % (
    hb[0][0], hb[1][0], hb[0][1], hb[1][1], hb[0][2], hb[1][2], g["stubs"][0].bounds[0][0], g["stubs"][0].bounds[1][0],
    g["stubs"][1].bounds[0][0], g["stubs"][1].bounds[1][0]))
out()
out("_total %.0f s_" % (time.time() - t_start))
