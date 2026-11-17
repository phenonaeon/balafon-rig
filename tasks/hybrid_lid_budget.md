# Hybrid LID-ONLY: hand budget (2026-10-23)

Build budget for `enclosure/cad/truewedge_hybrid_lid.py` (branch `hybrid-cores3`). The user has **already printed main's tray**
(`truewedge.py` on main) and has the 76.2 mm plate. Only a new hood may be designed. Axes and panel frame (x, v, w) as in
`truewedge.py`; the hood gets its own slope θ and inner-face height ZIN0_H. mm. **[u]** = not on a drawing.

## 0. Frozen and carried
- **Frozen (byte-identical):** tray (floor, end wall, holder rails, baffle, PowerBoost/Sparkle/USB bosses, hub posts, magnet
  cutouts, all end-wall holes), plate 112.1 × 76.2 × 4.76, feet, holder + cell, PowerBoost, Sparkle, #5993, jack, TB3M, PVB3,
  **STEMMA hub #5625 on its 3 posts** (it is needed again: Sparkle → hub → OLED + encoder), small-parts bay. Magnets stay at
  main's BL (9.3, 66.9) / FR (99.8, 9.3), because the tray's magnet cutouts fix them. The script imports nothing from main; it
  rebuilds the tray with main's code and **asserts** volume + bounds against `truewedge_tray.stl` (main's printed export).
- **Carried user decisions:** true wedge with one slope; magnetic clamshell; screws, no plastic latches; the hood seats on the
  plate inside the tray rim exactly as main's does (walls 0..2.4, 0.35 to the tray); D 76.2, L 112.1.
- **UI on the hood (2026-10-23 decision):** 1.5" OLED #4741 + dial #5880 (the Sparkle's in-play UI) **and** the CoreS3 SE
  (touch editor), all on the slope. Screen flush.

## 1. Part envelopes used (sliced from the vendor CAD here)
| part | envelope (panel) | notes |
|---|---|---|
| CoreS3 SE (hull) | 54 × 54; 16.5 deep from the face (full 54 to 13.1 deep, back cover ≥ 52.2 to 14.1) | ports on one side face: USB-C at mid-side (8.1 below face), Grove at +14 along the side (9.1 below face) |
| CoreS3 plug zones | USB #5978 15 × 5 × **24**; Grove 10.5 × 5.5 × 16 | as hybrid_budget §4 |
| OLED #4741 landscape | 46.99 (x) × 35.56 (v); glass up to 1.1 above the PCB; 7.53 deep at its two QT sockets (mid of each long edge, x 20.5..26.5 from its left edge), 6.6 elsewhere | QT zone 8 × 4.5 × **12** |
| encoder #5880 | 25.4 × 25.4; PCB w −8.5..−10.07; sockets to w −13.03 (mid of the ±v edges); module above the PCB only inside 4.35..21.05 | QT zone 12 |

## 2. Why the hybrid layout can't be reused at D 76.2
- **Hybrid layout (ports pointing down-slope).** The 24 mm USB zone has to end inside the front wall, so v0 ≥ 25.8.
  The CoreS3's top edge is then at v 79.8, which needs D 85.5.
- **D 76.2 limits.** At 20°, the CoreS3's top back corner (full size at w −13.1) must stay 1.0 inside the back wall (y ≤ 72.8):
  (v0+54)·cosθ + 13.1·sinθ ≤ 72.8 → **v0 ≤ 18.7**.
- **Port direction, checked one by one:**

| ports face | needs | at D 76.2 |
|---|---|---|
| −v (down-slope) | v0 ≥ 25.8 | ✗ (v0 ≤ 18.7 at 20°, ≤ 21.5 at 28°) |
| +v (up-slope) | 24 mm behind the top edge: v0 ≤ −2 | ✗ |
| −x (left wall) | CoreS3 at x ≥ 26.75. The left 24 mm column holds only the zones, which leaves 27 mm on the right: OLED (47 wide) fits nowhere | ✗ |
| **+x (toward the right column)** | zones x 56.75..80.75 in a band of v_c −7.5 … v_c +19.25 (USB at mid-side, Grove +14) | ✓ if the right column fits (§3) |

- **Orientation is forced.** With the ports facing +x, the only proper rotation is STL X → −x, Y → +w, Z → +v. So Grove sits
  up-slope of USB-C, the power button (inside) sits down-slope, and the screen is landscape upside-down: rotation 2 set in
  firmware.

## 3. Right column (x 59..108.7) and the slope
- **Ceiling over the end wall.** The new hood is taller than main's, so above the frozen end wall its right side becomes a
  2.4 hood wall (x 109.7..112.1, §7). Hood parts may then go to x ≤ 108.7.
- **OLED: landscape, front-right.** x 61.55..108.54 (OX0 61.55; 1.16 to the hood wall). Its up-slope QT zone runs at
  x 81.03..89.03. That is 0.27 past the USB zone's end (x 80.76), so the two zones are disjoint.
- **Encoder: above the OLED's QT zone.** x 82.5..107.9 (EX0 82.5).
  - It cannot sit beside the OLED zone, because 25.4 doesn't fit in x 89..108.7.
  - It cannot sit over the zone, because the module/bosses fill x 82.5..88.
  - It uses its **down-slope** socket: the zone at x 91.2..99.2 runs down beside the OLED zone and stops 0.05 above the OLED.
- **v-chain:**
  - The OLED's PCB corner sits 1.0 from the front wall (y = v·c + 3·s ≥ 3.4) → VO ≥ 2.25; build 1 measured 0.995, so **VO = 2.30**.
  - OLED top at 37.81; its QT zone reaches v 49.38.
  - The encoder's down zone must clear the OLED (VE − 11.94 ≥ 37.91) → **VE = 49.90**. Encoder top 75.30.
  - Back limit at the encoder's deepest edge (w −13.03): 75.25·cosθ + 13.03·sinθ ≤ 72.8.

| θ | encoder back y | verdict |
|---|---|---|
| 20° | 75.2 | ✗ 2.4 over |
| 25° | 73.7 | ✗ |
| 27° | 72.97 | ✗ |
| **28°** | **72.61** | **✓ 1.19 to the back wall** |
| 30° | 71.7 | ✓ but +3 mm taller at the back |

→ **θ = 28°.**
- **CoreS3 placement.**
  - The USB zone must clear the OLED (v_c − 7.5 ≥ 37.86) → v0 ≥ 18.4.
  - The back corner must stay 1.0 inside the back wall → v0 ≤ 21.5.
  - **v0 = 21.0** (x 2.75..56.75, v 21..75, v_c 48), which keeps the low edge highest above the holder.
  - Zone band v 40.5..67.25. The encoder (x ≥ 82.5) and the OLED (v ≤ 37.81) are both clear of it.

## 4. Height (ZIN0_H) by hand: the 1.0 part clearance to the frozen tray (θ 28°)
| constraint | requires |
|---|---|
| **OLED down-slope QT socket (w −7.53, v 2.7, x 82..88) over the holder / cell lead zone (top 28.11)** | **ZIN0 ≥ 34.49** |
| encoder sockets/PCB over the PVB3 nut (R11 at y 61.75, z 38.5; x 105.1..109.1) | ≥ 34.0 |
| encoder down QT zone over the TB3M (R5.56) | ≥ 31.9 (zone only) |
| CoreS3 rail start face (v 23) over the holder (y ≤ 27.5) and baffle (z 22, y ≤ 30.35) | ≥ 31.9 / 31.1 |
| CoreS3 low back edge (v 21, w −14.1) over the holder | ≥ 31.7 |
| front screw heads (w −25.65) / rails over the PowerBoost (18.17) | ≥ 27.7 |
| CoreS3 back face over the hub's QT plug zones (z 40.17, y 59.3..67.3) | ≥ 24.6 |
→ **HF_H = 37.8** (ZIN0_H = 35.08, 0.59 margin on the OLED socket). Back outer height z_out(D − 0.7) = **77.9**.
Versus main: +6.3 front, +18.7 back (main 31.5 / 59.2). Knob top ≈ 95.

## 5. CoreS3 retention: 45° rails + **front screws only** (user's option)
- **Why front screws only.** A back screw head at v 70, w −25.65 would sit at y 73.4, which is 0.4 from the back wall, so no
  back screws, back-wall driver windows or back rail screws. The CoreS3 keeps its two stock case screws in the back holes.
- **Front screws.** 2 × M3 × 20 ISO 7380 at (7.75, 26.0) and (51.75, 26.0), through U-slots in the rails into the CoreS3's
  corner inserts (4.0 engaged). This is hybrid §3 unchanged: rails top at w −24, 45° underside through the back-cover edge,
  tip at d 9.0.
- **Left rail.** On the left wall, from v 22.4 up to the back wall, where it merges; the outer envelope clips it.
  - Start = v0 + 1.4. Build 1 started at v0 + 2.0, which left 1.22 of rail between its end face and the U-slot (min 1.6).
    v0 + 1.4 leaves 1.82.
  - The rail's front-low corner is then at y 31.05, past the baffle (≥ 30.35). The end face crosses y 27.5 at z 31.1
    (holder needs ≥ 29.11) and y 30.35 at z 25.7 (baffle needs ≥ 23).
- **Right side: split, so the port band stays open.**
  - Pocket-wall stubs at x 57.1..59.0 with rail segments under them at v 22.4..40.2 (holds the right front screw) and v 67.55..75.35.
  - In the band v 40.5..67.25, nothing reaches above w −12.8: the zones run at w −3.2..−9.45.
  - No bridging member crosses the band (a 27 mm bridge would not print).
- Inward stop for touch presses: the left rail runs full length, plus 2 right segments. Outward: the 2 screws. x/v location:
  the 54.7 pocket (0.35/side).

## 5b. Dial screw access (missed in the first budget; build 1 failed on all 4 driver zones)
- **The problem.** The dial sits high on the slope, near the back wall. Every encoder screw axis (along −NRM: 28° off vertical,
  leaning back) leaves the hood through the back wall.
  - Front pair (head y 51.7, z 49.3): it crosses the wall 47..52 along the axis, at z 7.7..3.1, which is the wall's bottom
    edge. A PH0 × 40 handle (Ø15 from 40 along) hits the wall.
  - Back pair (head y 69.7, z 58.9): the blade crosses the wall 8.7..13.8 along the axis, at z 51.2..46.7.
  - No straight driver can reach these screws without an opening in the back wall.
- **The fix (hybrid precedent: square-edged back-wall driver windows).**
  - **Tool:** Wiha PicoFinish 261P **PH0 × 75**, art. 42414: blade 75, OAL 175, handle Ø18 (digicat.wiha.com, read
    2026-10-23). Blade modelled Ø3 [u]. The handle starts 75 along the axis, outside the hood for all 4 screws.
  - **Back pair:** a 4.0-wide window (axis x ±2.0) through the back wall, z = wall crossing ± (1.5/sin 28° = 3.2) ± 0.3.
    That is about z 43.2..54.7. Its floor is a 4.0 bridge in print (allowance bridge ≤ 4.5, as hybrid).
  - **Front pair:** the same window reaches below the wall's bottom edge, so it becomes a 4.0 × ≈ 7 notch in the back wall's
    bottom edge. It has no floor in print, so no allowance.
- **Deviation.** Four small openings in the back wall at x 85.0 and 105.4 (2 high slots, 2 bottom-edge notches). The tray's
  USB-C board area shows through the right notch.

## 6. Cell retention ribs
- **Why main's ribs can't be reused.** Main hangs its ribs from the top plate over the cell (z 29.21). Here the CoreS3 and the
  OLED cover that area.
- **Two fins** instead, each 2.0 thick (x 25..27, and x 57.1..59.0, which joins the lower stub).
  - Each fin is bounded by the front wall, by v ≤ v0 − 1.05 (1.05 below the CoreS3's down-slope face), y ≤ 21.05 and z ≥ 29.21.
  - That puts them 2.1 above the cell top, as main.
  - Both are clear of the OLED (x ≥ 61.55).

## 7. Hood over the frozen end wall
- **Shared top line.** Main's end-wall top = main's hood inner plane − 0.35. That plane is z_in_main(y) = 28.95 + 0.364·y.
  - The gap is 0.35 vertical, which is 0.329 normal to the 20° plane: the same as main, and above the 0.3 printed-printed
    minimum.
  - Build 1 declared a 0.35 zone there and failed on it. The zone is dropped; the default 0.3 applies, as on main.
- **New right wall.** It is a hood skirt x 109.7..112.1, from z_in_main(y) up to the new top. Its underside is main's inner
  face, so it keeps the same 0.35 gap to the end wall. Outer face flush at x 112.1.
- **Nothing tall to clear.** No tray part rises above the end-wall top: PVB3 nut 49.5 < 51.07.
- **Location unchanged.** As main: walls 0.35 outside the tray rim, magnet bosses in the tray cutouts.

## 8. Cables (straight + 24) × 1.2 ≤ length; tipped = lift 25, then 90° about the back-bottom edge
| cable | closed | tipped | length |
|---|---|---|---|
| Sparkle QT → hub (tray only, as main) | ≈ 46 | n/a | 100 |
| hub "to OLED" → OLED up-slope QT | ≈ 94 | ≈ 125 | 200 (#4401) |
| hub "to encoder" → encoder down-slope QT | ≈ 117 | ≈ 141 | 200 (#4401) |
| Sparkle TX/RX pads [u] → CoreS3 Grove PORT.A | ≈ 84 | ≈ 134 | 200 Grove |
| 5 V branch (bay) → CoreS3 USB-C via #5978 | ≈ 82 | ≈ 153 | 200 leads |

## 9. Paths
- **Lift-off:** 50 straight up.
- **Tip-back: lift 25.** The end wall's front-top corner (y 2.75, z 29.6) is then below the pivot (z 29.76). Every hood point
  starts at Δz ≥ 0 and moves up and back, at an angle steeper than the end wall's 20° top.
- Cell lift-out and Sparkle removal: unchanged (hood off).

## 10. Parameters (vs main)
| | main | lid |
|---|---|---|
| slope / HF / back | 20° / 31.5 / 59.2 | **28° / 37.8 / 77.9** |
| D × L, tray, plate, magnets, hub | 76.2 × 112.1 | same (frozen) |
| OLED | x 33, v 17, landscape | x 61.55, v 2.30, landscape |
| encoder | x 3.45, v 26, up-slope QT, 3 screws | x 82.5, v 49.90, **down-slope QT**, 4 screws (PH0 × 75 through back-wall openings) |
| CoreS3 | n/a | x 2.75..56.75, v 21..75, ports +x, 2 × M3×20 |
| hood right side | open over the end wall | 2.4 skirt over the end wall |

## 11. Deviations to report
1. The hood is much taller at the back: 77.9 vs 59.2 (slope 28° vs 20°). Front 37.8 vs 31.5.
2. CoreS3 landscape and upside-down (firmware rotation); its power button is inside (as hybrid).
3. CoreS3 front screws only: the 2 stock case screws stay in the back holes.
4. Dial moved to the back-right corner, OLED front-right, CoreS3 left. The dial uses its down-slope QT socket.
5. Cell ribs are fins from the front wall (2), not hung from the top plate.
6. Four driver openings in the back wall for the dial screws (§5b), and a longer driver (PH0 × 75).

## 12. Result (build 2, 2026-10-23)
`python truewedge_hybrid_lid.py`: 11 checks, **0 FAIL**, 196 declared exemptions → PASS.
- **Frozen tray asserted.** |dV| 0.0009 mm³ and bounds identical to main's `truewedge_tray.stl`.
- **Size.** Outer 112.1 × 76.2 × 37.8 (front) / 77.9 (back), + 2.5 feet. Knob top z 87.5. Hood 61.3 cm³ (≈ 78 g PETG);
  its print box is 112.1 × 101.0 × 64.9.
- **Cable needs, closed / tipped (of 200).** OLED 96 / 128, dial 118 / 142, Grove 84 / 134, USB 82 / 153. Sparkle → hub 75 of 100.
- **Build 1 failed on 5 items.** Each was fixed here in the budget before build 2:
  - §3 VO 2.30
  - §5 rail start v0 + 1.4
  - §5b dial driver openings + PH0 × 75
  - §7 skirt zone dropped
  - feature boxes re-drawn off the U-slots and under the skirt

## 13. Dry-fit fix: OLED window and depth (2026-11-13)
Bench: the 1.5" screen was "not centred in the cutout, set back from the cutout".
- **Centre.** Build 2 cut the window 1.5 inside the *glass*. The lit area (26.86 square) is centred across the 33.8 width but sits 1.9 from the free end and 7.74 from the flex end of the 36.5 length (RiTdisplay P22102 module drawing), so it was 2.92 off-centre toward the right end. The window is now the lit area + 1.2: x 73.59..102.85, v 6.03..35.29.
- **Depth.** PCB face w −3.0 → −2.13: the M1.6 × 5 screw tip stays 0.8 under the outer face (skin 1.67 → 0.8, declared). Nominal glass face is then 3.0 below the outer surface (was 3.9). M1.6 × 4 screws would allow w −1.13 with a 0.9 glass relief in the inner face (`OLED_SCREW_L`).
- **Bezel.** 45° chamfer on the outer 1.2 of the plate around the window.
- **v-chain.** At the new depth the PCB corner needs VO ≥ 2.72 for 1.0 to the front wall → VO 2.75; OLED QT zone then reaches 49.83, so VE 50.00 (encoder back clearance 1.19 → 1.10).
- Glass modelled at its real maximum (1.9 with tape; the vendor CAD has 1.1).
- Result: 11 checks, 0 FAIL, 198 exemptions.
