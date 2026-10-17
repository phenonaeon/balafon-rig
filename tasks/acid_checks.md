# Acid test of the wedge.py checks (2026-10-17)

An adversarial review of `enclosure/cad/wedge.py`. I did not edit wedge.py. Every run used a copy in the session scratchpad (`acid_checks/`). The harness is `mutate.py`, which makes one defect per copy and checks that each edit matched exactly once. The probes are `probe.py`, `probe2.py` and `probe3.py`. Each mutant's log is `<id>/run.log`.

## Score

- **35 distinct mutants** were run (plus 3 + 3 replicate runs to measure randomness).
- **26 builds failed** (exit 1). **9 passed** when they should have failed.
- Of the 26 failures, **7 were caught only by accident**: an unrelated check tripped, or a modelling artefact did. The defect itself (thin wall, floating feature, zero clearance) was never named.

| id | family | defect | result | the line that fired |
|---|---|---|---|---|
| M01 | part vs part | toggle centred 3 mm too far left | CAUGHT | `CLASH Sparkle terminal wires x Power toggle (1664 points)`; clearance −1.50; UI lift blocked |
| M02 | part vs tray | PowerBoost hook lips 0.25 into the PCB (PB_TOP typo) | CAUGHT | `CLASH PowerBoost 1000C x tray (16 points)` |
| M03 | part vs UI | OLED posts 0.5 too long | CAUGHT | `CLASH OLED 1.3in x ui (58 points)` |
| M04 | part vs hatch | hatch rib 0.4 into the holder top | CAUGHT | `CLASH 18650 in holder x hatch (49 points)`; hatch lift 0.04 mm3 |
| M05 | one body | hatch side lips 0.3 short of the plate | CAUGHT | `hatch is 3 separate pieces` |
| M05b | one body | same lips, joined by a 0.2 × 0.2 neck | caught by accident | one-body **passed**; only the overhang scan fired (the lips' flat tops) |
| **M05c** | one body | hatch rib with a 45° ridge top, 0.3 below the plate, 0.2 × 0.2 neck | **MISSED** | build passed, STLs written |
| M06 | overhang, tray | flat 3 mm shelf on the left wall | CAUGHT | `tray overhang not in the allowed list: 30.00 mm2` |
| M07 | overhang, UI | L-clip ledge under the panel | CAUGHT | `ui overhang not in the allowed list` (+ OLED clash) |
| M08 | overhang, hatch | 2 mm shelf on a side lip | CAUGHT | `hatch overhang not in the allowed list: 40.00 mm2` |
| **M09** | overhang mislabelled | USB snap-plate lip made a 2.1 mm cantilever, 0.9 deep | **MISSED** | classed as the allowed "USB snap-plate lip" (min(x, y) span 0.9 ≤ 1.0) |
| **M10** | overhang blind spot | 15 mm cantilever off the left wall with a 45° V underside | **MISSED** | its ridge line prints in mid-air; no face has n·down > 0.72 |
| M11 | jack outside zone | jack lowered to z 6.5 | CAUGHT | `jack nut socket ... reaches z -3.5, below the table` + floor clash |
| M12 | TB3M outside zone | TB3M lowered to z 5.5 | CAUGHT | `TB3M plug ... below the table`; wrench zone; floor clash |
| M13 | USB outside zone | recess mouth 12.0 wide | CAUGHT | `outside zone USB-C plug ... blocked: tray 4.65 mm3` |
| M14 | toggle outside zone | lever-guard collar 6 mm proud, starting at w = 0 | caught by accident | 0.37 mm² coplanar-face sliver flagged as an overhang; the lever-zone check did not fire |
| **M14b** | toggle outside zone | same collar starting 0.5 inside the panel | **MISSED** | `Int([..., O])` silently deletes the collar; the lever zone reports "clear" |
| M15 / M15b | cell lift | hold-down bar over the cell (flat / 45° V underside) | CAUGHT | `cell lift path blocked (44.10 mm3)` (M15b: the only failure) |
| M16 | UI lift | tab lips 2.1 deep in 2.3 windows | CAUGHT | `UI panel lift path blocked: 1.22 mm3 at [0, -2, 3]` + lip span 2.30 > 1.30 |
| M17 | hatch lift | hatch gap 0.1 instead of 0.6 | CAUGHT | `hatch lift path blocked: 4.29 mm3 at pose 7` |
| M18 | too deep | TB3M wire room 8 mm deeper, into the toggle | CAUGHT | CLASH + clearance −5.90 + UI lift |
| M19 | thin wall | rear wall 0.6 | caught by accident | `tray is 2 separate pieces` (the latch block came loose); no thickness rule |
| M19b | thin wall | WALL 0.8 everywhere | caught by accident | an overhang at the latch chin; walls 0.8 were not flagged |
| M19c | thin wall | hatch plate 0.8 | caught by accident | tongue geometry clash; the plate thickness was not flagged |
| **M19d** | thin wall | UI panel 1.0 thick (knob, toggle, 2 screws) | **MISSED** | build passed |
| **M20** | hole too small | toggle hole Ø5.2 for a 6.35 bushing, D-hole 10.4 for a 11.11 thread, jack hole 8.0 for a 9.5 thread, OLED window deleted | **MISSED** (all 4) | build passed |
| M20b | hole too small | shaft hole Ø4; USB slot 8.6 | CAUGHT | both are modelled parts: encoder × ui, USB × tray |
| **M21** | retention | PowerBoost hooks and USB snap lips deleted | **MISSED** | build passed (tray 0.1 cm³ lighter) |
| M22 (×4) | thin sliver | Ø1 pin through the PowerBoost PCB | CAUGHT 4/4 | but only **1, 1, 2, 4 points**: marginal |
| **M22c (×4)** | thin sliver | 0.6 × 0.6 nub 0.5 into the holder bottom | **MISSED 3/4** | caught once with 1 point. Probe: 21 % detection over 100 resamples |
| M23 / M23b | fit | hook gap −0.1 / 0.0; USB pin = hole | CAUGHT | boundary points count as "inside", so exact contact is caught |
| M23c | fit | hook gap 0.02 | caught by accident | caught only because `PB_PCB` (line 145) is 0.04 smaller than the board model; the real baseline hook gap is 0.16, not 0.2 |
| M23d | fit | hatch side lips touching the walls; tab lip = window height; USB slot 0.02/side | **MISSED** (printed↔printed) | only the USB slot fired, at the shell's corners vs the round slot ends. Zero clearance between printed parts passes |

## Findings (severity ranked)

### Critical

1. **Hole sizes are never checked for 3 of the 5 panel connectors (M20).** The part models stop short of the wall:
   - TB3M body: `L - WALL - 0.05` (line 174).
   - Jack flange: `JK_PAD_X - 0.05` (line 164).
   - Toggle body: w −0.02 (line 214); the bushing only starts at `PANEL_T + 0.02` (line 221).

   So nothing in the fit check passes through the D-hole, the jack hole or the toggle hole. A hole of any size, or no hole at all, passes. The OLED window can be deleted too (nothing needs it). Only the encoder shaft and the USB shell are modelled through their holes (M20b caught).
2. **No check covers on-board connectors' mating room, wiring or serviceability.** Probe 3 found three connectors from the vendor CAD:
   - **PowerBoost JST-PH battery jack** (2 pins at 2.0 pitch; housing x 27.0..34.9, y 3.96..11.56; mouth faces −y). It is **1.76 mm from the front wall's inner face (y 2.2)**, so a PH plug cannot be inserted. Verify the part, and whether the cell is meant to plug in or be soldered.
   - **Sparkle side-entry JST-SH sockets** (probably STEMMA QT 4-pin: 6.0 wide at x 57..63; and a 3-pin: 5.0 wide at x 64..69). Both mouths face the front wall **3.9 mm** away. The STEMMA QT cable to the panel encoder can't plug in or bend there. Verify against the Sparkle pinout.
   - **Sparkle USB-C** (the programming port) faces the PowerBoost **~3.3 mm** away. Firmware updates need the board unclipped.
   - None of these leads are modelled either: the cell leads through notch 1 (4 × 3 mm), the STEMMA QT 100 mm cables across the panel seam, the toggle EN/GND 2-pin plug, the MF-R110 polyfuse (PowerBoost 5Vo → Sparkle), the SA5.0A TVS at the USB board, the USB VBUS wires through notch 3. So the UI lift path (45 mm straight up) ignores the tethering cables. (The 1000 µF cap is at pod 1, outside the box.)
3. **Board retention is never asserted (M21).** Delete every PowerBoost hook and both USB snap lips, and the build passes. Nothing checks that each board has a downward, upward and sideways stop.

### Major

4. **Part-vs-printed sampling is random and sparse.** `fit[n].sample(6000)` (line 433) has no fixed seed. Surface density is 0.79 pts/mm² (holder) to 1.7 (PowerBoost).
   - A 0.6 × 0.6 × 0.5 mm intrusion into the holder was found 21 % of the time (probe, 100 resamples), and 1 run in 4 as a real mutant (M22c).
   - 1 × 1 × 0.5 → 55 %. A 0.4 × 3 × 0.5 rib → 63 %.
   - So **yes, a 0.5 mm intrusion can pass**, and the same file can pass one run and fail the next.
   - The Ø1 pin through the PowerBoost was caught on only 1–4 points.

   Fix: exact boolean volume, or seeded dense sampling plus vertex containment.
5. **There is no clearance or tolerance check between parts and printed parts, or between printed parts.**
   - Part↔printed only requires "no sample inside". Probe 3 measured baseline gaps of 0.02–0.05 mm (USB 0.02, every board 0.05). That is fine for seating faces, but fits get no allowance.
   - Printed↔printed allows up to 0.01 mm³ of overlap (line 452) and treats zero clearance as fine (M23d: hatch lips touching the walls and tab lips filling their windows both pass).
   - PETG fits need about 0.2–0.3.
   - The 0.01 mm³ threshold (lines 452, 570, 579, 590, 602) also lets a 0.05 × 0.05 × 3 mm interference through.
6. **The overhang classifier can be fooled two ways.**
   - (a) **Ridge and island blind spot (M10, M05c).** Only faces with n·down > 0.72 count (lines 476, 503). A feature whose underside is a 45° V has no such faces, yet its ridge line starts in mid-air. M10 is a 15 mm cantilever, M05c a nearly floating rib; both passed.
   - (b) **Mislabel (M09).** A zone matches by bounding box (lines 477–479, 513–514). The USB lip zone uses `axis None` → `min(ptp x, ptp y)` (line 515), so a long cantilever that is narrow in the other axis passes as "lip 0.9". Also, every "bridge" zone (lines 491–495) is narrower than its 12 mm limit (slots 2–10 wide), so the span limit can never fail there. Nothing checks that a "bridge" is anchored at both ends.
7. **The one-body check alone is fooled by a 0.2 × 0.2 mm neck (M05b, M05c).** There is no minimum section or minimum feature size. M05b was saved only by the overhang scan; M05c passed.
8. **No wall or feature thickness check (M19–M19d).** Thin walls were caught only by accident (a loose latch block, a chin overhang, a tongue clash). A 1.0 mm UI panel carrying the knob, toggle and screws passes (M19d). The baseline latch lip tip is **0.4 mm** thick (line 395: `(D-2.6, 13.3)`→`(D-2.6, 12.9)`), about 2 layers.
9. **Outside zones are mostly unblockable by construction.**
   - Every printed part is intersected with the envelope `O` (lines 401, 403, 405–406). The jack, TB3M and lever zones lie wholly outside `O` (x > L, or above the panel), so only the table rule (line 549) or the USB recess can ever trip them.
   - Anything that sticks out of the envelope (a lever guard, bumpers, feet) is **silently deleted**, and the zone then reports "clear" (M14b).
   - Fix: assert each feature's volume survives the trims, or check zones against the untrimmed features.
10. **Snap-hook strain is not computed.**
    - PowerBoost hooks: beam 1.4 thick, free length 4.57 (floor to PB_TOP + 1.5), lip overlap 0.5. ε = 1.5·t·δ/L² ≈ **5.0 %**. That is beyond the few-percent strain PETG takes repeatedly, and the vertical beam bends across its layer lines.
    - Sparkle hooks: about 1.9 %. USB plates: about 1.5 %. Latch arm: about 1.1 % (matches the budget).
    - Retention force (hatch latch, USB plug push-in against the snap lips) is not modelled. There are no magnets in this design.

### Minor

11. **Screw boss wall.** The M3 insert boss is Ø6.0 around a Ø4.0 hole (line 347), so the wall is 1.0, or about 0.7 beyond a 4.6 mm insert OD. A fastener spec sheet calls for a boss of at least Ø6.5 for M3 ([Albany County Fasteners](https://www.albanycountyfasteners.com/media/64/3d/5a/1764619189/heat-set-insert-specs.pdf)). DigiKey suggests 1.6 mm of wall ([DigiKey/Maker.io](https://www.digikey.com/es/maker/tutorials/2025/intro-to-freecad-part-4-how-to-use-heat-set-inserts)). Not checked.
12. **Tool access is checked only for the TB3M nut (inside) and the jack/toggle nuts (outside).**
    - Not checked: insert installation, soldering-iron access to the TB3M cups, the jack lugs and the toggle lugs (2–3 mm wire room), and finger access for the hatch latch (the arm sits flush in a 1.6 recess) and the USB snap plates (1.0 flex room).
    - The cell lift prism is the bare cell plus 0.5. It has no finger room and no holder-clip release.
13. **Hard-coded allowances and skips.**
    - EXEMPT pair (line 458) and clearance tolerance `CLR - 0.05` (line 470).
    - Zone grow 0.05 and span +0.01 (lines 477, 516). Bed band 0.01 (line 503).
    - `hatch_nolip` leaves the latch lip out of the hatch path (lines 405, 601); its flex is assumed, not checked.
    - The UI lift path's static set leaves out the hatch (line 587).
    - Lift poses step 1.5 mm and 2.5°. 2.5° moves the rear edge about 1.6 mm per step, so a thin obstacle could be skipped.
    - The encoder knob (Ø25) is not an in-use zone, so knob vs lever is not checked (far apart today).

## What held up

- Part↔part clash plus the hull clearance check is strong: the 1.5 margin catches near-misses.
- The exact-boolean outside zones, the lift paths and the table rule fired on every realistic block I tried.
- Exact contact (gap 0) between a board and a printed feature is caught, because boundary points count as inside.
