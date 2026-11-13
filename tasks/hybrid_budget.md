# Hybrid (CoreS3 SE) control box: hand budget (2026-10-21)

Build budget for `enclosure/cad/truewedge_hybrid.py` (branch `hybrid-cores3`). Spec: `tasks/design_list_hybrid.md` on top of
`tasks/design_list.md`. Base build: `truewedge.py` + `tasks/truewedge_budget.md` (all part data there still applies).
Axes and panel frame (x, v, w) as in `truewedge.py`. mm. **[u]** = not on a drawing, measure on arrival.

## 0. User decisions carried (unchanged)
True wedge, one slope · magnetic clamshell (2 magnets BL + FR, steel floor plate) · 2 printed parts · all I/O on the right end
wall · thread-forming screws into plain bosses for boards, no latches, no snap hooks · cell low front, charger behind ·
dial #5880 + knob on the slope · CoreS3 SE screen flush with the hood surface · PETG. Box size is not sacred.

## 1. CoreS3 SE data (sources read 2026-10-21)
| item | value | source |
|---|---|---|
| body | 54.0 × 54.0 × 15.5 (16.5 with the 1.0 back cover step), R5 plan corners, 37.8 g | docs.m5stack.com/en/core/CoreS3-SE; size drawing m5stack-doc…/1162/cores3-lite.pdf |
| 3-D | official housing STL (frame + back cover shells, no glass/PCB): github.com/m5stack/M5_Hardware/…/K128-SE_CoreS3-SE/Structures/CoreS3-SE.stl. Modelled as the **convex hull** of both shells (solid envelope) | M5 repo |
| STL frame | X, Z in-plane (device top = −Z), Y depth: screen face Y +11.2, back Y −5.3 | sliced here |
| ports (all on the −X side, the doc's "left") | **USB-C** opening Y 1.39..4.75 × Z −4.57..4.57 (centre 8.1 below the screen face); **Grove** opening Y −0.55..4.75 × Z 8.85..19.15 (centre 9.1 below the face); power button Y −1.95..7.75 × Z −16.65..−9.35 | STL slices |
| rear holes | 4 at (±22, ±22): Ø6 counterbore (back face to Y −4.2), Ø3.2 through the cover (to Y 0.3), Ø4–5 boss pocket in the frame Y 0.8..6.8 (insert) — the case screws. Mounting: M3 per CNX Software (2024-05-31); **[u]** M5 lists the bundled 2.0 hex key "for M2.5 screw": check on arrival (Ø3.6 rail holes pass either) | STL, drawing, CNX |
| screen | 2.0" 320×240 IPS (≈ 40.8 × 30.6 active), centred on the body | drawing |

### Spec correction found (S1): the SE has ONE Grove socket
The STL and drawing show a single HY2.0 socket: **PORT.A** (G2/G1). PORT.B/PORT.C (G17/G18) are not sockets on the SE
(on the CoreS3 they live on the DIN base); G17/G18 reach only the rear M5-Bus header. The Grove UART cable therefore plugs into
**PORT.A**, and the CoreS3 firmware opens `busio.UART` on G1/G2 (ESP32-S3 GPIO matrix: any GPIO can carry UART; G1/G2 are free,
the internal I2C is G11/G12). Connect only GND/TX/RX to the Sparkle (not the Grove 5 V). No geometry depends on this.

## 2. Placement budget (1-D, by hand)
**Depth.** CoreS3 is 16.5 deep below the outer surface → back plane w −14.1. Encoder: 13.0 below the inner face (QT sockets
4.53 under the PCB at w −8.5). The holder occupies y 5.6..26.5 up to z 28.1 (+1.0 → 29.1) over x 7.45..85.15; no deep part
can sit over it at the current height (z_in(26.5) = 38.5 → 9.4 of room).

**Slope band behind the cell** (y ≥ 27.55) is the only deep space, and both the CoreS3 (54) and the encoder (25.4) need it
→ they sit **side by side in x**: CoreS3 left x 2.75..56.75 (0.35 from the left wall), its pocket wall x 57.1..59.0,
encoder x 60.05..85.45 (1.05 gap), unchanged v 26..51.4. PVB3 body starts at x L − 40 = 72.1 → only the encoder overlaps it in
x, and it is far in (v, w) (PV centre v 67.5, w −22.4; encoder zone end v 63.3, w −13.8 → 9.5 > r 8).

**Port direction.** Ports ±x would need 24 mm of free x beside the CoreS3 at the encoder's v band (tested: L ≥ 124 or a
3rd magnet move). Ports **−v (down-slope)**: the CoreS3 is rotated so its port side faces the player; the plug zones run
down-slope over the cell, shallow (w −3.2..−9.5). Screen is **portrait** (device top at −x); display/touch rotation is a
firmware setting.
- USB plug zone (24 long, §4) must end ≥ 0 inside the front wall: zone top edge y = 0.94·v + 1.10 ≥ 2.4 → v ≥ 1.4 → **v0 = 25.8**
  (zone end v 1.8, y 2.8).
- Zone bottoms over the holder: USB w −8.23 at y 5.6 (v 2.97) → z = ZIN0 + 1.02 − 7.74 ≥ 28.1 + 1.6 margin → **ZIN0 = 36.45,
  HF = 39.0** (+7.5). Grove zone bottom −9.45 at v 9.8 → z 30.9.

**v1 = 79.8 → D.** Rear head of the back screws (§3) reaches y 81.76 → wall inner ≥ 82.8 → **D = 85.5** (+9.3; inner wall
83.1, head gap 1.34; CoreS3 rear corner y 79.8, gap 3.3).
- Knock-ons: BL magnet (9.3, D − 9.3); PVB3 y = D − 14.45 = 71.05 (still high back-right, z 38.5); Sparkle **frozen** at
  SP_Y0 = 39.20 (its old formula followed D; the BM pillar it measured to is gone); tray grows with D.
- Cell rib x 25 → **14** (the USB zone is at x 22.25..37.25). Ribs at 14 and 83.

## 3. CoreS3 retention (no latches; 2 printed parts; screws in the rear M3 holes)
- **Pocket**: rounded square 54.7 (0.35/side) R5.35 through the 2.4 top plate; locates x and v; screen flush (w 2.4).
- **Seat rails** (part of the hood): the hood left wall and a new pocket wall x 57.1..59.0 (w 0 → −24.0, v 25.45..80.15) each
  carry a rail whose underside rises at **45°** (prints: the hood prints with w as print z) from the back-cover edge
  (d = 0.75 from the wall, w −14.12) to a tip face at d 9.0; top (head seat) w −24.0. The back-cover edge sits on the 45° line
  (0.02 off) = inward stop for touch presses; tip thickness ≥ 1.6.
- **4 × M3 × 20 ISO 7380 button head** (dk 5.7, k 1.65, hex 2.0) from inside through Ø3.56 rail **U-slots** (0.28/side; the
  slot runs from the hole out through the rail tip, so the 45° underside never meets the hole wall at an acute edge — build 1
  found a 0.01 knife edge and a 0.69 cantilever on the tip side of a round hole; the head still lands on the semicircle end and
  two 1.07 side lands) into the CoreS3's corner inserts: tip at w −4.0 (STL Y 4.8, insert Y 0.8..6.8 → 4.0 engaged). Holes at d 5.35 from the walls
  (x 7.75 / 51.75; v 30.8 / 74.8). Head far edge d 8.2 < tip 9.0.
- **Driver access** (hood on the bench, S3): a hex 2.0 driver along each screw axis (−w). The front pair is open. The back pair's
  axis leaves through the back wall (y_exit = 1.0645·v_h + 0.364·(ZIN0 − 4.76) = 91.2 > 83.1) → a **rectangular driver window**
  through the back wall on each back axis, x ±2.0, z 15.4..31.8 (the Ø3 blade crosses the wall at 20°: axis z 26.9 → 20.3,
  ellipse half-height 1.5/sin 20° = 4.39). Edges square to the wall (a round bore at 20° leaves knife edges — build 1); top face
  is a floor in print, bottom face a 4.0 bridge (allowance bridge ≤ 4.5). Cut from the wall's inner plane y 83.1 out, so the
  BL gusset (top ≈ 16.5 at x 7.75, y ≤ 83.1) is untouched. Tool: Wiha PicoFinish 263 hex 2.0 × 40, modelled as blade Ø3 × 40 + handle Ø15 × 94 (same envelope as the PH0 261) [u].

**Hood tip-back path: lift 25 (was 20).** Build 1: with the taller box the front wall swings into the tray end wall's
front-top corner (y 2.75, z 37.1). Rotating about the back-bottom pivot, a front-wall point (Δy 83.1 from the pivot) clears a
0.35 gap only if Δz² < 4·83.1·0.35 → Δz < 10.8 → lift > 37.1 − 4.76 − 10.8 = 21.5 → **25**. Cable "tipped back" checks use 25.

## 4. Cables across the seam (plug zones + length: (straight + 24) × 1.2 ≤ cable, closed and tipped back)
| cable | ends | plug zone | closed / tipped need | cable |
|---|---|---|---|---|
| STEMMA QT | Sparkle QT (57.3, 39.8, 14.9) → encoder up-slope QT (72.75, 48.4, 41.8) | QT 8 × 4.5 × 12 (as main) | ≈ 67 / 144 | 200 (#4401) |
| Grove UART | CoreS3 PORT.A (43.75, v 25.8, w −6.7) → Sparkle TX/RX pads (PCB centre [u]) | HY2.0 plug 10.5 × 5.5 × 16 (housing ≈ 9.9 × 5 × 8.5 [u] + bend; opening 10.3 × 5.3) | ≈ 74 / 149 | 200 Grove, far plug cut, soldered |
| USB-C 5 V | CoreS3 USB-C (29.75, v 25.8, w −5.73) → small-parts bay (polyfuse branch) | #5978 15 × 5 × 24 (board 24.1 × 14.3 × 3.1 − 6.65 mated + 6.5 lead bend) | ≈ 89 / 174 | 200 leads (26 AWG) |
STEMMA hub, its 3 posts/screws and the 2nd 200 mm QT cable are removed; the OLED, its window, bosses and screws are removed.

## 5. Encoder
Unchanged module and depth, moved to x 60.05 (EX0), VE 26. All **4** screws now (the old seat-only hole was blocked by the BL
boss, which is now far). Up-slope QT socket used.

## 6. Parameter delta (vs truewedge.py)
| | main | hybrid |
|---|---|---|
| L × D × HF | 112.1 × 76.2 × 31.5 | 112.1 × **85.5** × **39.0** (back 70.1) |
| SP_Y0 | D-derived 39.20 | 39.20 fixed |
| EX0 | 3.45 | 60.05 |
| RIB_X | 25, 83 | 14, 83 |
| UI | OLED + hub | CoreS3 x_c 29.75, v_c 52.8, rails, 4 × M3×20, 2 back-wall driver slots |

## 7. Deviations to report
1. Box +9.3 deep, +7.5 tall (size not sacred).
2. Screen portrait (CoreS3 rotated so its ports face down-slope).
3. Grove link on PORT.A (UART on G1/G2), not "port C" (S1).
4. M3 screws thread into the CoreS3's own inserts (machine screws), heads on printed rails, not thread-forming into bosses.
5. Two Ø4 driver slots in the back wall. CoreS3 power button is inside (the SE boots on USB 5 V, confirmed 2026-11-09).

## 8. Result (build 2, 2026-10-21)
`python truewedge_hybrid.py`: 11 checks, **0 FAIL**, 170 declared exemptions → PASS. Outer 112.1 × 85.5 × 39.0 / 69.9 (+2.5 feet),
knob top z 72.2; hood 64.3 cm³, tray 29.9 cm³, plate 358 g. Build 1 failed on three items, each fixed here in the budget
(§3 U-slots, §3 driver windows, §3 lift 25) before build 2. Cable needs (closed / tipped): QT 70 / 147, Grove 74 / 154,
USB leads 88 / 176 of 200.
