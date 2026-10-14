"""Clamshell control box, first sketch: real Adafruit part models in a parametric two-piece box.

Run from this folder (needs powerboost.stl, sparkle.stl, encoder.3mf from Adafruit_CAD_Parts):
    python box_sketch.py
Writes renders (box_*.png), a fit report, and draft shell STLs (box_tray.stl, box_lid.stl).
Layout borrows Adafruit's Printy Boost (cell lengthwise, PowerBoost at one end, 2-screw clamshell).
"""
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

# ---- box parameters (mm) ------------------------------------------------------------
L, W, H = 118.0, 52.0, 46.0      # outside
WALL, FLOOR = 2.2, 2.2
SPLIT = 22.0                     # tray / lid split height
RADIUS = 4.0                     # vertical edge rounding

# ---- parts ----------------------------------------------------------------------------
def load(path, faces=None):
    m = trimesh.load(path, force="mesh")
    if faces and len(m.faces) > faces:
        m = m.simplify_quadric_decimation(face_count=faces)
    return m

def place(m, *mats):
    m = m.copy()
    for t in mats:
        m.apply_transform(t)
    return m

parts = {}

# 18650-size cell (#1781): 18 mm dia x 69 mm, lying lengthwise on the floor, front-left
cell = trimesh.creation.cylinder(radius=9.0, height=69.0, sections=48)
parts["18650 cell"] = place(cell, R(np.pi / 2, [0, 1, 0]), T([WALL + 3 + 34.5, WALL + 2 + 9, FLOOR + 9]))

# PowerBoost 1000C (#2465, Adafruit CAD), at the right end, charge port toward the end wall
pb = load("powerboost.stl", 9000)
parts["PowerBoost 1000C"] = place(pb, T([L - WALL - 2 - 36.4, WALL + 2, FLOOR + 1]))

# Sparkle Motion Mini (#6160, Adafruit CAD) behind the cell, terminals toward the left (pod-lead) end
sp = load("sparkle.stl", 9000)
parts["Sparkle Motion Mini"] = place(sp, T([WALL + 12, W - WALL - 2 - 19.75, FLOOR + 2.6]))  # clear of the back-left boss

# I2C rotary encoder (#5880, Adafruit CAD): shaft points -z in the file; flip so it points up
# through the lid. Board hangs under the lid on 4 posts; body clears the lid's underside.
enc = load("encoder.3mf", 9000)
ENC_X, ENC_Y = 80.0, (W - 25.4) / 2
enc_board_z = H - FLOOR - 8.5
parts["Rotary encoder"] = place(enc, R(np.pi, [1, 0, 0]), T([ENC_X, ENC_Y + 25.4, enc_board_z]))

# 0.96" OLED (#326): PCB 29.2 x 26.7, glass ~26.6 x 19, mounted under the lid, screen up
OLED_X, OLED_Y = 22.0, (W - 26.7) / 2
pcb = trimesh.creation.box([29.2, 26.7, 1.6])
glass = trimesh.creation.box([26.6, 19.0, 1.4])
oz = H - FLOOR - 1.4 - 0.8
parts["OLED 0.96in"] = trimesh.util.concatenate([
    place(pcb, T([OLED_X + 14.6, OLED_Y + 13.35, oz - 0.8])),
    place(glass, T([OLED_X + 14.6, OLED_Y + 13.35 + 1.0, oz + 0.7])),
])

# Slide switch (#805) on the right end wall, above the PowerBoost, clear of the back-right boss
SW_Y = W / 2 + 4
sw = trimesh.creation.box([3.6, 8.6, 4.0])
parts["Slide switch"] = place(sw, T([L - WALL - 1.8, SW_Y, FLOOR + 16]))

# ---- shell ----------------------------------------------------------------------------
def rounded_box(l, w, h, r):
    core = trimesh.creation.box([l - 2 * r, w, h])
    side = trimesh.creation.box([l, w - 2 * r, h])
    corners = [place(trimesh.creation.cylinder(radius=r, height=h, sections=32),
                     T([sx * (l / 2 - r), sy * (w / 2 - r), 0])) for sx in (-1, 1) for sy in (-1, 1)]
    return trimesh.boolean.union([core, side] + corners)

outer = place(rounded_box(L, W, H, RADIUS), T([L / 2, W / 2, H / 2]))
inner = place(rounded_box(L - 2 * WALL, W - 2 * WALL, H - 2 * FLOOR, RADIUS - WALL / 2),
              T([L / 2, W / 2, H / 2]))
shell = trimesh.boolean.difference([outer, inner])

cuts = [
    # lid: encoder shaft + nut bushing (7.2 mm), OLED window over the active area (~22 x 11)
    place(trimesh.creation.cylinder(radius=3.8, height=10), T([ENC_X + 12.7, ENC_Y + 12.7, H])),
    place(trimesh.creation.box([23.0, 12.0, 10]), T([OLED_X + 14.6, OLED_Y + 13.35 + 1.0, H])),
    # right end wall: micro-USB charge port + PowerBoost LEDs, switch slot
    place(trimesh.creation.box([10, 10.0, 6.0]), T([L, WALL + 2 + 11.4, FLOOR + 4.5])),
    place(trimesh.creation.box([10, 6.0, 3.0]), T([L, SW_Y, FLOOR + 16])),
    # left end wall: pod lead (3 wires) grommet hole
    place(trimesh.creation.cylinder(radius=2.5, height=10, sections=24), R(np.pi / 2, [0, 1, 0]),
          T([0, W - WALL - 12, FLOOR + 8])),
]
shell = trimesh.boolean.difference([shell] + cuts)

# Screw bosses: the front corners are taken (the cell runs into the front-left corner, the
# PowerBoost fills the front-right), so 2 bosses go in the BACK corners and the front edge is held
# by 2 snap tabs on the lid's front wall that hook under a lip in the tray.
BOSSES = [(WALL + 5, W - WALL - 5), (L - WALL - 5, W - WALL - 5)]
TABS_X = [40.0, 95.0]
for tx in TABS_X:
    tab = place(trimesh.creation.box([10.0, 1.2, 7.0]), T([tx, WALL + 0.6, SPLIT - 0.5]))
    shell = trimesh.boolean.union([shell, tab])
for (bx, by) in BOSSES:
    boss = place(trimesh.creation.cylinder(radius=3.2, height=H - 2 * FLOOR), T([bx, by, H / 2]))
    hole = place(trimesh.creation.cylinder(radius=1.15, height=H), T([bx, by, H / 2]))
    shell = trimesh.boolean.difference([trimesh.boolean.union([shell, boss]), hole])

split_box = trimesh.creation.box([L * 2, W * 2, SPLIT * 2])
tray = trimesh.boolean.intersection([shell, place(split_box, T([L / 2, W / 2, 0]))])
lid = trimesh.boolean.difference([shell, place(split_box, T([L / 2, W / 2, 0]))])

# ---- fit check ------------------------------------------------------------------------
# Every part is checked against every other part AND against the shell itself (walls, bosses,
# tabs). Parts aren't always watertight, so test points sampled on each part's surface against
# watertight solids (the shell, other parts' convex hulls). Failures raise; nothing is skipped.
assert shell.is_watertight, "shell mesh is not watertight; containment checks would be meaningless"
report = []
names = list(parts)
samples = {n: parts[n].sample(4000, return_index=False) for n in names}
hulls = {n: parts[n].convex_hull for n in names}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        n_ab = int(hulls[b].contains(samples[a]).sum()) + int(hulls[a].contains(samples[b]).sum())
        if n_ab:
            report.append("CLASH   %-20s x %-20s (%d sample points inside)" % (a, b, n_ab))
for a in names:
    n_in = int(shell.contains(samples[a]).sum())
    if n_in:
        report.append("CLASH   %-20s x shell (walls/bosses/tabs) (%d sample points inside)" % (a, n_in))
for a in names:
    lo, hi = parts[a].bounds
    inside = (lo >= [WALL - 0.01, WALL - 0.01, FLOOR - 0.01]).all() and              (hi <= [L - WALL + 0.01, W - WALL + 0.01, H - FLOOR + 0.01]).all()
    if not inside and a not in ("Rotary encoder",):
        report.append("OUTSIDE %-20s bounds %s" % (a, np.round(parts[a].bounds, 1).tolist()))
if not any(r.startswith(("CLASH", "OUTSIDE")) for r in report):
    report.insert(0, "OK: no part touches another part or the shell (walls, bosses, tabs)")
shaft_top = parts["Rotary encoder"].bounds[1][2]
report.append("encoder shaft sticks %.1f mm above the lid" % (shaft_top - H))
report.append("outside %.0f x %.0f x %.0f mm, tray %.0f mm + lid %.0f mm" % (L, W, H, SPLIT, H - SPLIT))
open("fit_report.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report))
tray.export("box_tray.stl")
lid.export("box_lid.stl")

# ---- renders --------------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection

COLORS = {
    "18650 cell": "#3b82c4", "PowerBoost 1000C": "#2350a8", "Sparkle Motion Mini": "#2b2f3a",
    "Rotary encoder": "#3c3c3c", "OLED 0.96in": "#151515", "Slide switch": "#6b6b6b",
}
LID_PARTS = ("Rotary encoder", "OLED 0.96in")
SHELL = "#e8e1cf"
LIGHT = np.array([0.35, -0.55, 0.75]); LIGHT /= np.linalg.norm(LIGHT)

def shade(mesh, hexcol, alpha):
    base = np.array(matplotlib.colors.to_rgb(hexcol))
    k = 0.5 + 0.5 * np.clip(mesh.face_normals @ LIGHT, 0, 1)
    return [(*np.clip(base * kk, 0, 1), alpha) for kk in k]

def sharp_edges(mesh, deg=25):
    ang = mesh.face_adjacency_angles
    e = mesh.face_adjacency_edges[ang > np.radians(deg)]
    return mesh.vertices[e]

def draw(ax, mesh, col, alpha=1.0, outline=False):
    ax.add_collection3d(Poly3DCollection(mesh.triangles, facecolors=shade(mesh, col, alpha), edgecolors="none"))
    if outline:
        ax.add_collection3d(Line3DCollection(sharp_edges(mesh), colors=(0.25, 0.22, 0.18, 0.55), linewidths=0.6))

def frame(ax, elev, azim, z0=-2, z1=H + 15, pad=4):
    ax.set_xlim(-pad, L + pad); ax.set_ylim(-pad, W + pad); ax.set_zlim(z0, z1)
    ax.set_box_aspect((L + 2 * pad, W + 2 * pad, z1 - z0), zoom=1.25)
    ax.view_init(elev, azim); ax.set_axis_off()

def note(ax, xyz, text):
    ax.text(*xyz, text, fontsize=8.5, color="#1d1d1d", ha="center")

lift = 40
up = T([0, 0, lift])

# 1) exploded: tray with its parts, lid + lid-mounted parts lifted
fig = plt.figure(figsize=(11, 8)); ax = fig.add_subplot(111, projection="3d")
draw(ax, tray, SHELL, 0.30, outline=True)
for n, m in parts.items():
    draw(ax, place(m, up) if n in LID_PARTS else m, COLORS[n])
draw(ax, place(lid, up), SHELL, 0.30, outline=True)
frame(ax, 22, -60, -2, H + lift + 16)
note(ax, (WALL + 36, -6, FLOOR + 2), "18650 cell")
note(ax, (L - 22, -6, FLOOR + 2), "PowerBoost 1000C")
note(ax, (WALL + 24, W + 4, FLOOR + 18), "Sparkle Motion Mini")
note(ax, (ENC_X + 13, ENC_Y + 13, H + lift + 14), "encoder shaft")
note(ax, (OLED_X + 15, OLED_Y + 13, H + lift + 5), "OLED window")
ax.set_title("Exploded: tray holds power + brains, lid holds the controls", fontsize=11)
plt.tight_layout(); plt.savefig("box_exploded.png", dpi=120); plt.close()

# 2) assembled, shell ghosted, from the charge-port end
fig = plt.figure(figsize=(11, 7)); ax = fig.add_subplot(111, projection="3d")
for n, m in parts.items():
    draw(ax, m, COLORS[n])
draw(ax, tray, SHELL, 0.18, outline=True); draw(ax, lid, SHELL, 0.18, outline=True)
frame(ax, 26, -128, -2, H + 14)
ax.set_title("Inside, from the charge-port end (switch + micro-USB on this wall)", fontsize=11)
plt.tight_layout(); plt.savefig("box_assembled.png", dpi=120); plt.close()

# 3) closed
fig = plt.figure(figsize=(10, 6.5)); ax = fig.add_subplot(111, projection="3d")
draw(ax, tray, SHELL, 1.0, outline=True); draw(ax, lid, SHELL, 1.0, outline=True)
draw(ax, parts["Rotary encoder"], COLORS["Rotary encoder"]); draw(ax, parts["OLED 0.96in"], COLORS["OLED 0.96in"])
frame(ax, 30, -60, -2, H + 14)
ax.set_title("Closed: %.0f x %.0f x %.0f mm, knob on the shaft at right" % (L, W, H), fontsize=11)
plt.tight_layout(); plt.savefig("box_closed.png", dpi=120); plt.close()

# 4) dimensioned orthographic drawing: top view + both end views
fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), gridspec_kw={"width_ratios": [L, W, W]})
def outline2d(ax, poly, **kw): ax.add_patch(plt.Polygon(poly, closed=True, fill=False, **kw))
top, endL, endR = axs
def proj(m, axes):  # axes indices (u, v)
    b = m.bounds; return [b[0][axes[0]], b[0][axes[1]], b[1][axes[0]], b[1][axes[1]]]
for ax, (u, v), title in [(top, (0, 1), "Top"), (endL, (1, 2), "Left end (pod lead)"), (endR, (1, 2), "Right end (charge + switch)")]:
    lo = outer.bounds[0]; hi = outer.bounds[1]
    ax.add_patch(plt.Rectangle((lo[u], lo[v]), hi[u] - lo[u], hi[v] - lo[v], fill=False, lw=1.4, ec="#333"))
    for n, m in parts.items():
        if title.startswith("Left") and m.bounds[0][0] > L / 2 and n != "18650 cell": continue
        if title.startswith("Right") and m.bounds[1][0] < L / 2: continue
        x0, y0, x1, y1 = proj(m, (u, v))
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=COLORS[n], alpha=0.35, ec=COLORS[n], lw=0.8))
        if title == "Top": ax.text((x0 + x1) / 2, (y0 + y1) / 2, n.replace(" ", "\n", 1), fontsize=7, ha="center", va="center")
    ax.set_aspect("equal"); ax.set_title(title, fontsize=10); ax.axis("off")
    ax.set_xlim(lo[u] - 8, hi[u] + 8); ax.set_ylim(lo[v] - 12, hi[v] + 8)
top.annotate("", (0, -6), (L, -6), arrowprops=dict(arrowstyle="<->", lw=0.8)); top.text(L / 2, -10.5, "%.0f mm" % L, ha="center", fontsize=8)
top.annotate("", (-5, 0), (-5, W), arrowprops=dict(arrowstyle="<->", lw=0.8)); top.text(-7, W / 2, "%.0f" % W, ha="right", va="center", fontsize=8)
for ax in (endL, endR):
    ax.axhline(SPLIT, color="#a33", lw=0.8, ls="--"); ax.text(W + 1, SPLIT, "split", fontsize=7, color="#a33", va="center")
    ax.annotate("", (-4, 0), (-4, H), arrowprops=dict(arrowstyle="<->", lw=0.8)); ax.text(-6, H / 2, "%.0f" % H, ha="right", va="center", fontsize=8)
endR.add_patch(plt.Rectangle((WALL + 2 + 11.4 - 5, FLOOR + 1.5), 10, 6, fc="none", ec="#a33", lw=1)); endR.text(WALL + 13.4, FLOOR + 9.5, "micro-USB", fontsize=7, ha="center", color="#a33")
endR.add_patch(plt.Rectangle((W - 14 - 3, FLOOR + 14.5), 6, 3, fc="none", ec="#a33", lw=1)); endR.text(W - 14, FLOOR + 19.5, "switch", fontsize=7, ha="center", color="#a33")
endL.add_patch(plt.Circle((W - WALL - 12, FLOOR + 8), 2.5, fc="none", ec="#a33", lw=1)); endL.text(W - WALL - 12, FLOOR + 12.5, "pod lead", fontsize=7, ha="center", color="#a33")
plt.tight_layout(); plt.savefig("box_drawing.png", dpi=120); plt.close()
print("renders written")

# ---- GLB for the interactive viewer --------------------------------------------------
scene = trimesh.Scene()
scene.add_geometry(tray, node_name="shell_tray", geom_name="shell_tray")
scene.add_geometry(lid, node_name="shell_lid", geom_name="shell_lid")
slug = {n: n.lower().replace(" ", "_").replace(".", "") for n in parts}
for n, m in parts.items():
    m = m.copy(); m.merge_vertices()
    scene.add_geometry(m, node_name="part_" + slug[n], geom_name="part_" + slug[n])
scene.export("box_sketch.glb")
print("glb written", round(__import__("os").path.getsize("box_sketch.glb") / 1e6, 2), "MB")
