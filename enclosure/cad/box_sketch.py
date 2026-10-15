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

INSERT_HOLE, INSERT_DEPTH = 4.0, 5.2     # M2.5x4 heat-set insert (CNC Kitchen: 4.0 hole, 4.6 OD, 1.6 wall; +1 mm depth)
POST_R = INSERT_HOLE / 2 + 1.6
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
CELL_X0, CELL_Y, CELL_Z = WALL + 3.0, WALL + 5.5 + 9.0, FLOOR + 9.0 + 0.4   # 5.5 mm off the front wall: room for the corner cone
cell = trimesh.creation.cylinder(radius=9.0, height=69.0, sections=64)
parts["18650 cell"] = place(cell, R(np.pi / 2, [0, 1, 0]), T([CELL_X0 + 34.5, CELL_Y, CELL_Z]))

def turned(frame_lo, frame_hi, x0, y0, z0):
    """Matrix that turns a board 180 deg about z and puts its footprint's low corner at (x0, y0)."""
    cx, cy = (frame_lo[0] + frame_hi[0]) / 2, (frame_lo[1] + frame_hi[1]) / 2
    w, d = frame_hi[0] - frame_lo[0], frame_hi[1] - frame_lo[1]
    return T([x0 + w / 2, y0 + d / 2, z0]) @ R(np.pi, [0, 0, 1]) @ T([-cx, -cy, 0])

def xy(m, pts):
    return [tuple(np.round((m @ [x, y, 0, 1])[:2], 3)) for x, y in pts]

# PowerBoost 1000C (#2465). In Adafruit's CAD the micro-USB socket is the 4.3 mm-tall block on the
# -x edge (y 7-15); the battery JST faces +x. Turned 180 deg so micro-USB faces the end wall.
# Holes (frame): 2.5 mm at (2.53,2.57),(2.53,20.35); 2.3 mm at (33.9,5.13),(33.9,18.27).
PB_X, PB_Y = L - WALL - 2.3 - 36.38, WALL + 4.0                  # clear of the front-right corner cone
PB_Z = FLOOR + STANDOFF
PB_M = turned((-0.28, 0.0), (36.1, 22.86), PB_X, PB_Y, PB_Z)
parts["PowerBoost 1000C"] = place(load("powerboost.stl", 9000), PB_M)
PB_SCREWS = xy(PB_M, [(2.53, 2.57), (2.53, 20.35)])
PB_PINS = xy(PB_M, [(33.9, 5.13), (33.9, 18.27)])
PB_USB_Y = xy(PB_M, [(0.0, 11.0)])[0][1]          # micro-USB centre line after turning

# Sparkle Motion Mini (#6160). In Adafruit's CAD the USB-C is on the -x edge (overhangs 1 mm) and the
# NeoPixel terminals on the +x edge. Turned 180 deg: terminals face the pod-lead end, USB-C faces the
# PowerBoost. The CAD has no terminal block, so add one (#6314: 12.4 mm total height).
# Holes 2.5 mm at (2.54,2.54),(2.54,17.15),(27.94,2.67),(27.94,17.08).
SP_X, SP_Y = WALL + 12.0, W - WALL - 2.0 - 19.75
SP_Z = FLOOR + STANDOFF
SP_M = turned((-1.05, 0.0), (30.48, 19.75), SP_X, SP_Y, SP_Z)
tblock = place(box([23.0, 2.9, 1.6], [30.6, 16.9, 12.4 - 2.55]), SP_M)
parts["Sparkle Motion Mini"] = trimesh.util.concatenate([place(load("sparkle.stl", 9000), SP_M), tblock])
# diagonal pair with the most clearance from underside components (5.5 and 4.4 mm; the others are 2.2 and 7.4)
SP_SCREWS = xy(SP_M, [(2.54, 17.15), (27.94, 2.67)])
SP_USB = xy(SP_M, [(-1.05, 9.5)])[0]                 # USB-C mouth after turning

# USB-C plug breakout (#5978, 24.1 x 14.3 x 3.1) plugged into the Sparkle's USB-C (right end)
parts["USB-C plug (5 V link)"] = box([SP_USB[0] + 0.4, SP_USB[1] - 7.15, SP_Z + 0.2], [SP_USB[0] + 0.4 + 24.1, SP_USB[1] + 7.15, SP_Z + 3.3])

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
SW_Y, SW_Z = W / 2 + 11.0, FLOOR + 12.0     # clear of the PowerBoost edge and the corner cone
# E-Switch EG1218 (= Adafruit #805): body 11.6 x 4.0 x 5.4 mm, slider 2 mm (TME / Findchips)
SW_HL, SW_D, SW_HH = 5.8, 4.0, 2.7
parts["Slide switch"] = box([L - WALL - SW_D, SW_Y - SW_HL, SW_Z - SW_HH], [L - WALL, SW_Y + SW_HL, SW_Z + SW_HH])

# 1000 uF capacitor: NOT in the box. It goes across 5V/GND at the first pod (Adafruit best practice),
# because the back-left corner cone needs the space by the terminals.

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
    # 45 deg cone from the column's underside into the corner, so it prints without supports
    corner = (WALL + 0.5 if mx < L / 2 else L - WALL - 0.5, WALL + 0.5 if my < W / 2 else W - WALL - 0.5)
    reach = np.hypot(mx - corner[0], my - corner[1]) + MAG_COL_R
    disc = cyl(MAG_COL_R, 0.01, mx, my, col_z0)
    tip = cyl(0.3, 0.01, corner[0], corner[1], col_z0 - reach)
    tray_feats.append(trimesh.util.concatenate([disc, tip]).convex_hull)
    # lid side: run the column up to the lid top so it grows straight off the bed when the lid prints
    lid_feats.append(cyl(MAG_COL_R, H - FLOOR + 0.01 - col_z1, mx, my, col_z1))
    lid_feats.append(box([mx - MAG_COL_R if mx < L / 2 else mx, my - MAG_COL_R if my < W / 2 else my, col_z1],
                         [mx if mx < L / 2 else mx + MAG_COL_R, my if my < W / 2 else my + MAG_COL_R, H - FLOOR + 0.01]))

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
# solid block from the floor up to the switch's underside (nothing to overhang), and a short
# 3.8 mm retaining ledge above it with a 45 deg chamfer on top so it prints without supports
PW = SW_HL + 1.2
tray_feats.append(box([L - WALL - SW_D - 2.0, SW_Y - PW, FLOOR - 0.01], [L - WALL + 0.01, SW_Y + PW, SW_Z - SW_HH - 0.05]))
ledge = box([L - WALL - SW_D - 0.2, SW_Y - PW, SW_Z + SW_HH + 0.05], [L - WALL + 0.01, SW_Y + PW, SW_Z + SW_HH + 1.8])
chamfer = trimesh.util.concatenate([box([L - WALL - SW_D - 0.2, SW_Y - PW, SW_Z + SW_HH + 1.79], [L - WALL + 0.01, SW_Y + PW, SW_Z + SW_HH + 1.8]),
                                    box([L - WALL - 0.01, SW_Y - PW, SW_Z + SW_HH + 1.8 + SW_D], [L - WALL + 0.01, SW_Y + PW, SW_Z + SW_HH + 1.81 + SW_D])]).convex_hull
tray_feats.append(U([ledge, chamfer]))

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
    lid_feats.append(box([OLED_X - 3.0, y0, rail_z0], [OLED_X + 29.2, y1, H - FLOOR + 0.01]))  # side wall (full rail length)
    lid_feats.append(box([OLED_X, lip0, rail_z0], [OLED_X + 29.2, lip1, rail_z0 + 1.2]))     # lip under PCB edge
lid_feats.append(box([OLED_X + 29.4, OLED_Y - 2.2, rail_z0], [OLED_X + 31.4, OLED_Y + 28.9, H - FLOOR + 0.01]))  # end stop
for (y0, y1) in ((OLED_Y - 2.2, OLED_Y + 1.2), (OLED_Y + 25.5, OLED_Y + 28.9)):        # entry: rails run on, then a
    lid_feats.append(box([OLED_X - 3.0, y0, rail_z0], [OLED_X - 0.2, y1, rail_z0 + 1.2]))  # 0.6 mm bump the PCB clicks
    lid_feats.append(box([OLED_X - 1.4, y0, rail_z0 + 1.2], [OLED_X - 0.2, y1, rail_z0 + 1.8]))  # past (rails flex)

# alignment lip: a ring inside the tray wall, hanging below the split, notched round the magnet columns
lip_out = place(rounded_box(L - 2 * (WALL + LIP_GAP), W - 2 * (WALL + LIP_GAP), LIP_H, RADIUS - WALL / 2), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
lip_in = place(rounded_box(L - 2 * (WALL + LIP_GAP + LIP_T), W - 2 * (WALL + LIP_GAP + LIP_T), LIP_H + 1, RADIUS - WALL), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
def col_footprint(mx, my, grow, z0, h):
    return U([cyl(MAG_COL_R + grow, h, mx, my, z0),
              box([(mx - MAG_COL_R - grow) if mx < L / 2 else mx, (my - MAG_COL_R - grow) if my < W / 2 else my, z0],
                  [mx if mx < L / 2 else (mx + MAG_COL_R + grow), my if my < W / 2 else (my + MAG_COL_R + grow), z0 + h])])
lip = D([lip_out, lip_in] + [col_footprint(mx, my, 0.4, SPLIT - LIP_H - 1, LIP_H + 2) for (mx, my) in MAGS]
        + [box([L - WALL - SW_D - 1.0, SW_Y - SW_HL - 2.0, SPLIT - LIP_H - 1], [L, SW_Y + SW_HL + 2.0, SPLIT + 0.01])])   # notch over the switch pocket
# the lip sits 0.2 mm inside the tray wall, so on its own it touches nothing: a ring just above the
# split, overlapping the lid wall, ties it on (found by the one-body check)
BRIDGE_H = 1.6
br_out = place(rounded_box(L - 2 * (WALL - 0.3), W - 2 * (WALL - 0.3), BRIDGE_H, RADIUS - WALL / 2), T([L / 2, W / 2, SPLIT + BRIDGE_H / 2]))
br_in = place(rounded_box(L - 2 * (WALL + LIP_GAP + LIP_T), W - 2 * (WALL + LIP_GAP + LIP_T), BRIDGE_H + 1, RADIUS - WALL), T([L / 2, W / 2, SPLIT + BRIDGE_H / 2]))
lip = U([lip, D([br_out, br_in])])

shell = U([shell] + tray_feats + lid_feats)

cuts = [
    cyl(3.6, 10, SHAFT[0], SHAFT[1], H - 6),                                                   # shaft + collar, 7.2 mm
    box([OLED_X + 3.5, OLED_Y + 5.5, H - 6], [OLED_X + 25.7, OLED_Y + 21.5, H + 1]),           # OLED window
    box([OLED_X + 1.1, OLED_Y + 3.8, OLED_PCB_TOP - 0.01], [OLED_X + 28.1, OLED_Y + 23.2, H - FLOOR + 0.6]),  # glass recess
    box([L - WALL - 1, PB_USB_Y - 6.0, PB_Z - 1.0], [L + 1, PB_USB_Y + 6.0, PB_Z + 7.5]),  # micro-USB plug overmold + LEDs
    box([L - WALL - 1, SW_Y - 3.6, SW_Z - 1.4], [L + 1, SW_Y + 3.6, SW_Z + 1.4]),              # slider slot (2 mm slider + travel)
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
    n_bodies = len(solid.split(only_watertight=False))
    assert n_bodies == 1, "%s is %d separate pieces; a floating feature would fall off the print" % (nm, n_bodies)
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
