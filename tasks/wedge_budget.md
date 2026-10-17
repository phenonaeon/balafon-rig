# Wedge console: hand dimension budget for the new I/O set (2026-10-17)

Status: decision received (2026-10-17): no knee guard; put the toggle where it fits well. §8 is the build budget and supersedes §3–§6 where they differ.

Axes as in `concept_wedge.md`:
- x runs left → right; the I/O face is x = L.
- y runs front (player side, y = 0) → rear.
- z runs up from the box bottom.

Walls and floor are 2.2. The cross wall is 2.4. Part-to-part clearance is ≥ 1.5. The slope is 15°, so the panel's inner face is z_in(y) = Hf − 2.28 + 0.2679·y.

## 1. Connector facts (manufacturer drawings, read 2026-10-16/17)

**[u]** means not on any drawing; measure on arrival.

| Part | Value | Source |
|---|---|---|
| **35RM3LS** jack | Recommended hole Ø9.91 (model Ø10.1 teardrop) | Switchcraft 35RM3_SERIES rev A, section B-B |
| | Flange Ø12.7 × 1.8, **inside** | same |
| | Body Ø8.4, 11.2 from the flange's panel face to the body end; lugs 12.7 beyond that, inside Ø12.7 | same |
| | 3/8-32 thread 7.1 long, then an M6×0.5 locking nose 3.8; 11.8 in front of the flange in total | same |
| | Hex nut, steel washer and O-rings come assembled | same |
| | Nut A/F about 12.7 **[u]** (not dimensioned) | — |
| | **Inside depth from the outer face (3.0 pad): 3.0 + 11.2 + 12.7 = 26.9, + 2 wire = 28.9.** Outside: 11.8 − 3.0 = 8.8 | derived |
| **TB3M** mini-XLR | D-hole Ø11.28 (0.444 +0.004/−0) with a 10.72 flat (0.422) | Switchcraft TB_M SERIES rev S |
| | Max panel 6.35 (0.250) | same |
| | Thread 7/16-32 UNS (Ø11.11); full thread starts 2.0 (0.078) behind the flange | same |
| | **Flange Ø11.81 × 1.27, on the MATING (outside) face** | same |
| | Body 12.45 (0.49) behind the flange; solder cups 4.3 (0.17) beyond | same |
| | Hex nut 14.2 A/F (0.56) × 2.3; washer Ø16.0 × 0.5 (0.63 × 0.02) | same |
| | **Inside depth from the outer face: 12.45 + 4.3 = 16.75, + 3 wire = 19.8** | derived |
| | Plug TA3FLX zone Ø18 × 45 **[u]** | survey_interfaces (unverified) |
| **100SP1K1B25M1QEH** toggle | SPDT on-none-on; throw ±25° | E-Switch 100 Series datasheet (11.4.2025), p.2 |
| | Body 12.70 (lug row = throw plane) × 6.86 × 8.89 long | same, p.2 |
| | M1 lugs 3.96 | same, p.8 |
| | B25 bushing: 1/4-40 UNS-2A, **8.00 overall incl. a 1.40 base flange**; keyway 0.72 × 1.02 | same, p.7 |
| | Panel cutout Ø6.35, keyed by a tab notch (0.85 / 0.55) or a Ø2.38 hole at 6.10 c-c for the lock-washer tang | same, p.7 |
| | K1 locking lever: **14.40 above the bushing top in the locked position** | same, p.5 |
| | Lever Ø about 5 **[u]**; pull-out travel about 1.5 **[u]** | — |
| | Hardware "H": 1/4-40 hex nut(s) T100000, lock washer T100011, lock ring T100015 per E-Switch listings | DigiKey forum |
| | Nut A/F 7.94 × 2.4 **[u]** (no drawing found) | — |
| | **Inside from the outer face (2.2 wall): 2.2 + 1.40 + 8.89 + 3.96 + 3 wire = 19.45.** Outside: bushing 8.00 − 1.40 − 2.2 = 4.4; **lever tip 4.4 + 14.4 = 18.8 beyond the face** | derived |
| **#5993** USB-C vertical breakout | PCB 30.48 × 15.24 × 1.57 | measured in Adafruit CAD `5993 USB-C Vertical Breakout.stl` (copied to enclosure/cad/usbc5993.stl) |
| | Shell 8.94 × 3.17, mouth **9.30 above the PCB top** (the old 9.5 † is now measured) | same |
| | Plastic base 19.66 × 5.81 × 2.0 above the PCB | same |
| | Legs 0.38 below the PCB | same |
| | Holes Ø2.5 at (2.54 \| 27.94, 2.54 \| 12.70) | Adafruit Eagle file, via survey_usbc |
| | Mouth at the recess floor (1.0 chamfered pocket, 13.5 × 7.5), so PCB top = L − 10.4 | design |
| | Sleeve from the wall to PCB top + 3.0 = L − 7.4: **grip 6.4** | design |
| | **Inside depth: 12.35 + 3 wire = 15.35** | derived |

**Finding:** the TB3M is **front-mount**. Its flange (Ø11.81) is larger than its own D-hole, so it can only enter from outside. The hex nut and washer therefore go **inside**, not outside as the brief says. Retention is unchanged: the flange carries push-in into the wall, and the metal nut carries pull-out. The nut is tightened from inside with a 9/16" open-end wrench, from above, with the UI panel off. That access zone is budgeted in §4.

## 2. Size of the right end face (L-end), baseline concept dimensions

| Region | y (inside) | z (inside) |
|---|---|---|
| Front band (under the slope) | 2.2..40.95 | 2.2..z_in(y): 22.8 at the front → 33.2 at the cross wall |
| Rear band (cell bay, under the hatch) | 43.35..67.3 | 2.2..25.3 |

Face area needed, with 1.5 clearances:

| Part | Needs |
|---|---|
| USB board | 33.5 × 18.2 |
| Jack | pad Ø18 + 1.5 → 21 |
| TB3M | inside nut corners Ø16.4 + 3 → 19.4 |
| Toggle body | 15.7 × 9.9 |

The total is about 1,580 mm². The face has about 1,560 mm² in two disconnected bands, before any packing loss. **The face is too small. The box must grow.**

Packing options I tried, all rejected:
- **USB in the front band (y 3.7..34.2, z 3.7..18.9).** Jack and TB3M then have nowhere to go:
  - Above the USB they need Hf ≥ 36.5–41.4 (+12..+17).
  - In the rear band they cost L: the jack is 28.9 deep, giving L 120.8 (+21.4).
- **USB board vertical.** It needs 33.5 of height; the face has at most 31.6.
- **Jack + TB3M side by side in the rear band.** Needs D +15.3, and the jack's 28.9 depth costs L +21.

## 3. Chosen packing (all but the toggle)

| Part | Face position (y, z) | Inside envelope | Why there |
|---|---|---|---|
| TB3M | (11.9, 12.0), front-bottom, front band | nut zone r 8.2 at x L−2.2..L−5.5; body r 5.56 to L−16.75; wires to L−19.8 | Nut corners clear the front wall and floor by 1.5 |
| Jack | (34.41, 12.0), rear-bottom, front band | pad Ø18 × 3.0 (merges into the cross wall); body/lugs r 6.35 to L−28.9 | It is 28.9 deep, so it must sit behind the boards' y-range: PowerBoost rear edge 26.56 + 1.5 + 6.35 = 34.41 |
| USB #5993 | board y 46.15..76.63, z 3.7..18.94; mouth (61.39, 11.32) | board at x L−10.4..L−12.35, wires to L−15.35 | Shallowest part, so it goes in the cell bay, where depth costs L. It sits behind the holder's right lead zone |

Spacings:
- TB3M to jack centres 22.5. Needed: inside 9 + 8.2 + 1.5 = 18.7; outside zones 10 + 9 = 19.
- USB recess (y 54.6..68.1) is 14.2 from the jack socket zone.

Outside zones, all on the face, all above the table (feet add 3):

| Connector | Zones |
|---|---|
| Jack | socket Ø20 × 8 at z 2..22; plug Ø14 × 25 |
| TB3M | flange Ø11.81 × 1.27; plug Ø18 × 45 at z 3..21 |
| USB | recess 13.5 × 7.5 × 1; plug overmold 12.34 × 6.5 × 30 |

## 4. Axis budgets (baseline without the toggle)

### x, rear band (y 44.65..78.15)

| x | Item |
|---|---|
| 0..2.2 | wall |
| 2.2..8.2 | left lead zone 6.0 (4 bend + 1.5 + 0.5) |
| 8.2..85.9 | holder 77.7 |
| 85.9..91.95 | right lead zone 6.05 |
| 91.95..107.3 | USB board + wires 15.35 |

So **L = 107.3 (+7.9)**. No transverse wall is needed: the USB is not a heat source and sits in the cell bay. Its VBUS/GND wires cross the cross wall through a floor notch, like the cell leads.

### x, front band (y 2.2..42.25)

| x | Item |
|---|---|
| 0..2.2 | wall |
| 2.2..3.7 | gap 1.5 |
| 3.7..5.5 | PowerBoost hook |
| 5.5..41.9 | PowerBoost |
| 41.9..43.7 | hook |
| 43.7..45.2 | gap 1.5 |
| 45.2..46.26 | Sparkle USB-C stub (faces the PowerBoost, as in the concept) |
| 46.26..77.76 | Sparkle (terminal block at its right end) |
| 77.76..83.76 | terminal wire room 6 (pod wires run straight to the TB3M) |
| 83.76..85.26 | gap 1.5 |
| 87.5..107.3 | TB3M insides (y 3.7..20.1) |

Slack 2.24. The jack insides run from x 78.4 at y 28.06..40.76, behind the boards. The thermal order is reversed from the concept (PowerBoost left, Sparkle right), which puts the warm board at the end away from the I/O.

### x, UI panel

| x | Item |
|---|---|
| 3.7..29.1 | encoder over the PowerBoost (shaft x 16.4; knob Ø25 edge at 28.9; 12.5 from the left edge) |
| 35.1..70.66 | OLED (glass 6.8 from the knob) |
| 70.66..107.3 | free (over the Sparkle terminal / TB3M / jack) |

The dial is now on the left, nearer the player's hand. The concept had it on the right.

### y, front band

| y | Item |
|---|---|
| 0..2.2 | front wall |
| 2.2..3.7 | gap 1.5 |
| 3.7..26.56 | PowerBoost (hooks on its x edges only) |
| 26.56..28.06 | gap 1.5 |
| 28.06..40.76 | jack body (y_c 34.41) |
| 40.76..42.25 | gap 1.5 |
| 42.25..44.65 | cross wall |

**The front band grows by 1.3** (cross wall 40.95 → 42.25).

The encoder bottom edge was 39.45 (it set y_e 11.56), so there is now 1.3 more slack there.

### y, rear band

| y | Item |
|---|---|
| 44.65..46.15 | gap 1.5 |
| 46.15..76.63 | USB board 30.48 |
| 76.63..78.13 | gap 1.5 |
| 78.13..80.35 | rear wall |

The holder (20.9) sits at y 46.15..67.05, against the cross-wall side. The strip behind it (67.05..78.13) is empty along x 8..86.

**D = 80.35 (+10.85).** The USB board's 30.48 drives this; the holder needs only 23.9.

### z

| Stack | Needs | Has | Spare |
|---|---|---|---|
| Jack pad top | z 21.0 vs z_in(25.4) = 29.0 | ✓ | 8.0 |
| TB3M nut top | 20.2 + 1.5 vs z_in(3.7) = 23.2 | ✓ | 1.5 |
| USB board top | 18.94 + 1.5 vs rear-band ceiling 25.3 | ✓ | 4.9 |
| Holder | top 23.51 + 1.5 vs 25.3 | ✓ | 0.29 (unchanged) |
| Encoder over the PowerBoost | Hf limit 23.34 | Hf 24.5 | 1.16 (unchanged) |
| OLED over the Sparkle terminal block | | | 1.38 (unchanged) |

### Thermal

The concept's scheme holds:
- Front inlets go at x 8..38 under the PowerBoost.
- Exhaust goes through the step face above the hatch, over the PowerBoost at x 10..40. It is not over the cell: the exhaust exits outside, above the hatch.

### Cell lift path

The hatch opening is 77.7 + 2 × 1.5 wide over the holder. The USB board lies outside the lift prism (x ≥ 91.95, holder x ≤ 85.9).

### TB3M nut access

Wrench zone: x L−2.2..L−8, y 0..28, z 4..top, open from above with the UI panel off. It is clear in the budget: the Sparkle wire room ends at 83.76 = L − 23.5.

## 5. Baseline result (without the toggle)

**L 107.3 × D 80.35 × Hf 24.5 / deck 27.5.** That is +7.9 / +10.85 / 0 / 0. All are under 15.

Deviations from the concept (and why):
- I/O moved to one end face.
- PowerBoost and Sparkle swapped ends, and the dial is now on the left.
- The USB board sits in the cell bay, which is why the box is deeper.
- The TB3M nut goes inside (the drawing shows a front-mount part).

## 6. The blocker: power-toggle guard

The K1 lever tip stands **18.8 beyond the outer face**, so a guard reaching past it must stand 19.8 proud. The switch body needs 19.45 behind the face. Options, with growth relative to the concept (99.4 × 69.5 × 24.5):

| | Option | L envelope | D | Hf / deck | Notes |
|---|---|---|---|---|---|
| **A** | Toggle on the end face, upper rear of the front band (y 28.05..40.75 body, z 22.5..29.4); **two printed fins** from the bed at y ±11.2 around the lever, out to x L+19.8 | **127.1 (+27.7)** | +10.85 | Hf 25.7 (+1.2) | Exactly what was asked. The fins add 20 mm of length and are a snag/drop lever |
| **B** | Toggle on the end face in a **guard pocket** recessed 19.8 so the lever is flush; body behind it | about **+12** L, but the pocket cuts through the jack zone. To work, Hf +7.8 or a full rearrangement | +10.85 | Hf +7.8 | Messy; I don't recommend it |
| **C** | Toggle on the **right end of the sloped UI face** (x 80..87, y 10..23). This is the "end region of the slope" fallback named in todo.md | **about 108.5 (+9.1)** | +10.85 | 0 | Lever points up toward the player; a knee can't reach it, and K1 still locks. No guard needed beyond a 3 mm collar. EN/GND cross the panel seam on a 2-pin plug (same as the STEMMA cable). Breaks the "all I/O on the end face" decision |
| **D** | End face, no guard; rely on the K1 lock (it must be pulled out before it moves) | 107.3 + lever 18.8 | +10.85 | Hf 25.7 | Lever exposed in drops |

**Recommendation: C.** It is the only option that stays under +15 in every axis, it needs no guard, and it keeps the end face for cables only. If the switch must stay on the end face, A is the honest version, at +27.7 envelope length.

## 7. Side alternative (no switch impact)

Raise the rear deck to 37.9 so the USB board stands vertical in the rear band. That gives D +1.3 instead of +10.85, but the deck goes up +10.4 and the box becomes a flat-top "short-slope" console rather than a wedge with a low cell deck. It is not chosen; listed for completeness.

## 8. Build budget (2026-10-17, supersedes §3–§6 where they differ)

### Toggle: option C, right end of the sloped UI panel, lever up
There is no free spot on the end face, and no guard is wanted. The body hangs 17.25 below the panel's inner face, along the panel normal: base 1.40 + body 8.89 + lugs 3.96 + wire 3. In world terms that is 16.66 down and 4.46 toward the rear.

**Where it fits.**
- In x, it sits between the Sparkle terminal wire zone and the TB3M insides.
- In y, it sits at panel y 14 (v 14.49), which keeps it clear of the jack body. Its rear-bottom corner is at y 24.6, z 11.0; the jack body starts at y 28.06.
- The bottom is at z 7.7, clear of the floor.
- Throw plane: along the slope (toward and away from the player). The lug row (12.7) runs along v and the 6.86 side along x.

**Cost: one more slot in the front-band x budget,** 1.5 + 6.86 + 1.5.

**Hardware.** Panel hole Ø6.5, plus a Ø2.6 tang hole at 6.10 c-c for the keyed lock washer. Washer and nut sit on the UI face.
- The panel is 2.2, so 4.4 of bushing stands above it: lock washer 0.5 + nut 2.4 [u].
- Lever tip: 18.8 above the UI face along the normal. This is the highest point of the box.
- The lever stays within the box footprint, and a drop on its top lands on the lever like on the knob. Accepted per the user.

**Wiring.** Two wires (EN, GND) cross the panel seam on a 2-pin plug.

### Corrections found while gathering (measured in the Adafruit CAD)
- **Sparkle underside part.** It reaches 2.55 below the PCB, at frame x 8.2..20.2. The concept's 1.45 was wrong.
  - Standoff becomes 4.05: 1.5 clear of the floor.
  - Terminal block top becomes 2.2 + 4.05 + 9.85 = **16.10**, against the OLED's low edge. The fit and clearance checks verify it.
- **Sparkle PCB.** Frame 0..30.47, with a 1.05 USB-C stub and the terminal block to frame 30.6. The concept used 31.5 + 1.06.
- **Sparkle terminal wire zone.** x 6 beyond the block, at y 8.4..22.4, z from the PCB top to SP_Z + 7. The screw-terminal wire entries are low on the block.
- **PowerBoost PCB.** Frame −0.28..36.10.

### USB-C board retention (tool-free; it is a wear part)
There is no screwdriver access between the holder (glued) and the board: the gap is only about 11. So:
- 4 teardrop posts Ø5.0 from the wall to the PCB top, each with a Ø2.2 locating pin 1.3 into the hole.
- 2 printed **side snap plates** standing from the floor beside the board's y edges, with lips over the PCB back face. Flex them outward to pull the board out.
- Each plate needs 1.4 thick + 0.2 gap + 1.0 flex room on each side.

### Final x budget, front band (L = 112.5)

| x | Item |
|---|---|
| 0..2.2 | wall |
| 2.2..3.7 | gap 1.5 |
| 3.7..5.5 | hook 1.8 |
| 5.5..41.88 | PowerBoost 36.38 |
| 41.88..43.68 | hook 1.8 |
| 43.68..45.18 | gap 1.5 |
| 45.18..76.83 | Sparkle (stub + PCB + terminal) |
| 76.83..82.83 | wire zone 6 |
| 82.83..84.33 | gap 1.5 |
| 84.33..91.19 | toggle body 6.86 |
| 91.19..92.69 | gap 1.5 |
| 92.69..112.5 | TB3M insides 19.8 |

**L = 112.5 (+5.2 over the 107.3 budget, +13.1 over the concept).**

The rear band holds holder 85.9 + lead zone 6 = 91.9, below L − 16.85 = 95.65 (slack 3.75). The jack insides start at L − 28.9 = 83.6, at y ≥ 28.06, behind every board and the wire zone (y ≤ 26.56).

### Final y budget, rear band (D = 82.55)

| y | Item |
|---|---|
| to 44.65 | cross wall rear face |
| 44.65..45.65 | flex room 1.0 |
| 45.65..47.05 | plate 1.4 |
| 47.05..47.25 | gap 0.2 |
| 47.25..77.73 | USB board 30.48 |
| 77.73..77.93 | gap 0.2 |
| 77.93..79.33 | plate 1.4 |
| 79.33..80.35 | flex room 1.02 |
| 80.35..82.55 | rear wall |

**D = 82.55 (+2.2 over the 80.35 budget, +13.05 over the concept).**

### Panel fastening
- **Rear: 2 hook tabs.** One at x 30.6..33.6 (between the encoder and the OLED), one at x 100..106.
  - Each tab plate hangs 0.2 in front of the cross wall; its lip goes 1.0 into a 1.2-deep window in the cross wall's front face at z 29.0..30.8.
  - **Install:** lower the panel 2.0 forward of home, then slide it back 2.0.
  - **Lift path:** slide forward 2.0, then lift straight up.
- **Front: 2 × M3 pan-head screws along the panel normal,** into M3 × 4 heat-set inserts (hole Ø4.0 × 4.0).
  - Each insert sits in a Ø6.0 × 5.0 boss on a 45° corbel. The left boss goes to the left wall at x 6, the right boss to the front wall at x 77.5. Both are at y 3.8.
  - The bosses clear the PowerBoost (corbel underside ≥ 1.5 above it) and the Sparkle front edge.
  - The screw heads sit on the UI face.

### Hatch
- **Plate:** y 45.25..82.55 (0.6 gap to the step face, so it can rotate), top z 27.5.
- **Tongues:** 2 tongues (x 35.2..44.8 and 75.2..84.8, 1.6 long, flush with the top at z 25.9..27.5) in cross-wall pockets at y 43.15..44.66, z 25.3..27.9.
- **Alignment:** 2 side lips.
- **Latch:** sprung latch arm, 6 wide × 1.2 thick × 14 long, in a 1.6 recess of the rear wall's outer face, x 49.5..58.5.
  - Lip 1.2 into a 7 × 2.1 window; bending strain about 1.1 %.
  - The wall keeps 2.2 by a 45°-chinned inner block.
- **Lift path:** release the latch, rotate rear-up 20° about the tongue axis (y 45.25, z 26.7), slide rearward 2.0, then lift.

### Venting
- **Inlets:** 6 slots 2 × 6 in the front wall at x 16..38, z 4..10, under the PowerBoost.
- **Exhaust (high):**
  - 5 slots 2 × 4 through the cross wall at x 10..28, z 28.3..32.3. They leave through the step face above the hatch, not over the cell.
  - 4 slots 2 × 4 high in the left wall at y 22..36, z 19..23.

### Outside zones (checked)
- **Jack:** socket Ø20 × 8 (tool); plug Ø14 × 25 (in use).
- **TB3M:** plug Ø18 × 45 (in use).
- **USB:** plug 12.34 × 6.5 × 30 (in use).
- **Toggle:**
  - nut socket Ø13 × 10 (tool);
  - lever sweep ±25° plus a finger pinch Ø18 at the tip (in use).
- **Inside:** TB3M nut wrench zone, x L−8.2..L−2.2, y 2.4..21.4, z 2.8..45, with the panel off.
- **Rules:**
  - In-use zones must not overlap each other or any printed part.
  - Tool zones must not overlap printed parts or other connectors' outside hardware.
  - All zones stay above the table (z ≥ −3 with the feet).

### Corrections from the first build (2026-10-17; budget fixed, then rebuilt)
- **TB3M washer/nut vs the wall's inner corner fillet.**
  - The inner vertical corners are R2.9, so at the right wall's inner face the fillet reaches y 4.56.
  - The washer (r 8.0) and nut corners (r 8.2) need y_c − 8.2 ≥ 4.56 + 1.5, so **TB3M y_c = 14.3** (was 11.9).
  - Jack centre spacing becomes 20.1 (≥ 19.5 ✓).
  - The wrench zone becomes y 5.3..23.3. The jack pad starts at 25.4 ✓.
- **TB3M D-hole roof.** The flat is 4.9, but the overhanging arcs run to the 45° tangent points, so the roof spans **7.98**. The bridge limit becomes 8.0 (still ≤ 12).
- **Panel hook-tab tops** must reach the plate's underside at the tab's rear face, z_in(XW0 − 0.2): the plate slopes.
- **Screw boss and corbel:** built as one convex hull (cylinder points + wall line). A separate cylinder end cap left zero-volume slivers.
