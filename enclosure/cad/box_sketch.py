"""Balafon control box: parametric clamshell with real Adafruit part models.

Run from this folder (needs powerboost.stl, sparkle.stl, encoder.3mf, oled938.stl from Adafruit_CAD_Parts):
    python box_sketch.py
Writes: fit_report.txt, box_tray.stl, box_lid.stl, box_sketch.glb (for the 3D viewer).
Every build runs the acceptance checks (fit, one body, magnet-slot clearance, overhang scan, piezo saddle
clearance, earbud-jack outside zones). If any fails, fit_report.txt lists it, nothing else is written and the script exits non-zero.

Fastening (draft 6, 2026-10-16; draft 5 2026-10-15): no screws or inserts.
  closure    4 pairs of Abra 10x5 mm N35 magnets (MAG-N-10X5), slid into slots from inside the box behind a
             1.5 mm printed skin on each closing face and epoxied (closing pushes each magnet into its skin
             instead of pulling it out of a pocket); 3 mm gap per pair. Alignment lip + thumb notch
  Sparkle    3 locating pins + 4 snap hooks (2 on the front edge, 2 thin ones on the back edge)
  PowerBoost 4 locating pins + 3 snap hooks (left edge, 2 on the front edge)
  encoder    4 lid posts with pegs, heat-staked (melted over with a soldering iron); shaft is plain 6 mm
  OLED       Adafruit 938 1.3" 128x64, 4 lid posts with pegs, heat-staked, glass up against the lid window
  piezo      TDK PS1240P02BT on its side in a printed saddle against the left end wall, 5 sound holes; glued
  18650      Samsung 35E protected button-top in an MPD BH-18650-W holder, CA-glued to the floor
             between printed locating rails
  switch     glued to a printed block behind the end-wall slot
  pod lead   wall hole + zip-tie anchor
  earbud     Switchcraft 35RM3LS panel jack (SC2589-ND) in the tray's back wall at x 66, z 19: flange inside on a
             3.0 mm pad (dia 18), steel washer + hex nut outside, dia 10.1 teardrop hole (point up); two ribs under
             the flange key the sleeve lug. Open J cord hook outside the back wall at x 26 (4 mm opening)
  5 V link   USB-C plug breakout (#5978) wired to PowerBoost 5Vo/GND, plugged into the Sparkle
Layout: holder along the front; Sparkle, USB-C plug and PowerBoost in a row along the back; vents over the PowerBoost;
earbud jack in the back wall above the USB-C plug. Draft 6 widens the box 52 -> 55 so the jack body clears the holder:
everything tied to the back wall (back row, its pins and hooks, vents, OLED/encoder centring) moved +3 in y; the
front-referenced features (holder and rails, piezo, switch, pod-lead hole, zip anchor) stay.
Facts behind the numbers: tasks/survey_box.md (enclosure/cad/survey.py on draft 4), tasks/survey_jack.md (jack),
tasks/survey_jack_spots.md (where it fits).
"""
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

# ---- box parameters (mm) ------------------------------------------------------------
L, W, H = 118.0, 55.0, 46.0      # outside (draft 6: W 52 -> 55 for the earbud jack)
WALL, FLOOR = 2.2, 2.2
SPLIT = 32.0                     # tray / lid split; magnet columns start above the holder (fit-checked)
RADIUS = 4.0
STANDOFF = 4.0                   # board underside above the floor (clears underside parts; fit-checked)

POST_R = 2.6                             # post under / over each board hole
PEG_R = {2.5: 1.15, 2.3: 1.05}           # peg / pin radius for each hole size
SP_T, PB_T, ENC_T, OLED_T = 1.99, 1.57, 1.57, 1.57   # PCB thickness of each board (measured in the CAD, survey 1)
PIN_DROP = 0.5                           # locating pins stop this far below the board top (hooks hold the board down)
ENC_STAKE, OLED_STAKE = 1.2, 2.5         # peg length left below a lid board to melt over (encoder: tip stays 0.5 above the split)
MAG_D, MAG_H = 10.3, 5.2                 # magnet slot section for Abra MAG-N-10X5 (10.0 x 5.0 +/- 0.1)
SKIN, MAG_FLOOR = 1.5, 1.5               # printed skin between each magnet and its closing face; floor under the tray slot
MAG_COL_R = MAG_D / 2 + 1.5              # column round each magnet slot (1.5 mm wall)
LIP_T, LIP_H, LIP_GAP = 1.2, 2.0, 0.2    # alignment lip on the lid
# Snap hooks: a beam standing HOOK_GAP outside the PCB edge, from the floor to HOOK_ABOVE over the PCB top, and a lip
# reaching `lip` in from the beam's inner face (so it covers lip - HOOK_GAP of the board). The lip's top slopes back to
# the beam top, so the board pushes the hook out on its way in.
HOOK_W, HOOK_GAP, HOOK_ABOVE = 5.0, 0.2, 1.5
OVERHANG_NZ = 0.72                       # a face whose normal points down more than this (about 44 deg) is an overhang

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

def xcyl(r, x0, x1, y, z, sections=32):
    """Cylinder along x."""
    return place(trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=sections), R(np.pi / 2, [0, 1, 0]),
                 T([(x0 + x1) / 2, y, z]))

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

def outline(m, lo, hi):
    """World (x0, y0, x1, y1) of a board's PCB outline, from its frame outline."""
    p = np.array(xy(m, [lo, hi]))
    return (*p.min(0), *p.max(0))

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
PB_PCB = outline(PB_M, (0.02, 0.0), (36.06, 22.86))   # x 77.16..113.20, y 29.34..52.20

# Sparkle Motion Mini (#6160). In Adafruit's CAD the USB-C is on the -x edge (overhangs 1 mm) and the
# NeoPixel terminals on the +x edge. Turned 180 deg: terminals face the pod-lead end, USB-C faces the
# PowerBoost. The CAD has no terminal block, so add one (#6314: 12.4 mm total height).
# Holes 2.5 mm at (2.54,2.54),(2.54,17.15),(27.94,2.67),(27.94,17.08).
SP_X, SP_Y = WALL + 12.0, W - WALL - 2.0 - 19.75
SP_Z = FLOOR + STANDOFF
SP_M = turned((-1.05, 0.0), (30.48, 19.75), SP_X, SP_Y, SP_Z)
tblock = place(box([23.0, 2.9, 1.6], [30.6, 16.9, 12.4 - 2.55]), SP_M)
parts["Sparkle Motion Mini"] = trimesh.util.concatenate([place(load("sparkle.stl"), SP_M), tblock])
# Underside clearance round the holes (hole centre to nearest part): 2.0 / 5.1 at the USB end, 4.4 / 7.1 at the
# terminal end, so the post under the USB-end hole by the tight spot is thin. The terminal-end holes are 0.2 mm
# from the terminal block, so nothing can stand above them: all Sparkle pins stop below the board top and the
# hooks hold it down.  (x, y, hole, post radius)
SP_PEGS = [(x, y, 2.5, r) for (x, y), r in zip(xy(SP_M, [(2.54, 2.54), (2.54, 17.15), (27.94, 2.67)]), (1.9, POST_R, POST_R))]
SP_USB = xy(SP_M, [(-1.05, 9.5)])[0]                 # USB-C mouth after turning
SP_PCB = outline(SP_M, (0.01, 0.0), (30.47, 19.74))  # x 14.21..44.67, y 31.06..50.80

# USB-C plug breakout (#5978, 24.1 x 14.3 x 3.1) plugged into the Sparkle's USB-C (right end)
parts["USB-C plug (5 V link)"] = box([SP_USB[0] + 0.4, SP_USB[1] - 7.15, SP_Z + 0.2], [SP_USB[0] + 0.4 + 24.1, SP_USB[1] + 7.15, SP_Z + 3.3])

# Rotary encoder (#5880): file has the shaft along -z; flip. Holes 2.5 mm, 20.32 mm square.
# x 77 (draft 4: 80) keeps the right-hand posts and the PCB out of the right lid magnet slots.
ENC_X, ENC_Y = 77.0, (W - 25.4) / 2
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

# Piezo TDK PS1240P02BT (datasheet: dia 12.2 +/- 0.5 x 6.5 +/- 0.5, two pins 5 mm apart on the back). On its side,
# sound port against the left end wall, between the front-left cone and the zip-tie anchor (survey 5, best spot).
# It rests on the floor, so its centre is half a diameter up (the survey's 11.9 mm body put it at z 8.2).
PZ_D, PZ_L, PZ_PIN = 12.2, 6.5, 4.0
PZ_Y, PZ_Z = 15.4, FLOOR + PZ_D / 2 + 0.05
PZ_X0 = WALL + 0.05                        # sound face
parts["Piezo PS1240"] = trimesh.util.concatenate(
    [xcyl(PZ_D / 2, PZ_X0, PZ_X0 + PZ_L, PZ_Y, PZ_Z)] +
    [box([PZ_X0 + PZ_L, PZ_Y + s * 2.5 - 0.35, PZ_Z - 0.35], [PZ_X0 + PZ_L + PZ_PIN, PZ_Y + s * 2.5 + 0.35, PZ_Z + 0.35]) for s in (-1, 1)])

# Earbud jack Switchcraft 35RM3LS (rear panel mount; customer drawing 35RM3_Series rev A, survey_jack.md): flange
# dia 12.7 x 1.8 inside against the pad, body dia 8.4, solder lugs within dia 12.7; the whole jack reaches JK_DEPTH
# behind the wall's outer face (drawing: 11.2 body + 12.7 lugs behind the flange's panel face = 23.9, so 27 from the
# outer face of a 3.0 wall leaves 0.1 spare), plus 2 mm of wire room behind the lugs. Axis along y; only the inside
# is modelled (thread, washer and nut are outside: see the outside-zone check).
JK_X, JK_Z = 66.0, 19.0                    # hole centre (survey_jack_spots: window x 58..74, z 17.5..20)
JK_WALL, JK_PAD_R = 3.0, 9.0               # wall at the jack (pad thickened inward), pad dia 18
JK_HOLE_R = 10.1 / 2                       # dia 9.91 recommended, modelled 10.1 (ream to 10)
JK_FL_R, JK_FL_T, JK_BODY_R, JK_LUG_R = 12.7 / 2, 1.8, 8.4 / 2, 12.7 / 2
JK_DEPTH, JK_LUG_L, JK_WIRE = 27.0, 12.7, 2.0
JK_PAD_Y = W - JK_WALL                     # pad's inner face, where the flange bears
JK_TIP_Y = W - JK_DEPTH                    # end of the lugs
def ycyl(r, y0, y1, x, z, sections=32):
    """Cylinder along y."""
    return place(trimesh.creation.cylinder(radius=r, height=y1 - y0, sections=sections), R(np.pi / 2, [1, 0, 0]),
                 T([x, (y0 + y1) / 2, z]))
parts["Earbud jack"] = trimesh.util.concatenate([
    ycyl(JK_FL_R, JK_PAD_Y - 0.05 - JK_FL_T, JK_PAD_Y - 0.05, JK_X, JK_Z),                       # flange
    ycyl(JK_BODY_R, JK_TIP_Y + JK_LUG_L - 0.01, JK_PAD_Y - 0.05 - JK_FL_T + 0.01, JK_X, JK_Z),   # body
    ycyl(JK_LUG_R, JK_TIP_Y - JK_WIRE, JK_TIP_Y + JK_LUG_L, JK_X, JK_Z)])                        # lugs + wire room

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
CORNERS = ("front-left", "front-right", "back-left", "back-right")
# Magnet slots: a disc at the column centre plus a channel out through the column's inner side, so a magnet slides
# in from inside the box (magnets go in before the boards). Directions (deg, 0 = +x, 90 = +y) along the corner
# diagonal toward the box centre, inside each corner's free fan (survey 6). The lid's right-hand slots run along the
# right wall instead (90 / 270, the edge of their fans): on the diagonal, encoder posts 3 and 4 stand 2.3 mm past
# the mouth even with the encoder at x 77, too close to lay a magnet down; along the wall the run is clear to the
# next column (21 mm), which is what the encoder shift was for (survey 6, found by the slot check).
SLOT_DIRS = {"tray": (45, 135, 315, 225), "lid": (45, 90, 315, 270)}
SLOT_Z = {"tray": SPLIT - SKIN - MAG_H, "lid": SPLIT + SKIN}           # slot bottoms: 25.3 / 33.5
col_z0, col_z1 = SLOT_Z["tray"] - MAG_FLOOR, SLOT_Z["lid"] + MAG_H + MAG_FLOOR
tray_feats, lid_feats = [], []

def quad(mx, my, grow, z0, z1):
    """The square between a column centre and its corner walls."""
    return box([(mx - MAG_COL_R - grow) if mx < L / 2 else mx, (my - MAG_COL_R - grow) if my < W / 2 else my, z0],
               [mx if mx < L / 2 else (mx + MAG_COL_R + grow), my if my < W / 2 else (my + MAG_COL_R + grow), z1])

for (mx, my) in MAGS:                                    # magnet columns, fused to the corner walls
    tray_feats.append(U([cyl(MAG_COL_R, col_z1 - col_z0, mx, my, col_z0), quad(mx, my, 0, col_z0, col_z1)]))
    # 45 deg cone from the column's underside into the corner, so it prints without supports
    corner = (WALL + 0.5 if mx < L / 2 else L - WALL - 0.5, WALL + 0.5 if my < W / 2 else W - WALL - 0.5)
    reach = np.hypot(mx - corner[0], my - corner[1]) + MAG_COL_R
    tip = cyl(0.3, 0.01, corner[0], corner[1], col_z0 - reach)
    tray_feats.append(trimesh.util.concatenate([cyl(MAG_COL_R, 0.01, mx, my, col_z0), quad(mx, my, 0, col_z0, col_z0 + 0.01), tip]).convex_hull)
    # lid side: run the column up to the lid top so it grows straight off the bed when the lid prints
    lid_feats.append(cyl(MAG_COL_R, H - FLOOR + 0.01 - col_z1, mx, my, col_z1))
    lid_feats.append(quad(mx, my, 0, col_z1, H - FLOOR + 0.01))

def peg_post(x, y, hole, face, out, pcb_t, stake, post_r=POST_R):
    """Post between a surface and a board, plus a peg through the board's hole.
    out=+1: tray board, face=(floor, board underside), peg points up.
    out=-1: lid board, face=(board top, lid inner face), peg points down.
    stake = peg length past the board's far face (negative: a locating pin that stops inside the hole)."""
    pr = PEG_R[hole]
    if out > 0:
        z0, zb = face
        return U([cyl(post_r, zb - 0.05 - z0, x, y, z0), cyl(pr, pcb_t + stake + 0.05, x, y, zb - 0.05)])
    zb, z1 = face
    return U([cyl(post_r, z1 - zb - 0.05, x, y, zb + 0.05), cyl(pr, pcb_t + stake + 0.05, x, y, zb - pcb_t - stake)])

for (x, y, h, r) in SP_PEGS:
    tray_feats.append(peg_post(x, y, h, (FLOOR - 0.01, SP_Z), +1, SP_T, -PIN_DROP, post_r=r))
for (x, y, h) in PB_PEGS:
    tray_feats.append(peg_post(x, y, h, (FLOOR - 0.01, PB_Z), +1, PB_T, -PIN_DROP))

def hook(axis, edge, out, at, top, beam, lip):
    """Snap hook on a tray board's edge. axis 0: the edge is the line x = edge, 1: y = edge; out = +1/-1, the
    side the board's outside is on; at = hook centre along the edge; top = PCB top z. Returns (beam, lip)."""
    def pt(u, t, z):                                     # u = distance out from the edge line, t = along it
        p = [0.0, 0.0, z]
        p[axis], p[1 - axis] = edge + out * u, t
        return p
    lo, hi = pt(HOOK_GAP, at - HOOK_W / 2, FLOOR - 0.01), pt(HOOK_GAP + beam, at + HOOK_W / 2, top + HOOK_ABOVE)
    b = box(np.minimum(lo, hi), np.maximum(lo, hi))
    prof = [(HOOK_GAP + 0.01, top + 0.05), (HOOK_GAP - lip, top + 0.05), (HOOK_GAP - lip, top + 0.45), (HOOK_GAP + 0.01, top + HOOK_ABOVE)]
    l = trimesh.convex.convex_hull([pt(u, t, z) for u, z in prof for t in (at - HOOK_W / 2, at + HOOK_W / 2)])
    return b, l

# (name, axis, edge line, outward side, centre along the edge, PCB top, beam, lip). Spots from survey 3: free of
# parts and with room behind the beam to flex. The Sparkle's back edge is 2 mm from the wall, so its hooks are thin.
SP_TOP, PB_TOP = SP_Z + SP_T, PB_Z + PB_T
HOOKS = [("Sparkle front 1", 1, SP_PCB[1], -1, 19.0, SP_TOP, 1.4, 0.7),
         ("Sparkle front 2", 1, SP_PCB[1], -1, 39.0, SP_TOP, 1.4, 0.7),
         ("Sparkle back 1", 1, SP_PCB[3], +1, 18.0, SP_TOP, 1.0, 0.5),
         ("Sparkle back 2", 1, SP_PCB[3], +1, 39.0, SP_TOP, 1.0, 0.5),
         ("PowerBoost left", 0, PB_PCB[0], -1, PB_PCB[1] + 11.16, PB_TOP, 1.4, 0.7),   # y 37.5 on draft 5
         ("PowerBoost front 1", 1, PB_PCB[1], -1, 92.0, PB_TOP, 1.4, 0.7),
         ("PowerBoost front 2", 1, PB_PCB[1], -1, 109.7, PB_TOP, 1.4, 0.7)]
hook_lips = {}
for (nm, axis, edge, out, at, top, beam, lip) in HOOKS:
    b, l = hook(axis, edge, out, at, top, beam, lip)
    tray_feats += [b, l]
    hook_lips[nm] = (l, axis, lip)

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
ZIP_SLOT = ([WALL + 1.0, LEAD_Y - 1.5, FLOOR + 1.5], [WALL + 8.0, LEAD_Y + 1.5, FLOOR + 3.0])
anchor = box([WALL + 2.0, LEAD_Y - 5.5, FLOOR - 0.01], [WALL + 7.0, LEAD_Y + 5.5, FLOOR + 5.0])
anchor = D([anchor, box(*ZIP_SLOT)])
tray_feats.append(anchor)

# piezo saddle: two cheeks from the floor up to the piezo's centre line, fused to the end wall, holding the body in
# a half-round seat (0.3 mm clearance for the +/-0.5 tolerance; glue it in). Shorter than the body, so the pins and
# their wires stay free at the back.
SEAT_R = PZ_D / 2 + 0.3
saddle = D([box([WALL - 0.01, PZ_Y - SEAT_R - 1.5, FLOOR - 0.01], [PZ_X0 + PZ_L - 1.0, PZ_Y + SEAT_R + 1.5, PZ_Z]),
            xcyl(SEAT_R, WALL - 1.0, PZ_X0 + PZ_L, PZ_Y, PZ_Z)])
tray_feats.append(saddle)

def hull(pts):
    return trimesh.convex.convex_hull(np.array(pts, float))

def disc_xz(cx, cz, r, n=64):
    """Circle in the xz plane; n divisible by 8 puts vertices at the 45 deg tangent points of a teardrop."""
    return [(cx + r * np.cos(a), cz + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def y_prism(prof_xz, y0, y1):
    return hull([(x, y, z) for x, z in prof_xz for y in (y0, y1)])

# earbud jack pad: dia 18 on the inside of the back wall making it JK_WALL thick, with a 45 deg chin below (a teardrop
# pointing down) so its underside prints without support
jack_pad = y_prism(disc_xz(JK_X, JK_Z, JK_PAD_R) + [(JK_X, JK_Z - JK_PAD_R * np.sqrt(2))], JK_PAD_Y, W - WALL + 0.01)
tray_feats.append(jack_pad)
# anti-rotation: two ribs at 6 o'clock, radius 6.8..9 (outside the flange), RIB_GAP apart, RIB_PROUD proud of the pad;
# the sleeve lug is bent into the gap. Their undersides run down to the wall at 45 deg (no overhang).
RIB_R0, RIB_R1, RIB_GAP, RIB_T, RIB_PROUD = 6.8, 9.0, 1.2, 1.2, 3.0
rib_yz = [(W - WALL + 0.01, JK_Z - RIB_R0), (JK_PAD_Y - RIB_PROUD, JK_Z - RIB_R0), (JK_PAD_Y - RIB_PROUD, JK_Z - RIB_R1),
          (W - WALL + 0.01, JK_Z - RIB_R1 - (W - WALL + 0.01 - (JK_PAD_Y - RIB_PROUD)))]
jack_ribs = [hull([(x, y, z) for y, z in rib_yz for x in (x0, x0 + s * RIB_T)])
             for x0, s in ((JK_X - RIB_GAP / 2, -1), (JK_X + RIB_GAP / 2, 1))]
tray_feats += jack_ribs

# cord hook: an open J (plan view) on the outside of the back wall, extruded straight up from the bed (z 0..HK_H), so
# it has no overhang. Stem on the lead-end side, arm parallel to the wall, tip turned back toward the wall leaving a
# HK_OPEN gap that faces the jack. Plan corners chamfered HK_CH so the cord doesn't snag.
HK_X, HK_H, HK_IN, HK_OPEN, HK_T, HK_CH = 26.0, 10.0, 5.0, 4.0, 1.6, 0.6   # channel HK_IN x HK_IN, walls HK_T
def chamfered_rect(x0, x1, y0, y1, corners):
    """Plan rectangle, extruded z 0..HK_H, with the named corners ('x0y1', ...) cut at 45 deg by HK_CH."""
    pts = []
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        key = ("x0" if cx == x0 else "x1") + ("y0" if cy == y0 else "y1")
        pts += [(cx + dx * HK_CH, cy), (cx, cy + dy * HK_CH)] if key in corners else [(cx, cy)]
    return hull([(x, y, z) for x, y in pts for z in (0.0, HK_H)])
hx0, hx1, hy1 = HK_X - HK_IN / 2, HK_X + HK_IN / 2, W + HK_IN
cord_hook = U([chamfered_rect(hx0 - HK_T, hx0, W - 0.5, hy1 + HK_T, ("x0y1",)),                       # stem
               chamfered_rect(hx0 - HK_T, hx1 + HK_T, hy1, hy1 + HK_T, ("x0y1", "x1y1")),             # arm
               chamfered_rect(hx1, hx1 + HK_T, W + HK_OPEN, hy1 + HK_T, ("x0y0", "x1y0", "x1y1"))])   # tip
tray_feats.append(cord_hook)

# lid: encoder and OLED hang from posts; pegs point down through the boards and are melted over from below
for (x, y) in ENC_HOLES:
    lid_feats.append(peg_post(x, y, 2.5, (ENC_Z, H - FLOOR + 0.01), -1, ENC_T, ENC_STAKE))
for (x, y) in OLED_HOLES:
    lid_feats.append(peg_post(x, y, 2.5, (OLED_PCB_TOP, H - FLOOR + 0.01), -1, OLED_T, OLED_STAKE, post_r=2.2))  # glass at r 2.35

# alignment lip: a ring inside the tray wall, hanging below the split, notched round the magnet columns
lip_out = place(rounded_box(L - 2 * (WALL + LIP_GAP), W - 2 * (WALL + LIP_GAP), LIP_H, RADIUS - WALL / 2), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
lip_in = place(rounded_box(L - 2 * (WALL + LIP_GAP + LIP_T), W - 2 * (WALL + LIP_GAP + LIP_T), LIP_H + 1, RADIUS - WALL), T([L / 2, W / 2, SPLIT - LIP_H / 2]))
def col_footprint(mx, my, grow, z0, h):
    return U([cyl(MAG_COL_R + grow, h, mx, my, z0), quad(mx, my, grow, z0, z0 + h)])
lip = D([lip_out, lip_in] + [col_footprint(mx, my, 0.4, SPLIT - LIP_H - 1, LIP_H + 2) for (mx, my) in MAGS]
        + [box([L - WALL - SW_D - 1.0, SW_Y - SW_HL - 2.0, SPLIT - LIP_H - 1], [L, SW_Y + SW_HL + 2.0, SPLIT + 0.01])])   # notch over the switch pocket
# the lip sits 0.2 mm inside the tray wall, so on its own it touches nothing: a ring just above the
# split, overlapping the lid wall, ties it on (found by the one-body check)
# stepped back towards the wall (0.35 mm per 0.4 mm) so it is ~45 deg when the lid prints upside down
BRIDGE_H, STEPS, STEP_IN = 1.6, 4, 0.35
rings = []
for i in range(STEPS):
    h, z0, t_in = BRIDGE_H / STEPS, SPLIT + i * BRIDGE_H / STEPS, WALL + LIP_GAP + LIP_T - i * STEP_IN
    br_out = place(rounded_box(L - 2 * (WALL - 0.3), W - 2 * (WALL - 0.3), h + 0.01, RADIUS - WALL / 2), T([L / 2, W / 2, z0 + h / 2 + 0.005]))
    br_in = place(rounded_box(L - 2 * t_in, W - 2 * t_in, h + 1, RADIUS - WALL), T([L / 2, W / 2, z0 + h / 2]))
    rings.append(D([br_out, br_in]))
lip = U([lip] + rings)

shell = U([shell] + tray_feats + lid_feats)

# vents over the PowerBoost (a venting cell must not pressurise the box), clear of the back-right column (x >= 102.5);
# 3.7 mm in from the back face (y 42.3..48.3 on draft 5)
VENTS = [box([x0, W - 9.7, H - FLOOR - 0.5], [x0 + 2.5, W - 3.7, H + 1]) for x0 in (81.0, 86.0, 91.0, 96.0)]
cut_named = {
    "shaft hole": cyl(3.6, 10, SHAFT[0], SHAFT[1], H - 6),                                       # shaft + collar, 7.2 mm
    # OLED window: the glass less a 1.5 mm border (active-area position to confirm on the real panel)
    "OLED window": box([min(g[0] for g in OLED_GLASS) + 1.5, min(g[1] for g in OLED_GLASS) + 1.5, H - FLOOR - 1],
                       [max(g[0] for g in OLED_GLASS) - 1.5, max(g[1] for g in OLED_GLASS) - 1.5, H + 1]),
    "thumb notch": box([L / 2 - 9, -1, SPLIT - 2.5], [L / 2 + 9, WALL + 0.01, SPLIT + 0.01]),    # to lift the lid
    "micro-USB port": box([L - WALL - 1, PB_USB_Y - 6.0, PB_Z - 1.0], [L + 1, PB_USB_Y + 6.0, PB_Z + 7.5]),  # plug overmold + LEDs
    "slider slot": box([L - WALL - 1, SW_Y - 3.6, SW_Z - 1.4], [L + 1, SW_Y + 3.6, SW_Z + 1.4]),  # 2 mm slider + travel
    "pod-lead hole": xcyl(2.6, -5, 5, LEAD_Y, LEAD_Z),
    # earbud jack: dia 10.1 teardrop, point up (45 deg roof), through the pad and wall
    "jack hole": y_prism(disc_xz(JK_X, JK_Z, JK_HOLE_R) + [(JK_X, JK_Z + JK_HOLE_R * np.sqrt(2))], JK_PAD_Y - 1, W + 1),
    # 5 x 1.6 mm sound holes in a cross over the piezo's sound port
    "piezo sound holes": U([xcyl(0.8, -1, WALL + 0.01, PZ_Y + dy, PZ_Z + dz, sections=16)
                            for dy, dz in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3))]),
}
cuts = list(cut_named.values()) + VENTS
shell = D([shell] + cuts)

split_lo = box([-50, -50, -50], [L + 50, W + 50, SPLIT])
tray = trimesh.boolean.intersection([shell, split_lo])
lid = U([D([shell, split_lo]), lip])

def channel(mx, my, deg, z0, run):
    """Slot disc at the column centre plus a MAG_D-wide channel running `run` from the centre along deg."""
    return U([cyl(MAG_D / 2, MAG_H, mx, my, z0),
              place(box([0, -MAG_D / 2, z0], [run, MAG_D / 2, z0 + MAG_H]), R(np.radians(deg), [0, 0, 1]), T([mx, my, 0]))])

# the slot is cut 0.5 mm past the column's inner face (the channel leaves the r MAG_COL_R column there)
slots = {half: [channel(mx, my, SLOT_DIRS[half][i], SLOT_Z[half], MAG_COL_R + 0.5) for i, (mx, my) in enumerate(MAGS)]
         for half in ("tray", "lid")}
tray = D([tray] + slots["tray"])
lid = D([lid] + slots["lid"])
# magnets pressed against their skins (0.05 mm gaps so the fit check sees them clear)
magnets = {"magnet %d%s" % (i + 1, s): cyl(5.0, 5.0, mx, my, z, sections=24)
           for i, (mx, my) in enumerate(MAGS) for s, z in (("a", SPLIT - SKIN - 5.05), ("b", SPLIT + SKIN + 0.05))}

# ---- checks ---------------------------------------------------------------------------
# Every check writes its result to the report; anything that can't be checked raises, nothing is skipped.
report, fails = [], []
def fail(s):
    fails.append(s)
    report.append(s)

# (a1) watertight and one body each
for nm, solid in (("tray", tray), ("lid", lid)):
    assert solid.is_watertight, nm + " is not watertight"
    n_bodies = len(solid.split(only_watertight=False))
    if n_bodies != 1:
        fail("FAIL    %s is %d separate pieces; a floating feature would fall off the print" % (nm, n_bodies))

# (a2) fit: parts (and magnets) vs each other, and vs the printed tray and lid (walls, posts, hooks, rails, lip,
# columns). Sampled surface points tested for containment in watertight solids.
fit = dict(parts, **magnets)
names = list(fit)
samples = {n: fit[n].sample(5000) for n in names}
hulls = {n: fit[n].convex_hull for n in names}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if not (hulls[a].bounds[0] <= hulls[b].bounds[1]).all() or not (hulls[b].bounds[0] <= hulls[a].bounds[1]).all():
            continue                                     # bounding boxes apart: can't touch
        k = int(hulls[b].contains(samples[a]).sum()) + int(hulls[a].contains(samples[b]).sum())
        if k:
            fail("CLASH   %-22s x %-22s (%d points)" % (a, b, k))
for a in names:
    for nm, solid in (("tray", tray), ("lid", lid)):
        p = samples[a]
        p = p[((p >= solid.bounds[0]) & (p <= solid.bounds[1])).all(1)]   # only points that could be inside (ray tests are slow)
        inside = p[solid.contains(p)] if len(p) else p
        if len(inside):
            fail("CLASH   %-22s x %-4s (%d points inside, around %s..%s)" % (
                a, nm, len(inside), np.round(inside.min(0), 1).tolist(), np.round(inside.max(0), 1).tolist()))
k = int(tray.contains(lid.sample(20000)).sum())
if k:
    fail("CLASH   lid x tray when closed (%d points)" % k)
for a in names:
    lo, hi = fit[a].bounds
    if a != "Rotary encoder" and not ((lo >= [WALL - .01, WALL - .01, FLOOR - .01]).all() and (hi <= [L - WALL + .01, W - WALL + .01, H - FLOOR + .01]).all()):
        fail("OUTSIDE %-22s %s" % (a, np.round(fit[a].bounds, 1).tolist()))
if not fails:
    report.append("OK: no part or magnet touches another, the tray or the lid; lid and tray don't overlap when closed; each half is one body")

# (b) magnet slots: each slot channel, plus a magnet's length in front of its mouth (room to lay the magnet down and
# slide it in), must meet no printed material of its own half except its own column (and the corner walls it is
# fused to). Parts don't count: the magnets go in before the boards.
for half, solid in (("tray", tray), ("lid", lid)):
    for i, (mx, my) in enumerate(MAGS):
        run = MAG_COL_R + MAG_D + 0.5
        own = col_footprint(mx, my, 0.0, -1, H + 2)
        hit = trimesh.boolean.intersection([D([solid, own]), channel(mx, my, SLOT_DIRS[half][i], SLOT_Z[half], run)])
        if len(hit.faces) and hit.volume > 1e-3:
            fail("CLASH   %s magnet slot %s (%d deg) runs into printed material: %.2f mm3 around %s..%s" % (
                half, CORNERS[i], SLOT_DIRS[half][i], hit.volume, np.round(hit.bounds[0], 1).tolist(), np.round(hit.bounds[1], 1).tolist()))
        else:
            report.append("OK      %s magnet slot %-11s %3d deg: slot + %.1f mm insertion run clear of all but its own column" % (
                half, CORNERS[i], SLOT_DIRS[half][i], MAG_D))

# (c) overhangs in print orientation: tray floor-down, lid flipped top-down. Every face pointing down more than
# OVERHANG_NZ, above the bed, is grouped into connected regions; each region must fall inside one allowed item
# and stay within its span limit (measured across the named axis; None = the region's narrow side).
def zone(lo, hi, grow=0.05):
    lo, hi = np.array(lo, float) - grow, np.array(hi, float) + grow
    return lambda v: bool(((v >= lo) & (v <= hi)).all())

def perp(deg):
    th = np.radians(deg)
    return np.array([-np.sin(th), np.cos(th), 0.0])

AX = {0: np.array([1.0, 0, 0]), 1: np.array([0, 1.0, 0])}
BRIDGE = 12.0                                            # longest bridge allowed between supports
ALLOWED = {"tray": [], "lid": []}                       # (name, inside(verts), span axis, limit)
for nm in ("micro-USB port", "slider slot", "pod-lead hole", "piezo sound holes"):
    ALLOWED["tray"].append((nm + " bridge", zone(*cut_named[nm].bounds), AX[1], BRIDGE))
ALLOWED["tray"].append(("zip-tie slot bridge", zone(*ZIP_SLOT), AX[1], BRIDGE))
# the jack hole's roof is 45 deg, so it shouldn't show up; if a facet does, it is a short slope inside the hole
ALLOWED["tray"].append(("jack hole teardrop roof", zone(*cut_named["jack hole"].bounds), AX[0], 2.0))
for half in ("tray", "lid"):
    for i, (mx, my) in enumerate(MAGS):
        ALLOWED[half].append(("magnet slot ceiling %s" % CORNERS[i], zone(*slots[half][i].bounds), perp(SLOT_DIRS[half][i]), BRIDGE))
for nm, (l, axis, lip_w) in hook_lips.items():
    ALLOWED["tray"].append(("hook lip underside %s" % nm, zone(*l.bounds), AX[axis], 0.7))
RING_IN = WALL + LIP_GAP + LIP_T + 0.05                 # the bridge ring's steps lie within this of the outside
ALLOWED["lid"].append(("lid bridge ring step", lambda v: bool(((v[:, 2] >= SPLIT - 0.01) & (v[:, 2] <= SPLIT + BRIDGE_H + 0.05)).all()
                       and (np.minimum.reduce([v[:, 0], L - v[:, 0], v[:, 1], W - v[:, 1]]) <= RING_IN).all()), None, STEP_IN))

def overhangs(mesh, down, bed_z):
    """Connected regions of down-facing faces (print orientation) above the bed: list of (vertices, area)."""
    up = mesh.triangles_center[:, 2]
    sel = (mesh.face_normals @ down > OVERHANG_NZ) & ((up > bed_z + 0.01) if down[2] < 0 else (up < bed_z - 0.01))
    sel &= mesh.area_faces > 1e-6                        # zero-area slivers from the booleans have no real normal
    idx = np.nonzero(sel)[0]
    adj = mesh.face_adjacency
    adj = adj[sel[adj[:, 0]] & sel[adj[:, 1]]]
    groups = trimesh.graph.connected_components(adj, nodes=idx, min_len=1)
    return [(mesh.vertices[np.unique(mesh.faces[g])], mesh.area_faces[g].sum()) for g in groups]

for half, solid, down, bed in (("tray", tray, np.array([0, 0, -1.0]), 0.0), ("lid", lid, np.array([0, 0, 1.0]), H)):
    seen = {}
    for v, area in overhangs(solid, down, bed):
        for nm, inside, axis, limit in ALLOWED[half]:
            if inside(v):
                span = np.ptp(v[:, :2] @ axis[:2]) if axis is not None else min(np.ptp(v[:, 0]), np.ptp(v[:, 1]))
                if span > limit + 0.01:
                    fail("FAIL    %s overhang %s spans %.2f mm (limit %.2f)" % (half, nm, span, limit))
                n, s = seen.get(nm, (0, 0.0))
                seen[nm] = (n + 1, max(s, span))
                break
        else:
            fail("FAIL    %s overhang not in the allowed list: %.2f mm2 at z %.2f, x %.1f..%.1f, y %.1f..%.1f" % (
                half, area, v[:, 2].mean(), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()))
    for nm, inside, axis, limit in ALLOWED[half]:
        if nm in seen:
            n, s = seen[nm]
            report.append("OK      %s overhang %-36s %2d region%s, span %.2f mm (limit %.2f)" % (half, nm, n, " " if n == 1 else "s", s, limit))

# (d) piezo saddle: at least 1.2 mm clear of everything that isn't the wall and floor it is fused to or its own piezo
pts = saddle.sample(4000)
pts = pts[(pts[:, 0] > WALL + 0.05) & (pts[:, 2] > FLOOR + 0.05)]
lo, hi = saddle.bounds
near = [m for m in tray_feats if m is not saddle] + [m for n, m in parts.items() if n != "Piezo PS1240"]
near = [m for m in near if (m.bounds[0] <= hi + 3).all() and (m.bounds[1] >= lo - 3).all()]
gap = min([np.abs(trimesh.proximity.closest_point(m, pts)[1]).min() for m in near] + [np.inf])
if gap < 1.2:
    fail("FAIL    piezo saddle is %.2f mm from another feature (spec: >= 1.2)" % gap)
else:
    report.append("OK      piezo saddle clears everything else by %s" % ("%.2f mm" % gap if np.isfinite(gap) else "more than 3 mm"))

# (e) earbud jack outside: a dia 20 x 8 nut/washer/socket zone and a dia 14 x 25 plug zone straight out from the
# wall's outer face must meet no part of the box (tray, lid, cord hook) and the plug must stay above the table (z 0)
JK_ZONES = {"nut/socket zone dia 20 x 8": ycyl(10.0, W + 0.05, W + 8.0, JK_X, JK_Z),
            "plug zone dia 14 x 25": ycyl(7.0, W + 0.05, W + 25.0, JK_X, JK_Z)}
for zn, zm in JK_ZONES.items():
    bad = []
    for nm, solid in (("tray", tray), ("lid", lid), ("cord hook", cord_hook)):
        hit = trimesh.boolean.intersection([solid, zm])
        if len(hit.faces) and hit.volume > 1e-3:
            bad.append("%s %.2f mm3 around %s..%s" % (nm, hit.volume, np.round(hit.bounds[0], 1).tolist(), np.round(hit.bounds[1], 1).tolist()))
    if zm.bounds[0][2] < 0:
        bad.append("reaches z %.1f, below the table" % zm.bounds[0][2])
    if bad:
        fail("FAIL    earbud jack %s is blocked: %s" % (zn, "; ".join(bad)))
    else:
        report.append("OK      earbud jack %-26s clear of the box and the cord hook, lowest point z %.1f" % (zn, zm.bounds[0][2]))
report.append("earbud jack hole x %.1f z %.1f; lugs + wire room reach y %.1f, %.1f mm from the holder (y %.1f); cord hook x %.0f, %.0f mm from the jack" % (
    JK_X, JK_Z, JK_TIP_Y - JK_WIRE, JK_TIP_Y - JK_WIRE - HL_Y - HL_W, HL_Y + HL_W, HK_X, JK_X - HK_X))

report.append("encoder shaft stands %.1f mm above the lid" % (parts["Rotary encoder"].bounds[1][2] - H))
report.append("outside %.0f x %.0f x %.0f mm, tray %.0f + lid %.0f mm" % (L, W, H, SPLIT, H - SPLIT))
report.append("magnets sit behind a %.1f mm skin on each face: %.1f mm gap per closed pair; slots load from inside" % (SKIN, 2 * SKIN))
report.append("hardware: 8 x 10x5 N35 magnets (Abra MAG-N-10X5), 5-minute epoxy; TDK PS1240P02BT piezo; Switchcraft 35RM3LS "
              "earbud jack with its steel washer + hex nut outside (no threadlocker on PETG); no screws or inserts "
              "(%d pegs to heat-stake, %d locating pins, %d snap hooks, 2 jack anti-rotation ribs, 1 cord hook)" % (
                  len(ENC_HOLES) + len(OLED_HOLES), len(SP_PEGS) + len(PB_PEGS), len(HOOKS)))
open("fit_report.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report))
if fails:
    raise SystemExit("box_sketch: %d check(s) failed (see fit_report.txt); STL and GLB not written" % len(fails))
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
