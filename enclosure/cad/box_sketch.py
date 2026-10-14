"""Balafon control box: parametric clamshell with real Adafruit part models.

Run from this folder (needs powerboost.stl, sparkle.stl, encoder.3mf from Adafruit_CAD_Parts):
    python box_sketch.py
Writes: fit_report.txt, box_tray.stl, box_lid.stl, box_sketch.glb (for the 3D viewer).

Fastening (2026-10-13):
  closure    4 pairs of 6x3 mm axial N52 magnets in corner columns at the split + alignment lip
  encoder    4 posts under the lid, M2.5 heat-set inserts (shaft is plain 6 mm, no panel nut)
  OLED       slide-in rails under the lid window (hole pattern to confirm when it arrives)
  Sparkle    2 diagonal posts, M2.5 inserts
  PowerBoost 2 posts with M2.5 inserts (2.5 mm holes) + 2 locating pins (2.3 mm holes)
  18650      2 printed snap C-clips
  switch     printed pocket behind the end-wall slot
  pod lead   wall hole + zip-tie anchor
  5 V link   USB-C plug breakout (#5978) wired to PowerBoost 5Vo/GND, plugged into the Sparkle
Layout after Adafruit's Printy Boost (cell lengthwise, PowerBoost at one end).
"""
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

# ---- box parameters (mm) ------------------------------------------------------------
L, W, H = 118.0, 52.0, 46.0      # outside
WALL, FLOOR = 2.2, 2.2
SPLIT = 26.0                     # tray / lid split; above the cell and PowerBoost so magnets fit
RADIUS = 4.0
STANDOFF = 6.0                   # board underside above the floor (room for a 4 mm insert)

INSERT_HOLE, INSERT_DEPTH = 3.4, 4.2     # M2.5 heat-set insert pocket
POST_R = 3.0
MAG_D, MAG_H = 6.2, 3.1                  # 6x3 magnet, glued fit
MAG_COL_R = 4.6                          # column around each magnet pocket (1.5 mm wall)
LIP_T, LIP_H, LIP_GAP = 1.2, 2.0, 0.2    # alignment lip on the lid

def place(m, *mats):
    m = m.copy()
    for t in mats:
        m.apply_transform(t)
    return m

def load(path, faces=None):
    m = trimesh.load(path, force="mesh")
    if faces and len(m.faces) > faces:
        m = m.simplify_quadric_decimation(face_count=faces)
    return m

def cyl(r, h, x, y, z0, sections=32):
    return place(trimesh.creation.cylinder(radius=r, height=h, sections=sections), T([x, y, z0 + h / 2]))

def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    return place(trimesh.creation.box(hi - lo), T((lo + hi) / 2))

U = trimesh.boolean.union
D = trimesh.boolean.difference

# ---- parts --------------------------------------------------------------------------
parts = {}

# 18650-size cell (#1781): 18 x 69, along the front
CELL_X0, CELL_Y, CELL_Z = WALL + 3.0, WALL + 2.0 + 9.0, FLOOR + 9.0 + 0.4
cell = trimesh.creation.cylinder(radius=9.0, height=69.0, sections=64)
parts["18650 cell"] = place(cell, R(np.pi / 2, [0, 1, 0]), T([CELL_X0 + 34.5, CELL_Y, CELL_Z]))

# PowerBoost 1000C (#2465): holes (frame) 2.5 mm at (2.53,2.57),(2.53,20.35); 2.3 mm at (33.9,5.13),(33.9,18.27)
PB_X, PB_Y = L - WALL - 2.3 - 36.4, WALL + 2.0
PB_Z = FLOOR + STANDOFF
parts["PowerBoost 1000C"] = place(load("powerboost.stl", 9000), T([PB_X + 0.28, PB_Y, PB_Z]))
PB_SCREWS = [(PB_X + 0.28 + 2.53, PB_Y + 2.57), (PB_X + 0.28 + 2.53, PB_Y + 20.35)]
PB_PINS = [(PB_X + 0.28 + 33.9, PB_Y + 5.13), (PB_X + 0.28 + 33.9, PB_Y + 18.27)]

# Sparkle Motion Mini (#6160): holes 2.5 mm at (2.54,2.54),(2.54,17.15),(27.94,2.67),(27.94,17.08)
SP_X, SP_Y = WALL + 12.0, W - WALL - 2.0 - 19.75
SP_Z = FLOOR + STANDOFF
parts["Sparkle Motion Mini"] = place(load("sparkle.stl", 9000), T([SP_X + 1.05, SP_Y, SP_Z]))
# diagonal pair with the most clearance from underside components (5.5 and 4.4 mm; the others are 2.2 and 7.4)
SP_SCREWS = [(SP_X + 1.05 + 2.54, SP_Y + 17.15), (SP_X + 1.05 + 27.94, SP_Y + 2.67)]

# USB-C plug breakout (#5978, 24.1 x 14.3 x 3.1) plugged into the Sparkle's USB-C (right end)
parts["USB-C plug (5 V link)"] = box([SP_X + 31.9, SP_Y + 2.7, SP_Z + 0.2], [SP_X + 31.9 + 24.1, SP_Y + 2.7 + 14.3, SP_Z + 3.3])

# Rotary encoder (#5880): file has the shaft along -z; flip. Holes 2.5 mm, 20.32 mm square.
ENC_X, ENC_Y = 80.0, (W - 25.4) / 2
ENC_Z = H - FLOOR - 8.5                     # top of the PCB
parts["Rotary encoder"] = place(load("encoder.3mf", 9000), R(np.pi, [1, 0, 0]), T([ENC_X, ENC_Y + 25.4, ENC_Z]))
ENC_HOLES = [(ENC_X + a, ENC_Y + b) for a in (2.54, 22.86) for b in (2.54, 22.86)]
SHAFT = (ENC_X + 12.7, ENC_Y + 12.7)

# 0.96" OLED (#326): PCB 29.2 x 26.7, glass 26.6 x 19, slid into rails under the lid, screen up
OLED_X, OLED_Y = 20.0, (W - 26.7) / 2
OLED_PCB_TOP = H - FLOOR - 1.6              # glass sits in a 1.6 mm recess under the window
pcb = box([OLED_X, OLED_Y, OLED_PCB_TOP - 1.6], [OLED_X + 29.2, OLED_Y + 26.7, OLED_PCB_TOP])
glass = box([OLED_X + 1.3, OLED_Y + 4.0, OLED_PCB_TOP], [OLED_X + 27.9, OLED_Y + 23.0, OLED_PCB_TOP + 1.4])
parts["OLED 0.96in"] = trimesh.util.concatenate([pcb, glass])

# Slide switch (#805) behind a slot in the right end wall
SW_Y, SW_Z = W / 2 + 9.0, FLOOR + 16.0      # clear of the PowerBoost edge (y <= 27.1)
parts["Slide switch"] = box([L - WALL - 3.6, SW_Y - 4.3, SW_Z - 2.0], [L - WALL, SW_Y + 4.3, SW_Z + 2.0])

LID_PARTS = ("Rotary encoder", "OLED 0.96in")

# ---- shell ----------------------------------------------------------------------------
def rounded_box(l, w, h, r):
    core = trimesh.creation.box([l - 2 * r, w, h])
    side = trimesh.creation.box([l, w - 2 * r, h])
    corners = [place(trimesh.creation.cylinder(radius=r, height=h, sections=32),
                     T([sx * (l / 2 - r), sy * (w / 2 - r), 0])) for sx in (-1, 1) for sy in (-1, 1)]
    return U([core, side] + corners)

outer = place(rounded_box(L, W, H, RADIUS), T([L / 2, W / 2, H / 2]))
inner = place(rounded_box(L - 2 * WALL, W - 2 * WALL, H - 2 * FLOOR, RADIUS - WALL / 2), T([L / 2, W / 2, H / 2]))
shell = D([outer, inner])

MAGS = [(WALL + MAG_COL_R, WALL + MAG_COL_R), (L - WALL - MAG_COL_R, WALL + MAG_COL_R),
        (WALL + MAG_COL_R, W - WALL - MAG_COL_R), (L - WALL - MAG_COL_R, W - WALL - MAG_COL_R)]
col_z0, col_z1 = SPLIT - MAG_H - 1.5, SPLIT + MAG_H + 1.5
tray_feats, lid_feats = [], []

for (mx, my) in MAGS:                                    # magnet columns, fused to the corner walls
    c = U([cyl(MAG_COL_R, col_z1 - col_z0, mx, my, col_z0),
           box([mx - MAG_COL_R if mx < L / 2 else mx, my - MAG_COL_R if my < W / 2 else my, col_z0],
               [mx if mx < L / 2 else mx + MAG_COL_R, my if my < W / 2 else my + MAG_COL_R, col_z1])])
    tray_feats.append(c)

def post(x, y, z_floor, z_top, insert=True, pin=False):
    p = cyl(POST_R, z_top - z_floor, x, y, z_floor)
    if pin:                                               # 2.0 mm locating pin through a 2.3 mm hole
        p = U([p, cyl(1.0, 2.2, x, y, z_top)])
    if insert:
        p = D([p, cyl(INSERT_HOLE / 2, INSERT_DEPTH + 0.01, x, y, z_top - INSERT_DEPTH)])
    return p

for (x, y) in SP_SCREWS:
    tray_feats.append(post(x, y, FLOOR - 0.01, SP_Z - 0.05))
for (x, y) in PB_SCREWS:
    tray_feats.append(post(x, y, FLOOR - 0.01, PB_Z - 0.05))
for (x, y) in PB_PINS:                                   # plain support posts under the 2.3 mm holes
    tray_feats.append(post(x, y, FLOOR - 0.01, PB_Z - 0.05, insert=False))

# 18650 snap C-clips: a ring around the cell, open at the top for the snap, on a foot
for cx in (CELL_X0 + 14.0, CELL_X0 + 50.0):
    ring = D([place(trimesh.creation.cylinder(radius=10.6, height=6.0, sections=64), R(np.pi / 2, [0, 1, 0]), T([cx, CELL_Y, CELL_Z])),
              place(trimesh.creation.cylinder(radius=9.25, height=6.2, sections=64), R(np.pi / 2, [0, 1, 0]), T([cx, CELL_Y, CELL_Z]))])
    ring = D([ring, box([cx - 4, CELL_Y - 5.5, CELL_Z + 6.0], [cx + 4, CELL_Y + 5.5, CELL_Z + 12])])   # snap opening
    tray_feats.append(ring)                               # ring bottom merges into the floor

# switch pocket: rails above and below the switch body, behind the wall slot
for z0, z1 in ((SW_Z - 4.0, SW_Z - 2.05), (SW_Z + 2.05, SW_Z + 4.0)):
    tray_feats.append(box([L - WALL - 6.0, SW_Y - 6.0, z0], [L - WALL + 0.01, SW_Y + 6.0, z1]))
tray_feats.append(box([L - WALL - 6.0, SW_Y - 6.0, FLOOR - 0.01], [L - WALL - 4.0, SW_Y + 6.0, SW_Z - 4.0]))  # rail support

# zip-tie anchor for the pod lead: a bridge with a 3 x 1.5 mm slot, beside the lead hole
LEAD_Y, LEAD_Z = 31.0, FLOOR + 8.0
anchor = box([WALL + 2.0, LEAD_Y - 5.5, FLOOR - 0.01], [WALL + 7.0, LEAD_Y + 5.5, FLOOR + 5.0])
anchor = D([anchor, box([WALL + 1.0, LEAD_Y - 1.5, FLOOR + 1.5], [WALL + 8.0, LEAD_Y + 1.5, FLOOR + 3.0])])
tray_feats.append(anchor)

# lid: encoder posts (insert at the bottom end; screw comes up through the PCB), OLED rails + recess
for (x, y) in ENC_HOLES:
    lid_feats.append(D([cyl(POST_R, H - FLOOR - ENC_Z - 0.05, x, y, ENC_Z + 0.05),
                        cyl(INSERT_HOLE / 2, INSERT_DEPTH, x, y, ENC_Z + 0.04)]))
rail_z0 = OLED_PCB_TOP - 1.6 - 1.2
for (y0, y1, lip0, lip1) in ((OLED_Y - 2.2, OLED_Y - 0.2, OLED_Y - 2.2, OLED_Y + 1.2),
                              (OLED_Y + 26.9, OLED_Y + 28.9, OLED_Y + 25.5, OLED_Y + 28.9)):
    lid_feats.append(box([OLED_X, y0, rail_z0], [OLED_X + 29.2, y1, H - FLOOR + 0.01]))       # side wall
    lid_feats.append(box([OLED_X, lip0, rail_z0], [OLED_X + 29.2, lip1, rail_z0 + 1.2]))     # lip under PCB edge
lid_feats.append(box([OLED_X + 29.4, OLED_Y - 2.2, rail_z0], [OLED_X + 31.4, OLED_Y + 28.9, H - FLOOR + 0.01]))  # end stop

# alignment lip: a ring inside the tray wall, hanging below the split, notched round the magnet columns
lip_out = place(rounded_box(L - 2 * (WALL + LIP_GAP), W - 2 * (WALL + LIP_GAP), LIP_H, RADIUS - WALL / 2), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
lip_in = place(rounded_box(L - 2 * (WALL + LIP_GAP + LIP_T), W - 2 * (WALL + LIP_GAP + LIP_T), LIP_H + 1, RADIUS - WALL), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
def col_footprint(mx, my, grow, z0, h):
    return U([cyl(MAG_COL_R + grow, h, mx, my, z0),
              box([(mx - MAG_COL_R - grow) if mx < L / 2 else mx, (my - MAG_COL_R - grow) if my < W / 2 else my, z0],
                  [mx if mx < L / 2 else (mx + MAG_COL_R + grow), my if my < W / 2 else (my + MAG_COL_R + grow), z0 + h])])
lip = D([lip_out, lip_in] + [col_footprint(mx, my, 0.4, SPLIT - LIP_H - 1, LIP_H + 2) for (mx, my) in MAGS])

shell = U([shell] + tray_feats + lid_feats)

cuts = [
    cyl(3.6, 10, SHAFT[0], SHAFT[1], H - 6),                                                   # shaft + collar, 7.2 mm
    box([OLED_X + 3.5, OLED_Y + 5.5, H - 6], [OLED_X + 25.7, OLED_Y + 21.5, H + 1]),           # OLED window
    box([OLED_X + 1.1, OLED_Y + 3.8, OLED_PCB_TOP - 0.01], [OLED_X + 28.1, OLED_Y + 23.2, H - FLOOR + 0.6]),  # glass recess
    box([L - WALL - 1, PB_Y + 11.43 - 6.0, PB_Z + 1.0], [L + 1, PB_Y + 11.43 + 6.0, PB_Z + 9.0]),  # micro-USB plug + LEDs
    box([L - WALL - 1, SW_Y - 3.0, SW_Z - 1.5], [L + 1, SW_Y + 3.0, SW_Z + 1.5]),              # switch slot
    place(trimesh.creation.cylinder(radius=2.6, height=10, sections=32), R(np.pi / 2, [0, 1, 0]), T([0, LEAD_Y, LEAD_Z])),  # pod lead
]
shell = D([shell] + cuts)

split_lo = box([-50, -50, -50], [L + 50, W + 50, SPLIT])
tray = trimesh.boolean.intersection([shell, split_lo])
lid = U([D([shell, split_lo]), lip])
pockets_tray = [cyl(MAG_D / 2, MAG_H + 0.01, mx, my, SPLIT - MAG_H) for (mx, my) in MAGS]
pockets_lid = [cyl(MAG_D / 2, MAG_H + 0.01, mx, my, SPLIT) for (mx, my) in MAGS]
tray = D([tray] + pockets_tray)
lid = D([lid] + pockets_lid)
magnets = {"magnet %d%s" % (i + 1, s): place(trimesh.creation.cylinder(radius=3.0, height=3.0, sections=24), T([mx, my, z]))
           for i, (mx, my) in enumerate(MAGS) for s, z in (("a", SPLIT - 1.55), ("b", SPLIT + 1.55))}

# ---- fit check ------------------------------------------------------------------------
# Parts vs parts, and parts vs the printed tray and lid (walls, posts, clips, rails, lip, columns).
# Sampled surface points tested for containment in watertight solids. Anything that can't be
# checked raises; nothing is silently skipped.
for nm, solid in (("tray", tray), ("lid", lid)):
    assert solid.is_watertight, nm + " is not watertight"
report = []
names = list(parts)
samples = {n: parts[n].sample(5000) for n in names}
hulls = {n: parts[n].convex_hull for n in names}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        k = int(hulls[b].contains(samples[a]).sum()) + int(hulls[a].contains(samples[b]).sum())
        if k:
            report.append("CLASH   %-22s x %-22s (%d points)" % (a, b, k))
for a in names:
    for nm, solid in (("tray", tray), ("lid", lid)):
        k = int(solid.contains(samples[a]).sum())
        if k:
            report.append("CLASH   %-22s x %-4s (%d points inside)" % (a, nm, k))
k = int(tray.contains(lid.sample(20000)).sum())
if k:
    report.append("CLASH   lid x tray when closed (%d points)" % k)
for a in names:
    lo, hi = parts[a].bounds
    if a != "Rotary encoder" and not ((lo >= [WALL - .01, WALL - .01, FLOOR - .01]).all() and (hi <= [L - WALL + .01, W - WALL + .01, H - FLOOR + .01]).all()):
        report.append("OUTSIDE %-22s %s" % (a, np.round(parts[a].bounds, 1).tolist()))
if not any(r.startswith(("CLASH", "OUTSIDE")) for r in report):
    report.insert(0, "OK: no part touches another part, the tray or the lid; lid and tray don't overlap when closed")
report.append("encoder shaft stands %.1f mm above the lid" % (parts["Rotary encoder"].bounds[1][2] - H))
report.append("outside %.0f x %.0f x %.0f mm, tray %.0f + lid %.0f mm" % (L, W, H, SPLIT, H - SPLIT))
report.append("hardware: 8 x 6x3 N52 axial magnets, 8 x M2.5 heat-set inserts (2 Sparkle, 2 PowerBoost, 4 encoder), 8 x M2.5x6 screws")
open("fit_report.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report))
tray.export("box_tray.stl")
lid.export("box_lid.stl")

# ---- GLB for the interactive viewer --------------------------------------------------
scene = trimesh.Scene()
scene.add_geometry(tray, node_name="shell_tray", geom_name="shell_tray")
scene.add_geometry(lid, node_name="shell_lid", geom_name="shell_lid")
for n, m in parts.items():
    key = "part_" + n.lower().replace(" ", "_").replace(".", "").replace("(", "").replace(")", "").replace("-", "")
    scene.add_geometry(m, node_name=key, geom_name=key)
for n, m in magnets.items():
    key = "mag_" + n.split()[1] + ("_lid" if n.endswith("b") else "_tray")
    scene.add_geometry(m, node_name=key, geom_name=key)
scene.export("box_sketch.glb")
print("glb written")
