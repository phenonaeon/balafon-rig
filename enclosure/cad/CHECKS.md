# checks.py: enclosure check harness

A check module that works for any design. It replaces the inline checks in `wedge.py` and fixes every item in `tasks/acid_verdict.md` section B. The proof is `test_checks.py`: run `python -m unittest test_checks` from `enclosure/cad` (63 tests, about 50 s). Run `python test_checks.py clean` to print a full report for the clean example box.

## Model
```python
import checks as ck
asm = ck.Assembly(floor_z=-3.0)          # defaults: clearance part-part 1.0, part-printed 1.0, printed-printed 0.3;
                                         # min_wall 1.6, min_neck 0.8, layer 0.2, 45 deg, hole allowance 0.25 + roof 0.2
asm.add_printed("tray", tray_mesh)                       # UNCLIPPED printed part, as assembled
asm.add_printed("lid", lid_mesh, print_matrix=ck.Rot((1,0,0),180))   # assembly -> print frame (+z up)
asm.add_part("board", board, connectors=("STEMMA QT",))  # boards, hardware, wires (ck.tube), keep-outs
...declarations...
asm.run_all().finish("report.txt")       # prints every check and every exemption; SystemExit(1) on any FAIL
```
Geometry can be a `trimesh.Trimesh`, a `manifold3d.Manifold`, or a list of them (they are unioned). If a mesh isn't a valid closed manifold, the harness raises `GeometryError`. Helpers: `box, cylinder, prism, hull, tube, union, difference, frame, xform, T, Rot`.

## Declarations (every exemption needs a reason, and the report prints it)
| call | purpose |
|---|---|
| `clearance_zone(a, b, zone, min_gap, reason)` / `contact(a, b, zone, reason)` | Inside the zone, the pair needs only `min_gap` (0 = seating face). Elsewhere the class default applies. Where zones overlap, the most lenient one applies. Size each zone so it reaches at least the class clearance past the interface. |
| `allow_interference(a, b, reason, zone=None)` | Declared overlap, for example a press fit. With a zone, only overlap inside that zone is allowed. |
| `hole(name, printed, part, origin, axis, depth=(t0,t1))` | The part must pass THROUGH the hole. The hole's bore gets its own clearance zone automatically. |
| `allow_thin(printed, zone, min_t, reason)`, `allow_neck(printed, zone, reason)` | Thickness or neck exceptions. |
| `allow_overhang(printed, name, zone, reason, cantilever=mm, bridge=mm)` | A typed allowance with limits. It must match real geometry: an allowance that matches nothing fails as stale. |
| `feature(printed, name, geom, cuts=())` | The feature must survive in the final part. This catches envelope trims that delete it. |
| `add_zone(socket_zone / spanner_zone / finger_zone(...))` | Tool and finger zones, built only from a `ToolSpec(name, source, **dims)`. |
| `connector(board, name, PlugSpec(...), mouth, out_dir, up)` | Plug-insertion zone for an on-board connector. Every name in `add_part(..., connectors=)` needs one. |
| `retain(part, travel=1.0, free={dir: reason})` | The part must be stopped in ±x, ±y and ±z. |
| `snap(name, t, deflection, length, material="PETG")` | Strain = 1.5·t·δ/L². The PETG limit is 2.5 %. |
| `path(name, moving, [translate(v), rotate(pt, axis, deg)], exclude={body: reason})` | The static set is EVERY other body unless excluded with a reason. |

## Checks (`run_all` runs them in this order)
1. **bodies**: each printed part is one body (`decompose`). For necks, the part is eroded by a polyhedral ball of inradius `min_neck/2` (`minkowski_difference`) and must still be one body. A 0.2 mm neck fails. Necks between 2r and about 2.13r may pass.
2. **interference**: exact intersection volume above 1e-5 mm³ for every pair (part×part, part×printed, printed×printed).
3. **clearance**: exact `min_gap` for each pair class. Printed-to-printed pairs are reported separately.
4. **holes**: the part's cross-section must exist past both wall faces and at stations no more than 0.25 mm apart. Per-side clearance is measured by bisection on 2-D offsets and must be at least the allowance. A hole whose axis is within 45° of horizontal also needs the allowance plus `roof_extra` upward.
5. **thickness**: one ray along the inward normal per sample. Samples are every face centroid plus a barycentric grid, kept to one per (face, res-cell); `res` defaults to 0.5. Failing samples are clustered and reported.
6. **overhang**: slices at the layer height in print orientation. A region more than layer·tan(45°) beyond the layer below is unsupported. Islands always fail. Reach is the geodesic distance from the material below, refined to step/64. A region counts as a **bridge** only when its far points see anchors on opposite sides (span = 2·reach); otherwise it is a cantilever. Each region must lie fully inside an allowance of the same kind, within its limit. Regions with reach ≤ the 45° step plus 0.1 mm are treated as noise.
7. **features**: declared features are present in the final part.
8. **zones**: each zone is tested against every body except its owners (printed parts unclipped) and against `floor_z`. Simultaneous plug and finger zones are tested against each other. Every board connector must have a zone.
9. **retention**: the part is stepped 0.05 mm at a time up to `travel` in each direction and must hit something.
10. **snaps**: strain is compared with the material limit.
11. **paths**: poses are spaced so no point moves more than 0.1 mm between them, and each pose is tested with exact booleans. A feature thinner than 0.1 mm along the path could slip between poses.

A check that raises an error is reported as a FAIL ("check crashed"), never as a pass.

## Runtime
Small synthetic parts take seconds. On the real wedge tray (6.7k triangles), the neck erosion alone takes about 19 s. Thickness costs about 11 µs per ray.
