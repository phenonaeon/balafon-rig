"""Balafon control box, clean-sheet WEDGE console (2026-10-17). Built in one pass from tasks/wedge_budget.md (sec. 8).

Run from any folder:  python wedge.py
Part models are read from this script's folder (override with env WEDGE_PARTS): powerboost.stl, sparkle.stl,
encoder.3mf, oled938.stl, usbc5993.stl (Adafruit_CAD_Parts). Outputs go to the current folder:
wedge_report.txt always; wedge_tray.stl, wedge_ui.stl, wedge_hatch.stl (each in its print orientation) and wedge.glb
(assembled, for the viewer) only when every check passes. Any failed check -> nonzero exit, no STL/GLB.

Axes: x left -> right (x = L is the I/O end, away from the instrument), y front (player) -> rear, z up from the box bottom.
Printed parts (PETG, no supports): tray (floor on bed), UI panel (UI face on bed), cell hatch (top face on bed).

CONNECTOR AND PART DIMENSIONS (mm; [u] = not on any drawing, measure on arrival)
| part | value | source |
|---|---|---|
| Switchcraft 35RM3LS earbud jack | panel hole 9.91 (modelled 10.1 teardrop); flange 12.7 x 1.8 INSIDE; body 8.4, 11.2 from flange panel face to body end; lugs 12.7 long in 12.7; 3/8-32 thread 7.1 + M6x0.5 locking nose 3.8 (11.8 in front of the flange); nut+washer+O-rings assembled; nut A/F ~12.7 [u] | Switchcraft drawing 35RM3_SERIES rev A |
| Switchcraft TB3M mini-XLR | D-hole 11.28 (+0.10/-0) with 10.72 flat; panel <= 6.35; 7/16-32 UNS (11.11); full thread 2.0 behind flange; flange 11.81 x 1.27 on the OUTSIDE (front mount: flange > D-hole); body 12.45 behind flange; solder cups 4.3; hex nut 14.2 A/F x 2.3 and washer 16.0 x 0.5 INSIDE | Switchcraft drawing TB_M SERIES rev S |
| TA3FLX plug zone | 18 x 45 [u] | survey_interfaces (unverified) |
| E-Switch 100SP1K1B25M1QEH toggle | SPDT on-none-on, throw +-25 deg; body 12.70 (lug row = throw plane) x 6.86 x 8.89; M1 lugs 3.96; B25 bushing 1/4-40 UNS-2A 8.00 overall incl. 1.40 base, keyway 0.72 x 1.02; cutout 6.35 + 2.38 tang hole at 6.10 c-c; K1 lever 14.40 above bushing top (locked); lever dia ~5 [u]; nut 7.94 A/F x 2.4 [u]; lock washer T100011 | E-Switch 100 Series datasheet 11.4.2025 pp. 2,5,7,8; DigiKey 100SP1K1B25M1QEH-ND |
| Adafruit #5993 USB-C vertical breakout | PCB 30.48 x 15.24 x 1.57; shell 8.94 x 3.17, mouth 9.30 above PCB top; base 19.66 x 5.81 x 2.0; legs 0.38 below; holes 2.5 at (2.54|27.94, 2.54|12.70) | Adafruit CAD 5993 STL (measured); hole grid from the Eagle file (survey_usbc) |
| Adafruit Mini Sparkle Motion | PCB frame 0..30.47 x 19.75 x 1.99; USB-C stub 1.05; underside part to 2.55 below (frame x 8.2..20.2); terminal block 9.85 above PCB bottom, frame x 23.0..30.6 | Adafruit CAD (measured); block per #6314 |
| Adafruit PowerBoost 1000C | frame -0.28..36.10 x 22.86; PCB 1.57; 6.37 total; nothing underneath | Adafruit CAD (measured) |
| MPD BH-18650-W holder | 77.7 x 20.9 x 21.31 | MPD datasheet rev G |
| Encoder #5880 / OLED #938 | as draft 6 (box_sketch.py) | Adafruit CAD |
"""
import os
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS_DIR = os.environ.get("WEDGE_PARTS", HERE)
def P(n):
    return os.path.join(PARTS_DIR, n)

# ---- helpers ----------------------------------------------------------------------------------------------
U = trimesh.boolean.union
Dif = trimesh.boolean.difference
Int = trimesh.boolean.intersection

def place(m, *mats):
    m = m.copy()
    for t in mats:
        m.apply_transform(t)
    return m

def load(path):
    return trimesh.load(path, force="mesh")

def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    return place(trimesh.creation.box(hi - lo), T((lo + hi) / 2))

def cyl(r, h, x, y, z0, sections=32):
    return place(trimesh.creation.cylinder(radius=r, height=h, sections=sections), T([x, y, z0 + h / 2]))

def xcyl(r, x0, x1, y, z, sections=32):
    return place(trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=sections), R(np.pi / 2, [0, 1, 0]),
                 T([(x0 + x1) / 2, y, z]))

def hull(pts):
    return trimesh.convex.convex_hull(np.array(pts, float))

def prism_x(prof_yz, x0, x1):
    return hull([(x, y, z) for y, z in prof_yz for x in (x0, x1)])

def circ(c0, c1, r, n=64):
    """Circle points; n divisible by 8 puts vertices on the 45 deg tangent points of a teardrop."""
    return [(c0 + r * np.cos(a), c1 + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def rounded_box(l, w, h, r):
    core = trimesh.creation.box([l - 2 * r, w, h])
    side = trimesh.creation.box([l, w - 2 * r, h])
    corners = [place(trimesh.creation.cylinder(radius=r, height=h, sections=32),
                     T([sx * (l / 2 - r), sy * (w / 2 - r), 0])) for sx in (-1, 1) for sy in (-1, 1)]
    return U([core, side] + corners)

def turned(frame_lo, frame_hi, x0, y0, z0):
    """Turn a board 180 deg about z and put its footprint's low corner at (x0, y0)."""
    cx, cy = (frame_lo[0] + frame_hi[0]) / 2, (frame_lo[1] + frame_hi[1]) / 2
    w, d = frame_hi[0] - frame_lo[0], frame_hi[1] - frame_lo[1]
    return T([x0 + w / 2, y0 + d / 2, z0]) @ R(np.pi, [0, 0, 1]) @ T([-cx, -cy, 0])

def xy(m, pts):
    return [tuple(np.round((m @ [x, y, 0, 1])[:2], 3)) for x, y in pts]

def outline(m, lo, hi):
    p = np.array(xy(m, [lo, hi]))
    return (*p.min(0), *p.max(0))

# ---- box parameters (budget sec. 8) ------------------------------------------------------------------------
WALL = FLOOR = 2.2
RADIUS = 4.0
SLOPE = np.radians(15.0)
SN, CS, TN = np.sin(SLOPE), np.cos(SLOPE), np.tan(SLOPE)
PANEL_T = 2.2
HF = 24.5                         # front edge height
HD = 27.5                         # rear deck (hatch) top
HATCH_T = 2.2
HATCH_GAP = 0.6                   # hatch front edge to the step face, so it can rotate out
XW0, XW1 = 42.25, 44.65           # cross wall (front band | cell bay)
Y_ST = XW1                        # panel rear edge = step
CLR = 1.5                         # part-to-part clearance

def z_out(y):
    return HF + TN * y
def z_in(y):
    return HF - PANEL_T / CS + TN * y

# front-band x budget
PB_X0 = WALL + CLR + 1.8                          # 5.5 (left hook 1.8)
PB_FRAME = ((-0.28, 0.0), (36.1, 22.86))
PB_W = PB_FRAME[1][0] - PB_FRAME[0][0]            # 36.38
SP_X0 = PB_X0 + PB_W + 1.8 + CLR                  # 45.18: Sparkle USB-C stub start
SP_TB_X1 = SP_X0 + 1.05 + 30.6                    # terminal block end 76.83
WIRE_ROOM = 6.0
SW_X0 = SP_TB_X1 + WIRE_ROOM + CLR                # 84.33 toggle body
SW_X1 = SW_X0 + 6.86
XLR_DEPTH = 19.8
L = round(SW_X1 + CLR + XLR_DEPTH, 2)             # 112.5
# rear band y budget (USB-C board with side snap plates)
USB_Y0 = XW1 + 1.0 + 1.4 + 0.2                    # 47.25
D = round(USB_Y0 + 30.48 + 0.2 + 1.4 + 1.02 + WALL, 2)   # 82.55

# ---- parts ----------------------------------------------------------------------------------------------------
parts = {}           # tray-mounted
panel_parts = {}     # mounted on the UI panel

# MPD holder + cell, glued between rails, against the cross-wall side of the cell bay
HL_X, HL_Y = WALL + 6.0, XW1 + CLR
HL_L, HL_W, HL_H = 77.7, 20.9, 21.31
holder = box([HL_X, HL_Y, FLOOR + 0.05], [HL_X + HL_L, HL_Y + HL_W, FLOOR + HL_H])
stubs = [box([x0, HL_Y + HL_W / 2 - 1.5, FLOOR + HL_H - 6.0], [x0 + 4.0, HL_Y + HL_W / 2 + 1.5, FLOOR + HL_H - 3.0])
         for x0 in (HL_X - 4.0, HL_X + HL_L)]
parts["18650 in holder"] = trimesh.util.concatenate([holder] + stubs)
CELL_C = (HL_X + HL_L / 2, HL_Y + HL_W / 2, FLOOR + HL_H - 1.0 - 9.3)      # cell axis (for the lift path)
CELL_LEN, CELL_R = 69.5, 9.3

# PowerBoost 1000C, turned as in draft 6 (its micro-USB faces the Sparkle; unused)
PB_Y0, PB_STANDOFF = WALL + CLR, 1.5
PB_Z = FLOOR + PB_STANDOFF
PB_M = turned(*PB_FRAME, PB_X0, PB_Y0, PB_Z)
parts["PowerBoost 1000C"] = place(load(P("powerboost.stl")), PB_M)
PB_PEGS = [(x, y, 2.5) for x, y in xy(PB_M, [(2.53, 2.57), (2.53, 20.35)])] + \
          [(x, y, 2.3) for x, y in xy(PB_M, [(33.9, 5.13), (33.9, 18.27)])]
PB_PCB = outline(PB_M, (0.02, 0.0), (36.06, 22.86))

# Mini Sparkle Motion, unturned: USB-C stub toward the PowerBoost, terminal block toward the I/O end
SP_Y, SP_STANDOFF = 5.5, 4.05              # underside part reaches 2.55 below the PCB: 1.5 clear of the floor
SP_Z = FLOOR + SP_STANDOFF
SP_M = T([SP_X0 + 1.05, SP_Y, SP_Z])
tblock = place(box([23.0, 2.9, 1.6], [30.6, 16.9, 9.85]), SP_M)
parts["Sparkle Motion Mini"] = trimesh.util.concatenate([place(load(P("sparkle.stl")), SP_M), tblock])
SP_PEGS = [(x, y, 2.5, r) for (x, y), r in zip(xy(SP_M, [(2.54, 2.54), (2.54, 17.15), (27.94, 2.67)]), (1.9, 2.6, 2.6))]
SP_PCB = outline(SP_M, (0.01, 0.0), (30.47, 19.74))
SP_TOP = SP_Z + 1.99
parts["Sparkle terminal wires"] = box([SP_TB_X1 + 0.02, SP_Y + 2.9, SP_TOP + 0.05], [SP_TB_X1 + WIRE_ROOM, SP_Y + 16.9, SP_Z + 7.0])

# Earbud jack 35RM3LS in the right wall, behind the boards' y range
JK_Y = PB_Y0 + 22.86 + CLR + 12.7 / 2      # 34.41
JK_Z = 12.0
JK_PAD_T, JK_PAD_R, JK_HOLE_R = 3.0, 9.0, 10.1 / 2
JK_PAD_X = L - JK_PAD_T                    # pad inner face, where the flange bears
parts["Earbud jack 35RM3LS"] = trimesh.util.concatenate([
    xcyl(12.7 / 2, JK_PAD_X - 0.05 - 1.8, JK_PAD_X - 0.05, JK_Y, JK_Z),            # flange
    xcyl(8.4 / 2, JK_PAD_X - 11.2, JK_PAD_X - 1.85 + 0.01, JK_Y, JK_Z),            # body
    xcyl(12.7 / 2, L - 28.9, JK_PAD_X - 11.2 + 0.01, JK_Y, JK_Z)])                 # lugs + 2 wire room

# Pod lead TB3M (front mount: flange outside, washer + nut inside)
XLR_Y, XLR_Z = 14.3, 12.0                  # washer/nut corners 1.5 clear of the wall's inner corner fillet (r 2.9), budget 8
XLR_FLAT = 10.72 - 11.28 / 2               # flat 5.08 above the axis (on top: bridged roof)
parts["Pod lead TB3M"] = trimesh.util.concatenate([
    xcyl(8.0, L - WALL - 0.55, L - WALL - 0.05, XLR_Y, XLR_Z),                     # washer 16 x 0.5
    xcyl(8.2, L - WALL - 0.55 - 2.35, L - WALL - 0.56, XLR_Y, XLR_Z, sections=6),  # hex nut 14.2 A/F
    xcyl(11.11 / 2, L - 12.45, L - WALL - 0.05, XLR_Y, XLR_Z),                     # body
    xcyl(4.5, L - 16.75, L - 12.45 + 0.01, XLR_Y, XLR_Z),                          # solder cups
    xcyl(11.11 / 2, L - XLR_DEPTH, L - 16.75 + 0.01, XLR_Y, XLR_Z)])               # wire room

# USB-C #5993: board parallel to the right wall, connector through a close slot + sleeve, in the cell bay
USB_Z0 = FLOOR + CLR
USB_PCB_TOP = L - 1.0 - 0.1 - 9.30         # mouth 0.1 below the 1.0 recess floor
USB_M = T([USB_PCB_TOP - 1.57, USB_Y0, USB_Z0]) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
USB_C = (USB_Y0 + 15.24, USB_Z0 + 7.6)     # shell centre (y, z)
USB_HOLES = [(USB_Y0 + a, USB_Z0 + b) for a in (2.54, 27.94) for b in (2.54, 12.70)]
USB_BACK = USB_PCB_TOP - 1.57
parts["USB-C 5993"] = trimesh.util.concatenate([
    place(load(P("usbc5993.stl")), USB_M),
    box([L - 15.35, USB_Y0 + 2.0, USB_Z0 + 1.0], [USB_BACK - 0.4, USB_Y0 + 28.48, USB_Z0 + 14.2])])   # wire room

# ---- UI panel frame: x along x, v up the slope, w along the outward normal; w = 0 is the panel's inner face -----
MP = np.eye(4)
MP[:3, 0], MP[:3, 1], MP[:3, 2], MP[:3, 3] = [1, 0, 0], [0, CS, SN], [0, -SN, CS], [0, 0, z_in(0)]
NRM = np.array([0, -SN, CS])
def pw(x, v, w):
    return (MP @ [x, v, w, 1.0])[:3]
def on_panel(m):
    return place(m, MP)
def lcyl(r, w0, w1, x, v, sections=32):
    """Cylinder along the panel normal, in panel coordinates."""
    return on_panel(cyl(r, w1 - w0, x, v, w0, sections))

ENC_X, ENC_V, ENC_W = WALL + CLR, 11.56 / CS, -8.5          # encoder PCB top 8.5 below the inner face
panel_parts["Rotary encoder"] = on_panel(place(load(P("encoder.3mf")), R(np.pi, [1, 0, 0]), T([ENC_X, ENC_V + 25.4, ENC_W])))
ENC_HOLES = [(ENC_X + a, ENC_V + b) for a in (2.54, 22.86) for b in (2.54, 22.86)]
SHAFT = (ENC_X + 12.7, ENC_V + 12.7)
KNOB_EDGE = SHAFT[0] + 12.5
OLED_X, OLED_V = KNOB_EDGE + 6.8 - 0.58, 5.5 / CS
OLED_PCB_W = -2.05
OLED_M = T([OLED_X, OLED_V + 33.02, OLED_PCB_W]) @ R(np.pi, [1, 0, 0])
panel_parts["OLED 1.3in"] = on_panel(place(load(P("oled938.stl")), OLED_M))
OLED_HOLES = xy(OLED_M, [(a, b) for a in (2.54, 33.02) for b in (2.54, 30.48)])
OLED_GLASS = xy(OLED_M, [(0.58, 5.13), (34.98, 28.13)])
SW_X, SW_V = (SW_X0 + SW_X1) / 2, 14.0 / CS
SW_DEPTH = 1.40 + 8.89 + 3.96 + 3.0                          # 17.25 below the inner face
panel_parts["Power toggle 100SP1K1"] = on_panel(box([SW_X - 3.43, SW_V - 6.35, -SW_DEPTH], [SW_X + 3.43, SW_V + 6.35, -0.02]))

# outside hardware (GLB + zone checks, not in the fit)
SW_BUSH_TOP = 8.0 - 1.40                                   # bushing top 6.6 above the inner face (base 1.40 sits under the panel)
outside_hw = {
    "TB3M flange": xcyl(11.81 / 2, L, L + 1.27, XLR_Y, XLR_Z),
    "jack thread + nut": xcyl(7.35, L, L + 8.8, JK_Y, JK_Z),
    "toggle bushing + nut": lcyl(4.6, PANEL_T + 0.02, SW_BUSH_TOP, SW_X, SW_V),
}

# ---- shell ------------------------------------------------------------------------------------------------------
foot = place(rounded_box(L, D, 60, RADIUS), T([L / 2, D / 2, 30]))
front_prof = prism_x([(-1, -1), (Y_ST, -1), (Y_ST, z_out(Y_ST)), (-1, z_out(-1))], -1, L + 1)
rear_prof = box([-1, Y_ST - 0.01, -1], [L + 1, D + 1, HD])
O = Int([foot, U([front_prof, rear_prof])])
inner = place(rounded_box(L - 2 * WALL, D - 2 * WALL, 200, RADIUS - WALL / 2), T([L / 2, D / 2, FLOOR + 100]))
cavity = Dif([inner, box([-1, XW0, -1], [L + 1, XW1, 300])])
panelR = prism_x([(-1, z_in(-1)), (Y_ST, z_in(Y_ST)), (Y_ST, 300), (-1, 300)], -2, L + 2)
hatchR = box([-2, Y_ST, HD - HATCH_T], [L + 2, D + 2, 300])
gapR = box([-2, Y_ST - 0.001, HD - HATCH_T], [L + 2, Y_ST + HATCH_GAP, 300])

tray_feats, tray_cuts, panel_feats, panel_cuts, hatch_feats = [], {}, [], {}, []
HOOK_W, HOOK_GAP, HOOK_ABOVE = 5.0, 0.2, 1.5
POST_R, PIN_DROP = 2.6, 0.5
PEG_R = {2.5: 1.15, 2.3: 1.05}

def board_post(x, y, hole, z_board, post_r=POST_R, pcb_t=1.57):
    pr = PEG_R[hole]
    return U([cyl(post_r, z_board - 0.05 - (FLOOR - 0.01), x, y, FLOOR - 0.01),
              cyl(pr, pcb_t - PIN_DROP + 0.05, x, y, z_board - 0.05)])

def hook(axis, edge, out, at, top, beam, lip):
    def pt(u, t, z):
        p = [0.0, 0.0, z]
        p[axis], p[1 - axis] = edge + out * u, t
        return p
    lo, hi = pt(HOOK_GAP, at - HOOK_W / 2, FLOOR - 0.01), pt(HOOK_GAP + beam, at + HOOK_W / 2, top + HOOK_ABOVE)
    b = box(np.minimum(lo, hi), np.maximum(lo, hi))
    prof = [(HOOK_GAP + 0.01, top + 0.05), (HOOK_GAP - lip, top + 0.05), (HOOK_GAP - lip, top + 0.45), (HOOK_GAP + 0.01, top + HOOK_ABOVE)]
    l = hull([pt(u, t, z) for u, z in prof for t in (at - HOOK_W / 2, at + HOOK_W / 2)])
    return b, l

for (x, y, h) in PB_PEGS:
    tray_feats.append(board_post(x, y, h, PB_Z))
for (x, y, h, r) in SP_PEGS:
    tray_feats.append(board_post(x, y, h, SP_Z, post_r=r, pcb_t=1.99))
PB_TOP = PB_Z + 1.57
PB_MID = (PB_PCB[1] + PB_PCB[3]) / 2
HOOKS = [("Sparkle front 1", 1, SP_PCB[1], -1, SP_X0 + 1.05 + 5.7, SP_TOP, 1.4, 0.7),
         ("Sparkle front 2", 1, SP_PCB[1], -1, SP_X0 + 1.05 + 26.7, SP_TOP, 1.4, 0.7),
         ("Sparkle back 1", 1, SP_PCB[3], +1, SP_X0 + 1.05 + 5.7, SP_TOP, 1.4, 0.7),
         ("Sparkle back 2", 1, SP_PCB[3], +1, SP_X0 + 1.05 + 25.7, SP_TOP, 1.4, 0.7),
         ("PowerBoost left", 0, PB_PCB[0], -1, PB_MID, PB_TOP, 1.4, 0.7),
         ("PowerBoost right 1", 0, PB_PCB[2], +1, PB_PCB[1] + 3.0, PB_TOP, 1.4, 0.7),
         ("PowerBoost right 2", 0, PB_PCB[2], +1, PB_PCB[3] - 3.0, PB_TOP, 1.4, 0.7)]
hook_lips = {}
for (nm, axis, edge, out, at, top, beam, lip) in HOOKS:
    b, l = hook(axis, edge, out, at, top, beam, lip)
    tray_feats += [b, l]
    hook_lips[nm] = (l, axis, lip)

# holder rails (front, rear, low end stops; leads pass over the stops)
tray_feats += [box([HL_X + 12, HL_Y + HL_W + 0.3, FLOOR - 0.01], [HL_X + HL_L - 12, HL_Y + HL_W + 1.5, FLOOR + 4.0]),
               box([HL_X + 12, HL_Y - 1.2, FLOOR - 0.01], [HL_X + HL_L - 12, HL_Y - 0.3, FLOOR + 4.0])]
for x0 in (HL_X - 1.8, HL_X + HL_L + 0.3):
    tray_feats.append(box([x0, HL_Y + 3.0, FLOOR - 0.01], [x0 + 1.5, HL_Y + HL_W - 3.0, FLOOR + 3.0]))

# earbud jack: pad (teardrop chin down), anti-rotation ribs at 6 o'clock, teardrop hole (point up)
tray_feats.append(prism_x(circ(JK_Y, JK_Z, JK_PAD_R) + [(JK_Y, JK_Z - JK_PAD_R * np.sqrt(2))], JK_PAD_X, L - WALL + 0.01))
RIB_R0, RIB_R1, RIB_GAP, RIB_T, RIB_PROUD = 6.8, 9.0, 1.2, 1.2, 3.0
xw, xp = L - WALL + 0.01, JK_PAD_X - RIB_PROUD
rib_xz = [(xw, JK_Z - RIB_R0), (xp, JK_Z - RIB_R0), (xp, JK_Z - RIB_R1), (xw, JK_Z - RIB_R1 - (xw - xp))]
for y0, s in ((JK_Y - RIB_GAP / 2, -1), (JK_Y + RIB_GAP / 2, 1)):
    tray_feats.append(hull([(x, y, z) for x, z in rib_xz for y in (y0, y0 + s * RIB_T)]))
tray_cuts["jack hole"] = prism_x(circ(JK_Y, JK_Z, JK_HOLE_R) + [(JK_Y, JK_Z + JK_HOLE_R * np.sqrt(2))], JK_PAD_X - 1, L + 1)

# TB3M D-hole, flat on top (bridged roof)
dpts = [(y, z) for y, z in circ(XLR_Y, XLR_Z, 11.28 / 2, 96) if z <= XLR_Z + XLR_FLAT]
hw = np.sqrt((11.28 / 2) ** 2 - XLR_FLAT ** 2)
tray_cuts["TB3M D-hole"] = prism_x(dpts + [(XLR_Y - hw, XLR_Z + XLR_FLAT), (XLR_Y + hw, XLR_Z + XLR_FLAT)], L - WALL - 1, L + 1)

# USB-C: sleeve with a 45 deg chin, stadium slot, 45 deg recess, teardrop posts + locating pins, side snap plates
cy, cz = USB_C
SLV_X0 = USB_PCB_TOP + 2.0 + 1.0            # sleeve stops 1.0 short of the plastic base
sl_lo, sl_hi = (cy - 6.225, cz - 3.325), (cy + 6.225, cz + 3.325)
chin_z = sl_lo[1] - (L - WALL - SLV_X0)
tray_feats.append(hull([(x, y, z) for x in (SLV_X0, L - WALL + 0.01) for y in (sl_lo[0], sl_hi[0]) for z in (sl_lo[1], sl_hi[1])] +
                       [(L - WALL + 0.01, y, chin_z) for y in (sl_lo[0], sl_hi[0])]))
stad = circ(cy - (9.25 - 3.45) / 2, cz, 3.45 / 2) + circ(cy + (9.25 - 3.45) / 2, cz, 3.45 / 2)
tray_cuts["USB slot"] = prism_x(stad, SLV_X0 - 0.05, L + 1)
tray_cuts["USB recess"] = hull([(L - 1.0, cy + a * 6.75, cz + b * 3.75) for a in (-1, 1) for b in (-1, 1)] +
                               [(L + 0.01, cy + a * 7.76, cz + b * 4.76) for a in (-1, 1) for b in (-1, 1)])
usb_pins = []
for (y, z) in USB_HOLES:
    tray_feats.append(prism_x(circ(y, z, 2.5) + [(y, z - 2.5 * np.sqrt(2))], USB_PCB_TOP + 0.02, L - WALL + 0.01))
    pin = xcyl(1.1, USB_PCB_TOP - 1.3, USB_PCB_TOP + 0.05, y, z, sections=16)
    tray_feats.append(pin)
    usb_pins.append(pin)
usb_lips = []
for s, yb in ((-1, USB_Y0), (+1, USB_Y0 + 30.48)):
    y_out = yb + s * 0.2
    plate = box([L - 14.2, min(y_out, y_out + s * 1.4), FLOOR - 0.01], [L - 11.0, max(y_out, y_out + s * 1.4), USB_Z0 + 15.24 - 0.5])
    xb = USB_BACK - 0.05
    tri = [(xb - 1.6, y_out), (xb, y_out), (xb, yb - s * 0.6)]
    lip = hull([(x, y, z) for x, y in tri for z in (USB_Z0 + 9.0, USB_Z0 + 14.0)])
    tray_feats += [plate, lip]
    usb_lips.append(lip)

# cross wall: lead notches, USB wire notch, exhaust slots, panel hook windows, hatch tongue pockets
NOTCHES = [(3.5, 7.5), (HL_X + HL_L + 2.0, HL_X + HL_L + 6.0), (L - 15.0, L - 11.0)]
for i, (a, b) in enumerate(NOTCHES):
    tray_cuts["cross-wall notch %d" % (i + 1)] = box([a, XW0 - 0.01, FLOOR - 0.01], [b, XW1 + 0.01, FLOOR + 3.0])
for i in range(5):
    tray_cuts["exhaust slot %d" % (i + 1)] = box([10 + 4 * i, XW0 - 0.01, 28.3], [12 + 4 * i, XW1 + 0.01, 32.3])
TABS = [(30.6, 33.6), (100.0, 106.0)]
for i, (a, b) in enumerate(TABS):
    tray_cuts["hook window %d" % (i + 1)] = box([a - 0.4, XW0 - 0.01, 29.0], [b + 0.4, XW0 + 1.2, 30.8])
TONGUES = [(35.0, 45.0), (75.0, 85.0)]
for i, (a, b) in enumerate(TONGUES):
    tray_cuts["tongue pocket %d" % (i + 1)] = box([a, XW1 - 1.5, HD - HATCH_T], [b, XW1 + 0.01, HD + 0.4])
for i in range(4):
    tray_cuts["left-wall exhaust %d" % (i + 1)] = box([-1, 22 + 4 * i, 19.0], [WALL + 0.01, 24 + 4 * i, 23.0])
for i in range(6):
    tray_cuts["front inlet %d" % (i + 1)] = box([16 + 4 * i, -1, 4.0], [18 + 4 * i, WALL + 0.01, 10.0])

# rear wall: latch recess outside (1.6), inner block keeps 2.2 of wall (45 deg chin), latch window
LR = (49.5, 58.5)
tray_cuts["latch recess"] = box([LR[0], D - 1.6, 9.3], [LR[1], D + 1, 60])
tray_feats.append(hull([(x, y, z) for x in LR for y in (D - 3.8, D - WALL + 0.01) for z in (9.3, HD - HATCH_T)] +
                       [(x, D - WALL + 0.01, 9.3 - 1.6) for x in LR]))
tray_cuts["latch window"] = box([50.5, D - 3.81, 11.4], [57.5, D - 1.59, 13.5])

# UI panel screw bosses: along the panel normal, insert from above; 45 deg corbel to the nearest wall
BOSS_R, BOSS_L, INS_R, INS_D = 3.0, 5.0, 2.0, 4.0
BOSSES = [("left", 6.0, 3.8 / CS, 0), ("right", 77.5, 3.8 / CS, 1)]      # corbel to wall axis 0: x = WALL, 1: y = WALL
boss_meshes = {}
for nm, bx, bv, ax in BOSSES:
    disc = [pw(bx + BOSS_R * np.cos(a), bv + BOSS_R * np.sin(a), -BOSS_L) for a in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    disc = np.array(disc)
    reach = disc[:, ax].max() - WALL
    z_low = disc[:, 2].min() - reach
    line = []
    for t in (disc[:, 1 - ax].min(), disc[:, 1 - ax].max()):
        p = [0.0, 0.0, z_low]
        p[ax], p[1 - ax] = WALL - 0.01, t
        line.append(p)
    top = [pw(bx + BOSS_R * np.cos(a), bv + BOSS_R * np.sin(a), 0.0) for a in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    b = hull(list(disc) + top + line)                   # boss + corbel as one convex solid (no seam slivers)
    boss_meshes[nm] = b
    tray_feats.append(b)
    tray_cuts["insert hole %s" % nm] = lcyl(INS_R, -INS_D, 0.5, bx, bv)
    panel_cuts["screw hole %s" % nm] = lcyl(1.7, -1.0, PANEL_T + 1.0, bx, bv)

# ---- UI panel features ---------------------------------------------------------------------------------------------
def panel_post(x, v, w_board, pcb_t, stake, post_r, hole=2.5):
    pr = PEG_R[hole]
    return on_panel(U([cyl(post_r, -w_board - 0.05 + 0.3, x, v, w_board + 0.05),
                       cyl(pr, pcb_t + stake + 0.05, x, v, w_board - pcb_t - stake)]))
for (x, v) in ENC_HOLES:
    panel_feats.append(panel_post(x, v, ENC_W, 1.57, 1.2, POST_R))
for (x, v) in OLED_HOLES:
    panel_feats.append(panel_post(x, v, OLED_PCB_W, 1.57, 2.5, 2.2))
tab_lips = []
for (a, b) in TABS:
    panel_feats.append(box([a, XW0 - 1.8, 28.6], [b, XW0 - 0.2, z_in(XW0 - 0.2) + 0.3]))
    lip = box([a, XW0 - 0.21, 29.2], [b, XW0 + 1.0, 30.6])
    panel_feats.append(lip)
    tab_lips.append(lip)
g0, g1 = OLED_GLASS
panel_cuts["shaft hole"] = lcyl(3.6, -1, PANEL_T + 1, *SHAFT)
panel_cuts["OLED window"] = on_panel(box([min(g0[0], g1[0]) + 1.5, min(g0[1], g1[1]) + 1.5, -1], [max(g0[0], g1[0]) - 1.5, max(g0[1], g1[1]) - 1.5, PANEL_T + 1]))
panel_cuts["toggle hole"] = lcyl(3.25, -1, PANEL_T + 1, SW_X, SW_V)
panel_cuts["toggle tang hole"] = lcyl(1.3, -1, PANEL_T + 1, SW_X + 6.10, SW_V, sections=16)

# ---- hatch features ----------------------------------------------------------------------------------------------
for (a, b) in TONGUES:
    hatch_feats.append(box([a + 0.2, XW1 - 1.0, HD - 1.6], [b - 0.2, Y_ST + HATCH_GAP + 0.01, HD]))
for x0 in (WALL + 0.2, L - WALL - 1.4):
    hatch_feats.append(box([x0, Y_ST + 3.0, HD - HATCH_T - 2.0], [x0 + 1.2, D - 5.0, HD - HATCH_T + 0.01]))
LATCH_X = (51.0, 57.0)
latch_arm = box([LATCH_X[0], D - 1.4, 11.3], [LATCH_X[1], D - 0.2, HD - HATCH_T + 0.01])
latch_lip = prism_x([(D - 1.4 + 0.01, 13.3), (D - 2.6, 13.3), (D - 2.6, 12.9), (D - 1.4 + 0.01, 11.7)], *LATCH_X)

# ---- assemble the printed parts ----------------------------------------------------------------------------------
tray = Dif([O, panelR, hatchR, gapR, cavity])
tray = U([tray] + tray_feats)
tray = Dif([tray] + list(tray_cuts.values()) + [panelR, hatchR, gapR])
tray = Int([tray, O])
ui = U([Int([O, panelR])] + panel_feats)
ui = Int([Dif([ui] + list(panel_cuts.values())), O])
hatch_base = Dif([Int([O, hatchR]), gapR])
hatch_nolip = Int([U([hatch_base] + hatch_feats + [latch_arm]), O])
hatch = Int([U([hatch_nolip, latch_lip]), O])
printed = {"tray": tray, "ui": ui, "hatch": hatch}

# ---- checks --------------------------------------------------------------------------------------------------------
report, fails = [], []
def fail(s):
    fails.append(s)
    report.append(s)
def ok(s):
    report.append(s)
def vol(a, b):
    h = Int([a, b])
    return h.volume if len(h.faces) else 0.0

# (a) watertight, one body
for nm, m in printed.items():
    if not m.is_watertight:
        fail("FAIL    %s is not watertight" % nm)
    n = len(m.split(only_watertight=False))
    if n != 1:
        fail("FAIL    %s is %d separate pieces" % (nm, n))
    else:
        ok("OK      %-5s one body, watertight, %.1f cm3" % (nm, m.volume / 1000))

# (b) fit: every part vs every part, vs every printed part (assembled); printed parts vs each other
fit = dict(parts, **panel_parts)
names = list(fit)
samples = {n: fit[n].sample(6000) for n in names}
hulls = {n: fit[n].convex_hull for n in names}
nfit = len(fails)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if not (hulls[a].bounds[0] <= hulls[b].bounds[1]).all() or not (hulls[b].bounds[0] <= hulls[a].bounds[1]).all():
            continue
        k = int(hulls[b].contains(samples[a]).sum()) + int(hulls[a].contains(samples[b]).sum())
        if k:
            fail("CLASH   %-24s x %-24s (%d points)" % (a, b, k))
for a in names:
    for nm, solid in printed.items():
        p = samples[a]
        p = p[((p >= solid.bounds[0]) & (p <= solid.bounds[1])).all(1)]
        inside = p[solid.contains(p)] if len(p) else p
        if len(inside):
            fail("CLASH   %-24s x %-5s (%d points, around %s..%s)" % (a, nm, len(inside), np.round(inside.min(0), 1).tolist(), np.round(inside.max(0), 1).tolist()))
for a, b in (("tray", "ui"), ("tray", "hatch"), ("ui", "hatch")):
    v = vol(printed[a], printed[b])
    if v > 1e-2:
        fail("CLASH   %s x %s assembled: %.3f mm3" % (a, b, v))
if len(fails) == nfit:
    ok("OK      fit: no part touches another part or any printed part; tray, UI panel and hatch don't overlap when assembled")

# (c) part-to-part clearance >= 1.5 (convex hulls, so conservative)
EXEMPT = {frozenset(("Sparkle Motion Mini", "Sparkle terminal wires"))}
worst = []
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if frozenset((a, b)) in EXEMPT:
            continue
        if not (hulls[a].bounds[0] - CLR <= hulls[b].bounds[1]).all() or not (hulls[b].bounds[0] - CLR <= hulls[a].bounds[1]).all():
            continue
        d1 = -trimesh.proximity.signed_distance(hulls[b], hulls[a].sample(1500)).max()
        d2 = -trimesh.proximity.signed_distance(hulls[a], hulls[b].sample(1500)).max()
        d = min(d1, d2)
        worst.append((d, a, b))
        if d < CLR - 0.05:
            fail("FAIL    clearance %-24s x %-24s %.2f mm (need %.1f)" % (a, b, d, CLR))
worst.sort()
ok("OK      part clearances checked on %d close pairs; tightest: %s" % (len(worst), "; ".join("%s/%s %.2f" % (a, b, d) for d, a, b in worst[:4])))

# (d) overhangs in print orientation
OVERHANG_NZ = 0.72
def zone(lo, hi, grow=0.05):
    lo, hi = np.array(lo, float) - grow, np.array(hi, float) + grow
    return lambda v: bool(((v >= lo) & (v <= hi)).all())
AX = {0: np.array([1.0, 0, 0]), 1: np.array([0, 1.0, 0])}
ALLOWED = {"tray": [], "ui": [], "hatch": []}
ALLOWED["tray"].append(("jack hole teardrop roof", zone(*tray_cuts["jack hole"].bounds), AX[1], 2.0))
ALLOWED["tray"].append(("TB3M D-hole roof", zone(*tray_cuts["TB3M D-hole"].bounds), AX[1], 8.0))   # flat 4.9 + arcs to the 45 deg points
ALLOWED["tray"].append(("USB slot roof", zone(*tray_cuts["USB slot"].bounds), AX[1], 12.0))
for i, pn in enumerate(usb_pins):
    ALLOWED["tray"].append(("USB locating pin %d" % (i + 1), zone(*pn.bounds), AX[1], 2.5))
for i, lp in enumerate(usb_lips):
    ALLOWED["tray"].append(("USB snap-plate lip %d" % (i + 1), zone(*lp.bounds), None, 1.0))
for nm, (l, axis, lip) in hook_lips.items():
    ALLOWED["tray"].append(("hook lip %s" % nm, zone(*l.bounds), AX[axis], lip))
for nm, c in tray_cuts.items():
    if nm.startswith(("cross-wall notch", "exhaust slot", "hook window", "tongue pocket", "front inlet", "latch window")):
        ALLOWED["tray"].append((nm + " bridge", zone(*c.bounds), AX[0], 12.0))
    elif nm.startswith("left-wall exhaust"):
        ALLOWED["tray"].append((nm + " bridge", zone(*c.bounds), AX[1], 12.0))
for i, lp in enumerate(tab_lips):
    ALLOWED["ui"].append(("hook tab lip %d" % (i + 1), zone(*lp.bounds), AX[1], 1.3))
ALLOWED["hatch"].append(("latch lip", zone(*latch_lip.bounds), AX[1], 1.3))
DOWN = {"tray": np.array([0, 0, -1.0]), "ui": NRM, "hatch": np.array([0, 0, 1.0])}

def overhangs(mesh, down):
    bed = (mesh.vertices @ down).max()
    sel = (mesh.face_normals @ down > OVERHANG_NZ) & (mesh.triangles_center @ down < bed - 0.01) & (mesh.area_faces > 1e-6)
    idx = np.nonzero(sel)[0]
    adj = mesh.face_adjacency
    adj = adj[sel[adj[:, 0]] & sel[adj[:, 1]]]
    groups = trimesh.graph.connected_components(adj, nodes=idx, min_len=1)
    return [(mesh.vertices[np.unique(mesh.faces[g])], mesh.area_faces[g].sum()) for g in groups]

for nm, solid in printed.items():
    seen = {}
    for v, area in overhangs(solid, DOWN[nm]):
        for an, inside, axis, limit in ALLOWED[nm]:
            if inside(v):
                span = np.ptp(v @ axis) if axis is not None else min(np.ptp(v[:, 0]), np.ptp(v[:, 1]))
                if span > limit + 0.01:
                    fail("FAIL    %s overhang %s spans %.2f mm (limit %.2f)" % (nm, an, span, limit))
                n, s = seen.get(an, (0, 0.0))
                seen[an] = (n + 1, max(s, span))
                break
        else:
            fail("FAIL    %s overhang not in the allowed list: %.2f mm2 around x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f" % (
                nm, area, v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
    ok("OK      %-5s overhang scan (print orientation): %d allowed region groups, worst %s" % (
        nm, len(seen), ", ".join("%s %.2f" % (k, s) for k, (n, s) in sorted(seen.items(), key=lambda kv: -kv[1][1])[:2]) or "none"))

# (e) outside zones
def lever_zone():
    """Lever (dia 5) in both locked positions (+-25 deg, tip 14.4 above the bushing top) plus a dia-18 pinch at each tip."""
    pts = []
    for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        pts.append(pw(SW_X + 3.0 * np.cos(a), SW_V + 3.0 * np.sin(a), SW_BUSH_TOP))
        for sgn in (-1, 1):
            tv = SW_V + sgn * 14.4 * np.tan(np.radians(25))
            for dw in (-9.0, 0.0, 9.0):
                r = np.sqrt(max(81.0 - dw * dw, 0.0))
                pts.append(pw(SW_X + r * np.cos(a), tv + r * np.sin(a), SW_BUSH_TOP + 14.4 + dw))
    return hull(pts)
TOOL_ZONES = {"jack nut socket dia 20 x 8": (xcyl(10.0, L + 0.05, L + 8.0, JK_Y, JK_Z), "jack thread + nut"),
              "toggle nut socket dia 13 x 10": (lcyl(6.5, PANEL_T + 0.05, PANEL_T + 10.0, SW_X, SW_V), "toggle bushing + nut")}
USE_ZONES = {"jack plug dia 14 x 25": xcyl(7.0, L + 0.05, L + 25.0, JK_Y, JK_Z),
             "TB3M plug dia 18 x 45": xcyl(9.0, L + 1.32, L + 45.0, XLR_Y, XLR_Z),
             "USB-C plug 12.34 x 6.5 x 30": box([L - 0.9, cy - 6.17, cz - 3.25], [L + 30.0, cy + 6.17, cz + 3.25]),
             "toggle lever sweep + pinch": lever_zone()}
TABLE_Z = -3.0
nz = len(fails)
for zn, zm in list(USE_ZONES.items()) + [(k, v[0]) for k, v in TOOL_ZONES.items()]:
    bad = ["%s %.2f mm3" % (pn, vol(pm, zm)) for pn, pm in printed.items() if vol(pm, zm) > 1e-3]
    if zm.bounds[0][2] < TABLE_Z:
        bad.append("reaches z %.1f, below the table" % zm.bounds[0][2])
    if bad:
        fail("FAIL    outside zone %s blocked: %s" % (zn, "; ".join(bad)))
    else:
        ok("OK      outside zone %-30s clear of tray/UI/hatch, lowest z %.1f" % (zn, zm.bounds[0][2]))
uz = list(USE_ZONES.items())
for i, (a, am) in enumerate(uz):
    for b, bm in uz[i + 1:]:
        if vol(am, bm) > 1e-3:
            fail("FAIL    in-use zones overlap: %s x %s" % (a, b))
for zn, (zm, own) in TOOL_ZONES.items():
    for hn, hm in outside_hw.items():
        if hn != own and vol(zm, hm) > 1e-3:
            fail("FAIL    tool zone %s hits %s" % (zn, hn))
if len(fails) == nz:
    ok("OK      in-use plug/lever zones don't overlap each other; tool zones clear of the other connectors' hardware")
# inside: TB3M nut wrench zone with the UI panel off
wrench = box([L - WALL - 6.0, XLR_Y - 9.0, XLR_Z - 9.2], [L - WALL - 0.02, XLR_Y + 9.0, 45.0])
static_parts = [hulls[n] for n in parts if n != "Pod lead TB3M"]
v = vol(wrench, U([tray] + static_parts))
if v > 1e-2:
    fail("FAIL    TB3M inside nut wrench zone blocked (%.2f mm3)" % v)
else:
    ok("OK      TB3M nut wrench zone (inside, panel off) is clear from above")

# (f) cell lift path (hatch off): the cell's prism straight up must meet nothing but its own holder
cell_prism = box([CELL_C[0] - CELL_LEN / 2, CELL_C[1] - CELL_R - 0.5, CELL_C[2]], [CELL_C[0] + CELL_LEN / 2, CELL_C[1] + CELL_R + 0.5, 90])
static_cell = U([tray, ui] + [hulls[n] for n in fit if n != "18650 in holder"])
v = vol(cell_prism, static_cell)
if v > 1e-2:
    fail("FAIL    cell lift path blocked (%.2f mm3)" % v)
else:
    ok("OK      cell lift path: straight up through the hatch opening, clear (hatch off)")

# (g) UI panel lift path: slide 2.0 forward (hook lips leave their windows), then straight up 45
PANEL_SLIDE = 2.0
moving = U([ui] + [hulls[n] for n in panel_parts])
static = U([tray] + [hulls[n] for n in parts])
poses = [(0, -PANEL_SLIDE * k / 4, 0) for k in range(1, 5)] + [(0, -PANEL_SLIDE, 1.5 * k) for k in range(1, 31)]
worst = max(((vol(place(moving, T(p)), static), p) for p in poses), key=lambda t: t[0])
if worst[0] > 1e-2:
    fail("FAIL    UI panel lift path blocked: %.2f mm3 at offset %s" % (worst[0], np.round(worst[1], 2).tolist()))
else:
    ok("OK      UI panel lift path: slide %.1f forward then 45 up, clear (%d poses)" % (PANEL_SLIDE, len(poses)))

# (h) hatch lift path: latch released (lip flexed out), rotate rear-up 20 deg about the tongue axis, slide back, lift
AXIS_PT = [0, Y_ST + HATCH_GAP, HD - 0.8]
static_h = U([tray, ui] + [hulls[n] for n in fit])
hposes = [R(np.radians(a), [1, 0, 0], AXIS_PT) for a in np.arange(2.5, 20.01, 2.5)]
rot = R(np.radians(20), [1, 0, 0], AXIS_PT)
hposes += [T([0, 0.5 * k, 0]) @ rot for k in range(1, 5)] + [T([0, 2.0, 2.0 * k]) @ rot for k in range(1, 21)]
hworst = max(((vol(place(hatch_nolip, M), static_h), i) for i, M in enumerate(hposes)), key=lambda t: t[0])
if hworst[0] > 1e-2:
    fail("FAIL    hatch lift path blocked: %.2f mm3 at pose %d" % hworst)
else:
    ok("OK      hatch lift path: rotate 20 deg rear-up about the tongues, slide 2 back, lift 40, clear (%d poses)" % len(hposes))

# ---- summary ------------------------------------------------------------------------------------------------
enc_low = panel_parts["Rotary encoder"].bounds[0][2]
lever_tip = pw(SW_X, SW_V, SW_BUSH_TOP + 14.4)
shaft_top = pw(*SHAFT, -8.5 + 21.4)
ok("outside %.1f (L) x %.2f (D) mm; front edge %.1f, panel rear edge %.2f, deck %.1f; lever tip z %.1f (highest), encoder shaft top z %.1f" % (
    L, D, HF, z_out(Y_ST), HD, lever_tip[2], shaft_top[2]))
ok("parts placed: PowerBoost x %.2f..%.2f; Sparkle stub %.2f, terminal block end %.2f; toggle x %.2f..%.2f at panel y 14; "
   "TB3M (y %.1f, z %.1f); jack (y %.2f, z %.1f); USB-C mouth (y %.2f, z %.2f); holder x %.1f..%.1f" % (
       PB_PCB[0], PB_PCB[2], SP_X0, SP_TB_X1, SW_X0, SW_X1, XLR_Y, XLR_Z, JK_Y, JK_Z, cy, cz, HL_X, HL_X + HL_L))
ok("volumes: tray %.1f, UI %.1f, hatch %.1f cm3 (PETG ~%.0f g solid-equivalent)" % (
    tray.volume / 1000, ui.volume / 1000, hatch.volume / 1000, 1.27 * (tray.volume + ui.volume + hatch.volume) / 1000))
ok("hardware: 2 x M3 pan-head screws + 2 x M3x4 heat-set inserts (UI panel); TB3M washer + nut inside; jack nut outside; "
   "toggle lock washer + nut on the UI face; 4 rubber feet 3 mm (not modelled)")
open("wedge_report.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report))
if fails:
    raise SystemExit("wedge: %d check(s) failed (see wedge_report.txt); STL and GLB not written" % len(fails))

# ---- exports: STLs in print orientation, GLB assembled -------------------------------------------------------
def to_bed(m, M):
    m = place(m, M)
    return place(m, T([0, 0, -m.bounds[0][2]]))
to_bed(tray, np.eye(4)).export("wedge_tray.stl")
to_bed(ui, R(np.radians(165), [1, 0, 0])).export("wedge_ui.stl")
to_bed(hatch, R(np.pi, [1, 0, 0])).export("wedge_hatch.stl")
scene = trimesh.Scene()
for nm, m in printed.items():
    scene.add_geometry(m, node_name="shell_" + nm, geom_name="shell_" + nm)
for n, m in list(fit.items()) + list(outside_hw.items()):
    key = "part_" + "".join(ch if ch.isalnum() else "_" for ch in n.lower())
    if len(m.faces) > 9000:
        m = m.simplify_quadric_decimation(face_count=9000)
    scene.add_geometry(m, node_name=key, geom_name=key)
scene.export("wedge.glb")
print("exports written")
