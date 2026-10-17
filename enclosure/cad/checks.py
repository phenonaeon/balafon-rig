"""Design-agnostic check harness for 3D-printed enclosures (balafon rig, 2026-10-17).

Replaces the inline checks of wedge.py, fixing every item of tasks/acid_verdict.md section B.
Usage and the meaning of every check: CHECKS.md.  Proof: test_checks.py (python -m unittest test_checks).

Principles (LESSONS.md, 2026-10-13 .. 2026-10-17):
- exact geometry (manifold3d booleans, exact min_gap) or deterministic sampling at a stated resolution; no random sampling
- a check that cannot run FAILS (never `except: pass`)
- nothing is skipped silently: every exemption carries a reason and is printed in the report
- zones come from specs (ToolSpec / PlugSpec with a source), never from the room available
- printed parts are checked UNCLIPPED, exactly as passed in
"""
from __future__ import annotations

import math
import time
import traceback

import numpy as np
import trimesh
import manifold3d as mf
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

EPS_VOL = 1e-5        # mm3: any boolean overlap above this is a clash (a 0.05 x 0.05 x 3 sliver is 7.5e-3)
EPS_AREA = 1e-6       # mm2
TOL = 1e-6            # mm, distance comparisons
STRAIN_LIMIT = {"PETG": 0.025}     # allowable repeated bending strain (task brief default); pass limit= for others
CHECK_ORDER = ("bodies", "interference", "clearance", "holes", "thickness", "overhang", "features",
               "zones", "retention", "snaps", "paths")


class GeometryError(ValueError):
    pass


# ================================================================== geometry helpers
def solid(g, name="geometry"):
    """trimesh.Trimesh | manifold3d.Manifold | list of them (unioned) -> valid, non-empty Manifold, else GeometryError."""
    if isinstance(g, mf.Manifold):
        M = g
    elif isinstance(g, trimesh.Trimesh):
        M = _tm_to_mf(g)
        if M.status() != mf.Error.NoError:
            h = g.copy()
            h.merge_vertices()
            M = _tm_to_mf(h)
    elif isinstance(g, (list, tuple)):
        if not g:
            raise GeometryError("%s: empty list" % name)
        M = union([solid(x, name) for x in g])
    else:
        raise TypeError("%s: expected Trimesh, Manifold or list, got %s" % (name, type(g).__name__))
    if M.status() != mf.Error.NoError:
        raise GeometryError("%s: not a closed oriented manifold (%s)" % (name, M.status()))
    if M.is_empty() or M.volume() <= 0:
        raise GeometryError("%s: empty or inside-out (volume %.4g)" % (name, 0.0 if M.is_empty() else M.volume()))
    return M


def _tm_to_mf(t):
    return mf.Manifold(mf.Mesh64(vert_properties=np.ascontiguousarray(t.vertices, dtype=np.float64),
                                 tri_verts=np.ascontiguousarray(t.faces, dtype=np.uint64)))


def mesh(M):
    """Manifold -> trimesh.Trimesh."""
    m = M.to_mesh64()
    return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(np.int64),
                           process=False)


def union(ms):
    ms = [solid(m) if not isinstance(m, mf.Manifold) else m for m in ms]
    ms = [m for m in ms if not m.is_empty()]
    if not ms:
        return mf.Manifold()
    return mf.Manifold.batch_boolean(ms, mf.OpType.Add) if len(ms) > 1 else ms[0]


def difference(a, cuts):
    a = solid(a) if not isinstance(a, mf.Manifold) else a
    cuts = [c if isinstance(c, mf.Manifold) else solid(c) for c in (cuts if isinstance(cuts, (list, tuple)) else [cuts])]
    return mf.Manifold.batch_boolean([a] + cuts, mf.OpType.Subtract) if cuts else a


def box(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return mf.Manifold.cube(tuple(hi - lo)).translate(tuple(lo))


def frame(origin, z_axis, x_hint=None):
    """4x4 local->world with local z along z_axis."""
    z = np.asarray(z_axis, float)
    z = z / np.linalg.norm(z)
    h = np.asarray(x_hint, float) if x_hint is not None else (np.array([0, 0, 1.0]) if abs(z[2]) < 0.9 else np.array([1.0, 0, 0]))
    x = h - z * (h @ z)
    if np.linalg.norm(x) < 1e-9:
        x = np.cross(z, [0, 1.0, 0]) if abs(z[1]) < 0.9 else np.cross(z, [1.0, 0, 0])
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    F = np.eye(4)
    F[:3, 0], F[:3, 1], F[:3, 2], F[:3, 3] = x, y, z, origin
    return F


def xform(M, mat):
    return M.transform(np.asarray(mat, float)[:3, :])


def T(v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


def Rot(axis, deg, point=(0, 0, 0)):
    return trimesh.transformations.rotation_matrix(math.radians(deg), np.asarray(axis, float), np.asarray(point, float))


def cylinder(p0, p1, r, segments=48):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    h = np.linalg.norm(p1 - p0)
    return xform(mf.Manifold.cylinder(h, r, r, segments), frame(p0, p1 - p0))


def hull(points):
    return mf.Manifold.hull_points(np.asarray(points, float))


def prism(poly2d, p0, p1, x_hint=None):
    """Extrude a 2-D polygon (list of (u, v)) or CrossSection from p0 to p1 (local u, v from frame(p0, p1-p0, x_hint))."""
    cs = poly2d if isinstance(poly2d, mf.CrossSection) else mf.CrossSection([np.asarray(poly2d, float)])
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    return xform(cs.extrude(float(np.linalg.norm(p1 - p0))), frame(p0, p1 - p0, x_hint))


def tube(points, d, segments=16):
    """Cable/wire keep-out: union of cylinders + spheres along a polyline."""
    pts = [np.asarray(p, float) for p in points]
    parts = [cylinder(a, b, d / 2, segments) for a, b in zip(pts, pts[1:])]
    parts += [mf.Manifold.sphere(d / 2, segments).translate(tuple(p)) for p in pts]
    return union(parts)


def beam_strain(t, deflection, length):
    """Cantilever snap-fit strain: 1.5 * t * delta / L^2 (fixed root, constant section)."""
    return 1.5 * t * deflection / length ** 2


def _bb(M):
    b = M.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def _bb_close(A, B, margin=0.0):
    (alo, ahi), (blo, bhi) = _bb(A), _bb(B)
    return bool((alo - margin <= bhi).all() and (blo - margin <= ahi).all())


def _vol(M):
    return 0.0 if M.is_empty() else M.volume()


def _fbb(lo, hi):
    return "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])


def _gap(A, B, search):
    if A.is_empty() or B.is_empty():
        return math.inf
    return A.min_gap(B, search)


def _ball(r):
    """Convex polyhedral ball whose INRADIUS is r (circumradius ~1.07 r)."""
    s = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
    inr = np.min(np.abs(np.einsum("ij,ij->i", s.face_normals, s.vertices[s.faces[:, 0]])))
    s.apply_scale(r / inr)
    return solid(s, "ball")


# ================================================================== report
class Report:
    """Collects every check line and every exemption. finish() prints/writes and exits nonzero on any FAIL."""

    def __init__(self, title="enclosure checks"):
        self.title = title
        self.entries = []          # (status, check, item, message)
        self.exemptions = []       # (check, item, reason)
        self.checks_run = []
        self.timings = {}

    def ok(self, check, item, msg=""):
        self.entries.append(("PASS", check, item, msg))

    def fail(self, check, item, msg=""):
        self.entries.append(("FAIL", check, item, msg))

    def info(self, check, item, msg=""):
        self.entries.append(("INFO", check, item, msg))

    def exempt(self, check, item, reason):
        if (check, item, reason) not in self.exemptions:
            self.exemptions.append((check, item, reason))

    def failures(self, check=None):
        return [e for e in self.entries if e[0] == "FAIL" and (check is None or e[1] == check)]

    @property
    def passed(self):
        return bool(self.checks_run) and not self.failures()

    def text(self):
        out = ["== %s ==" % self.title, ""]
        for c in self.checks_run:
            es = [e for e in self.entries if e[1] == c]
            nf = sum(e[0] == "FAIL" for e in es)
            out.append("[%s] %s  (%.2f s)" % ("FAIL" if nf else "PASS", c, self.timings.get(c, 0.0)))
            for s, _, item, msg in es:
                out.append("  %-4s %s: %s" % (s, item, msg))
        out += ["", "EXEMPTIONS (%d, every one with its reason):" % len(self.exemptions)]
        for c, item, reason in self.exemptions:
            out.append("  [%s] %s -- %s" % (c, item, reason))
        nf = len(self.failures())
        out += ["", "SUMMARY: %d checks run, %d FAIL lines, %d exemptions -> %s" % (
            len(self.checks_run), nf, len(self.exemptions), "PASS" if self.passed else "FAIL")]
        return "\n".join(out)

    def exit_code(self):
        return 0 if self.passed else 1

    def finish(self, path=None, echo=True):
        txt = self.text()
        if path:
            with open(path, "w") as f:
                f.write(txt + "\n")
        if echo:
            print(txt)
        if self.exit_code():
            raise SystemExit(1)
        return 0


def _check(name):
    def deco(fn):
        def wrapper(self, *a, **k):
            t0 = time.perf_counter()
            if name not in self.report.checks_run:
                self.report.checks_run.append(name)
            try:
                fn(self, *a, **k)
            except Exception as e:  # a check that cannot run fails loudly
                tb = traceback.extract_tb(e.__traceback__)[-1]
                self.report.fail(name, "harness", "check crashed: %s: %s (line %d)" % (type(e).__name__, e, tb.lineno))
            self.report.timings[name] = self.report.timings.get(name, 0.0) + time.perf_counter() - t0
            return self.report
        wrapper.__name__ = fn.__name__
        wrapper.__doc__ = fn.__doc__
        return wrapper
    return deco


def _need_reason(reason):
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("every exemption needs a non-empty reason")
    return reason


# ================================================================== zones from specs
class ToolSpec:
    """A real tool's dimensions (mm) with the source they came from (datasheet, measured tool, ...)."""

    def __init__(self, name, source, **dims):
        if not source or not str(source).strip():
            raise ValueError("ToolSpec %s: a source is required (zones come from real tools, not from the room)" % name)
        self.name, self.source, self.dims = name, source, dims

    def __getitem__(self, k):
        if k not in self.dims:
            raise KeyError("ToolSpec %s has no dimension %r (has %s)" % (self.name, k, sorted(self.dims)))
        return self.dims[k]

    def __repr__(self):
        return "%s (%s; %s)" % (self.name, ", ".join("%s %g" % kv for kv in self.dims.items()), self.source)


class PlugSpec(ToolSpec):
    """A mating plug: width (across), height (along `up`), length (body out of the mouth), bend_room (cable)."""

    def __init__(self, name, source, width, height, length, bend_room=0.0):
        super().__init__(name, source, width=width, height=height, length=length, bend_room=bend_room)


class Zone:
    """Keep-clear volume. kind: tool | plug | finger | other. owners: bodies the zone may touch (listed in the report)."""

    def __init__(self, name, geom, spec, kind="tool", owners=(), simultaneous=False):
        if not isinstance(spec, ToolSpec):
            raise ValueError("Zone %s: needs a ToolSpec/PlugSpec (real dimensions + source)" % name)
        self.name, self.M, self.spec, self.kind = name, solid(geom, name), spec, kind
        self.owners, self.simultaneous = tuple(owners), simultaneous


def socket_zone(name, spec, base, axis_out, owners=()):
    """Socket/nut driver: cylinder of spec['od'] from base (deepest socket mouth position) for spec['length']."""
    a = np.asarray(axis_out, float) / np.linalg.norm(axis_out)
    b = np.asarray(base, float)
    return Zone(name, cylinder(b, b + a * spec["length"], spec["od"] / 2), spec, "tool", owners)


def finger_zone(name, spec, base, axis_out, owners=(), simultaneous=True):
    """Finger/lever sweep: cylinder of spec['diameter'] for spec['length'] from base."""
    a = np.asarray(axis_out, float) / np.linalg.norm(axis_out)
    b = np.asarray(base, float)
    return Zone(name, cylinder(b, b + a * spec["length"], spec["diameter"] / 2), spec, "finger", owners, simultaneous)


def spanner_zone(name, spec, nut_center, axis, handle_dir, owners=()):
    """Open/ring spanner: head disc spec['head_width'] x spec['thickness'] on the nut, handle spec['handle_width'] x
    spec['handle_length'] along handle_dir, swung +-spec['swing_deg']/2 about the nut axis."""
    F = frame(nut_center, axis, handle_dir)
    t, W = spec["thickness"], spec["head_width"]
    head = xform(mf.Manifold.cylinder(t, W / 2, W / 2, 64).translate((0, 0, -t / 2)), F)
    hw, hl = spec["handle_width"], spec["handle_length"]
    sw = spec.dims.get("swing_deg", 30.0)
    hands = []
    for ang in np.linspace(-sw / 2, sw / 2, max(2, int(math.ceil(sw / 5.0)) + 1)):
        hb = box((0, -hw / 2, -t / 2), (hl, hw / 2, t / 2))
        hands.append(xform(hb, F @ Rot((0, 0, 1), ang)))
    return Zone(name, union([head] + hands), spec, "tool", owners)


def plug_zone(name, plug, mouth, out_dir, up, owners=(), simultaneous=True):
    """Plug body + cable bend room: width x height box from the mouth plane outward for length + bend_room."""
    o = np.asarray(out_dir, float) / np.linalg.norm(out_dir)
    u = np.asarray(up, float)
    x = np.cross(u, o)
    F = frame(mouth, o, x)
    w, h, L = plug["width"], plug["height"], plug["length"] + plug["bend_room"]
    return Zone(name, xform(box((-w / 2, -h / 2, 0.01), (w / 2, h / 2, L)), F), plug, "plug", owners, simultaneous)


def translate(v):
    return ("translate", tuple(np.asarray(v, float)))


def rotate(point, axis, deg):
    return ("rotate", tuple(np.asarray(point, float)), tuple(np.asarray(axis, float)), float(deg))


# ================================================================== 2-D helpers (overhang, holes)
def _cs_union(cs):
    cs = [c for c in cs if not c.is_empty()]
    if not cs:
        return mf.CrossSection()
    return mf.CrossSection.batch_boolean(cs, mf.OpType.Add) if len(cs) > 1 else cs[0]


def _off(cs, d):
    return cs.offset(d, mf.JoinType.Round, 2.0, 64)


def _boundary_points(cs, spacing):
    pts = []
    for poly in cs.to_polygons():
        P = np.asarray(poly, float)
        Q = np.roll(P, -1, axis=0)
        for a, b in zip(P, Q):
            n = max(1, int(math.ceil(np.linalg.norm(b - a) / spacing)))
            t = np.arange(n)[:, None] / n
            pts.append(a + (b - a) * t)
    return np.vstack(pts) if pts else np.zeros((0, 2))


def _seg_dist(pts, cs):
    """Distance from points to the boundary of a CrossSection."""
    segs = []
    for poly in cs.to_polygons():
        P = np.asarray(poly, float)
        segs.append(np.stack([P, np.roll(P, -1, axis=0)], 1))
    if not segs or not len(pts):
        return np.full(len(pts), np.inf)
    S = np.vstack(segs)
    a, b = S[:, 0], S[:, 1]
    ab = b - a
    L2 = np.maximum((ab ** 2).sum(1), 1e-18)
    out = np.empty(len(pts))
    for i in range(0, len(pts), 512):
        p = pts[i:i + 512, None, :]
        t = np.clip(((p - a) * ab).sum(2) / L2, 0, 1)
        d = np.linalg.norm(p - (a + ab * t[..., None]), axis=2)
        out[i:i + 512] = d.min(1)
    return out


def _opposite(cands, anchors):
    """True if, from every candidate far point, the nearest anchors lie on opposite sides (angle > 120 deg)."""
    if len(anchors) < 2 or not len(cands):
        return False
    if len(cands) > 60:
        cands = cands[np.linspace(0, len(cands) - 1, 60).astype(int)]
    for m in cands:
        d = np.linalg.norm(anchors - m, axis=1)
        dmin = d.min()
        sel = d <= dmin + max(0.3, 0.15 * dmin)
        V = anchors[sel] - m
        n = np.linalg.norm(V, axis=1)
        V = V[n > 1e-9] / n[n > 1e-9, None]
        if len(V) > 400:
            V = V[np.linspace(0, len(V) - 1, 400).astype(int)]
        if len(V) < 2 or (V @ V.T).min() > -0.5:
            return False
    return True


def _classify(U, C, base, pad, step):
    """Unsupported region U (in layer component C) -> (kind, value). Reach = geodesic distance from `base` (the material
    of the layer below inside C) to the farthest point of U, grown inside D = U + the allowance band next to it, in
    `step` increments refined to step/64. Bridge only if the far points see anchors on opposite sides; span = 2*reach."""
    D = _cs_union([U, (C - base) ^ _off(U, pad)])
    band = D ^ _off(base, 0.02)
    if band.area() < EPS_AREA:
        return "island", math.inf
    target = 1e-4 + 1e-3 * U.area()
    SupC, U_meas, U = base, U, D     # grow inside D, but coverage is judged on the unsupported region only

    def unc(G):
        return (U_meas - G).area()
    x0, y0, x1, y1 = U.bounds()
    diag = math.hypot(x1 - x0, y1 - y0)
    step = max(step, diag / 100.0)            # big regions: coarser growth, still refined to step/64 below
    cap = int(math.ceil(3 * diag / step)) + 5  # geodesic reach > 3x the diagonal: treat as unreachable (conservative)
    G, prevG, n, last = band, band, 0, unc(band)
    while last > target and n < cap:
        prevG = G
        G = (G.offset(step, mf.JoinType.Round, 2.0, 24) ^ U).simplify(0.002)   # simplify: stop vertex blow-up
        n += 1
        u = unc(G)
        if u >= last - 1e-9 and n > 3:        # stalled (only slivers left): stop, count what grew
            break
        last = u
    if n == 0:
        reach = 0.02
    else:
        lo, hi = 0.0, step
        for _ in range(6):
            mid = (lo + hi) / 2
            if unc(_off(prevG, mid) ^ U) <= target:
                hi = mid
            else:
                lo = mid
        reach = 0.02 + (n - 1) * step + hi
    R = (U_meas - prevG) if n else U_meas
    cands = _boundary_points(R, 0.1) if not R.is_empty() else _boundary_points(U_meas, 0.1)
    up = _boundary_points(U, 0.05)
    anchors = up[_seg_dist(up, SupC) <= 0.03]
    if _opposite(cands, anchors):
        return "bridge", 2 * reach
    return "cantilever", reach


def _cs_in_zone(U, z, Zp, frac=1e-3):
    slab = U.extrude(0.002).translate((0, 0, z - 0.001))
    v = slab.volume()
    return v > 0 and _vol(slab - Zp) <= frac * v


def _cs_touches_zone(U, z, Zp):
    slab = U.extrude(0.002).translate((0, 0, z - 0.001))
    return _vol(slab ^ Zp) > 0


# ================================================================== the assembly
class Body:
    def __init__(self, name, M, kind, print_matrix=None, material="PETG", connectors=()):
        self.name, self.M, self.kind = name, M, kind
        self.print_matrix = np.eye(4) if print_matrix is None else np.asarray(print_matrix, float)
        self.material, self.connectors = material, tuple(connectors)


class Assembly:
    """Holds every solid in its assembled position and every declaration; each check_* method appends to self.report.

    Bodies: add_part (bought parts, hardware, wires, keep-outs) and add_printed (UNCLIPPED printed parts with their
    print orientation). Every exemption is declared with a reason and printed by the report.
    """

    def __init__(self, report=None, clearance=None, min_wall=1.6, min_neck=0.8, layer=0.2, max_overhang_deg=45.0,
                 min_reach=0.1, overhang_step=0.1, thickness_res=0.5, hole_allowance=0.25, roof_extra=0.2,
                 floor_z=None, path_step=0.1):
        self.report = report or Report()
        self.clear = dict(part_part=1.0, part_printed=1.0, printed_printed=0.3)
        self.clear.update(clearance or {})
        self.min_wall, self.min_neck = min_wall, min_neck
        self.layer, self.max_overhang_deg, self.min_reach, self.overhang_step = layer, max_overhang_deg, min_reach, overhang_step
        self.thickness_res, self.hole_allowance, self.roof_extra = thickness_res, hole_allowance, roof_extra
        self.floor_z, self.path_step = floor_z, path_step
        self.bodies = {}
        self._interf, self._czones, self._holes, self._thin, self._necks = {}, [], [], [], []
        self._overhang, self._features, self._zones, self._connectors = [], [], [], {}
        self._retain, self._snaps, self._paths = [], [], []

    # ---------------- bodies
    def _add(self, name, geom, kind, **kw):
        if name in self.bodies:
            raise ValueError("duplicate body name %r" % name)
        self.bodies[name] = Body(name, solid(geom, name), kind, **kw)

    def add_part(self, name, geom, connectors=()):
        """Non-printed solid (board, connector, hardware, wire keep-out). connectors: names of on-board connectors that
        each need a plug zone via connector()."""
        self._add(name, geom, "part", connectors=connectors)

    def add_printed(self, name, geom, print_matrix=None, material="PETG"):
        """Printed part, UNCLIPPED, in assembled position. print_matrix: 4x4 assembly -> print frame (+z up; bed = min z)."""
        self._add(name, geom, "printed", print_matrix=print_matrix, material=material)

    def _cls(self, a, b):
        ka, kb = self.bodies[a].kind, self.bodies[b].kind
        if ka == kb == "printed":
            return "printed_printed"
        return "part_part" if ka == kb == "part" else "part_printed"

    def _body(self, n):
        if n not in self.bodies:
            raise KeyError("unknown body %r" % n)
        return self.bodies[n]

    # ---------------- declarations (each needs a reason)
    def allow_interference(self, a, b, reason, zone=None):
        self._body(a), self._body(b)
        self._interf[frozenset((a, b))] = (None if zone is None else solid(zone, "zone"), _need_reason(reason))

    def clearance_zone(self, a, b, zone, min_gap, reason):
        """Inside `zone` the pair a/b needs only min_gap (0 = seating contact). The most lenient zone touching either
        closest point applies. Size the zone to reach >= the class clearance beyond the interface in every direction."""
        self._body(a), self._body(b)
        self._czones.append((frozenset((a, b)), solid(zone, "zone"), float(min_gap), _need_reason(reason), "zone %d" % len(self._czones)))

    def contact(self, a, b, zone, reason):
        self.clearance_zone(a, b, zone, 0.0, reason)

    def hole(self, name, printed, part, origin, axis, depth, allowance=None, roof_extra=None, up=(0, 0, 1)):
        """`part` passes through `printed` along axis; depth=(t0, t1) is the wall span along the axis from origin."""
        self._body(printed), self._body(part)
        self._holes.append(dict(name=name, printed=printed, part=part, origin=np.asarray(origin, float),
                                axis=np.asarray(axis, float) / np.linalg.norm(axis), depth=tuple(depth),
                                allowance=self.hole_allowance if allowance is None else allowance,
                                roof=self.roof_extra if roof_extra is None else roof_extra, up=np.asarray(up, float)))

    def allow_thin(self, printed, zone, min_t, reason):
        self._thin.append((printed, solid(zone, "zone"), float(min_t), _need_reason(reason)))

    def allow_neck(self, printed, zone, reason):
        self._necks.append((printed, solid(zone, "zone"), _need_reason(reason)))

    def allow_overhang(self, printed, name, zone, reason, cantilever=None, bridge=None):
        """Declared overhang region (assembly-frame zone). Each detected region must lie fully inside, be of an allowed
        kind and within its limit; an allowance that matches no region fails as stale."""
        if cantilever is None and bridge is None:
            raise ValueError("allow_overhang %s: give a cantilever and/or bridge limit" % name)
        lim = {k: v for k, v in (("cantilever", cantilever), ("bridge", bridge)) if v is not None}
        self._overhang.append(dict(printed=printed, name=name, zone=solid(zone, "zone"), reason=_need_reason(reason), limits=lim))

    def feature(self, printed, name, geom, cuts=()):
        """Declared feature that must survive in the final printed part (minus deliberate cuts)."""
        self._features.append((printed, name, solid(geom, name), [solid(c, "cut") for c in cuts]))

    def add_zone(self, zone):
        self._zones.append(zone)

    def connector(self, board, name, plug, mouth, out_dir, up):
        """On-board connector: its plug-insertion zone (owned by the board) must be clear."""
        self._body(board)
        z = plug_zone("%s %s plug" % (board, name), plug, mouth, out_dir, up, owners=(board,))
        self._connectors[(board, name)] = z
        self._zones.append(z)

    def retain(self, part, travel=1.0, step=0.05, directions=None, free=None, against=None):
        """part must be stopped within `travel` in every direction (default +-x, +-y, +-z). free: {dir: reason}."""
        self._body(part)
        free = {k: _need_reason(v) for k, v in (free or {}).items()}
        self._retain.append(dict(part=part, travel=travel, step=step, directions=directions, free=free, against=against))

    def snap(self, name, t, deflection, length, material="PETG", limit=None, source=""):
        self._snaps.append(dict(name=name, t=t, d=deflection, L=length, material=material, limit=limit, source=source))

    def path(self, name, moving, moves, step=None, exclude=None):
        """Removal/assembly path. Static set = EVERY other body unless excluded with a reason."""
        for n in moving:
            self._body(n)
        ex = {k: _need_reason(v) for k, v in (exclude or {}).items()}
        self._paths.append(dict(name=name, moving=list(moving), moves=list(moves), step=step or self.path_step, exclude=ex))

    # ================================================================ checks
    @_check("bodies")
    def check_bodies(self, names=None, min_neck=None):
        """Every printed part is ONE body, and eroding it by min_neck/2 (polyhedral ball, inradius min_neck/2) still
        leaves one body: a neck thinner than min_neck splits the core (necks between 2r and 2.13r may pass)."""
        rep, nk = self.report, self.min_neck if min_neck is None else min_neck
        printed = [b for b in self.bodies.values() if b.kind == "printed" and (not names or b.name in names)]
        for b in printed:
            pieces = [p for p in b.M.decompose() if p.volume() > EPS_VOL]
            if len(pieces) != 1:
                rep.fail("bodies", b.name, "%d separate pieces: %s" % (len(pieces), "; ".join(
                    "%.3f mm3 at %s" % (p.volume(), _fbb(*_bb(p))) for p in pieces)))
                continue
            rep.ok("bodies", b.name, "one body, %.2f cm3" % (b.M.volume() / 1000))
            E = b.M.minkowski_difference(_ball(nk / 2))
            for pn, zone, reason in self._necks:
                if pn == b.name:
                    rep.exempt("bodies", "%s neck allowance %s" % (pn, _fbb(*_bb(zone))), reason)
                    E = E + (b.M ^ zone.minkowski_sum(_ball(nk / 2 + 0.05)))   # grown so it reaches the eroded core
            core = [p for p in E.decompose() if p.volume() > EPS_VOL]
            if not core:
                rep.fail("bodies", b.name, "thinner than the %.2f mm minimum neck everywhere" % nk)
            elif len(core) > 1:
                rep.fail("bodies", b.name, "neck thinner than %.2f mm: eroding by %.2f splits it into %d pieces: %s" % (
                    nk, nk / 2, len(core), "; ".join(_fbb(*_bb(p)) for p in core)))
            else:
                rep.ok("bodies", b.name, "no neck thinner than %.2f mm (erosion stays one body)" % nk)
        if not printed:
            rep.info("bodies", "-", "no printed parts")

    @_check("interference")
    def check_interference(self):
        """Exact intersection volume (manifold booleans) for every pair: part x part, part x printed, printed x printed."""
        rep, names, n = self.report, list(self.bodies), 0
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                A, B = self.bodies[a].M, self.bodies[b].M
                if not _bb_close(A, B):
                    continue
                n += 1
                I = A ^ B
                v = _vol(I)
                if v <= EPS_VOL:
                    continue
                cls = self._cls(a, b).replace("_", "-")
                ex = self._interf.get(frozenset((a, b)))
                if ex:
                    zone, reason = ex
                    rep.exempt("interference", "%s x %s%s" % (a, b, "" if zone is None else " inside " + _fbb(*_bb(zone))), reason)
                    if zone is None:
                        rep.ok("interference", "%s x %s" % (a, b), "%.4f mm3 overlap (declared)" % v)
                        continue
                    I = I - zone
                    v = _vol(I)
                    if v <= EPS_VOL:
                        rep.ok("interference", "%s x %s" % (a, b), "overlap only inside the declared zone")
                        continue
                rep.fail("interference", "%s x %s" % (a, b), "%s CLASH %.4f mm3 at %s" % (cls, v, _fbb(*_bb(I))))
        if not rep.failures("interference"):
            rep.ok("interference", "all", "%d close pairs tested exactly, no overlap > %.0e mm3" % (n, EPS_VOL))

    def _hole_zones(self):
        out = []
        for h in self._holes:
            c = self.clear[self._cls(h["printed"], h["part"])]
            F = frame(h["origin"], h["axis"])
            P = xform(self.bodies[h["part"]].M, np.linalg.inv(F))
            t0, t1 = h["depth"]
            r = 0.0
            for t in np.linspace(t0, t1, 3):
                s = P.slice(float(t))
                for poly in s.to_polygons():
                    r = max(r, np.linalg.norm(np.asarray(poly), axis=1).max())
            m = c + 0.1
            o, a = h["origin"], h["axis"]
            z = cylinder(o + a * (t0 - m), o + a * (t1 + m), r + h["allowance"] + m, 64)
            out.append((frozenset((h["printed"], h["part"])), z, h["allowance"],
                        "hole fit: the bore is held to the hole check's %.2f/side allowance" % h["allowance"], "hole " + h["name"]))
        return out

    @_check("clearance")
    def check_clearance(self, **mins):
        """Exact minimum gap (manifold min_gap) per pair class: part-part, part-printed, printed-printed (mating faces).
        Declared clearance zones (and hole bores) relax it locally; every zone is printed."""
        rep = self.report
        mins = dict(self.clear, **mins)
        zones = self._czones + self._hole_zones()
        names = list(self.bodies)
        tight = {k: [] for k in mins}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                cls = self._cls(a, b)
                c = mins[cls]
                A, B = self.bodies[a].M, self.bodies[b].M
                if not _bb_close(A, B, c):
                    continue
                zs = sorted([z for z in zones if z[0] == frozenset((a, b))], key=lambda z: z[2])
                label = "%s x %s" % (a, b)
                cname = cls.replace("_", "-")
                if not zs:
                    g = _gap(A, B, c + 0.01)
                    tight[cls].append((g, label))
                    if g < c - TOL:
                        rep.fail("clearance", label, "%s gap %.3f mm < %.2f" % (cname, g, c))
                    continue
                Z = union([z[1] for z in zs])
                g = _gap(A - Z, B - Z, c + 0.01)
                tight[cls].append((g, label + " (outside zones)"))
                if g < c - TOL:
                    rep.fail("clearance", label, "%s gap %.3f mm < %.2f outside the declared zones" % (cname, g, c))
                done = mf.Manifold()
                for _, Zi, mz, reason, zl in zs:
                    rep.exempt("clearance", "%s %s (min %.2f) at %s" % (label, zl, mz, _fbb(*_bb(Zi))), reason)
                    if mz > 0:
                        Ri = Zi - done
                        g = min(_gap(A ^ Ri, B - done, mz + 0.01), _gap(A - done, B ^ Ri, mz + 0.01))
                        if g < mz - TOL:
                            rep.fail("clearance", label, "%s gap %.3f mm < %.2f inside %s" % (cname, g, mz, zl))
                    done = done + Zi
        for cls, lst in tight.items():
            lst.sort()
            rep.ok("clearance", cls.replace("_", "-") + " (min %.2f)" % mins[cls],
                   "%d pairs within reach; tightest: %s" % (len(lst), "; ".join("%s %.3f" % (l, g) for g, l in lst[:3]) or "none"))

    @_check("holes")
    def check_holes(self):
        """Each connector must pass THROUGH its hole (part section present beyond both wall faces and at every station,
        <= 0.25 mm apart); per-side clearance >= allowance by 2-D offset of the part section; holes whose axis is within
        45 deg of horizontal also need allowance + roof_extra upward."""
        rep = self.report
        for h in self._holes:
            item = "%s (%s in %s)" % (h["name"], h["part"], h["printed"])
            F = frame(h["origin"], h["axis"])
            Fi = np.linalg.inv(F)
            P = xform(self.bodies[h["part"]].M, Fi)
            W = xform(self.bodies[h["printed"]].M, Fi)
            t0, t1 = h["depth"]
            a, roof = h["allowance"], h["roof"]
            bad = []
            for t in (t0 - 0.05, t1 + 0.05):
                if P.slice(float(t)).area() < EPS_AREA:
                    bad.append("part stops short: no section at t=%.2f (beyond the wall face)" % t)
            u3 = Fi[:3, :3] @ h["up"]
            horiz = np.linalg.norm(u3[:2]) >= math.sin(math.radians(45))
            u = u3[:2] / np.linalg.norm(u3[:2]) if horiz else None
            n = max(3, int(math.ceil((t1 - t0) / 0.25)) + 1)
            worst, worst_roof = math.inf, math.inf
            for t in np.linspace(t0 + 0.01, t1 - 0.01, n):
                Ps, Ws = P.slice(float(t)), W.slice(float(t))
                if Ps.area() < EPS_AREA:
                    bad.append("part stops short: no section at t=%.2f inside the wall" % t)
                    continue
                if (Ws ^ _off(Ps, a + 2.0)).area() < EPS_AREA:
                    bad.append("no wall within %.2f of the part at t=%.2f (depth wrong or hole oversize)" % (a + 2.0, t))
                    continue

                def blocked(cs):
                    return (cs ^ Ws).area() > 1e-7
                if blocked(Ps):
                    c = -1.0
                else:
                    lo, hi = 0.0, a + roof + 1.0
                    if blocked(_off(Ps, hi)):
                        for _ in range(14):
                            mid = (lo + hi) / 2
                            lo, hi = (lo, mid) if blocked(_off(Ps, mid)) else (mid, hi)
                    c = lo
                worst = min(worst, c)
                if horiz and roof > 0:
                    base = _off(Ps, a)
                    k = max(2, int(math.ceil(roof / 0.02)) + 1)
                    sweep = _cs_union([base.translate(tuple(u * s)) for s in np.linspace(0, roof, k)])
                    if blocked(sweep):
                        worst_roof = min(worst_roof, t)
            if worst < 0:
                bad.append("part overlaps the hole wall (hole smaller than the part)")
            elif worst < a - 1e-3:
                bad.append("per-side clearance %.3f < required %.2f" % (worst, a))
            if worst_roof < math.inf and worst >= a - 1e-3:
                bad.append("horizontal hole: roof clearance < %.2f + %.2f sag allowance" % (a, roof))
            if bad:
                rep.fail("holes", item, "; ".join(dict.fromkeys(bad)))
            else:
                rep.ok("holes", item, "through; min per-side clearance %.3f (need %.2f)%s" % (
                    worst, a, ", roof +%.2f ok" % roof if horiz else ""))
        if not self._holes:
            rep.info("holes", "-", "no holes declared")

    @_check("thickness")
    def check_thickness(self, names=None, min_t=None, res=None):
        """Ray thickness: deterministic samples (every face centroid + barycentric grid <= res apart) cast along the inward
        normal; distance to the opposite surface must be >= min_t, except inside declared allow_thin zones."""
        rep = self.report
        min_t = self.min_wall if min_t is None else min_t
        res = self.thickness_res if res is None else res
        for b in self.bodies.values():
            if b.kind != "printed" or (names and b.name not in names):
                continue
            tm = mesh(b.M)
            pts, nrm = _samples(tm, res)
            req = np.full(len(pts), min_t)
            for pn, zone, mt, reason in self._thin:
                if pn != b.name:
                    continue
                rep.exempt("thickness", "%s >= %.2f at %s" % (pn, mt, _fbb(*_bb(zone))), reason)
                lo, hi = _bb(zone)
                cand = np.nonzero(((pts >= lo - 1e-6) & (pts <= hi + 1e-6)).all(1))[0]
                if len(cand):
                    inside = mesh(zone).contains(pts[cand])
                    req[cand[inside]] = np.minimum(req[cand[inside]], mt)
            cap = float(req.max()) + 0.5
            th = np.full(len(pts), np.inf)
            for i in range(len(pts)):
                o = pts[i] - nrm[i] * 1e-4
                e = pts[i] - nrm[i] * cap
                hits = b.M.ray_cast(tuple(o), tuple(e))
                if hits:
                    th[i] = 1e-4 + hits[0].distance * (cap - 1e-4)
            badi = np.nonzero(th < req - 1e-4)[0]
            if not len(badi):
                rep.ok("thickness", b.name, "%d rays (res %.2f), thinnest %.3f, min %.2f" % (len(pts), res, th.min(), min_t))
                continue
            P = pts[badi]
            pairs = cKDTree(P).query_pairs(max(1.5 * res, 0.6), output_type="ndarray")
            g = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(P), len(P))) if len(pairs) else \
                coo_matrix((len(P), len(P)))
            nc, lab = connected_components(g, directed=False)
            for c in range(nc):
                s = badi[lab == c]
                rep.fail("thickness", b.name, "%.3f mm thick (need %.2f) over %d samples at %s" % (
                    th[s].min(), req[s].min(), len(s), _fbb(pts[s].min(0), pts[s].max(0))))

    @_check("overhang")
    def check_overhangs(self, names=None, layer=None, max_angle=None, min_reach=None, step=None):
        """Layer-by-layer support scan in print orientation: each layer region not within layer*tan(max_angle) of the
        layer below is an overhang. Islands (no support in their layer) always fail. Others are measured: reach (geodesic
        from the anchor), bridge only when anchored on opposite sides (span 2*reach), else cantilever."""
        rep = self.report
        layer = layer or self.layer
        max_angle = max_angle or self.max_overhang_deg
        min_reach = self.min_reach if min_reach is None else min_reach
        step = step or self.overhang_step
        allow_d = layer * math.tan(math.radians(max_angle)) + 1e-3
        for b in self.bodies.values():
            if b.kind != "printed" or (names and b.name not in names):
                continue
            Mp = xform(b.M, b.print_matrix)
            zlo = _bb(Mp)[0][2]
            PMs = T((0, 0, -zlo)) @ b.print_matrix
            Mp = Mp.translate((0, 0, -zlo))
            inv = np.linalg.inv(PMs)
            allows = [dict(a, Zp=xform(a["zone"], PMs), used=[], worst={}) for a in self._overhang if a["printed"] == b.name]
            H = _bb(Mp)[1][2]
            fails = []
            nreg, prev, k = 0, None, 0
            while (k + 0.5) * layer < H:
                z = (k + 0.5) * layer
                S = Mp.slice(z)
                if prev is None:
                    prev, k = S, k + 1
                    continue
                sup = _off(prev, allow_d)
                Un = S - sup
                if Un.area() > EPS_AREA:
                    Un = _off(_off(Un, -0.005), 0.005)
                    comps = [u for u in Un.decompose() if u.area() > 1e-4]
                    Sc = S.decompose() if comps else []
                    for U in comps:
                        C = max(Sc, key=lambda c: (c ^ U).area())
                        SupC = C ^ sup
                        if SupC.area() < EPS_AREA:
                            kind, val = "island", math.inf
                        else:
                            base = C ^ prev
                            if base.area() < EPS_AREA:
                                base = SupC
                            kind, val = _classify(U, C, base, allow_d + 0.05, step)
                            r = val / 2 if kind == "bridge" else val
                            if kind != "island" and r <= allow_d + min_reach:   # within the 45 deg step + noise floor
                                continue
                        nreg += 1
                        pp = _boundary_points(U, 0.5)
                        w = (inv @ np.c_[pp, np.full(len(pp), z), np.ones(len(pp))].T).T[:, :3]
                        wb = (w.min(0), w.max(0))
                        if kind == "island":
                            fails.append(("island (prints in mid-air)", None, kind, val, z, wb))
                            continue
                        matched = [a for a in allows if _cs_in_zone(U, z, a["Zp"])]
                        if not matched:
                            part = [a["name"] for a in allows if _cs_touches_zone(U, z, a["Zp"])]
                            why = "not in any allowed zone" + (" (partly outside %s)" % ", ".join(part) if part else "")
                            fails.append((why, None, kind, val, z, wb))
                            continue
                        okd = False
                        for a in matched:
                            a["used"].append(val)
                            lim = a["limits"].get(kind)
                            if lim is not None and val <= lim + 1e-6:
                                okd = True
                                a["worst"][kind] = max(a["worst"].get(kind, 0.0), val)
                        if not okd:
                            a = matched[0]
                            lim = a["limits"].get(kind)
                            why = ("%s exceeds the %s limit %.2f of" % (kind, kind, lim)) if lim is not None else \
                                ("is a %s but only %s is allowed in" % (kind, "/".join(a["limits"])))
                            fails.append((why + " " + a["name"], a["name"], kind, val, z, wb))
                prev, k = S, k + 1
            for g in _group(fails):
                why, an, kind, vals, zs, lo, hi = g
                rep.fail("overhang", b.name, "%s %s: worst %s %.2f mm over %d layer(s) z(print) %.2f..%.2f at %s" % (
                    kind, why, "span" if kind == "bridge" else "reach", max(vals), len(vals), min(zs), max(zs), _fbb(lo, hi)))
            for a in allows:
                rep.exempt("overhang", "%s %s (%s) at %s" % (b.name, a["name"], ", ".join(
                    "%s <= %.2f" % kv for kv in a["limits"].items()), _fbb(*_bb(a["zone"]))), a["reason"])
                if not a["used"]:
                    rep.fail("overhang", b.name, "stale allowance %s: no overhang found inside its zone" % a["name"])
                else:
                    rep.ok("overhang", "%s %s" % (b.name, a["name"]), "%d region(s); worst %s" % (
                        len(a["used"]), ", ".join("%s %.2f" % kv for kv in a["worst"].items()) or "-"))
            if not fails:
                rep.ok("overhang", b.name, "%d layers of %.2f, %d overhang region(s), all allowed" % (k, layer, nreg))

    @_check("features")
    def check_features(self):
        """Declared features must survive in the final printed part (catches silent trims, e.g. clipping to an envelope)."""
        rep = self.report
        for pn, name, F, cuts in self._features:
            miss = difference(F, cuts) - self._body(pn).M if cuts else F - self._body(pn).M
            v = _vol(miss)
            if v > EPS_VOL:
                rep.fail("features", "%s %s" % (pn, name), "%.3f mm3 of the feature is missing from the part at %s" % (v, _fbb(*_bb(miss))))
            else:
                rep.ok("features", "%s %s" % (pn, name), "present")
        if not self._features:
            rep.info("features", "-", "no features declared")

    @_check("zones")
    def check_zones(self, floor_z=None):
        """Tool / plug / finger zones vs every body (printed parts UNCLIPPED) except their listed owners; below the
        floor/table; simultaneous zones vs each other; every on-board connector has a plug zone."""
        rep = self.report
        fz = self.floor_z if floor_z is None else floor_z
        for b in self.bodies.values():
            for c in b.connectors:
                if (b.name, c) not in self._connectors:
                    rep.fail("zones", "%s %s" % (b.name, c), "on-board connector has no plug-insertion zone")
        for z in self._zones:
            for o in z.owners:
                rep.exempt("zones", "%s may touch %s" % (z.name, o), "owner (the zone serves this part)")
            bad = []
            for b in self.bodies.values():
                if b.name in z.owners or not _bb_close(z.M, b.M):
                    continue
                v = _vol(z.M ^ b.M)
                if v > EPS_VOL:
                    bad.append("%s %.3f mm3" % (b.name, v))
            lo = _bb(z.M)[0][2]
            if fz is not None and lo < fz - TOL:
                bad.append("reaches z %.2f, below the floor/table z %.2f" % (lo, fz))
            if bad:
                rep.fail("zones", "%s zone %s" % (z.kind, z.name), "blocked: %s [%r]" % ("; ".join(bad), z.spec))
            else:
                rep.ok("zones", "%s zone %s" % (z.kind, z.name), "clear [%r]" % z.spec)
        sim = [z for z in self._zones if z.simultaneous]
        for i, a in enumerate(sim):
            for b in sim[i + 1:]:
                if _bb_close(a.M, b.M) and _vol(a.M ^ b.M) > EPS_VOL:
                    rep.fail("zones", "%s x %s" % (a.name, b.name), "in-use zones overlap")
        if not self._zones:
            rep.info("zones", "-", "no zones declared")

    def _static(self, exclude):
        return [b for b in self.bodies.values() if b.name not in exclude]

    def _collide(self, M, statics):
        lo, hi = _bb(M)
        hits = []
        for b in statics:
            blo, bhi = _bb(b.M)
            if (lo <= bhi).all() and (blo <= hi).all():
                v = _vol(M ^ b.M)
                if v > EPS_VOL:
                    hits.append((b.name, v))
        return hits

    @_check("retention")
    def check_retention(self):
        """Each retained part, translated in steps up to `travel` in each direction, must hit something."""
        rep = self.report
        dirs6 = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
        for r in self._retain:
            M = self.bodies[r["part"]].M
            statics = [self.bodies[n] for n in r["against"]] if r["against"] else self._static({r["part"]})
            for dn, d in (r["directions"] or dirs6).items():
                if dn in r["free"]:
                    rep.exempt("retention", "%s free in %s" % (r["part"], dn), r["free"][dn])
                    continue
                d = np.asarray(d, float) / np.linalg.norm(d)
                stop = None
                for s in np.arange(1, int(math.ceil(r["travel"] / r["step"])) + 1) * r["step"]:
                    h = self._collide(M.translate(tuple(d * s)), statics)
                    if h:
                        stop = (s, h[0][0])
                        break
                if stop is None:
                    rep.fail("retention", r["part"], "moves %.2f mm in %s with nothing stopping it" % (r["travel"], dn))
                else:
                    rep.ok("retention", "%s %s" % (r["part"], dn), "stopped by %s after <= %.2f mm" % (stop[1], stop[0]))
        if not self._retain:
            rep.info("retention", "-", "no retained parts declared")

    @_check("snaps")
    def check_snaps(self):
        """Cantilever snap strain 1.5*t*delta/L^2 vs the material limit (PETG 2.5 % default)."""
        rep = self.report
        for s in self._snaps:
            lim = s["limit"] if s["limit"] is not None else STRAIN_LIMIT.get(s["material"])
            if lim is None:
                rep.fail("snaps", s["name"], "no strain limit for material %s (pass limit=)" % s["material"])
                continue
            e = beam_strain(s["t"], s["d"], s["L"])
            msg = "strain %.2f %% (t %.2f, deflection %.2f, L %.2f) vs %s limit %.2f %%" % (
                100 * e, s["t"], s["d"], s["L"], s["material"], 100 * lim)
            (rep.fail if e > lim + 1e-12 else rep.ok)("snaps", s["name"], msg)
        if not self._snaps:
            rep.info("snaps", "-", "no flexing features declared")

    @_check("paths")
    def check_paths(self):
        """Pose sweep: poses are spaced so no point of the moving set moves more than `step` (default 0.1 mm) between
        poses; every pose is tested with exact booleans against EVERY other body unless excluded with a reason."""
        rep = self.report
        for p in self._paths:
            M = union([self.bodies[n].M for n in p["moving"]])
            for n, why in p["exclude"].items():
                rep.exempt("paths", "%s ignores %s" % (p["name"], n), why)
            statics = self._static(set(p["moving"]) | set(p["exclude"]))
            lo, hi = _bb(M)
            corners = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
            poses, P = [], np.eye(4)
            for mv in p["moves"]:
                if mv[0] == "translate":
                    v = np.asarray(mv[1], float)
                    n = max(1, int(math.ceil(np.linalg.norm(v) / p["step"])))
                    poses += [T(v * i / n) @ P for i in range(1, n + 1)]
                    P = T(v) @ P
                elif mv[0] == "rotate":
                    pt, ax, deg = np.asarray(mv[1]), np.asarray(mv[2]) / np.linalg.norm(mv[2]), mv[3]
                    c = (P @ corners.T).T[:, :3] - pt
                    rmax = np.linalg.norm(c - np.outer(c @ ax, ax), axis=1).max()
                    n = max(1, int(math.ceil(rmax * math.radians(abs(deg)) / p["step"])))
                    poses += [Rot(ax, deg * i / n, pt) @ P for i in range(1, n + 1)]
                    P = Rot(ax, deg, pt) @ P
                else:
                    raise ValueError("unknown move %r" % (mv,))
            first = None
            for i, Q in enumerate(poses):
                h = self._collide(xform(M, Q), statics)
                if h:
                    first = (i, Q, h)
                    break
            if first:
                i, Q, h = first
                rep.fail("paths", p["name"], "blocked at pose %d/%d (offset %s): %s" % (
                    i + 1, len(poses), np.round(Q[:3, 3], 2).tolist(), "; ".join("%s %.3f mm3" % x for x in h)))
            else:
                rep.ok("paths", p["name"], "clear over %d poses (<= %.2f mm per step) vs %d bodies" % (len(poses), p["step"], len(statics)))
        if not self._paths:
            rep.info("paths", "-", "no paths declared")

    def run_all(self):
        for c in (self.check_bodies, self.check_interference, self.check_clearance, self.check_holes,
                  self.check_thickness, self.check_overhangs, self.check_features, self.check_zones,
                  self.check_retention, self.check_snaps, self.check_paths):
            c()
        return self.report


def _samples(tm, res):
    """Deterministic surface samples: sub-triangle centroids of an n x n barycentric split (n = ceil(longest edge/res));
    n = 1 gives the face centroid, so every face is sampled. Returns points, outward unit normals."""
    tri = tm.triangles
    nrm = tm.face_normals
    area = tm.area_faces
    keep = area > 1e-10
    tri, nrm = tri[keep], nrm[keep]
    e = np.stack([np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1), np.linalg.norm(tri[:, 2] - tri[:, 1], axis=1),
                  np.linalg.norm(tri[:, 0] - tri[:, 2], axis=1)], 1).max(1)
    ns = np.maximum(1, np.ceil(e / res).astype(int))
    P, N = [], []
    for n in np.unique(ns):
        idx = np.nonzero(ns == n)[0]
        bc = [((i + 1 / 3) / n, (j + 1 / 3) / n) for i in range(n) for j in range(n - i)]
        bc += [((i + 2 / 3) / n, (j + 2 / 3) / n) for i in range(n - 1) for j in range(n - 1 - i)]
        bc = np.array(bc)
        a, b, c = tri[idx, 0], tri[idx, 1], tri[idx, 2]
        pts = (a[:, None] + bc[None, :, 0:1] * (b - a)[:, None] + bc[None, :, 1:2] * (c - a)[:, None]).reshape(-1, 3)
        fid = np.repeat(idx, len(bc))
        if n > 1:   # sliver faces: keep one sample per (face, res-cell) so spacing stays ~res, not res^2/area
            q = np.floor(pts / res).astype(np.int64)
            _, keep_i = np.unique(np.c_[fid, q], axis=0, return_index=True)
            pts, fid = pts[keep_i], fid[keep_i]
        P.append(pts)
        N.append(nrm[fid])
    P.append(tri.mean(1))       # every face centroid, always
    N.append(nrm)
    return np.vstack(P), np.vstack(N)


def _group(fails):
    """Merge per-layer overhang failures of the same kind/reason whose world bboxes touch (1 mm margin)."""
    groups = []
    for why, an, kind, val, z, (lo, hi) in fails:
        for g in groups:
            if g[0] == why and g[2] == kind and (lo - 1.0 <= g[6]).all() and (g[5] - 1.0 <= hi).all():
                g[3].append(val)
                g[4].append(z)
                g[5], g[6] = np.minimum(g[5], lo), np.maximum(g[6], hi)
                break
        else:
            groups.append([why, an, kind, [val], [z], lo.copy(), hi.copy()])
    return groups
