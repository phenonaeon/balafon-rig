"""Balafon control box, HYBRID LID-ONLY (branch hybrid-cores3, 2026-10-23): main's ALREADY-PRINTED tray + plate + every
tray-mounted part, FROZEN, under a new hood that carries the 1.5" OLED #4741 + dial #5880 (Sparkle UI) AND a flush
M5Stack CoreS3 SE (touch editor). Built in one pass from tasks/hybrid_lid_budget.md.

The tray section below is main's truewedge.py code, verbatim, with main's parameters (SLOPE 20, HF 31.5, ZIN0, z_in);
the script asserts the built tray against main's printed export truewedge_tray.stl (volume + bounds). The hood has its own
slope/height (SLOPE_H 28, HF_H 37.8, zh_in/zh_out) and panel frame (MP, P, NRM). Every check is done by checks.py.

Run from any folder:  python truewedge_hybrid_lid.py
Outputs (env TW_OUT, default this folder): truewedge_hybrid_lid_report.txt always; truewedge_hybrid_lid_hood.stl (print
orientation), truewedge_hybrid_lid.glb and tasks/hybrid_lid_renders/*.png only when every check passes. No tray STL:
the tray is the one already printed from main.

Axes: x left -> right (x = L is the flush I/O end), y front (player) -> rear, z up from the underside of the steel plate.
Panel frame (hood UI): v up the slope along the hood's inner face from y = 0, w along the outward normal (w = 0 = inner face).

Part data (mm; [u] = not on a drawing, measure on arrival): see tasks/truewedge_budget.md section 1. Highlights:
| part | data | source |
|---|---|---|
| E-Switch PVB3F230SS3R1 | cutout D16.00 + two flats 14.60 (double-D); M16x1; bezel D18 x 1.5; 33.0+-1 bezel -> terminal tips; 26.0+-1 to the body base; nut not dimensioned [u] (<= 19 A/F assumed, D22 x 4) | E-Switch PVB3 datasheet 7/1/2026 pp.2-4 |
| Switchcraft TB3M | D-hole 11.28/10.72; 7/16-32 (D11.11), flat 4.98; flange D11.81 x 1.27 outside; body 12.45; cups 4.3; washer D16 x 0.5 + nut 14.2 A/F x 2.3 inside | TB_M rev S |
| Switchcraft 35RM3LS | thread 3/8-32 (D9.53); flange D12.7 x 1.8 inside; body 11.2; lugs 12.7; 11.8 in front of the flange; nut ~12.7 A/F [u] outside | 35RM3 rev A |
| Adafruit #5993 | PCB 30.48 x 15.24 x 1.57; shell 8.94 x 3.17 from 4.00 to 10.87 above the PCB bottom; holes D2.5 at (2.54|27.94, 2.54|12.70) | usbc5993.stl |
| Mini Sparkle Motion | PCB 30.48 x 19.75 x 1.99; terminal block frame x 23.0..30.6 y 2.9..16.9 top 9.85; QT socket on the y = 0 edge | sparkle.stl, wedge.py |
| PowerBoost 1000C | frame -0.28..36.10 x 22.86; holes D2.5 (2.54, 2.54/20.32), D2.3 (33.91, 5.18/18.32) | powerboost.stl |
| #5880 encoder / #4741 OLED | Adafruit CAD (encoder.3mf, oled4741.stl) | Adafruit |
| M5Stack CoreS3 SE | 54 x 54 x 16.5; ports on the STL -X side: USB-C Y 1.39..4.75 Z +-4.57, Grove PORT.A Y -0.55..4.75 Z 8.85..19.15; rear holes (+-22, +-22) D3.2 thru cover, insert Y 0.8..6.8 | M5_Hardware K128-SE CoreS3-SE.stl (cores3se.stl); hybrid_budget sec. 1 |
| Adafruit #5978 USB-C plug breakout | 24.1 x 14.3 x 3.1 | adafruit.com/product/5978 (2026-10-21) |
| ISO 7049 ST2.2 | dk 4.0, k 1.6; holes 0.82-0.86 d1, bosses D5.2, engagement >= 1.7 d1 | budget sec. 1 |
"""
import math
import os
import sys

import numpy as np
import trimesh
import manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import checks as ck                                                                  # noqa: E402
from checks import box, cylinder, union, difference, hull, xform, T, Rot             # noqa: E402

PARTS_DIR = os.environ.get("TW_PARTS", HERE)
OUT_DIR = os.environ.get("TW_OUT", HERE)
RENDER_DIR = os.environ.get("TW_RENDERS", os.path.join(HERE, "..", "..", "tasks", "hybrid_lid_renders"))
MAIN_TRAY_STL = os.path.join(HERE, "truewedge_tray.stl")            # main's printed tray (export of main's truewedge.py)

# ============================================================== parameters: MAIN (frozen tray; truewedge_budget sections 2-5)
SLOPE = math.radians(20.0)
SN, CS, TN = math.sin(SLOPE), math.cos(SLOPE), math.tan(SLOPE)
D, L = 76.2, 112.1
HF = 31.5                    # front outer height
WALL = TOP = 2.4             # hood walls / top (normal)
PLATE = 4.76                 # 3/16" steel
FLR0, FLR1 = 4.80, 6.80      # tray floor (0.04 epoxy line)
PP = 0.35                    # printed-printed gaps (harness min 0.3)
HM = 0.03                    # hole polygon margin over the 0.25 allowance (polygons are inscribed)
G = 1.05                     # planned part gaps (harness min 1.0; +0.05 so float noise cannot fail them)
EW = 3.0                     # end wall
ZIN0 = HF - TOP / CS
FEET = 2.5


def z_in(y):
    return ZIN0 + TN * y


def z_out(y):
    return HF + TN * y


TY0, TY1 = WALL + PP, D - WALL - PP        # tray y extent 2.75..73.45
TX0 = WALL + PP                            # tray x start

# magnets: Abra MAG-N-10X5, pocket D10.4, boss D13.8, boss z 4.76..12.8, magnet 1.2 above the steel
MR, POCKET_R, MAG_R, MAG_H, MAG_GAP, BOSS_TOP = 6.9, 5.2, 5.0, 5.0, 1.2, 12.8
MAGS = {"BL": (WALL + MR, D - WALL - MR), "FR": (L - EW - PP - MR, WALL + MR)}   # 2 on a diagonal (~17 N); the back-middle pillar was dropped: it blocked the OLED cable path

# holder + cell
HX0, HY0 = WALL + G + 4.0, TY0 + 1.8 + G                # 7.45, 5.60
HL, HW, HH = 77.7, 20.9, 21.31
HX1, HY1, HZ1 = HX0 + HL, HY0 + HW, FLR1 + HH
CELL_R, CELL_LEN = 9.3, 69.5
CELL_AX = (HX0 + HL / 2, HY0 + HW / 2, HZ1 - 1.0 - CELL_R)
LEAD_Y, LEAD_Z = (CELL_AX[1] - 3.0, CELL_AX[1] + 3.0), (20.0, HZ1)

# back row
PB_X0, PB_Y0, PB_SO = WALL + G, HY1 + G + 1.8 + G, 5.0             # PowerBoost frame x -0.28 at 3.45, y 30.40
PB_Z = FLR1 + PB_SO
SP_SLIDE = 1.6
SP_X0 = PB_X0 + 36.38 + G + SP_SLIDE + 1.05                        # Sparkle PCB frame x 0 -> 43.53
SP_Y0 = D - WALL - 2 * MR - G - 19.75                              # 39.20 (1.05 to the BM pillar)
SP_SO = 4.6
SP_Z = FLR1 + SP_SO
SP_TOP = SP_Z + 1.99

# end face (budget sec. 3)
JK = (34.0, 15.0)
TB = (37.0, 32.4)
PV = (D - WALL - G - 11.0, 38.5)
YU, ZU = 41.4, FLR1 + G                                             # USB board y0, z0
USB_PCB_BACK = L - 12.17                                            # PCB bottom (back) face; top at L - 10.6
SLEEVE_X0 = USB_PCB_BACK + 4.75                                     # sleeve starts 4.75 above the PCB bottom
CB_D, CB_R = 1.7, 2.3                                               # USB screw counterbore
TIE_SLOTS = [(17.0, 20.0), (23.5, 26.5)]
TIE_Z = (10.0, 23.5)

# screws
ST22 = dict(dk=4.0, k=1.6, d=2.2)
M16 = dict(dk=3.2, k=1.3, d=1.6)
M3BH = dict(dk=5.7, k=1.65, d=3.0)      # ISO 7380 M3 button head, hex 2.0

# ============================================================== parameters: NEW HOOD (hybrid_lid_budget sec. 2-7)
SLOPE_H = math.radians(28.0)            # sec. 3: the OLED + QT zone + dial v-chain fits D 76.2 only from 28 deg
SN_H, CS_H, TN_H = math.sin(SLOPE_H), math.cos(SLOPE_H), math.tan(SLOPE_H)
HF_H = 37.8                             # sec. 4: OLED down-slope QT socket 1.0 over the holder needs ZIN0_H >= 34.49
ZIN0_H = HF_H - TOP / CS_H              # 35.08
LIFT = 25.0                             # sec. 9: hood lift before tipping back
SKIRT_X = L - WALL                      # sec. 7: 2.4 hood skirt over the frozen end wall (x 109.7..112.1)


def zh_in(y):
    return ZIN0_H + TN_H * y


def zh_out(y):
    return HF_H + TN_H * y


# OLED #4741 landscape, front-right; dial #5880 above its QT zone (down-slope socket); CoreS3 SE left, ports +x (sec. 2-3)
# OLED depth (2026-11-13, dry fit: "set back from the cutout"): the board sits as close to the top plate as its screws allow.
# The M1.6 screw tip must stay OLED_SKIN under the outer face: OW_PCB = TOP - skin - 0.3 (hole past the tip) - (length - 1.57 PCB).
OLED_SCREW_L, OLED_SKIN = 5.0, 0.8      # M1.6 x 5 (on the bench). With M1.6 x 4 the board comes 1.0 further forward: change this one number.
OLED_GLASS_T = 1.9                      # glass + polarizer + tape above the PCB, max (RiTdisplay P22102: module 1.41 +- 0.1; tape [u] <= 0.4)
OW_PCB = round(TOP - OLED_SKIN - 0.3 - (OLED_SCREW_L - 1.57), 2)     # -2.13 (was -3.0)
OLED_POCKET = max(0.0, round(OW_PCB + OLED_GLASS_T + 0.3, 2))         # relief in the inner face if the glass would come within 0.3 of it
OX0, VO = 61.55, 2.75                   # OLED x 61.55..108.54, v 2.75..38.31 (PCB top corner 1.0 normal to the front wall at the new depth)
EX0, VE, EW_PCB = 82.5, 50.00, -8.5     # encoder x 82.5..107.9, v 50.00..75.40
C3_X0, C3_V0 = WALL + 0.35, 21.0        # CoreS3 body x 2.75..56.75, v 21..75 (ports face +x)
C3_XC, C3_VC = C3_X0 + 27.0, C3_V0 + 27.0
C3_FACE = TOP                           # screen face flush with the outer surface (w = TOP)
C3_BACK = C3_FACE - 16.5                # back plane w -14.1
C3_GAP = 0.35                           # pocket clearance per side
PWALL = (C3_X0 + 54.0 + C3_GAP, 59.0)   # right pocket-wall stubs x 57.10..59.00
RAIL_TOP, RAIL_TIP, RAIL_C = -24.0, 9.0, 0.75   # head seat w; tip face d from the wall; back-cover edge d from the wall (hybrid sec. 3)
RAIL_V0 = C3_V0 + 1.4                   # rails/stubs start 1.4 above the CoreS3's low edge: clear of the holder and baffle, 1.82 to the U-slot (sec. 5)
USB_BAND = (C3_VC - 7.5, C3_VC + 19.25) # USB-C (15 wide at mid-side) + Grove (10.5 wide at +14) plug zones leave through x 56.75
STUB_LO = (RAIL_V0, USB_BAND[0] - 0.3)  # right stub + rail segment below the port band
STUB_HI = (USB_BAND[1] + 0.3, C3_V0 + 54.0 + C3_GAP + 3.0)   # ... and above it (runs into the back wall)
C3_HOLES = [(C3_XC + a, C3_VC + b) for a in (-22.0, 22.0) for b in (-22.0, 22.0)]   # panel (x, v)
C3_FRONT = [C3_HOLES[0], C3_HOLES[2]]   # front (down-slope) pair screwed; the back pair keeps the stock case screws (sec. 5)
FIN_X = [(25.0, 27.0), PWALL]           # cell-retention fins from the front wall (sec. 6)
FIN_V = C3_V0 - 1.05                    # fins stay 1.05 below the CoreS3's down-slope face

# ============================================================== geometry helpers
MX = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])   # extrude-frame (y, z, x) -> world


def prism_x(cs, x0, x1):
    """Extrude a CrossSection drawn in world (y, z) along +x from x0 to x1."""
    M = MX.copy()
    M[0, 3] = x0
    return xform(cs.extrude(x1 - x0), M)


def circ(r, c=(0, 0), n=64):
    return mf.CrossSection.circle(r, n).translate(tuple(c))


def rect(lo, hi):
    return mf.CrossSection.square((hi[0] - lo[0], hi[1] - lo[1])).translate(tuple(lo))


def poly(pts):
    return mf.CrossSection([np.asarray(pts, float)])


def cs_hull(*cs):
    return mf.CrossSection.batch_hull(list(cs))


def tear(r, c, trunc, n=64):
    """Circle r at c plus 45 deg tangents to an apex above; flat-topped at height `trunc` above c."""
    a = r * math.sqrt(2.0)
    h = min(trunc, a)
    pts = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(math.radians(135), math.radians(405), n)]
    w = a - h
    pts += [(c[0] + w, c[1] + h), (c[0] - w, c[1] + h)] if w > 1e-6 else [(c[0], c[1] + a)]
    return poly(pts)


def tear_down(r, c, n=64):
    """Circle r at c plus 45 deg tangents to an apex BELOW (a printable chin for a horizontal post)."""
    a = r * math.sqrt(2.0)
    pts = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(math.radians(-45), math.radians(225), n)]
    pts.append((c[0], c[1] - a))
    return poly(pts)


def hexagon(r_corner, c):
    return poly([(c[0] + r_corner * math.cos(math.radians(30 + 60 * i)), c[1] + r_corner * math.sin(math.radians(30 + 60 * i)))
                 for i in range(6)])


def xcyl(x0, x1, c, r, seg=64):
    return cylinder((x0, c[0], c[1]), (x1, c[0], c[1]), r, seg)


# panel frame of the NEW hood
MP = np.eye(4)
MP[:3, 0], MP[:3, 1], MP[:3, 2], MP[:3, 3] = (1, 0, 0), (0, CS_H, SN_H), (0, -SN_H, CS_H), (0, 0, ZIN0_H)
NRM = np.array([0.0, -SN_H, CS_H])
PRINT_HOOD = Rot((1, 0, 0), 180.0 - math.degrees(SLOPE_H))   # outward normal -> -z: UI face on the bed
PRINT_UP_HOOD = np.linalg.inv(PRINT_HOOD)[:3, :3] @ np.array([0, 0, 1.0])


def P(x, v, w):
    return (MP @ np.array([x, v, w, 1.0]))[:3]


def pcyl(x, v, w0, w1, r, seg=48):
    return cylinder(P(x, v, w0), P(x, v, w1), r, seg)


def pbox(lo, hi):
    return xform(box(lo, hi), MP)


def load(name):
    return trimesh.load(os.path.join(PARTS_DIR, name), force="mesh")


def vhull(v):
    v = np.unique(np.round(np.asarray(v, float), 5), axis=0)
    if len(v) < 4 or (v.max(0) - v.min(0)).min() < 1e-3:
        return None
    h = mf.Manifold.hull_points(v)
    return None if h.is_empty() or h.volume() < 1e-6 else h


def comp_hulls(mesh, is_pcb):
    """Each separate shell of a vendor mesh -> its convex hull (conservative envelope); the PCB shell is skipped and
    rebuilt as a box with real holes (a hull would fill the mounting holes)."""
    out = []
    for p in mesh.split(only_watertight=False):
        if is_pcb(p.bounds):
            continue
        h = vhull(p.vertices)
        if h is not None:
            out.append(h)
    return out


def pcb(size, holes):
    return difference(box((0, 0, 0), size), [cylinder((x, y, -1), (x, y, size[2] + 1), r, 32) for x, y, r in holes])


def screw(p_face, d_in, length, s):
    """Pan-head screw: head (dk x k) behind the clamped face p_face, shank (d) going d_in for `length`."""
    p, a = np.asarray(p_face, float), np.asarray(d_in, float) / np.linalg.norm(d_in)
    return union([cylinder(p - a * s["k"], p, s["dk"] / 2, 32), cylinder(p, p + a * length, s["d"] / 2, 24)])


def tf(M, pts):
    return [tuple((M @ np.array([x, y, z, 1.0]))[:3]) for x, y, z in pts]


# ============================================================== bought parts
parts = {}          # name -> Manifold (world)
connectors = {}     # name -> tuple of on-board connector names
hood_parts = []     # bodies that travel with the hood

# --- plate, feet
parts["steel plate"] = box((0, 0, 0), (L, D, PLATE))
parts["rubber feet"] = union([cylinder((x, y, -FEET), (x, y, 0), 6.0, 32) for x in (9.0, L - 9.0) for y in (9.0, D - 9.0)])

# --- 18650 holder (open-top cavity) + cell
cav = union([xcyl(CELL_AX[0] - CELL_LEN / 2, CELL_AX[0] + CELL_LEN / 2, CELL_AX[1:], CELL_R),
             box((CELL_AX[0] - CELL_LEN / 2, CELL_AX[1] - CELL_R, CELL_AX[2]), (CELL_AX[0] + CELL_LEN / 2, CELL_AX[1] + CELL_R, HZ1 + 1))])
parts["18650 holder BH-18650-W"] = difference(box((HX0, HY0, FLR1), (HX1, HY1, HZ1)), cav)
parts["18650 cell 35E"] = xcyl(CELL_AX[0] - CELL_LEN / 2, CELL_AX[0] + CELL_LEN / 2, CELL_AX[1:], CELL_R)
parts["cell lead zone left"] = box((HX0 - 4.0, LEAD_Y[0], LEAD_Z[0]), (HX0, LEAD_Y[1], LEAD_Z[1]))
parts["cell lead zone right"] = box((HX1, LEAD_Y[0], LEAD_Z[0]), (HX1 + 4.0, LEAD_Y[1], LEAD_Z[1]))

# --- PowerBoost 1000C (unturned: micro-USB toward the left wall, unused)
PB_M = T((PB_X0 + 0.28, PB_Y0, PB_Z))
PB_HOLES = [(2.54, 2.54, 1.25), (2.54, 20.32, 1.25), (33.91, 5.18, 1.15), (33.91, 18.32, 1.15)]
pbm = load("powerboost.stl")
parts["PowerBoost 1000C"] = xform(union(comp_hulls(pbm, lambda b: (b[1] - b[0])[0] > 35 and (b[1] - b[0])[2] < 1.7)
                                        + [pcb((36.1, 22.86, 1.57), PB_HOLES)]).simplify(0.01), PB_M)   # 69k -> 17k tris, <= 0.01 mm
PB_W = tf(PB_M, [(x, y, 0) for x, y, _ in PB_HOLES])
PB_TOPZ = PB_Z + 1.57
parts["PowerBoost screws"] = union([screw((x, y, PB_TOPZ), (0, 0, -1), 6.5, ST22) for x, y, _ in PB_W])

# --- Mini Sparkle Motion (unturned: QT socket on the y = 0 edge faces -y, terminal block toward +x)
SP_M = T((SP_X0, SP_Y0, SP_Z))
SP_HOLES = [(2.54, 2.54, 1.25), (2.54, 17.15, 1.25), (27.94, 2.67, 1.25), (27.94, 17.08, 1.25)]
spm = load("sparkle.stl")
parts["Sparkle Motion Mini"] = xform(union(comp_hulls(spm, lambda b: (b[1] - b[0])[0] > 30 and abs(b[1][2] - 1.99) < 0.01 and b[0][2] > -0.01)
                                           + [pcb((30.48, 19.75, 1.99), SP_HOLES), box((23.0, 2.9, 1.99), (30.6, 16.9, 9.85))]), SP_M)
connectors["Sparkle Motion Mini"] = ("STEMMA QT",)
SP_SCREW = tf(SP_M, [(2.54, 17.15, 0)])[0]
parts["Sparkle screw"] = screw((SP_SCREW[0], SP_SCREW[1], SP_TOP), (0, 0, -1), 6.5, ST22)
parts["Sparkle terminal wires"] = xform(box((30.62, 2.9, 1.99), (36.6, 16.9, 9.85)), SP_M)

# --- small-parts bay (MF-R110, TVS, 1N4148s, sleeved on wires)
parts["small-parts bay"] = box((62.0, HY1 + G + 1.8 + G, FLR1 + G), (77.0, SP_Y0 - G, 15.0))

# --- #5993 USB-C board: frame x -> world y, frame y -> world z, frame z (connector side) -> world +x
USB_M = np.array([[0, 0, 1, USB_PCB_BACK], [1, 0, 0, YU], [0, 1, 0, ZU], [0, 0, 0, 1.0]])
USB_HOLES = [(2.54, 2.54), (27.94, 2.54), (2.54, 12.70), (27.94, 12.70)]
um = load("usbc5993.stl")
usb_bits = [pcb((30.48, 15.24, 1.57), [(x, y, 1.25) for x, y in USB_HOLES])]
for p in um.split(only_watertight=False):
    b = p.bounds
    if (b[1] - b[0])[0] > 30:
        continue
    M = ck.solid(p, "usb comp")
    lo = M.trim_by_plane((0, 0, -1), -3.05)                     # z <= 3.05: base, pins, legs
    mid = M.trim_by_plane((0, 0, 1), 3.05).trim_by_plane((0, 0, -1), -4.0)
    for q in (lo, mid):
        if not q.is_empty() and q.volume() > 1e-6:
            usb_bits.append(q.hull())
    if (b[1] - b[0])[0] > 9.0 and b[1][2] > 10.8:              # the shell: its upper part as its outer prism
        usb_bits.append(M.trim_by_plane((0, 0, 1), 4.0).hull())
parts["USB-C 5993"] = xform(union(usb_bits), USB_M)
connectors["USB-C 5993"] = ("USB-C receptacle",)
USB_SHELL = (10.77, 6.01, 19.71, 9.18)                             # shell section (frame), sliced 2026-10-18
USB_MOUTH = (YU + (USB_SHELL[0] + USB_SHELL[2]) / 2, ZU + (USB_SHELL[1] + USB_SHELL[3]) / 2)
USB_W = [(YU + x, ZU + y) for x, y in USB_HOLES]
for i, (y, z) in enumerate(USB_W):
    parts["USB screw %d" % (i + 1)] = screw((L - CB_D, y, z), (-1, 0, 0), 16.0, ST22)
parts["USB-C wires"] = box((USB_PCB_BACK - 3.5, YU + 6.2, ZU + 1.0), (USB_PCB_BACK - 0.45, YU + 24.3, ZU + 14.2))   # behind the 0.38 shell legs

# --- earbud jack 35RM3LS (rear mount: flange inside, nut outside)
parts["Earbud jack 35RM3LS"] = union([
    xcyl(L - EW - 1.8, L - EW, JK, 6.35), xcyl(L - EW - 11.2, L - EW - 1.79, JK, 4.2), xcyl(L - 28.9, L - EW - 11.19, JK, 6.35),
    xcyl(L - EW - 0.01, L + 4.1, JK, 9.53 / 2), xcyl(L + 4.09, L + 8.8, JK, 3.0),
    xcyl(L, L + 0.5, JK, 7.0), prism_x(hexagon(12.7 / math.sqrt(3), JK), L + 0.49, L + 2.6)])

# --- TB3M (front mount: flange outside, washer + nut inside), D-flat at the BOTTOM (latch button up, A10)


def d_sec(r, flat, c):
    return circ(r, c) ^ rect((c[0] - 20, c[1] - flat), (c[0] + 20, c[1] + 20))


parts["Pod lead TB3M"] = union([
    xcyl(L, L + 1.27, TB, 11.81 / 2), prism_x(d_sec(11.11 / 2, 4.98, TB), L - 3.6, L + 0.01), xcyl(L - 12.45, L - 3.59, TB, 11.11 / 2),
    xcyl(L - EW - 0.5, L - EW, TB, 8.0), prism_x(hexagon(8.2, TB), L - EW - 2.8, L - EW - 0.49),
    xcyl(L - 16.75, L - 12.44, TB, 4.5), xcyl(L - 19.8, L - 16.74, TB, 11.11 / 2)])

# --- E-Switch PVB3F230SS3R1 (bezel outside, nut inside [u]); double-D thread, flats horizontal
pv_sec = circ(8.0, PV) ^ rect((PV[0] - 20, PV[1] - 7.3), (PV[0] + 20, PV[1] + 7.3))
parts["Power switch PVB3F230SS3R1"] = union([
    xcyl(L, L + 1.5, PV, 9.0), prism_x(pv_sec, L - 27.0, L + 0.01), xcyl(L - EW - 4.0, L - EW, PV, 11.0),
    xcyl(L - 34.0, L - 26.99, PV, 7.0), xcyl(L - 40.0, L - 33.99, PV, 8.0)])

# --- encoder #5880 in the hood (frame x -> v, frame y -> x, frame z -> -w): QT sockets face +-v
E_M = MP @ np.array([[0, 1, 0, EX0], [1, 0, 0, VE], [0, 0, -1, EW_PCB], [0, 0, 0, 1.0]])
ENC_HOLES = [(x, y) for x in (2.54, 22.86) for y in (2.54, 22.86)]
em = load("encoder.3mf")
enc_bits = [pcb((25.4, 25.4, 1.57), [(x, y, 1.25) for x, y in ENC_HOLES])]
for p in em.split(only_watertight=False):
    b = p.bounds
    if (b[1] - b[0])[0] > 25:
        continue
    if b[0][2] < -15:                                              # module + bushing + shaft: not one hull
        M = ck.solid(p, "encoder module")
        enc_bits += [M.trim_by_plane((0, 0, 1), -6.55).hull(),
                     cylinder((12.7, 12.7, -13.6), (12.7, 12.7, -6.5), 3.40, 48),
                     cylinder((12.7, 12.7, -21.4), (12.7, 12.7, -13.59), 3.00, 48)]
    else:
        h = vhull(p.vertices)
        if h is not None:
            enc_bits.append(h)
parts["Rotary encoder 5880"] = xform(union(enc_bits), E_M)
connectors["Rotary encoder 5880"] = ("STEMMA QT down-slope",)    # the up-slope one would run into the back wall (budget sec. 3)
ENC_W = [(EX0 + y, VE + x) for x, y in ENC_HOLES]                 # panel (x, v)
SHAFT = (EX0 + 12.7, VE + 12.7)
ENC_SCREWED = [0, 1, 2, 3]       # far from the BL magnet boss here: all 4 driver lines are clear
for i in ENC_SCREWED:
    x, v = ENC_W[i]
    parts["encoder screw %d" % (i + 1)] = screw(P(x, v, EW_PCB - 1.57), NRM, 6.5, ST22)
KNOB_W0 = TOP + 1.0
BUSH_TOP = EW_PCB + 13.6                                               # M7 bushing top, w 5.1
parts["knob D25 [u]"] = difference(pcyl(*SHAFT, KNOB_W0, KNOB_W0 + 16.0, 12.5, 64),
                                   [pcyl(*SHAFT, KNOB_W0 - 0.1, KNOB_W0 + 12.0, 3.05, 48), pcyl(*SHAFT, KNOB_W0 - 0.1, BUSH_TOP + 1.1, 4.5, 48)])
hood_parts += ["Rotary encoder 5880", "knob D25 [u]"] + ["encoder screw %d" % (i + 1) for i in ENC_SCREWED]

# --- OLED #4741 1.5" 128x128 grayscale, LANDSCAPE on the slope (Adafruit CAD shifted +5.08 in frame y so the PCB is
# 35.56 x 46.99; frame y (long) -> x, frame x -> v, frame z -> -w; glass 33.8 x 36.5 x 1.1 toward the hood).
# The 4 corner holes are 2.45..2.96 from the glass along x; all 4 take M1.6 screws (top ones at v 47: drivable).
OL = 46.99
O_M = MP @ np.array([[0, 1, 0, OX0], [1, 0, 0, VO], [0, 0, -1, OW_PCB], [0, 0, 0, 1.0]])
OLED_HOLES = [(x, y) for x in (2.54, 33.02) for y in (2.54, 44.45)]
om = load("oled4741.stl")
om.apply_translation((0, 5.08, 0))
parts["OLED 4741"] = xform(union(comp_hulls(om, lambda b: (b[1] - b[0])[1] > 46 and (b[1] - b[0])[2] < 1.7 and b[0][2] > -0.01)
                                + [pcb((35.56, OL, 1.57), [(x, y, 1.25) for x, y in OLED_HOLES])]), O_M)
connectors["OLED 4741"] = ("STEMMA QT up-slope",)
OLED_W = [(OX0 + y, VO + x) for x, y in OLED_HOLES]
OLED_SCREWED = [0, 1, 2, 3]
GLASS = (OX0 + 5.50, VO + 1.01, OX0 + 42.00, VO + 34.81)
# Lit area (2026-11-13, dry fit: "not centred in the cutout"). RiTdisplay P22102 module drawing: active area 26.86 x 26.86,
# centred across the 33.8 width (3.47 each side) but NOT along the 36.5 length: 1.9 from the free end, 7.74 from the flex end.
# On #4741 the flex end is the end away from the header (fab print: glass 0.20 in below the header edge) = low frame y = low x here.
ACTIVE = (GLASS[0] + 7.74, GLASS[1] + 3.47, GLASS[0] + 7.74 + 26.86, GLASS[1] + 3.47 + 26.86)
WIN_M = 1.2                             # window = lit area + 1.2 all round (the panel's own viewing area is + 1.0)
WINDOW = (ACTIVE[0] - WIN_M, ACTIVE[1] - WIN_M, ACTIVE[2] + WIN_M, ACTIVE[3] + WIN_M)
WIN_CH = 1.2                            # 45-deg bezel chamfer on the outer 1.2 of the plate: less shadow on the recessed panel
parts["OLED 4741"] = union([parts["OLED 4741"], xform(box((1.01, 5.50, -OLED_GLASS_T), (34.81, 42.00, 0.0)), O_M)])   # glass at its real max thickness (the CAD's is 1.1)
for i in OLED_SCREWED:
    x, v = OLED_W[i]
    parts["OLED screw %d" % (i + 1)] = screw(P(x, v, OW_PCB - 1.57), NRM, OLED_SCREW_L, M16)
hood_parts += ["OLED 4741"] + ["OLED screw %d" % (i + 1) for i in OLED_SCREWED]

# --- M5Stack CoreS3 SE (hybrid_lid_budget sec. 2, 5). STL frame: X, Z in-plane (device top = -Z), Y depth (screen face
# +11.2, back -5.3). Mounted X -> -x (ports on -X face +x, toward the right column), Y -> +w, Z -> +v (Grove up-slope of
# the USB-C; device top toward the player: landscape, rotated 180 in firmware).
C3_M = MP @ np.array([[-1, 0, 0, C3_XC], [0, 0, 1, C3_VC], [0, 1, 0, C3_FACE - 11.2], [0, 0, 0, 1.0]])
c3m = load("cores3se.stl")
c3v = np.vstack([q.vertices for q in c3m.split(only_watertight=False) if q.bounds[1][2] > 0])   # the assembled copy (the STL also holds an exploded one)
parts["CoreS3 SE"] = xform(mf.Manifold.hull_points(c3v), C3_M)
connectors["CoreS3 SE"] = ("USB-C (5 V in)", "Grove PORT.A (UART)")


def c3p(X, Y, Z):
    return tuple((C3_M @ np.array([X, Y, Z, 1.0]))[:3])


C3_USB = c3p(-27.0, 3.07, 0.0)        # receptacle opening centre (STL slice)
C3_GROVE = c3p(-27.0, 2.10, 14.0)     # PORT.A opening centre (STL slice)
C3_SCREWS = ["CoreS3 screw front-left", "CoreS3 screw front-right"]
for n, (x, v) in zip(C3_SCREWS, C3_FRONT):
    parts[n] = screw(P(x, v, RAIL_TOP), NRM, 20.0, M3BH)
hood_parts += ["CoreS3 SE"] + C3_SCREWS

# --- STEMMA QT 5-port hub #5625 (Adafruit CAD: PCB 25.4 x 17.78 x 1.57, 5 top-entry JST-SH sockets in a row, holes
# D2.5 at (2.54|22.86, 2.54|15.24)). On 4 printed posts behind the PowerBoost, raised above the Sparkle (z 21.2) and
# clear of the back-left magnet gusset; sockets up. Sparkle -> hub (100 mm); hub -> OLED and hub -> encoder (200 mm
# each, across the seam, stay plugged in when the hood tips back).
HUBX0, HUBY0, HUBZ = 17.4, 54.5, 22.3                              # PCB bottom face z
HUB_HOLES = [(x, y) for x in (2.54, 22.86) for y in (2.54, 15.24)]
HUB_POSTS = [0, 1, 3]             # 3 posts: the one at (22.86, 2.54) would sit 0.67 from the Sparkle and block its slide-out
HUB_TOP = HUBZ + 1.57
hm = load("hub5625.stl")
parts["STEMMA hub 5625"] = xform(union(comp_hulls(hm, lambda b: (b[1] - b[0])[0] > 25 and (b[1] - b[0])[2] < 1.7)
                                      + [pcb((25.4, 17.78, 1.57), [(x, y, 1.25) for x, y in HUB_HOLES])]), T((HUBX0, HUBY0, HUBZ)))
HUB_SOCK = {"to encoder": 7.22, "to Sparkle": 12.30, "to OLED": 22.46}   # socket 1 (x 2.14) would overlap the encoder plug zone      # frame x of the used socket centres
connectors["STEMMA hub 5625"] = tuple(HUB_SOCK)
HUB_W = [(HUBX0 + x, HUBY0 + y) for i, (x, y) in enumerate(HUB_HOLES) if i in HUB_POSTS]
parts["hub screws"] = union([screw((x, y, HUB_TOP), (0, 0, -1), 6.5, ST22) for x, y in HUB_W])

# --- magnets
for k, (x, y) in MAGS.items():
    parts["magnet %s" % k] = cylinder((x, y, PLATE + MAG_GAP), (x, y, PLATE + MAG_GAP + MAG_H), MAG_R, 48)
    hood_parts.append("magnet %s" % k)

# ============================================================== printed: NEW HOOD (hybrid_lid_budget)
BK = 0.7                     # back-top corner: a face square to the slope (vertical in print), no knife edge
outer = prism_x(poly([(0, PLATE), (D, PLATE), (D, zh_out(D - BK) - BK / TN_H), (D - BK, zh_out(D - BK)), (0, zh_out(0))]), 0, L)
inner = prism_x(poly([(WALL, -1), (D - WALL, -1), (D - WALL, zh_in(D - WALL)), (WALL, zh_in(WALL))]), WALL, L + 1)
hood_add, hood_cut = [], []
# skirt over the frozen end wall (sec. 7): its underside is main's hood inner plane z_in(y) = end-wall top + 0.35
skirt = prism_x(poly([(WALL, z_in(WALL)), (D - WALL, z_in(D - WALL)), (D - WALL, zh_in(D - WALL) + 1.0), (WALL, zh_in(WALL) + 1.0)]), SKIRT_X, L)
hood_add.append(skirt)


def mag_boss(c, kind):
    x, y = c
    cyl = cylinder((x, y, PLATE), (x, y, BOSS_TOP), MR, 64)
    if kind == "front":      # gusset rising 35 deg toward the front wall (prints for >= 25 deg)
        zt = BOSS_TOP + 2 * MR * math.tan(math.radians(35))
        return hull_of([cyl, box((x - MR, 0.5, PLATE), (x + MR, WALL - 0.3, zt))])   # 0.3 inside the wall: no flush pinch edges in the STL
    if kind == "left":       # gusset rising 50 deg toward the left wall (prints for >= 41.2 deg)
        zt = BOSS_TOP + 2 * MR * math.tan(math.radians(50))
        return hull_of([cyl, box((0.5, y - MR, PLATE), (WALL - 0.3, y + MR, zt))])   # 0.3 inside the wall: no flush pinch edges in the STL
    # back wall: a pillar up to the top plate (a back-wall gusset would need >= 65 deg)
    return cylinder((x, y, PLATE), (x, y, zh_out(y + MR) + 1.0), MR, 64)


def hull_of(ms):
    return mf.Manifold.batch_hull(ms)


hood_add += [mag_boss(MAGS["BL"], "left"), mag_boss(MAGS["FR"], "front")]
for k, (x, y) in MAGS.items():
    hood_cut.append(cylinder((x, y, PLATE - 0.1), (x, y, PLATE + MAG_GAP + MAG_H), POCKET_R, 48))
# encoder bosses (D5.2, holes D1.8), shaft hole D7.3
for i, (x, v) in enumerate(ENC_W):
    hood_add.append(pcyl(x, v, EW_PCB, 0.2, 2.6))
    if i in ENC_SCREWED:
        hood_cut.append(pcyl(x, v, EW_PCB - 0.1, EW_PCB - 1.57 + 6.5 + 0.5, 0.9, 24))  # to 0.5 past the screw tip
hood_cut.append(pcyl(*SHAFT, -1.0, TOP + 1.0, 3.40 + 0.25 + 0.03, 96))
# OLED bosses (D3.0, holes D1.3), window 1.5 inside the glass
for i in OLED_SCREWED:
    x, v = OLED_W[i]
    hood_add.append(pcyl(x, v, OW_PCB, 0.2, 1.5, 32))
    hood_cut.append(pcyl(x, v, OW_PCB - 0.1, OW_PCB - 1.57 + OLED_SCREW_L + 0.3, 0.65, 24))     # 0.3 past the screw tip, OLED_SKIN left
hood_cut.append(pbox((WINDOW[0], WINDOW[1], -1.0), (WINDOW[2], WINDOW[3], TOP + 1.0)))                 # window centred on the LIT AREA
hood_cut.append(hull([tuple(P(x + sx * g, v + sv * g, w)) for w, g in ((TOP - WIN_CH, 0.0), (TOP + 0.01, WIN_CH + 0.01))
                      for x, sx in ((WINDOW[0], -1), (WINDOW[2], 1)) for v, sv in ((WINDOW[1], -1), (WINDOW[3], 1))]))
if OLED_POCKET > 0:                                          # glass relief in the inner face (glass + 0.4 a side)
    hood_cut.append(pbox((GLASS[0] - 0.4, GLASS[1] - 0.4, -1.0), (GLASS[2] + 0.4, GLASS[3] + 0.4, OLED_POCKET)))
# cell-retention fins from the front wall (sec. 6): 2.1 above the cell top, bounded 1.05 below the CoreS3's down-slope face
RIB_Z0 = CELL_AX[2] + CELL_R + 2.1
FIN_Y1 = CELL_AX[1] + 5.0
fins = [box((x0, 0.5, RIB_Z0), (x1, FIN_Y1, HF_H + 20.0)) ^ pbox((x0 - 1.0, -100.0, -100.0), (x1 + 1.0, FIN_V, 10.0)) for x0, x1 in FIN_X]
hood_add += fins
# CoreS3 pocket (54.7 square, R5.35, through the top plate), right pocket-wall stubs, 45-deg seat rails, M3 U-slots
# (hybrid_budget sec. 3 rail section; hybrid_lid_budget sec. 5: rails start at RAIL_V0, the right side is split around the
# port band, the up-slope ends run into the back wall; front pair of screws only, no back-wall driver windows)
PK = (C3_X0 - C3_GAP, C3_V0 - C3_GAP, C3_X0 + 54.0 + C3_GAP, C3_V0 + 54.0 + C3_GAP)
RK = 5.0 + C3_GAP
pocket_cs = rect((PK[0] + RK, PK[1] + RK), (PK[2] - RK, PK[3] - RK)).offset(RK, mf.JoinType.Round, circular_segments=64)
hood_cut.append(xform(pocket_cs.extrude(TOP + 2.0).translate((0, 0, -1.0)), MP))
for v0, v1 in (STUB_LO, STUB_HI):
    hood_add.append(pbox((PWALL[0], v0, RAIL_TOP), (PWALL[1], v1, 0.2)))


def seat_w(d):
    """Rail underside: 45 deg line through the back-cover edge (d = RAIL_C from the wall), 0.02 below the back plane."""
    return C3_BACK - 0.02 - (d - RAIL_C)


def rail(x_wall, sgn, v0, v1):
    sec = [(-0.6, RAIL_TOP), (-0.6, seat_w(-0.6)), (RAIL_TIP, seat_w(RAIL_TIP)), (RAIL_TIP, RAIL_TOP)]
    return hull([tuple(P(x_wall + sgn * d, v, w)) for d, w in sec for v in (v0, v1)])


C3_RAILS = [rail(WALL, 1, RAIL_V0, STUB_HI[1]), rail(PWALL[0], -1, *STUB_LO), rail(PWALL[0], -1, *STUB_HI)]
hood_add += C3_RAILS
C3_HOLE_R = 1.5 + 0.25 + HM
for x, v in C3_FRONT:                                       # U-slot: hole + run-out through the rail tip (no acute edge on the 45-deg underside)
    xo = x + (RAIL_TIP + 1.0 - (x - WALL)) if x < C3_XC else x - (RAIL_TIP + 1.0 - (PWALL[0] - x))
    hood_cut.append(hull_of([pcyl(x, v, RAIL_TOP - 1.0, C3_BACK + 0.5, C3_HOLE_R, 48), pcyl(xo, v, RAIL_TOP - 1.0, C3_BACK + 0.5, C3_HOLE_R, 48)]))
# dial screw driver openings in the back wall (sec. 5b): every encoder screw axis leaves through the back wall. Square-edged,
# x +-2.0 around the axis, z = wall crossing +-(1.5/sin 28 + 0.3); the front pair's reach below the wall's bottom edge (notches).
ENC_WIN = []
for i in ENC_SCREWED:
    x, v = ENC_W[i]
    H = np.asarray(P(x, v, EW_PCB - 1.57 - 1.6))
    t0, t1 = [(yw - H[1]) / -NRM[1] for yw in (D - WALL, D)]
    zz = [H[2] - NRM[2] * t for t in (t0, t1)]
    h = 1.5 / -NRM[1] + 0.3
    ENC_WIN.append((x, min(zz) - h, max(zz) + h))
    hood_cut.append(box((x - 2.0, D - WALL - 0.1, max(min(zz) - h, PLATE - 0.1)), (x + 2.0, D + 0.1, max(zz) + h)))
# vents: inlets low in the left wall beside the cell, exhaust high in the back wall
for y0 in (17.5, 21.5, 25.5):
    hood_cut.append(box((-0.1, y0, 8.0), (WALL + 0.1, y0 + 2.0, 16.0)))
for x0 in (22.0, 26.0, 30.0, 34.0, 38.0, 42.0):
    hood_cut.append(box((x0, D - WALL - 0.1, 38.0), (x0 + 2.0, D + 0.1, 48.0)))
# finger notch at the free (front-left) corner
hood_cut.append(box((-0.1, 4.0, PLATE - 0.1), (WALL + 0.1, 16.0, PLATE + 3.0)))
hood_raw = difference(union([difference(outer, inner)] + hood_add), hood_cut)
hood = hood_raw ^ outer                                     # nothing outside the wedge (rails/stubs running into the back wall are clipped here)

# ============================================================== printed: TRAY
tray_add, tray_cut = [], []
floor = box((TX0, TY0, FLR0), (L, TY1, FLR1))
endwall = prism_x(poly([(TY0, FLR0), (TY1, FLR0), (TY1, z_in(TY1 - 1.8) - PP), (TY1 - 1.8, z_in(TY1 - 1.8) - PP), (TY0, z_in(TY0) - PP)]), L - EW, L)
for k, (x, y) in MAGS.items():
    tray_cut.append(box((max(x - MR - PP, TX0 - 1), y - MR - PP if y > D / 2 else TY0 - 1, FLR0 - 1),
                        (x + MR + PP, y + MR + PP if y < D / 2 else TY1 + 1, FLR1 + 1)))
# holder rails, baffle, end stops
BAF_Y = (HY1 + G, HY1 + G + 1.8)
tray_add += [box((12.0, TY0, FLR1 - 0.01), (80.0, TY0 + 1.8, 9.8)),
             box((TX0, BAF_Y[0], FLR1 - 0.01), (42.0, BAF_Y[1], 22.0)),
             box((42.0, BAF_Y[0], FLR1 - 0.01), (L - 28.9 - G, BAF_Y[1], 9.8)),
             box((HX0 - G - 1.8, 17.0, FLR1 - 0.01), (HX0 - G, 24.0, 9.8)),
             box((HX1 + G, 17.0, FLR1 - 0.01), (HX1 + G + 1.8, 24.0, 9.8))]
# PowerBoost bosses D5.2 x 5.0, holes D1.8 x 5.5
for x, y, _ in PB_W:
    tray_add.append(cylinder((x, y, FLR1 - 0.01), (x, y, PB_Z), 2.6, 48))
    tray_cut.append(cylinder((x, y, FLR0 + 1.6), (x, y, PB_Z + 0.1), 0.9, 24))     # 1.6 floor left under the hole
# hub posts D5.2 from the floor to z 22.3, holes D1.8 (ST2.2 x 6.5 thread-forming)
for x, y in HUB_W:
    tray_add.append(cylinder((x, y, FLR1 - 0.01), (x, y, HUBZ), 2.6, 48))
    tray_cut.append(cylinder((x, y, HUB_TOP - 6.5 - 0.5), (x, y, HUBZ + 0.1), 0.9, 24))
# Sparkle boss + two corner lips at the terminal end (fixed; board slides +x 1.6 under them)
tray_add.append(cylinder((SP_SCREW[0], SP_SCREW[1], FLR1 - 0.01), (SP_SCREW[0], SP_SCREW[1], SP_Z), 2.6, 48))
tray_cut.append(cylinder((SP_SCREW[0], SP_SCREW[1], FLR0 + 1.6), (SP_SCREW[0], SP_SCREW[1], SP_Z + 0.1), 0.9, 24))
LIP_Y = [(0.15, 1.85), (17.95, 19.65)]                    # 1.05 from the terminal block (y 2.9..16.9)
sp_lips = []
for y0, y1 in LIP_Y:
    seat = xform(box((29.68, y0, FLR1 - SP_Z - 0.01), (32.58, y1, 0.0)), SP_M)
    post = xform(box((30.78, y0, -0.01), (32.58, y1, 1.99 + 0.25 + 1.6)), SP_M)
    lip = xform(box((29.68, y0, 1.99 + 0.25), (32.58, y1, 1.99 + 0.25 + 1.6)), SP_M)
    sp_lips.append(union([seat, post, lip]))
tray_add += sp_lips
# USB stack: spacers (wall side), back bosses (behind the board), webs, sleeve block, slot, recess, counterbores
SPACER_R = [2.1, 3.05, 3.05, 3.05]


def post_x(c, r, x0, x1, web_to):
    return union([prism_x(tear_down(r, c), x0, x1), prism_x(rect((c[0] - 0.9, web_to), (c[0] + 0.9, c[1])), x0, x1)])


for i, (y, z) in enumerate(USB_W):
    web_to = FLR1 - 0.01 if z < 15 else USB_W[i - 2][1]
    tray_add.append(post_x((y, z), SPACER_R[i], USB_PCB_BACK + 1.57, L - EW + 0.01, web_to))
    tray_add.append(post_x((y, z), 2.6, USB_PCB_BACK - 7.5, USB_PCB_BACK, web_to))   # 1.67 skin behind the thread hole
    tray_cut.append(prism_x(cs_hull(circ(1.35 + HM, (y, z), 48), circ(1.35 + HM, (y, z + 0.2), 48)), USB_PCB_BACK + 1.0, L + 0.1))
    tray_cut.append(prism_x(tear(CB_R, (y, z), CB_R + 0.5), L - CB_D, L + 0.1))
    tray_cut.append(xcyl(USB_PCB_BACK - 5.83, USB_PCB_BACK + 0.05, (y, z), 0.95, 24))
shell = rect((YU + USB_SHELL[0], ZU + USB_SHELL[1]), (YU + USB_SHELL[2], ZU + USB_SHELL[3]))
slot = cs_hull(shell.offset(0.25 + HM, mf.JoinType.Square), shell.offset(0.25 + HM, mf.JoinType.Square).translate((0, 0.2)))
sb = slot.bounds()
tray_add.append(prism_x(rect((sb[0] - 1.9, FLR1 - 0.01), (sb[2] + 1.9, sb[3] + 1.8)), SLEEVE_X0, L - EW + 0.01))
tray_cut.append(prism_x(slot, SLEEVE_X0 - 0.1, L + 0.1))
grow = 1.31 / math.tan(math.radians(50))
my, mz = USB_MOUTH
tray_cut.append(hull([(L - 1.3, my + a * 6.75, mz + b * 3.75) for a in (-1, 1) for b in (-1, 1)]
                     + [(L + 0.01, my + a * (6.75 + grow), mz + b * (3.75 + grow)) for a in (-1, 1) for b in (-1, 1)]))
# jack, TB3M, PVB3 holes (+0.25/side, +0.2 roof; teardrop/flat-bridge tops)
JK_HOLE = cs_hull(circ(4.765 + 0.25 + HM, JK, 96), tear(4.765 + 0.25 + HM, (JK[0], JK[1] + 0.2), 6.0, 96))
TB_HOLE = cs_hull(circ(5.555 + 0.25 + HM, TB, 96), tear(5.555 + 0.25 + HM, (TB[0], TB[1] + 0.2), 6.8, 96)) ^ \
    rect((TB[0] - 20, TB[1] - 4.98 - 0.25 - HM), (TB[0] + 20, TB[1] + 20))
pvb = circ(8.25 + HM, PV, 96) ^ rect((PV[0] - 20, PV[1] - 7.55 - HM), (PV[0] + 20, PV[1] + 7.55 + HM))
PV_HOLE = cs_hull(pvb, pvb.translate((0, 0.2)))
for cs in (JK_HOLE, TB_HOLE, PV_HOLE):
    tray_cut.append(prism_x(cs, L - EW - 0.1, L + 0.1))
# tie-off: two slots, the bar between them takes the strap
for y0, y1 in TIE_SLOTS:
    tray_cut.append(box((L - EW - 0.1, y0, TIE_Z[0]), (L + 0.1, y1, TIE_Z[1])))
tray = difference(union([floor, endwall] + tray_add), tray_cut)


# ============================================================== FROZEN-TRAY assertion: the tray built above must be main's printed tray
def frozen_tray_check():
    ref = trimesh.load(MAIN_TRAY_STL, force="mesh")           # main's export, print orientation (bed at z = 0)
    t = ck.mesh(tray)
    dv = abs(t.volume - ref.volume)
    db = np.abs((t.bounds - [0, 0, t.bounds[0][2]]) - ref.bounds).max()
    msg = "tray %.3f cm3 vs main's truewedge_tray.stl %.3f cm3 (|dV| %.4f mm3); bounds (bed-aligned) max diff %.5f mm; extents %s" % (
        t.volume / 1e3, ref.volume / 1e3, dv, db, np.round(t.extents, 3).tolist())
    return dv < 0.05 and db < 1e-3, msg


FROZEN_OK, FROZEN_MSG = frozen_tray_check()
assert FROZEN_OK, "tray differs from main's printed tray: " + FROZEN_MSG

# ============================================================== assembly + declarations
rep = ck.Report("truewedge_hybrid_lid (main's printed tray + new hood: OLED + dial + CoreS3 SE, branch hybrid-cores3, 2026-10-23)")
rep.ok("bodies", "frozen tray == main's printed tray", FROZEN_MSG)
asm = ck.Assembly(report=rep, floor_z=-FEET)
asm.add_printed("tray", tray)
asm.add_printed("hood", hood, print_matrix=PRINT_HOOD)
for n, g in parts.items():
    asm.add_part(n, g, connectors=connectors.get(n, ()))
HOOD_SET = ["hood"] + hood_parts

# --- seating contacts and fits (every exemption has its reason). Each zone reaches >= 1.2 past its interface (CHECKS.md).
E = 1.2
asm.contact("tray", "steel plate", box((-1, -1, PLATE - E), (L + 1, D + 1, FLR0 + E)), "tray floor epoxied to the plate (0.04 glue line)")
asm.contact("hood", "steel plate", box((-1, -1, PLATE - E), (L + 1, D + 1, PLATE + E)), "hood walls and magnet bosses stand on the steel")
asm.contact("rubber feet", "steel plate", box((-1, -1, -E), (L + 1, D + 1, E)), "adhesive feet under the plate")
asm.contact("18650 holder BH-18650-W", "tray", box((HX0 - E, HY0 - E, FLR1 - E), (HX1 + E, HY1 + E, FLR1 + E)),
            "holder epoxied to the floor (MPD: glue or tape mount)")
asm.contact("18650 cell 35E", "18650 holder BH-18650-W", union([xcyl(CELL_AX[0] - CELL_LEN / 2 - E, CELL_AX[0] + CELL_LEN / 2 + E, CELL_AX[1:], CELL_R + E),
            box((CELL_AX[0] - CELL_LEN / 2 - E, CELL_AX[1] - CELL_R - E, CELL_AX[2]), (CELL_AX[0] + CELL_LEN / 2 + E, CELL_AX[1] + CELL_R + E, HZ1 + E))]),
            "cell sits in the holder's spring contacts (MPD BH-18650-W, made for protected cells)")
for side, x in (("left", HX0), ("right", HX1)):
    asm.contact("cell lead zone %s" % side, "18650 holder BH-18650-W", box((x - E, LEAD_Y[0] - E, LEAD_Z[0] - E), (x + E, LEAD_Y[1] + E, LEAD_Z[1] + E)),
                "the lead leaves the holder end here")


def thread(screw_name, printed, zone, why):
    asm.allow_interference(screw_name, printed, why, zone=zone)
    asm.contact(screw_name, printed, zone, why)


TF = "thread-forming screw: its thread is formed into the printed hole (hole 0.82-0.86 d1, EJOT/Screwerk PET guidance)"
# PowerBoost
asm.contact("PowerBoost 1000C", "tray", union([cylinder((x, y, PB_Z - E), (x, y, PB_Z + 0.3), 2.6 + E) for x, y, _ in PB_W]), "PCB seats on its 4 bosses")
asm.contact("PowerBoost screws", "PowerBoost 1000C", union([cylinder((x, y, PB_Z - 0.1), (x, y, PB_TOPZ + 1.6 + E), 2.0 + E) for x, y, _ in PB_W]),
            "screw heads clamp the PCB; shanks pass its D2.5/D2.3 holes")
thread("PowerBoost screws", "tray", union([cylinder((x, y, FLR0 + 1.5), (x, y, PB_TOPZ + 0.1), 1.1 + E) for x, y, _ in PB_W]), TF)
# hub
asm.contact("STEMMA hub 5625", "tray", union([cylinder((x, y, HUBZ - E), (x, y, HUBZ + 0.3), 2.6 + E) for x, y in HUB_W]), "PCB seats on its 4 posts")
asm.contact("hub screws", "STEMMA hub 5625", union([cylinder((x, y, HUBZ - 0.1), (x, y, HUB_TOP + 1.6 + E), 2.0 + E) for x, y in HUB_W]),
            "screw heads clamp the PCB; shanks pass its D2.5 holes")
thread("hub screws", "tray", union([cylinder((x, y, HUB_TOP - 6.6), (x, y, HUBZ + 0.1), 1.1 + E) for x, y in HUB_W]), TF)
# Sparkle
asm.contact("Sparkle Motion Mini", "tray", union([cylinder((SP_SCREW[0], SP_SCREW[1], SP_Z - E), (SP_SCREW[0], SP_SCREW[1], SP_Z + 0.3), 2.6 + E)]
            + [xform(box((29.68 - E, y0 - E, -E), (32.58 + E, y1 + E, 1.99 + 0.25 + 1.6 + E)), SP_M) for y0, y1 in LIP_Y]),
            "PCB seats on its boss; its corners sit on the lip seats under fixed lips (0.25 vertical play, PCB end 0.3 from the posts)")
asm.contact("Sparkle screw", "Sparkle Motion Mini", cylinder((SP_SCREW[0], SP_SCREW[1], SP_Z - 0.1), (SP_SCREW[0], SP_SCREW[1], SP_TOP + 1.6 + E), 2.0 + E),
            "screw head clamps the PCB")
thread("Sparkle screw", "tray", cylinder((SP_SCREW[0], SP_SCREW[1], FLR0 + 1.5), (SP_SCREW[0], SP_SCREW[1], SP_TOP + 0.1), 1.1 + E), TF)
asm.contact("Sparkle terminal wires", "Sparkle Motion Mini", xform(box((30.62 - E, 2.9 - E, 1.99 - E), (30.62 + E, 16.9 + E, 9.85 + E)), SP_M),
            "wires enter the terminal block")
# USB-C board
for i, (y, z) in enumerate(USB_W):
    n = "USB screw %d" % (i + 1)
    asm.contact(n, "tray", xcyl(L - CB_D - E, L + 0.05, (y, z), CB_R + E), "screw head bears on its counterbore floor")
    thread(n, "tray", xcyl(USB_PCB_BACK - 6.0, USB_PCB_BACK + 1.57 + E, (y, z), 1.1 + E), TF)
    asm.contact(n, "USB-C 5993", xcyl(USB_PCB_BACK - E, USB_PCB_BACK + 1.57 + E, (y, z), 1.1 + E), "shank passes the board's D2.5 hole (0.15/side)")
asm.contact("USB-C 5993", "tray", union([box((USB_PCB_BACK - E, y - 3.1 - E, FLR1 - 0.1), (USB_PCB_BACK + 1.57 + E, y + 3.1 + E, USB_W[3][1] + 3.1 + E))
                                          for y in (USB_W[0][0], USB_W[1][0])]),
            "board clamped between the wall-side spacers and the back bosses (and their webs)")
asm.contact("USB-C wires", "USB-C 5993", box((USB_PCB_BACK - 0.45 - E, YU + 6.2 - E, ZU + 1.0 - E), (USB_PCB_BACK + E, YU + 24.3 + E, ZU + 14.2 + E)),
            "VBUS/GND wires soldered to the header pads")
# jack, TB3M, PVB3: clamped faces (the bore itself is held to 0.25/side by the holes check)
asm.contact("Earbud jack 35RM3LS", "tray", union([xcyl(L - EW - E, L - EW + E, JK, 6.35 + E), xcyl(L - E, L + E, JK, 7.33 + E)]),
            "flange inside and washer outside clamp the wall")
asm.contact("Pod lead TB3M", "tray", union([xcyl(L - E, L + E, TB, 5.905 + E), xcyl(L - EW - E, L - EW + E, TB, 8.2 + E)]),
            "flange outside and washer inside clamp the wall")
asm.contact("Power switch PVB3F230SS3R1", "tray", union([xcyl(L - E, L + E, PV, 9.0 + E), xcyl(L - EW - E, L - EW + E, PV, 11.0 + E)]),
            "bezel outside and nut inside clamp the wall")
# encoder, knob, OLED in the hood
asm.contact("Rotary encoder 5880", "hood", union([pcyl(x, v, EW_PCB - 0.3, EW_PCB + E, 2.6 + E) for x, v in ENC_W]), "PCB seats on its 4 hood bosses")
for i in ENC_SCREWED:
    x, v = ENC_W[i]
    n = "encoder screw %d" % (i + 1)
    asm.contact(n, "Rotary encoder 5880", pcyl(x, v, EW_PCB - 1.57 - 1.6 - E, EW_PCB + E, 2.0 + E), "screw head clamps the PCB; shank in its D2.5 hole")
    thread(n, "hood", pcyl(x, v, EW_PCB - 1.57 - 0.1, EW_PCB + 5.5, 1.1 + E), TF)
asm.contact("knob D25 [u]", "Rotary encoder 5880", pcyl(*SHAFT, KNOB_W0 - 0.2, KNOB_W0 + 12.0 + E, 3.05 + E), "knob bore on the D-shaft")
asm.contact("OLED 4741", "hood", union([pcyl(OLED_W[i][0], OLED_W[i][1], OW_PCB - 1.57, OW_PCB + 0.3, 1.5 + E) for i in OLED_SCREWED]),
            "PCB seats on its 4 corner screw bosses")
asm.clearance_zone("OLED 4741", "hood", union([pcyl(OLED_W[i][0], OLED_W[i][1], OW_PCB - 0.5, 0.3, 4.0) for i in OLED_SCREWED]), 0.9,
                   "corner screw bosses (D3.0 for M1.6) sit 0.95 from the glass edge: the hole is 2.45 from the glass on #4741; the glass edge is a passive panel frame, nothing moves there")
asm.clearance_zone("OLED 4741", "hood", pbox((GLASS[0] - 1.5, GLASS[1] - 1.5, OW_PCB - 0.2), (GLASS[2] + 1.5, GLASS[3] + 1.5, TOP + 1.5)), 0.2,
                   "glass face %.2f under the top plate's inner face (max-thickness glass %.1f; nominal 1.5 leaves %.2f): a static panel behind its window, "
                   "brought forward as far as the M1.6 x %g screws allow" % (-(OW_PCB + OLED_GLASS_T) + OLED_POCKET, OLED_GLASS_T, -(OW_PCB + 1.5) + OLED_POCKET, OLED_SCREW_L))
for i in OLED_SCREWED:
    x, v = OLED_W[i]
    n = "OLED screw %d" % (i + 1)
    asm.contact(n, "OLED 4741", pcyl(x, v, OW_PCB - 1.57 - 1.3 - E, OW_PCB + 0.3, 1.6 + E), "screw head clamps the PCB; shank in its D2.5 hole")
    thread(n, "hood", pcyl(x, v, OW_PCB - 1.57 - 0.1, OW_PCB - 1.57 + OLED_SCREW_L + 0.1, 0.8 + E), TF)
for k, (x, y) in MAGS.items():
    asm.contact("magnet %s" % k, "hood", cylinder((x, y, PLATE + MAG_GAP - 0.1), (x, y, PLATE + MAG_GAP + MAG_H + E), POCKET_R + E),
                "magnet epoxied at the top of its D10.4 pocket (0.2/side)")
# CoreS3 SE in its pocket: 0.35/side to the pocket edges, left wall and right stubs; back-cover edge on the 45-deg rails
c3_band = difference(pbox((PK[0] - E, PK[1] - E, C3_BACK - E), (PK[2] + E, PK[3] + E, TOP + E)),
                     [pbox((PK[0] + C3_GAP + 2.5, PK[1] + C3_GAP + 2.5, C3_BACK - E - 1), (PK[2] - C3_GAP - 2.5, PK[3] - C3_GAP - 2.5, TOP + E + 1))])
asm.contact("CoreS3 SE", "hood", c3_band,
            "located by the 54.7 pocket (0.35/side, a slip fit for a 54.0 body) and seated on the 45-deg rails along its back-cover edges "
            "(0.02 line gap): the inward stop for touch presses")
for n, (x, v) in zip(C3_SCREWS, C3_FRONT):
    asm.contact(n, "hood", pcyl(x, v, RAIL_TOP - M3BH["k"] - E, RAIL_TOP + E, M3BH["dk"] / 2 + E), "button head bears on the rail top")
    asm.clearance_zone(n, "hood", pcyl(x, v, RAIL_TOP - 0.1, C3_BACK + 0.1, C3_HOLE_R + E), 0.25,
                       "shank in its D3.56 rail U-slot (0.28/side) and past the rail's 45-deg underside")
    z = pcyl(x, v, C3_BACK - 0.1, RAIL_TOP + 20.0 + 0.1, 2.0 + E)
    asm.allow_interference(n, "CoreS3 SE", "M3 passes the back cover's D3.2 hole into the corner insert (STL: insert pocket Y 0.8..6.8; "
                           "tip at Y 4.8, 4.0 engaged) [u: M3 per CNX; M5 lists the bundled hex key for M2.5]", zone=z)
    asm.contact(n, "CoreS3 SE", z, "screw inside the CoreS3's own corner hole and insert (modelled as a solid hull)")

# --- holes: every connector passes THROUGH its hole (+0.25/side, +0.2 roof on horizontal holes)
asm.hole("earbud jack hole", "tray", "Earbud jack 35RM3LS", (L - EW, JK[0], JK[1]), (1, 0, 0), (0, EW))
asm.hole("TB3M D-hole", "tray", "Pod lead TB3M", (L - EW, TB[0], TB[1]), (1, 0, 0), (0, EW))
asm.hole("PVB3 double-D cutout", "tray", "Power switch PVB3F230SS3R1", (L - EW, PV[0], PV[1]), (1, 0, 0), (0, EW))
asm.hole("USB-C slot + sleeve", "tray", "USB-C 5993", (SLEEVE_X0, USB_MOUTH[0], USB_MOUTH[1]), (1, 0, 0), (0.05, (L - 1.3) - SLEEVE_X0 - 0.07))
for i, (y, z) in enumerate(USB_W):
    asm.hole("USB screw %d through wall + spacer" % (i + 1), "tray", "USB screw %d" % (i + 1), (L - CB_D, y, z), (-1, 0, 0),
             (0, (L - CB_D) - (USB_PCB_BACK + 1.57)))
asm.hole("encoder bushing hole", "hood", "Rotary encoder 5880", P(*SHAFT, 0.0), NRM, (0, TOP), up=PRINT_UP_HOOD)

# --- thin / overhang allowances (typed, with limits; a stale one fails)
asm.allow_thin("hood", union([pcyl(OLED_W[i][0], OLED_W[i][1], OW_PCB - 0.2, TOP + 0.2, 1.7) for i in OLED_SCREWED]), 0.75,
               "M1.6 thread-forming boss D3.0 = 1.875 d1 (Screwerk PET 1.85 d1); >=0.95 from the OLED glass (A7); "
               "0.8 skin (4 layers) left over each blind screw hole so the board can sit close under the top plate")
asm.allow_thin("hood", pbox((WINDOW[0] - WIN_CH - 1.5, WINDOW[1] - WIN_CH - 1.5, -0.2), (WINDOW[2] + WIN_CH + 1.5, WINDOW[3] + WIN_CH + 1.5, TOP + 0.2)), 1.1,
               "OLED window bezel: 1.2 straight lip + 45-deg chamfer on the outer 1.2 (6 layers at the edge; a passive frame, nothing bears on it)")
asm.allow_thin("tray", xcyl(USB_PCB_BACK + 1.4, L - CB_D + 0.1, USB_W[0], CB_R + 0.3), 0.5,
               "compression spacer (not threaded) beside the board's 0603 (1.05 clear): D4.2 around the D2.7 + roof bore; its counterbore floor ring is 1.3")
asm.allow_thin("tray", union([xcyl(USB_PCB_BACK + 1.4, L - EW + 0.2, c, 3.4) for c in USB_W[1:]]), 1.4,
               "compression spacers D6.1 around the D2.7 + 0.2 roof bore (1.5 above it)")
for nm, cs, br in (("earbud jack hole roof", JK_HOLE, 3.5), ("TB3M hole roof", TB_HOLE, 3.5), ("PVB3 cutout roof", PV_HOLE, 7.5)):
    b = cs.bounds()
    asm.allow_overhang("tray", nm, box((L - EW - 0.5, b[0] - 0.5, (b[1] + b[3]) / 2), (L + 0.5, b[2] + 0.5, b[3] + 0.5)),
                       "horizontal hole roof: teardrop flanks + short flat bridge", cantilever=1.5, bridge=br)
asm.allow_overhang("tray", "USB slot + sleeve roof", box((SLEEVE_X0 - 0.5, sb[0] - 0.5, USB_MOUTH[1]), (L + 0.5, sb[2] + 0.5, sb[3] + 0.5)),
                   "flat 9.6 bridge over the USB-C shell slot (survey_usbc: flat top is fine in PETG)", cantilever=1.5, bridge=10.5)
for i, (y, z) in enumerate(USB_W):
    asm.allow_overhang("tray", "USB screw %d bore + counterbore" % (i + 1), box((USB_PCB_BACK - 6.5, y - 3.0, z), (L + 0.5, y + 3.0, z + 3.2)),
                       "D2.7 bore bridge, D1.9 thread-hole bridge, teardrop counterbore", cantilever=1.5, bridge=3.0)
for j, (y0, y1) in enumerate(TIE_SLOTS):
    asm.allow_overhang("tray", "tie slot %d roof" % (j + 1), box((L - EW - 0.5, y0 - 0.5, TIE_Z[1] - 0.5), (L + 0.5, y1 + 0.5, TIE_Z[1] + 0.5)),
                       "3.0 flat bridge over the strap slot", bridge=3.5)
for j, lp in enumerate(sp_lips):
    lo = np.array(lp.bounding_box()[:3])
    hi = np.array(lp.bounding_box()[3:])
    asm.allow_overhang("tray", "Sparkle lip %d" % (j + 1), box(lo - 0.5, hi + 0.5), "fixed lip over the PCB corner: 1.1 cantilever", cantilever=1.4)
for x0 in (17.5, 21.5, 25.5):
    asm.allow_overhang("hood", "inlet slot y%.1f" % x0, box((-0.5, x0 - 0.5, 7.0), (WALL + 0.5, x0 + 2.5, 9.0)), "2.0 bridge over a vent slot (its ends lean 20 deg in print)", bridge=2.6, cantilever=0.8)
for x0 in (22.0, 26.0, 30.0, 34.0, 38.0, 42.0):
    asm.allow_overhang("hood", "exhaust slot x%.0f" % x0, box((x0 - 0.5, D - WALL - 0.5, 37.0), (x0 + 2.5, D + 0.5, 39.0)), "2.0 bridge over a vent slot (its ends lean 20 deg in print)", bridge=2.6, cantilever=0.8)

for x, z0, z1 in ENC_WIN:
    if z0 > PLATE:
        asm.allow_overhang("hood", "dial driver window x%.1f floor" % x, box((x - 2.5, D - WALL - 0.5, z0 - 0.5), (x + 2.5, D + 0.5, z0 + 0.5)),
                           "4.0 bridge under the back-wall driver window (its face leans 28 deg in print)", cantilever=2.2, bridge=4.5)

# --- features that must survive in the final parts
for x0, x1 in FIN_X:
    asm.feature("hood", "cell fin x%.0f" % x0, box((x0 + 0.1, CELL_AX[1] - 4.9, RIB_Z0 + 0.1), (x1 - 0.1, CELL_AX[1] + 4.9, RIB_Z0 + 1.0)))
for j, (xw, sg) in enumerate(((WALL, 1), (PWALL[0], -1))):
    asm.feature("hood", "CoreS3 seat rail %s (front screw)" % ("left", "right")[j],
                hull([tuple(P(xw + sg * d, v, w)) for d in (1.0, 2.5) for v in (RAIL_V0 + 1.0, STUB_LO[1] - 1.0) for w in (-23.0, -21.0)]))
asm.feature("hood", "end-wall skirt", box((SKIRT_X + 0.1, 30.0, z_in(32.0) + 0.1), (L - 0.1, 32.0, z_in(30.0) + 3.0)))
for k, (x, y) in MAGS.items():
    asm.feature("hood", "magnet boss %s" % k, difference(cylinder((x, y, PLATE + 0.1), (x, y, BOSS_TOP - 0.1), MR - 0.1), cylinder((x, y, PLATE), (x, y, BOSS_TOP), POCKET_R + 0.1)))
asm.feature("tray", "tie-off bar", box((L - EW + 0.1, TIE_SLOTS[0][1] + 0.1, TIE_Z[0] + 0.1), (L - 0.1, TIE_SLOTS[1][0] - 0.1, TIE_Z[1] - 0.1)))
asm.feature("tray", "baffle", box((TX0 + 0.1, HY1 + 1.1, FLR1 + 0.1), (41.9, HY1 + 2.7, 21.9)))

# --- zones in use (final assembly; hood on)
QT = ck.PlugSpec("STEMMA QT (JST-SH 4p) plug + 28 AWG bend", "concept_truewedge 4.5 / acid A6", width=8.0, height=4.5, length=12.0)
asm.connector("Sparkle Motion Mini", "STEMMA QT", QT, tf(SP_M, [(13.78, 0.57, 1.99 + 1.48)])[0], (0, -1, 0), (0, 0, 1))
asm.connector("OLED 4741", "STEMMA QT up-slope", QT, tuple((O_M @ [35.12, 23.48, 3.05, 1])[:3]), tuple(P(0, 1, 0) - P(0, 0, 0)), NRM)
for nm, fx in HUB_SOCK.items():
    asm.connector("STEMMA hub 5625", nm, QT, (HUBX0 + fx, HUBY0 + 8.82, HUBZ + 5.87), (0, 0, 1), (1, 0, 0))
ENC_QT = tuple((E_M @ [0.06, 12.7, 3.05, 1])[:3])
OLED_QT = tuple((O_M @ [35.12, 23.48, 3.05, 1])[:3])
asm.connector("Rotary encoder 5880", "STEMMA QT down-slope", QT, ENC_QT, tuple(-MP[:3, 1]), NRM)
DOWNSLOPE = tuple(-MP[:3, 1])
P5978 = ck.PlugSpec("Adafruit #5978 USB-C plug breakout 24.1 x 14.3 x 3.1 (6.65 mated) + 2 soldered leads",
                    "adafruit.com/product/5978 (2026-10-21); USB Type-C plug mating length 6.65; zone 17.45 out + 6.5 lead bend", width=15.0, height=5.0, length=24.0)
GROVE = ck.PlugSpec("Grove HY2.0-4P plug + 4-wire bend", "Seeed Grove cable housing ~9.9 x 5 x 8.5 [u]; CoreS3 PORT.A opening 10.3 x 5.3 (CoreS3-SE.stl)",
                    width=10.5, height=5.5, length=16.0)
asm.connector("CoreS3 SE", "USB-C (5 V in)", P5978, C3_USB, (1, 0, 0), tuple(NRM))
asm.connector("CoreS3 SE", "Grove PORT.A (UART)", GROVE, C3_GROVE, (1, 0, 0), tuple(NRM))
USBC = ck.PlugSpec("USB-C plug overmold", "survey_usbc (12.34 x 6.5 x 30)", width=12.34, height=6.5, length=30.0)
asm.connector("USB-C 5993", "USB-C receptacle", USBC, (L - 1.3, USB_MOUTH[0], USB_MOUTH[1]), (1, 0, 0), (0, 0, 1))
EAR = ck.PlugSpec("right-angle 3.5 mm earbud plug D14", "survey_jack (D14 x 25)", width=14.0, height=14.0, length=25.0)
asm.add_zone(ck.plug_zone("earbud plug", EAR, (L + 8.8, JK[0], JK[1]), (1, 0, 0), (0, 0, 1), owners=("Earbud jack 35RM3LS",)))
TA3 = ck.PlugSpec("Switchcraft TA3FLX D10.5 x 35.9 + boot", "TA_FX rev H (zone D18 x 45)", width=18.0, height=18.0, length=45.0)
asm.add_zone(ck.plug_zone("TA3FLX pod-lead plug", TA3, (L + 1.27, TB[0], TB[1]), (1, 0, 0), (0, 0, 1), owners=("Pod lead TB3M",)))
FINGER = ck.ToolSpec("fingertip on the PVB3 actuator", "MIL-STD-1472H pushbutton practice (single finger, min 13 between buttons); D20 for a 95th-pct fingertip",
                     diameter=20.0, length=25.0)
asm.add_zone(ck.finger_zone("PVB3 press", FINGER, (L + 1.5, PV[0], PV[1]), (1, 0, 0), owners=("Power switch PVB3F230SS3R1",)))
GRIP = ck.ToolSpec("thumb + finger on a D25 knob", "MIL-STD-1472H knob practice (D25 knob + 10 per finger pad)", diameter=45.0, length=16.0)
asm.add_zone(ck.finger_zone("knob grip", GRIP, P(*SHAFT, KNOB_W0), NRM, owners=("knob D25 [u]", "Rotary encoder 5880")))
SOCK_JACK = ck.ToolSpec("1/2 in socket on the jack nut (outside)", "Facom R.9/16 D18.7 x 22 used as the upper bound (RS 2360901) + extension", od=18.7, length=100.0)
asm.add_zone(ck.socket_zone("jack nut socket (outside)", SOCK_JACK, (L + 0.01, JK[0], JK[1]), (1, 0, 0), owners=("Earbud jack 35RM3LS",)))
PH0 = dict(blade=3.0, blade_len=40.0, handle=15.0, handle_len=94.0)


def driver_zone(name, tip, axis_out, owners, spec_name, source, dims=None):
    k = dims or PH0
    a = np.asarray(axis_out, float) / np.linalg.norm(axis_out)
    t = np.asarray(tip, float)
    g = union([cylinder(t, t + a * k["blade_len"], k["blade"] / 2, 24),
               cylinder(t + a * k["blade_len"], t + a * (k["blade_len"] + k["handle_len"]), k["handle"] / 2, 32)])
    return ck.Zone(name, g, ck.ToolSpec(spec_name, source, **k), "tool", owners)


WIHA = "Wiha PicoFinish 261 PH0 x 40 (OAL 134; handle modelled D15, listed 9-13)"
for i, (y, z) in enumerate(USB_W):
    asm.add_zone(driver_zone("USB screw %d driver (outside)" % (i + 1), (L - 0.1, y, z), (1, 0, 0), ("USB screw %d" % (i + 1),), WIHA,
                             "klium.nl / ehorst.de Wiha 261 listings"))

# --- retention (each part must be stopped in +-x, +-y, +-z)
for n in ("PowerBoost 1000C", "Sparkle Motion Mini", "USB-C 5993", "Earbud jack 35RM3LS", "Pod lead TB3M", "Power switch PVB3F230SS3R1",
          "Rotary encoder 5880", "OLED 4741", "STEMMA hub 5625", "CoreS3 SE"):
    asm.retain(n, travel=1.0)
asm.retain("18650 cell 35E", travel=2.5)
asm.retain("18650 holder BH-18650-W", travel=1.2, free={"+z": "epoxied to the floor (MPD BH-18650-W: glue or tape mount)"})
for k in MAGS:
    asm.retain("magnet %s" % k, travel=1.3)
asm.retain("hood", travel=1.0, free={"+z": "held down by 2 magnets (~17 N); lifting it is the cell swap"})

# --- paths
asm.path("hood lift-off", HOOD_SET, [ck.translate((0, 0, 50.0))])
asm.path("hood tip-back onto its back wall (lift %.0f)" % LIFT, HOOD_SET, [ck.translate((0, 0, LIFT)), ck.rotate((0, D, PLATE + LIFT), (1, 0, 0), -90.0)])
HOOD_EX = {n: "removed first (path 'hood lift-off')" for n in HOOD_SET}
asm.path("cell lift-out (hood off)", ["18650 cell 35E"], [ck.translate((0, 0, 30.0))], exclude=HOOD_EX)
asm.path("Sparkle removal (screw out, hood off)", ["Sparkle Motion Mini"],
         [ck.translate((-SP_SLIDE, 0, 0)), ck.translate((0, 0, 7.0)), ck.translate((0, -5.5, 0)), ck.translate((0, 0, 40.0))],
         exclude=dict(HOOD_EX, **{"Sparkle screw": "removed first", "Sparkle terminal wires": "pod wires unscrewed from the terminal block first"}))

# --- unused on-board connectors (documented, no zone needed)
for n, why in (("Sparkle USB-C", "unused: 5 V comes in through MF-R110 to JP1; firmware is updated over WiFi or with the board out (1 screw)"),
               ("Sparkle D13 JST-SH", "unused (no piezo)"),
               ("PowerBoost micro-USB", "unused: charging comes from the #5993 on the end wall"),
               ("PowerBoost JST-PH", "unused: the cell is soldered to BAT/GND through an inline JST-PH pair"),
               ("encoder up-slope STEMMA QT", "unused: the hub cable plugs into the down-slope socket (the up-slope zone would run into the back wall)"),
               ("hub sockets 1 and 4", "spare (passive 5-port hub; 3 sockets used)"),
               ("OLED down-slope STEMMA QT", "unused: the cable uses the up-slope socket"),
               ("CoreS3 power button", "inside the box (port-side face, v %.1f): the SE starts on USB 5 V (CONFIRMED 2026-11-09: the SE boots when USB 5 V is applied)" % (C3_VC - 13.0)),
               ("CoreS3 back screw holes", "keep the CoreS3's 2 stock case screws (front screws only, hybrid_lid_budget sec. 5)"),
               ("CoreS3 microSD / M5-Bus / reset", "unused while docked (piece library is edited on the touch UI)")):
    rep.info("zones", n, why)

# ============================================================== stage assemblies (zones only): S2 = hood off, S3 = hood on the bench
SOCK_PV = ck.ToolSpec("3/8-in long socket for the PVB3 nut [u]", "Facom J.22LA 60 long (RS 2359706); OD [u], D30 assumed; + extension", od=30.0, length=100.0)
# S1: power switch nut tightened before the hub goes in (assembly order: switch, then hub)
s1 = ck.Assembly(report=rep, floor_z=-FEET)
s1.add_printed("tray", tray)
for n, g in parts.items():
    if n not in hood_parts and n not in ("STEMMA hub 5625", "hub screws"):
        s1.add_part(n, g)
s1.add_zone(ck.socket_zone("[S1 before the hub] PVB3 nut long socket along the axis", SOCK_PV, (L - EW - 0.01, PV[0], PV[1]), (-1, 0, 0),
                           owners=("Power switch PVB3F230SS3R1",)))
s2 = ck.Assembly(report=rep, floor_z=-FEET)
s2.add_printed("tray", tray)
for n, g in parts.items():
    if n not in hood_parts:
        s2.add_part(n, g)
SOCK_TB = ck.ToolSpec("Facom R.9/16 1/4-in socket on an extension", "RS 2360901 (D18.7 x 22); extension modelled at D18.7", od=18.7, length=128.0)
s2.add_zone(ck.socket_zone("[S2 hood off] TB3M nut socket along the axis", SOCK_TB, (L - EW - 0.5, TB[0], TB[1]), (-1, 0, 0), owners=("Pod lead TB3M",)))
for i, (x, y, _) in enumerate(PB_W):
    s2.add_zone(driver_zone("[S2 hood off] PowerBoost screw %d driver" % (i + 1), (x, y, PB_TOPZ + 1.6), (0, 0, 1), ("PowerBoost screws",), WIHA,
                            "klium.nl / ehorst.de Wiha 261 listings"))
s2.add_zone(driver_zone("[S2 hood off] Sparkle screw driver", (SP_SCREW[0], SP_SCREW[1], SP_TOP + 1.6), (0, 0, 1), ("Sparkle screw",), WIHA,
                        "klium.nl / ehorst.de Wiha 261 listings"))
for i, (x, y) in enumerate(HUB_W):
    s2.add_zone(driver_zone("[S2 hood off] hub screw %d driver" % (i + 1), (x, y, HUB_TOP + 1.6), (0, 0, 1), ("hub screws",), WIHA,
                            "klium.nl / ehorst.de Wiha 261 listings"))
for j, yt in enumerate((4.4, 7.9, 11.4, 14.9)):
    tip = tf(SP_M, [(26.8, yt, 9.85)])[0]
    s2.add_zone(driver_zone("[S2 hood off] terminal screw %d driver" % (j + 1), tip, (0, 0, 1), ("Sparkle Motion Mini",),
                            "Wiha PicoFinish 260 slotted 2.0 x 40 (OAL 140)", "tequipment.net Wiha 26029"))
TIE = ck.ToolSpec("hook-and-loop tie 12.7 x 2", "VELCRO ONE-WRAP 1/2 in", width=12.7, thickness=2.0)
tie_zone = union([box((L - EW, y0 + 0.01, TIE_Z[0] + 0.01), (L + 0.01, y1 - 0.01, TIE_Z[1] - 0.01)) for y0, y1 in TIE_SLOTS]
                 + [box((L - EW - 3.0, TIE_SLOTS[0][0] + 0.01, TIE_Z[0] + 0.01), (L - EW, TIE_SLOTS[1][1] - 0.01, TIE_Z[1] - 0.01))])
s2.add_zone(ck.Zone("[S2] tie-off strap path behind the bar", tie_zone, TIE, "other", owners=()))

s3 = ck.Assembly(report=rep)
s3.add_printed("hood", hood, print_matrix=PRINT_HOOD)
for n in hood_parts:
    s3.add_part(n, parts[n])
PH0_75 = dict(blade=3.0, blade_len=75.0, handle=18.0, handle_len=100.0)
for i in ENC_SCREWED:
    x, v = ENC_W[i]
    s3.add_zone(driver_zone("[S3 hood on bench] encoder screw %d driver (through its back-wall opening)" % (i + 1), P(x, v, EW_PCB - 1.57 - 1.6), -NRM,
                            ("encoder screw %d" % (i + 1),), "Wiha PicoFinish 261P PH0 x 75 art. 42414 (OAL 175, handle D18; blade D3 [u])",
                            "digicat.wiha.com 261P table (read 2026-10-23)", dims=PH0_75))
for i in OLED_SCREWED:
    x, v = OLED_W[i]
    s3.add_zone(driver_zone("[S3 hood on bench] OLED screw %d driver" % (i + 1), P(x, v, OW_PCB - 1.57 - 1.3), -NRM, ("OLED screw %d" % (i + 1),),
                            "Wiha PicoFinish 261 PH0 x 40 (fits M1.6 PT pan heads)", "klium.nl / ehorst.de Wiha 261 listings"))
HEX2 = "Wiha PicoFinish 263 hex 2.0 x 40 [u: envelope taken as the 261 PH0 x 40: blade D3 x 40, handle D15 x 94]"
for n, (x, v) in zip(C3_SCREWS, C3_FRONT):
    s3.add_zone(driver_zone("[S3 hood on bench] %s driver" % n, P(x, v, RAIL_TOP - M3BH["k"]), -NRM, (n,), HEX2, "wiha.com PicoFinish 263 range"))


# ============================================================== run
def summary():
    hb = np.array(hood.bounding_box())
    kb = np.array(parts["knob D25 [u]"].bounding_box())
    lines = ["outer: L %.2f x D %.2f x H %.2f (front) / %.2f (back) mm + %.1f feet; slope %.0f deg; knob top z %.2f (main: 31.5 / %.2f, 20 deg)"
             % (L, D, HF_H, zh_out(D - BK), FEET, math.degrees(SLOPE_H), kb[5], z_out(D - BK)),
             "printed volumes: hood %.1f cm3, tray %.1f cm3 (PETG ~%.0f g / %.0f g)" % (hood.volume() / 1e3, tray.volume() / 1e3,
                                                                                     hood.volume() * 1.27e-3, tray.volume() * 1.27e-3),
             "steel plate %.0f g" % (L * D * PLATE * 7.85e-3),
             "hood print box %s" % np.round(np.ptp(np.array(xform(hood, PRINT_HOOD).bounding_box()).reshape(2, 3), axis=0), 1).tolist()]
    return lines


def export():
    """Hood STL (print orientation), assembled GLB, 2 renders (player view, hood tipped back) -- only after every check passes.
    No tray STL: the tray is main's, already printed (asserted equal above)."""
    import truewedge_export as te
    h = ck.mesh(xform(hood, PRINT_HOOD))
    h.apply_translation((0, 0, -h.bounds[0][2]))
    h.merge_vertices()                                       # weld as a slicer does; faces that collapse onto a repeated
    f = h.faces                                              # vertex (where features meet exactly) are dropped, no geometry change
    h.update_faces((f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]))
    h.remove_unreferenced_vertices()
    assert h.is_watertight, "hood STL not watertight after cleanup"
    h.export(os.path.join(OUT_DIR, "truewedge_hybrid_lid_hood.stl"))
    col = lambda n: (0.13, 0.13, 0.15) if n == "CoreS3 SE" else te.color_of(n)
    sc = trimesh.Scene()
    allb = dict(parts, tray=tray, hood=hood)
    meshes = {}
    for n, g in allb.items():
        m = ck.mesh(g)
        m.visual.face_colors = np.array([int(255 * c) for c in col(n)] + [255], dtype=np.uint8)
        meshes[n] = m
        node = ("shell_" if n in ("tray", "hood") else "part_") + te.slug(n)
        sc.add_geometry(m, node_name=node, geom_name=node)
    sc.export(os.path.join(OUT_DIR, "truewedge_hybrid_lid.glb"))
    os.makedirs(RENDER_DIR, exist_ok=True)
    show = [n for n in allb if "zone" not in n and "wires" not in n and "bay" not in n]
    te.render([(meshes[n], col(n)) for n in show], (-0.35, -0.55, 0.95), (0, 0, 1), os.path.join(RENDER_DIR, "01_player_view.png"),
              "Hybrid lid: player view (CoreS3 SE flush left, OLED front-right, dial back-right)")
    pose = ck.Rot((1, 0, 0), -90.0, (0, D, PLATE + LIFT)) @ ck.T((0, 0, LIFT))
    opened = []
    for n in show:
        m = meshes[n].copy()
        if n in HOOD_SET:
            m.apply_transform(pose)
        opened.append((m, col(n)))
    te.render(opened, (1.0, -1.1, 1.25), (0, 0, 1), os.path.join(RENDER_DIR, "02_hood_tipped_back.png"),
              "Hybrid lid open: new hood lifted %.0f and tipped back on main's printed tray" % LIFT)
    print("exported: truewedge_hybrid_lid_hood.stl, truewedge_hybrid_lid.glb, renders in", os.path.abspath(RENDER_DIR))


if __name__ == "__main__":
    for ln in summary():
        rep.info("bodies", "summary", ln)
    asm.run_all()
    s1.check_zones()
    s2.check_zones()
    s3.check_zones()
    # cables across the seam: straight distance between the ends + 12 mm plug/bend at each end, x1.2 slack, must fit the cable
    def tipped(p):
        q = np.asarray(p, float) + (0, 0, LIFT)
        c = np.array([0, D, PLATE + LIFT])
        r = q - c
        return c + np.array([r[0], r[2], -r[1]])
    sp = np.asarray(tf(SP_M, [(13.78, 0.57, 1.99 + 1.48)])[0], float)
    hub = {nm: np.array((HUBX0 + fx, HUBY0 + 8.82, HUBZ + 5.87)) for nm, fx in HUB_SOCK.items()}
    oled, enc = np.asarray(OLED_QT), np.asarray(ENC_QT)
    sp_pads = np.asarray(tf(SP_M, [(15.24, 9.88, 1.99)])[0], float)          # TX/RX pads (GPIO25/26): PCB centre [u]
    bay = np.array([69.5, (HY1 + 2 * G + 1.8 + SP_Y0 - G) / 2, (FLR1 + G + 15.0) / 2])   # MF-R110 5 V branch in the small-parts bay
    usb3, grv3 = np.asarray(C3_USB), np.asarray(C3_GROVE)
    for nm, a, b, length in (("Sparkle QT -> hub, STEMMA QT 100 mm (tray only)", sp, hub["to Sparkle"], 100.0),
                             ("hub -> OLED up-slope QT, 200 mm #4401 (hood closed)", hub["to OLED"], oled, 200.0),
                             ("hub -> OLED up-slope QT, 200 mm #4401 (hood tipped back)", hub["to OLED"], tipped(oled), 200.0),
                             ("hub -> encoder down-slope QT, 200 mm #4401 (hood closed)", hub["to encoder"], enc, 200.0),
                             ("hub -> encoder down-slope QT, 200 mm #4401 (hood tipped back)", hub["to encoder"], tipped(enc), 200.0),
                             ("Sparkle TX/RX -> CoreS3 PORT.A, Grove 200 mm (hood closed)", sp_pads, grv3, 200.0),
                             ("Sparkle TX/RX -> CoreS3 PORT.A, Grove 200 mm (hood tipped back)", sp_pads, tipped(grv3), 200.0),
                             ("5 V branch -> CoreS3 USB-C via #5978, 200 mm leads (hood closed)", bay, usb3, 200.0),
                             ("5 V branch -> CoreS3 USB-C via #5978, 200 mm leads (hood tipped back)", bay, tipped(usb3), 200.0)):
        need = (np.linalg.norm(a - b) + 24.0) * 1.2
        (rep.ok if need <= length else rep.fail)("paths", "cable " + nm, "needs %.0f mm of %.0f mm cable" % (need, length))
    report_path = os.path.join(OUT_DIR, "truewedge_hybrid_lid_report.txt")
    txt = rep.text()
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    print(txt)
    if not rep.passed:
        raise SystemExit(1)
    export()
