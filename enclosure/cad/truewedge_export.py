"""Exports for truewedge.py (called only after every check passes): print-orientation STLs, assembled GLB, 4 renders."""
import os
import re

import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.collections import PolyCollection     # noqa: E402

import checks as ck                                   # noqa: E402

COLORS = {"tray": (0.93, 0.55, 0.18), "hood": (0.32, 0.50, 0.78), "steel plate": (0.45, 0.45, 0.48), "rubber feet": (0.12, 0.12, 0.12)}


def color_of(name):
    if name in COLORS:
        return COLORS[name]
    n = name.lower()
    if "magnet" in n or "screw" in n:
        return (0.78, 0.78, 0.80)
    if "cell" in n and "lead" not in n:
        return (0.20, 0.55, 0.30)
    if "holder" in n:
        return (0.15, 0.15, 0.15)
    if "zone" in n or "wires" in n or "bay" in n:
        return (0.85, 0.25, 0.25)
    if any(k in n for k in ("powerboost", "sparkle", "usb-c 5993", "encoder", "oled")):
        return (0.10, 0.42, 0.20)
    return (0.30, 0.30, 0.32)


def slug(n):
    return re.sub(r"[^a-z0-9]+", "_", n.lower()).strip("_")


def render(items, eye, up, path, title):
    """Orthographic painter's-algorithm render. items: [(trimesh, rgb)]. eye: direction from the scene toward the camera."""
    e = np.asarray(eye, float)
    e /= np.linalg.norm(e)
    d = -e
    r = np.cross(d, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, d)
    light = e * 0.6 + u * 0.5 + r * 0.3
    light /= np.linalg.norm(light)
    polys, cols, depth = [], [], []
    for m, rgb in items:
        if m.edges_unique_length.max() > 3.0:   # small faces so the painter's depth sort holds
            v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=3.0)
            m = trimesh.Trimesh(v, f, process=False)
        tri = m.triangles
        n = m.face_normals
        vis = n @ e > 1e-6
        tri, n = tri[vis], n[vis]
        sh = 0.30 + 0.70 * np.clip(n @ light, 0, 1)
        P2 = np.stack([tri @ r, tri @ u], axis=2)
        polys.append(P2)
        cols.append(np.clip(np.outer(sh, rgb), 0, 1))
        depth.append((tri @ d).mean(1))
    P2, C, Z = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(-Z)
    fig, ax = plt.subplots(figsize=(12, 9), dpi=110)
    ax.add_collection(PolyCollection(P2[o], facecolors=C[o], edgecolors=C[o], linewidths=0.15))
    lo, hi = P2.reshape(-1, 2).min(0), P2.reshape(-1, 2).max(0)
    pad = 0.05 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad)
    ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=13)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def export(tw):
    out = tw.OUT_DIR
    # print-orientation STLs (bed at z = 0)
    t = ck.mesh(tw.tray)
    t.apply_translation((0, 0, -t.bounds[0][2]))
    t.export(os.path.join(out, "truewedge_tray.stl"))
    h = ck.mesh(ck.xform(tw.hood, tw.PRINT_HOOD))
    h.apply_translation((0, 0, -h.bounds[0][2]))
    h.export(os.path.join(out, "truewedge_hood.stl"))
    # assembled GLB
    sc = trimesh.Scene()
    allb = dict(tw.parts, tray=tw.tray, hood=tw.hood)
    meshes = {}
    for n, g in allb.items():
        m = ck.mesh(g)
        rgb = color_of(n)
        m.visual.face_colors = np.array([int(255 * c) for c in rgb] + [255], dtype=np.uint8)
        meshes[n] = m
        node = ("shell_" if n in ("tray", "hood") else "part_") + slug(n)
        sc.add_geometry(m, node_name=node, geom_name=node)
    sc.export(os.path.join(out, "truewedge.glb"))
    # renders
    os.makedirs(tw.RENDER_DIR, exist_ok=True)
    show = [n for n in allb if "zone" not in n and "wires" not in n and "bay" not in n]
    closed = [(meshes[n], color_of(n)) for n in show]
    Z = (0, 0, 1)
    render(closed, (1.0, -1.25, 1.0), Z, os.path.join(tw.RENDER_DIR, "01_iso.png"), "True wedge, closed (iso, front-right)")
    render(closed, (-0.35, -0.55, 0.95), Z, os.path.join(tw.RENDER_DIR, "02_player_view.png"), "Player view (from the front-left, above)")
    render(closed, (1.0, -0.12, 0.22), Z, os.path.join(tw.RENDER_DIR, "03_io_end.png"),
           "I/O end: USB-C (low back), earbud (low front), TB3M (mid), PVB3 (high back), tie-off slots (front)")
    pose = ck.T((0, 0, 0))
    pose = ck.Rot((1, 0, 0), -90.0, (0, tw.D, tw.PLATE + 20.0)) @ ck.T((0, 0, 20.0))
    opened = []
    for n in show:
        m = meshes[n].copy()
        if n in tw.HOOD_SET:
            m.apply_transform(pose)
        opened.append((m, color_of(n)))
    render(opened, (1.0, -1.1, 1.25), Z, os.path.join(tw.RENDER_DIR, "04_open_hood_tipped_back.png"), "Open: hood lifted 20 and tipped back onto its back wall")
    print("exported: truewedge_tray.stl, truewedge_hood.stl, truewedge.glb, renders in", os.path.abspath(tw.RENDER_DIR))
