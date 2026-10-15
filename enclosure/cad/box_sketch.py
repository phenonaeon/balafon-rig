"""Balafon control box: parametric clamshell with real Adafruit part models.

Run from this folder (needs powerboost.stl, sparkle.stl, encoder.3mf, oled938.stl from Adafruit_CAD_Parts):
    python box_sketch.py
Writes: fit_report.txt, box_tray.stl, box_lid.stl, box_sketch.glb (for the 3D viewer).

Fastening (2026-10-15): no screws or inserts. Pegs go through each board's holes and the tips are
melted over with a soldering iron (heat-staking).
  closure    4 pairs of Abra 10x5 mm N35 magnets (MAG-N-10X5) in corner columns, sunk RECESS below the
             closing faces to tame the pull, + alignment lip + thumb notch in the front wall
  encoder    4 lid posts with pegs (shaft is plain 6 mm, no panel nut)
  OLED       Adafruit 938 1.3" 128x64, 4 lid posts with pegs, glass up against the lid window
  Sparkle    2 diagonal posts with pegs
  PowerBoost 4 posts with pegs (2.5 mm and 2.3 mm holes)
  18650      Samsung 35E protected button-top in an MPD BH-18650-W holder, CA-glued to the floor
             between printed locating rails
  switch     printed pocket behind the end-wall slot
  pod lead   wall hole + zip-tie anchor
  5 V link   USB-C plug breakout (#5978) wired to PowerBoost 5Vo/GND, plugged into the Sparkle
Layout: holder along the front; Sparkle, USB-C plug and PowerBoost in a row along the back.
"""
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

# ---- box parameters (mm) ------------------------------------------------------------
L, W, H = 118.0, 52.0, 46.0      # outside
WALL, FLOOR = 2.2, 2.2
SPLIT = 32.0                     # tray / lid split; magnet columns start above the holder (fit-checked)
RADIUS = 4.0
STANDOFF = 4.0                   # board underside above the floor (clears underside parts; fit-checked)

POST_R = 2.6                             # post under / over each board hole
PCB_T, STAKE = 1.6, 1.4                  # board thickness; peg length left above the board to melt over
PEG_R = {2.5: 1.05, 2.3: 0.95}           # peg radius for each hole size
MAG_D, MAG_H = 10.3, 5.1                 # Abra MAG-N-10X5 (10.0 x 5.0 +/- 0.1), glued fit
RECESS = 1.0                             # magnet sits this far below each closing face: 2 mm gap per pair
MAG_COL_R = MAG_D / 2 + 1.5              # column around each magnet pocket (1.5 mm wall)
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

# MPD BH-18650-W holder (77.7 x 20.9 x 21.31, datasheet rev G) with a protected 35E inside, along the front.
# Leads leave both ends near the top: 4 mm stubs keep room for the bend.
HL_X, HL_Y = 19.0, WALL + 0.6
HL_L, HL_W, HL_H = 77.7, 20.9, 21.31
holder = box([HL_X, HL_Y, FLOOR + 0.05], [HL_X + HL_L, HL_Y + HL_W, FLOOR + HL_H])
stubs = [box([x0, HL_Y + HL_W / 2 - 1.5, FLOOR + HL_H - 6.0], [x0 + 4.0, HL_Y + HL_W / 2 + 1.5, FLOOR + HL_H - 3.0])
         for x0 in (HL_X - 4.0, HL_X + HL_L)]
parts["18650 in holder"] = trimesh.util.concatenate([holder] + stubs)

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
PB_X, PB_Y = L - WALL - 2.3 - 36.38, W - WALL - 0.6 - 22.86      # back row, against the end wall
PB_Z = FLOOR + STANDOFF
PB_M = turned((-0.28, 0.0), (36.1, 22.86), PB_X, PB_Y, PB_Z)
parts["PowerBoost 1000C"] = place(load("powerboost.stl"), PB_M)
PB_PEGS = [(x, y, 2.5) for x, y in xy(PB_M, [(2.53, 2.57), (2.53, 20.35)])] + \
          [(x, y, 2.3) for x, y in xy(PB_M, [(33.9, 5.13), (33.9, 18.27)])]
PB_USB_Y = xy(PB_M, [(0.0, 11.0)])[0][1]          # micro-USB centre line after turning

# Sparkle Motion Mini (#6160). In Adafruit's CAD the USB-C is on the -x edge (overhangs 1 mm) and the
# NeoPixel terminals on the +x edge. Turned 180 deg: terminals face the pod-lead end, USB-C faces the
# PowerBoost. The CAD has no terminal block, so add one (#6314: 12.4 mm total height).
# Holes 2.5 mm at (2.54,2.54),(2.54,17.15),(27.94,2.67),(27.94,17.08).
SP_X, SP_Y = WALL + 12.0, W - WALL - 2.0 - 19.75
SP_Z = FLOOR + STANDOFF
SP_M = turned((-1.05, 0.0), (30.48, 19.75), SP_X, SP_Y, SP_Z)
tblock = place(box([23.0, 2.9, 1.6], [30.6, 16.9, 12.4 - 2.55]), SP_M)
parts["Sparkle Motion Mini"] = trimesh.util.concatenate([place(load("sparkle.stl"), SP_M), tblock])
# Underside clearance round the holes (hole centre to nearest part): 2.0 / 5.1 at the USB end (2.54, 2.54 / 17.15),
# 4.4 / 7.1 at the terminal end. The terminal-end holes are 0.2 mm from the terminal block, so no room to melt a
# head there: the USB end is staked (thin post where the underside is tight), the terminal end gets a flush
# locating pin on a full post.  (x, y, hole, post radius, stake length)
SP_PEGS = [(x, y, 2.5, r, st) for (x, y), r, st in zip(xy(SP_M, [(2.54, 2.54), (2.54, 17.15), (27.94, 2.67)]),
                                                       (1.9, POST_R, POST_R), (STAKE, STAKE, -0.2))]
SP_USB = xy(SP_M, [(-1.05, 9.5)])[0]                 # USB-C mouth after turning

# USB-C plug breakout (#5978, 24.1 x 14.3 x 3.1) plugged into the Sparkle's USB-C (right end)
parts["USB-C plug (5 V link)"] = box([SP_USB[0] + 0.4, SP_USB[1] - 7.15, SP_Z + 0.2], [SP_USB[0] + 0.4 + 24.1, SP_USB[1] + 7.15, SP_Z + 3.3])

# Rotary encoder (#5880): file has the shaft along -z; flip. Holes 2.5 mm, 20.32 mm square.
ENC_X, ENC_Y = 80.0, (W - 25.4) / 2
ENC_Z = H - FLOOR - 8.5                     # top of the PCB
parts["Rotary encoder"] = place(load("encoder.3mf"), R(np.pi, [1, 0, 0]), T([ENC_X, ENC_Y + 25.4, ENC_Z]))
ENC_HOLES = [(ENC_X + a, ENC_Y + b) for a in (2.54, 22.86) for b in (2.54, 22.86)]
SHAFT = (ENC_X + 12.7, ENC_Y + 12.7)

# 1.3" OLED (#938), Adafruit CAD: PCB 35.56 x 33.02 x 1.57, glass 34.4 x 23 x 2 on the -z face, STEMMA
# sockets on +z. Flipped so the glass faces up and touches the lid's inner face under the window.
# Holes 2.5 mm at (2.54|33.02, 2.54|30.48); they sit outside the glass, so lid posts reach the PCB.
OLED_X, OLED_Y = 20.0, (W - 33.02) / 2
OLED_GLASS_TOP = H - FLOOR - 0.05
OLED_PCB_TOP = OLED_GLASS_TOP - 2.0          # glass-side face of the PCB
OLED_M = T([OLED_X, OLED_Y + 33.02, OLED_PCB_TOP]) @ R(np.pi, [1, 0, 0])
parts["OLED 1.3in"] = place(load("oled938.stl"), OLED_M)
OLED_HOLES = xy(OLED_M, [(a, b) for a in (2.54, 33.02) for b in (2.54, 30.48)])
OLED_GLASS = xy(OLED_M, [(0.58, 5.13), (34.98, 28.13)])

# Slide switch (#805) behind a slot in the right end wall
SW_Y, SW_Z = WALL + 12.0, FLOOR + 6.0      # front of the end wall, past the holder, low: under the corner cone
# E-Switch EG1218 (= Adafruit #805): body 11.6 x 4.0 x 5.4 mm, slider 2 mm (TME / Findchips)
SW_HL, SW_D, SW_HH = 5.8, 4.0, 2.7
parts["Slide switch"] = box([L - WALL - SW_D, SW_Y - SW_HL, SW_Z - SW_HH], [L - WALL, SW_Y + SW_HL, SW_Z + SW_HH])

# 1000 uF capacitor: NOT in the box. It goes across 5V/GND at the first pod (Adafruit best practice),
# because the back-left corner cone needs the space by the terminals.

LID_PARTS = ("Rotary encoder", "OLED 1.3in")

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
col_z0, col_z1 = SPLIT - RECESS - MAG_H - 1.5, SPLIT + RECESS + MAG_H + 1.5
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
    quad = box([mx - MAG_COL_R if mx < L / 2 else mx, my - MAG_COL_R if my < W / 2 else my, col_z0],   # the square
               [mx if mx < L / 2 else mx + MAG_COL_R, my if my < W / 2 else my + MAG_COL_R, col_z0 + 0.01])  # into the walls
    tip = cyl(0.3, 0.01, corner[0], corner[1], col_z0 - reach)
    tray_feats.append(trimesh.util.concatenate([disc, quad, tip]).convex_hull)
    # lid side: run the column up to the lid top so it grows straight off the bed when the lid prints
    lid_feats.append(cyl(MAG_COL_R, H - FLOOR + 0.01 - col_z1, mx, my, col_z1))
    lid_feats.append(box([mx - MAG_COL_R if mx < L / 2 else mx, my - MAG_COL_R if my < W / 2 else my, col_z1],
                         [mx if mx < L / 2 else mx + MAG_COL_R, my if my < W / 2 else my + MAG_COL_R, H - FLOOR + 0.01]))

def peg_post(x, y, hole, face, out, post_r=POST_R, stake=STAKE):
    """Post between a surface and a board, plus a peg through the board's hole.
    out=+1: tray board, face=(floor, board underside), peg points up.
    out=-1: lid board, face=(board top, lid inner face), peg points down."""
    pr = PEG_R[hole]
    if out > 0:
        z0, zb = face
        return U([cyl(post_r, zb - 0.05 - z0, x, y, z0), cyl(pr, PCB_T + stake + 0.05, x, y, zb - 0.05)])
    zb, z1 = face
    return U([cyl(post_r, z1 - zb - 0.05, x, y, zb + 0.05), cyl(pr, PCB_T + STAKE + 0.05, x, y, zb - PCB_T - STAKE)])

for (x, y, h, r, st) in SP_PEGS:
    tray_feats.append(peg_post(x, y, h, (FLOOR - 0.01, SP_Z), +1, post_r=r, stake=st))
for (x, y, h) in PB_PEGS:
    tray_feats.append(peg_post(x, y, h, (FLOOR - 0.01, PB_Z), +1))

# holder: CA glue / tape to the floor; low rails locate it (front wall on one side, a rail behind,
# end stops kept low and short so the leads pass over them)
tray_feats.append(box([HL_X + 12, HL_Y + HL_W + 0.3, FLOOR - 0.01], [HL_X + HL_L - 12, HL_Y + HL_W + 1.5, FLOOR + 4.0]))
for x0 in (HL_X - 1.8, HL_X + HL_L + 0.3):
    tray_feats.append(box([x0, HL_Y + 3.0, FLOOR - 0.01], [x0 + 1.5, HL_Y + HL_W - 3.0, FLOOR + 3.0]))

# switch pocket: a solid block from the floor up to the switch's underside and two side cheeks; the slider
# sits in the wall slot and the body is CA-glued to the block (no ledge above it, so nothing overhangs)
PW = SW_HL + 1.2
tray_feats.append(box([L - WALL - SW_D - 2.0, SW_Y - PW, FLOOR - 0.01], [L - WALL + 0.01, SW_Y + PW, SW_Z - SW_HH - 0.05]))
for y0, y1 in ((SW_Y - PW, SW_Y - SW_HL - 0.1), (SW_Y + SW_HL + 0.1, SW_Y + PW)):
    tray_feats.append(box([L - WALL - SW_D - 2.0, y0, FLOOR - 0.01], [L - WALL + 0.01, y1, SW_Z + SW_HH]))

# zip-tie anchor for the pod lead: a bridge with a 3 x 1.5 mm slot, beside the lead hole
LEAD_Y, LEAD_Z = 31.0, FLOOR + 8.0
anchor = box([WALL + 2.0, LEAD_Y - 5.5, FLOOR - 0.01], [WALL + 7.0, LEAD_Y + 5.5, FLOOR + 5.0])
anchor = D([anchor, box([WALL + 1.0, LEAD_Y - 1.5, FLOOR + 1.5], [WALL + 8.0, LEAD_Y + 1.5, FLOOR + 3.0])])
tray_feats.append(anchor)

# lid: encoder and OLED hang from posts; pegs point down through the boards and are melted over from below
for (x, y) in ENC_HOLES:
    lid_feats.append(peg_post(x, y, 2.5, (ENC_Z, H - FLOOR + 0.01), -1))
for (x, y) in OLED_HOLES:
    lid_feats.append(peg_post(x, y, 2.5, (OLED_PCB_TOP, H - FLOOR + 0.01), -1, post_r=2.2))   # 2.6 touches the glass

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
# stepped back towards the wall (0.35 mm per 0.4 mm) so it is ~45 deg when the lid prints upside down
BRIDGE_H, STEPS = 1.6, 4
rings = []
for i in range(STEPS):
    h, z0, t_in = BRIDGE_H / STEPS, SPLIT + i * BRIDGE_H / STEPS, WALL + LIP_GAP + LIP_T - i * 0.35
    br_out = place(rounded_box(L - 2 * (WALL - 0.3), W - 2 * (WALL - 0.3), h + 0.01, RADIUS - WALL / 2), T([L / 2, W / 2, z0 + h / 2 + 0.005]))
    br_in = place(rounded_box(L - 2 * t_in, W - 2 * t_in, h + 1, RADIUS - WALL), T([L / 2, W / 2, z0 + h / 2]))
    rings.append(D([br_out, br_in]))
lip = U([lip] + rings)

shell = U([shell] + tray_feats + lid_feats)

cuts = [
    cyl(3.6, 10, SHAFT[0], SHAFT[1], H - 6),                                                   # shaft + collar, 7.2 mm
    # OLED window: the glass less a 1.5 mm border (active-area position to confirm on the real panel)
    box([min(g[0] for g in OLED_GLASS) + 1.5, min(g[1] for g in OLED_GLASS) + 1.5, H - FLOOR - 1],
        [max(g[0] for g in OLED_GLASS) - 1.5, max(g[1] for g in OLED_GLASS) - 1.5, H + 1]),
    box([L / 2 - 9, -1, SPLIT - 2.5], [L / 2 + 9, WALL + 0.01, SPLIT + 0.01]),                 # thumb notch to lift the lid
    box([L - WALL - 1, PB_USB_Y - 6.0, PB_Z - 1.0], [L + 1, PB_USB_Y + 6.0, PB_Z + 7.5]),  # micro-USB plug overmold + LEDs
    box([L - WALL - 1, SW_Y - 3.6, SW_Z - 1.4], [L + 1, SW_Y + 3.6, SW_Z + 1.4]),              # slider slot (2 mm slider + travel)
    place(trimesh.creation.cylinder(radius=2.6, height=10, sections=32), R(np.pi / 2, [0, 1, 0]), T([0, LEAD_Y, LEAD_Z])),  # pod lead
]
shell = D([shell] + cuts)

split_lo = box([-50, -50, -50], [L + 50, W + 50, SPLIT])
tray = trimesh.boolean.intersection([shell, split_lo])
lid = U([D([shell, split_lo]), lip])
# pockets open at the closing face; each magnet is glued at the bottom, RECESS below the face
pockets_tray = [cyl(MAG_D / 2, MAG_H + RECESS + 0.01, mx, my, SPLIT - MAG_H - RECESS) for (mx, my) in MAGS]
pockets_lid = [cyl(MAG_D / 2, MAG_H + RECESS + 0.01, mx, my, SPLIT) for (mx, my) in MAGS]
tray = D([tray] + pockets_tray)
lid = D([lid] + pockets_lid)
magnets = {"magnet %d%s" % (i + 1, s): place(trimesh.creation.cylinder(radius=5.0, height=5.0, sections=24), T([mx, my, z]))
           for i, (mx, my) in enumerate(MAGS) for s, z in (("a", SPLIT - RECESS - 2.55), ("b", SPLIT + RECESS + 2.55))}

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
        inside = samples[a][solid.contains(samples[a])]
        if len(inside):
            report.append("CLASH   %-22s x %-4s (%d points inside, around %s..%s)" % (
                a, nm, len(inside), np.round(inside.min(0), 1).tolist(), np.round(inside.max(0), 1).tolist()))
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
report.append("magnets sit %.1f mm below each face: %.1f mm gap per closed pair" % (RECESS, 2 * RECESS))
report.append("hardware: 8 x 10x5 N35 magnets (Abra MAG-N-10X5), CA glue; no screws or inserts (13 pegs to heat-stake + 1 locating pin)")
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
    if len(m.faces) > 9000:                              # keep the viewer file small
        m = m.simplify_quadric_decimation(face_count=9000)
    scene.add_geometry(m, node_name=key, geom_name=key)
for n, m in magnets.items():
    key = "mag_" + n.split()[1] + ("_lid" if n.endswith("b") else "_tray")
    scene.add_geometry(m, node_name=key, geom_name=key)
scene.export("box_sketch.glb")
print("glb written")
