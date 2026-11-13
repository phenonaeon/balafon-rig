# True-wedge control box: hand budget (2026-10-18)

Build budget for `enclosure/cad/truewedge.py`. Spec: `tasks/design_list.md` (every item decided). Paper layout: `tasks/concept_truewedge.md`, with its **porch dropped** (the tray end wall is the flush right end of the wedge) and its toggle **replaced by the E-Switch PVB3F230SS3R1**. All lengths in mm. **[u]** = not on any drawing; measure on arrival.

Axes as in the concept: x left → right (x = L is the flush I/O end), y front (player, y = 0) → rear, z up from the underside of the steel plate. Table = z −2.5 (rubber feet).

## 0. Decisions this budget had to take (none changes a design-list item)

| # | Decision | Why |
|---|---|---|
| B1 | **Plate 3/16" × 3" (76.2 wide), not 2½"** | With the porch gone, the PVB3 (Ø22 nut [u], 40 deep with wires) has to share the end face with the jack, TB3M and USB-C. On a 63.5-deep box the end face cannot hold all four with harness clearances (worked in §3: the PVB3 and TB3M nuts need 20.2 between centres, plus the jack under one of them, and the face above the jack is only ≈ 24 tall). 3" bar is the size the concept already confirmed live (Everbilt 3/16 × 3, Home Depot); 2½" was never confirmed. Size is not a user decision ("size is not sacred"). |
| B2 | **Magnets back-left (corner boss), back-middle (pillar), front-right (corner boss); lift corner = front-left** | Without the porch, two of the concept's three magnets had nowhere to land. Magnet bosses stand on the steel at a hood wall and must print with the hood UI face on the bed (print-up (0, 0.342, −0.940)): a **front**-wall boss prints with a ≥ 25° gusset, a **left**-wall boss with ≥ 41.2°, a **back**-wall boss only as a pillar up to the top plate. A boss must also never sit under a cell lead: the hood lifts straight up, so a front-left boss under the holder's left lead zone would drag the leads (found in this budget; the concept had exactly that, "lead zone 4 over the magnet boss"). So: BL corner boss (left-wall gusset 50°), BM pillar on the back wall at x 57, FR corner boss (front-wall gusset 35°) 2.25 clear of the right lead zone. The free corner (front-left, nearest the player) is the lift point, with a finger notch. |
| B3 | **USB-C screws enter from the outside face** (SUPERSEDED 2026-11-12: not assemblable. The shell projects into the sleeve, so the board can't drop between spacers and back bosses. Built instead: back posts trimmed, M2 × 12 from inside, nuts in the outside counterbores) | The #5993 board is behind the end wall. A driver from inside would have to run 60+ mm along −x through the Sparkle/PowerBoost row (blocked). Screws from outside pass the wall and a printed **spacer** (wall → board, compression), go through the board and thread into a printed **back boss** behind the board. Plug insertion then pushes the board onto the back bosses (rigid printed back stop, the literal A2 fix). 4 × ISO 7049 ST2.2 × 16 pan heads sit in Ø4.6 counterbores on the end face. |
| B4 | **OLED on M1.6 thread-forming screws** (the other boards on ST2.2) | The OLED's holes are 2.59 from the glass edge. A boss for ST2.2 (≥ 1.85·d1 = Ø4.07) would be 0.55 from the glass (A7 demands ≥ 1.0). For d1 = 1.6, 1.875·d1 = Ø3.0 → 1.09 from the glass. Wall 0.85 is declared (`allow_thin`, boss proportion per the screw maker). |
| B5 | **Sparkle: 1 screw + 2 fixed ledges** | Its hole at (2.54, 2.54) has an underside part 2.04 from the hole centre (no boss fits), and both terminal-end holes are 0.2 from the terminal block (no head fits). So: ST2.2 through hole (2.54, 17.15) into a Ø5.2 boss, and the two terminal-end **corners** (1.0 from the block) slide under two **fixed** printed lips (0.8 over the PCB, 0.25 play; nothing flexes): the board goes down 1.6 short of its place, slides +1.6 under the lips, then the screw goes in. So the Sparkle sits 2.6 from the PowerBoost. |
| B6 | **PVB3 nut tool = long socket along the axis, hood off** | The nut is not dimensioned on the PVB3 datasheet [u]. The zone is a Ø30 × 100 socket+extension on the switch axis, sized for a ≤ 22 A/F nut on a 3/8"-drive long socket (Facom J.22LA, 60 long; OD **[u]**, Ø30 assumed). Re-check when the switch arrives. |

## 1. Part and connector data (verified sources; nothing new invented)

From `wedge.py` docstring, `wedge_budget.md` §1, `acid_dimensions.md` "Verified correct", the surveys, and two new reads:

| Part | Used here | Source |
|---|---|---|
| **E-Switch PVB3F230SS3R1** | Cutout **Ø16.00 (+0.20) with two flats 14.60 (+0.10)** (double-D, keyed); M16×1.0; bezel Ø18.0 × 1.50 proud, flat actuator flush; **33.0 ± 1.0** bezel underside → terminal tips; 26.0 ± 1.0 bezel → body base; terminals 7.0; panel 1–7; travel 3.0; SPDT. Wiring: C → PowerBoost EN, **NC → GND** (pressed in = NC open = ON). Nut **not dimensioned [u]**: modelled as hex ≤ 19 A/F → Ø22 × 4. | E-Switch PVB3 datasheet (7/1/2026) pp. 2–4, 8 (read 2026-10-18 from configured-product-images.s3.amazonaws.com/Datasheets/PVB3.pdf) |
| TB3M | D-hole Ø11.28 / flat 10.72; 7/16-32 (Ø11.11), housing flat 4.98 from the axis; flange Ø11.81 × 1.27 **outside**; body 12.45 behind the flange; cups 4.3; washer Ø16 × 0.5 + nut 14.2 A/F × 2.3 **inside**; panel ≤ 6.35 | Switchcraft TB_M rev S |
| TA3FLX | Ø10.5 × 35.9 → zone Ø18 × 45 | Switchcraft TA_FX rev H |
| 35RM3LS | hole Ø9.91 (thread 3/8-32 = Ø9.53); flange Ø12.7 × 1.8 inside; 11.2 flange → body end; lugs 12.7; 11.8 in front of the flange; nut ~12.7 A/F [u] + washer outside | Switchcraft 35RM3 rev A |
| #5993 USB-C | PCB 30.48 × 15.24 × 1.57; shell 8.94 × 3.17, 6.87 long (z 4.00..10.87 above PCB bottom); body/base 12.0 × 5.0 below it (to z 3.0); mouth 9.30 above PCB top; holes Ø2.5 at (2.54 \| 27.94, 2.54 \| 12.70); two 0603s 3.15 / 4.09 from the nearest holes | `usbc5993.stl` (sliced 2026-10-18) |
| Mini Sparkle Motion | PCB 30.48 × 19.75 × 1.99; stub 1.05; underside parts to 2.55; terminal block frame x 23.0..30.6, y 2.9..16.9, top 9.85 above PCB bottom; STEMMA QT socket frame x 10.78..16.78 on the y = 0 edge (faces −y); D13 JST (unused) beside it | `sparkle.stl`, `wedge.py` |
| PowerBoost 1000C | frame −0.28..36.10 × 22.86, 6.37 tall, nothing underneath; holes Ø2.5 (2.54, 2.54 / 20.32), Ø2.3 (33.91, 5.18 / 18.32) | `powerboost.stl`, acid minor 6 |
| #5880 encoder | PCB 25.4²; shaft side: body ⌀ r 8.28 to 6.5, bushing Ø6.80 to 13.6, shaft Ø6.0 to 21.4; QT sockets on the two frame-x edges (2.96 tall, back side) | `encoder.3mf` (sliced 2026-10-18) |
| #938 OLED | PCB 35.56 × 33.02 × 1.57; glass 34.4 × 23 × 2.0 at frame y 5.13..28.13; holes 2.54 inset (2.59 from the glass); QT sockets on both frame-x edges (back side, 2.96) | `oled938.stl` |
| BH-18650-W + 35E | 77.7 × 20.9 × 21.31 (±0.5); cell Ø18.6 × 69.5, top 1.0 below the holder rim; leads leave both ends near the top | MPD rev G; acid |
| Magnet | Ø10 × 5 N42, ≈ 25.5 N rated, ≈ 8.5 N at 1.2 gap | concept §6 |

### Screws and bosses (design list: thread-forming screws into plain printed bosses)
- **ST2.2** (ISO 7049, pan head, PH0): **dk 4.0 max, k 1.6 max** (DIN EN ISO 7049:2011 via fasten.it / globalfastener). Plastic-specific equivalent: EJOT PT K22 ("PT-alternative" M2.2).
- **Pilot hole**: PET row of the EJOT-PT-alternative hole chart gives **1.65 for M2.2 (0.75·d1)**; Screwerk STP table, PET: hole 0.81·d1, boss **1.85·d1**, engagement **1.70·d1**; EJOT EVO PT: hole 0.85·d1, depth ≥ 2·d1; EJOT DELTA PT: 0.8·d1 (up to 0.88·d1 for stiff materials). FDM holes print small, and side (horizontal) holes should be one step larger (Bambu BT screw guidance). **Chosen:** vertical holes Ø1.80 (0.82·d1), horizontal holes Ø1.90 (0.86·d1); boss **Ø5.2** (2.36·d1, wall 1.7 ≥ the 1.6 harness wall); engagement ≥ 3.74 (1.7·d1).
- Lengths: ST2.2 × 6.5 on 1.57 boards → 4.93 engaged (2.2·d1); on the 1.99 Sparkle → 4.51; USB ST2.2 × 16 from the 1.7 counterbore → 5.43 into the back boss.
- **M1.6 PT-type** (OLED): hole 1.30 (0.81·d1), boss **Ø3.0** (1.875·d1), × 5 → 3.43 engaged (2.1·d1): 3.0 of boss + 0.43 into the 2.4 hood plate (skin 1.97 left above the tip).
- Sources: https://us.screwerk.com/en/products/stp.html ; https://cdn.shopify.com/s/files/1/0056/7856/3437/files/MetPTholesize.pdf ; https://www.ejot.de/medias/sys_master/Industry_Flyer/Industry_Flyer/hd3/hbc/9334340976670/EJOT-EVO-PT-Flyer-08.23-en.pdf ; https://www.ejot.de/medias/sys_master/Industry_Flyer/Industry_Flyer/h11/hc7/9331662782494/EJOT-DELTA-PT-Flyer-08.23-en.pdf ; https://www.fasten.it/en/norms/norm/iso_7049 ; https://forum.bambulab.com/t/how-to-design-screw-holes-for-3d-printing/217352

### Real tools and plugs (every zone comes from one of these)
| Zone | Spec | Source |
|---|---|---|
| PH0 driver | Wiha PicoFinish PH 0 × 40: blade Ø3 × 40, OAL 134 → handle 94, modelled Ø15 (largest listed PicoFinish handle is 9; 15 is conservative) | Wiha 261 series listings (klium.nl, ehorst.de, oritech) |
| Terminal-block driver | Wiha PicoFinish slotted 2.0 × 40, OAL 140, same handle | tequipment.net Wiha 26029 |
| TB3M nut | Facom R.9/16 (1/4" drive): Ø18.7 × 22, on a 1/4" extension (modelled at Ø18.7 for its full 117 length) | RS 2360901 |
| Jack nut (outside) | 1/2" socket, modelled with the R.9/16's Ø18.7 as an upper bound, × 100 with extension | RS 2360901 |
| PVB3 nut | 3/8" long socket Facom J.22LA, 60 long (RS 2359706); OD [u], Ø30 assumed; × 100 with extension | RS 2359706 |
| Fingertip on the PVB3 | Ø20 × 25 (MIL-STD-1472H single-finger pushbutton practice: min 13 between buttons; Ø20 covers a 95th-percentile fingertip) | MIL-STD-1472H |
| Knob grip | Ø45 × 16 around a Ø25 knob (two fingertip pads of ~10 each) | MIL-STD-1472H knob spacing practice |
| STEMMA QT plug | JST-SH plug + 28 AWG bend: 8 wide × 4.5 tall × 12 long | concept §4.5 / acid A6 |
| USB-C plug | overmold 12.34 × 6.5 × 30 | survey_usbc |
| Earbud plug | Ø14 × 25 (box 14 × 14) from the nose | survey_jack |
| TA3FLX | Ø18 × 45 (box 18 × 18) from the flange | TA_FX rev H |
| Tie-off strap | hook-and-loop tie 12.7 wide × 2 thick (VELCRO ONE-WRAP ½") | product size |

## 2. Shell

| | Value |
|---|---|
| Slope | 20° (concept §2): outer top z = 31.5 + 0.36397·y |
| **Length L** | **108.5** (set by the hood UI row and the TB3M depth, §4.1) |
| **Depth D** | **76.2** (3" plate, B1) |
| Front / back height | 31.5 / **59.24** (+2.5 feet) |
| Plate | 108.5 × 76.2 × 4.76 A36, z 0..4.76, **309 g** |
| Hood | top 2.4 (normal; 2.554 vertical) → inner face **z_in(y) = 28.946 + 0.36397·y**; walls 2.4 (front, back, left); open at x = L (U-frame); stands on the plate |
| Tray | floor z 4.80..6.80 (0.04 epoxy), x 2.75..L, y 2.75..73.45 (0.35 inside the hood walls); **end wall 3.0, x L−3..L, top = z_in(y) − 0.35**, flush with the hood's top and walls at x = L |
| Print | tray floor on the bed; hood UI face on the bed (print matrix Rot(x, 160°)) |

Location: the three magnet bosses sit in 0.35 notches in the tray floor (x/y), the end wall sits in the hood U-frame (0.35 to the front/back walls and the top), and the hood stands on the plate (z). No rim, no latch, no hinge.

## 3. End face (seen from +x; y right, z up)

Inside clearance 1.0 to the hood (along the normal: centre z ≤ z_in(y) − (r + 1)/cos 20°).

| Item | Centre (y, z) | Inside envelope | Depth behind x = L | Outside |
|---|---|---|---|---|
| Earbud jack 35RM3LS | (34.50, 15.00) | lugs/flange r 6.35 | 28.9 (lugs + 2 wire) | nut ~Ø14.7 + nose to L + 8.8; plug Ø14 × 25 |
| TB3M | (37.00, 32.40) | nut corners r 8.2 (washer r 8), body r 5.56 | 19.8 | flange Ø11.81 × 1.27; TA3FLX zone Ø18 × 45 |
| PVB3 | (61.80, 38.50) | nut r 11 [u] (x L−7..L−3), body r 8 | 40 (34 + 6 wire) | bezel Ø18 × 1.5; finger Ø20 × 25 |
| USB #5993 board | y 42.00..72.48, z 7.80..23.04; mouth (57.24, 15.42) | board + spacers + back bosses | 18.17 (back bosses) | recess 13.5 × 7.5 × 1.3 (50° chamfer); plug 12.34 × 6.5 × 30 |
| Tie-off | slots y 17..20 and 23.5..26.5, z 11..23 (bar between) | strap path x L−6..L−3 | 6 | strap |

Checks (centre distances; needed values include 1.0 clearance):
- TB3M–jack 17.58 ≥ 15.55; TB3M–PVB3 25.54 ≥ 20.2; TB3M nut–USB board corner (42.0, 23.04) 10.61 ≥ 9.2; TB3M–upper spacer (44.54, 20.5, r 3.05) 14.09 ≥ 12.25.
- TB3M z 32.40 ≤ z_in(37) − 9.2/cos 20° = 32.62. PVB3 z 38.50 ≤ z_in(61.8) − 12/cos 20° = 38.67; PVB3 y 61.8 = 73.8 − 1 − 11.
- PVB3 nut bottom 27.50 vs USB top 23.04 (4.46). PVB3 socket zone (r 15) bottom 23.50 vs the USB board top 23.04; the upper spacer at y 69.94 (top 23.55) is under the zone where its bottom is 38.5 − √(15² − 8.14²) = 25.9.
- USB board y 42.0 vs jack lugs y ≤ 40.85 (1.15); its spacer at (44.54, 10.34) vs the jack (dist 10.97 ≥ 6.35 + 2.15 + 1).
- Outside, in-use zones: USB plug y 51.07..63.41 z 12.17..18.67; PVB3 finger y 51.8..71.8 z 28.5..48.5; TA3FLX y 28..46 z 23.4..41.4; earbud z 8..22 → pairwise clear (smallest: earbud–TA3FLX 1.4 in z).
- All outside zones above the table (lowest: USB driver handle z 2.84 > −2.5).

## 4. Axis budgets

### 4.1 x
**Hood UI row (sets L):** wall 2.4 | 1.0 | encoder 3.40..28.80 (bosses to 28.86) | OLED left plug zone 28.90..40.90 | OLED 40.90..76.46 | right plug zone (Sparkle tether) 76.46..88.46 | 0.24 | TB3M wire zone from L − 19.8 = 88.70 (zone and TB3M overlap in y and z, so they separate in x). → **L = 108.5**.

**Front row:**
| x | Item |
|---|---|
| 0..2.4 | hood left wall (lift corner: 12 × 3 finger notch in its bottom edge at y 4..16) |
| 3.40..7.40 | left lead zone (4, z 20..28.11), 1.0 from the wall |
| 7.40..85.10 | holder 77.7 (end stops 1.0 away at y 17..24); cell x 11.50..81.00 |
| 85.10..89.10 | right lead zone |
| 89.10..91.35 | 2.25 |
| 91.35..105.15 | FR magnet boss Ø13.8 (pocket Ø10.4, walls 1.7) |
| 105.15..105.50 | 0.35 |
| 105.50..108.50 | end wall |

**Back row:**
| x | Item |
|---|---|
| 3.40..39.78 | PowerBoost (frame −0.28..36.10), bosses Ø5.2 (nearest wall gap 1.22) |
| 39.78..42.38 | 2.6 (1.0 + the 1.6 slide-out of the Sparkle) |
| 42.38..74.03 | Sparkle stub 1.05 + PCB 30.48 + block to 30.6; corner-lip posts 74.21..76.01 |
| 74.03..80.03 | terminal wire zone 6 (y 42.15..56.15, clear of the jack in y) |
| 62..77 | small-parts bay (y 29.5..38.25) |
| 79.60..108.5 | jack (L − 28.9) |
| 90.33..108.5 | USB stack (back bosses from L − 18.17) |
| 68.50..108.5 | PVB3 (40), above the boards (z ≥ 27.5) |
| 2.4..16.2 / 50.1..63.9 | BL corner boss / BM pillar (y 60.0..73.8) |

### 4.2 y
| y | Front row | Back row |
|---|---|---|
| 0..2.4 | hood front wall | |
| 2.75..4.55 | holder front rail (1.8, x 12..80) | |
| 5.55..26.45 | holder (1.0 to rails) | |
| 27.45..29.25 | baffle (x 2.75..42, to z 22) / rear rail (x 42..78.6, 3 tall) | |
| 30.25..53.11 | | PowerBoost |
| 27.82..39.82 | | Sparkle QT plug zone (x 53.21..61.21) |
| 39.25..59.00 | | Sparkle (1.0 to the BM pillar at 60.0) |
| 60.0..73.8 | | BL boss, BM pillar |
| 73.8..76.2 | hood back wall | |

### 4.3 z
| Stack | Needs | Has |
|---|---|---|
| Holder top 28.11 + 1.0 vs hood at its front edge (y 5.55) | 29.11 | 30.97 |
| Cell-retention ribs (hood, x 24..26 and 79..81, y 11..21) | bottom 29.21 | cell top 27.11 (rise 2.1 ≪ 9.3 needed to escape); holder 1.1 below |
| Encoder (v 26..51.4) lowest point | over the baffle (z ≤ 22) and behind the holder (y ≥ 27.45) | (y 28.89, z 25.59); PCB edge (27.88, 28.38) |
| OLED (v 20..53.02) lowest back edge | ≥ 29.11 over the holder | z 31.49 |
| PowerBoost on 5.0 bosses | top 18.17 | encoder 7.4 above |
| Sparkle on 4.0 bosses (underside 2.55) | terminal-block top 20.65 | PVB3 body bottom 30.5 |
| USB board bottom | ≥ floor + 1.0 | z 7.80 |
| Magnet | boss z 4.76..12.8; pocket Ø10.4 × 6.2; magnet z 5.96..10.96 (1.2 gap to the steel); roof 1.84 | |

### 4.4 Hood UI (panel frame: v up the slope on the inner face from y = 0, w along the outward normal)
| Item | x | v | w |
|---|---|---|---|
| Encoder #5880, turned 90° so its QT sockets face ±v | 3.40..28.80 | 26.0..51.4 | PCB shaft face −8.5; body top −2.0; parts to −13.03 |
| Encoder bosses Ø5.2 ×4 | 5.94 / 26.26 | 28.54 / 48.86 | 0..−8.5 |
| Shaft / knob Ø25 [u] | 16.10 | 38.70 | knob w 3.4..19.4 (1.0 above the face) |
| Encoder QT (up-slope, used) zone | 12.1..20.1 | 51.4..63.4 | −13.8..−9.3 (ends y 64.3, z 37.7) |
| OLED #938 (landscape) | 40.90..76.46 | 20.0..53.02 | glass front −1.0 (1.0 to the hood), PCB −3.0..−4.57, sockets to −7.53 |
| OLED bosses Ø3.0 ×4 | 43.44 / 73.92 | 22.54 / 50.48 | 0..−3.0 (1.09 from the glass) |
| Window | 42.98..74.38 | 26.39..46.39 | 1.5 inside the glass |
| OLED QT left (to encoder) zone | 28.90..40.90 | 32.51..40.51 | −8.3..−3.8 |
| OLED QT right (200 mm tether to the Sparkle) zone | 76.46..88.46 | same | same (ends y ≤ 40.9: the PVB3 body starts at y 53.8) |

## 5. Mounting summary
| Board | Fixing |
|---|---|
| PowerBoost | 4 × ST2.2 × 6.5 into Ø5.2 bosses 5.0 tall (holes Ø1.8 × 5.5) |
| Sparkle | 1 × ST2.2 × 6.5 at (2.54, 17.15) into a Ø5.2 boss 4.0 tall; terminal-end corners under two fixed lips (seat + 0.25 play, lip 0.8 over the PCB, 1.6 thick, 1.0 from the block) |
| #5993 USB-C | 4 × ST2.2 × 16 from outside: Ø4.6 × 1.7 counterbore, Ø2.7 (+0.2 roof) through the wall and spacers (Ø6.1; Ø4.3 at the 0603 corner), thread into Ø5.2 back bosses (holes Ø1.9 × 6), all on 1.8 webs to the floor; shell in a 9.44 × 3.87 flat-topped slot through a sleeve block (grip 6.87, ends 1.0 before the base) |
| Encoder | 4 × ST2.2 × 6.5 into Ø5.2 hood bosses 8.5 tall; knob presses go into the screws (A13) |
| OLED | 4 × M1.6 × 5 into Ø3.0 hood bosses |
| Jack / TB3M / PVB3 | metal nuts (jack outside; TB3M and PVB3 inside); holes +0.25/side, horizontal holes with +0.2 roof and a truncated teardrop or flat bridge |
| Holder | epoxy between rails and end stops (1.0 each side for MPD ±0.5) |
| Magnets | epoxy at the top of Ø10.4 pockets (1.2 recess) |

Closure: 3 × ≈ 8.5 N ≈ 25 N against a ≈ 1 N hood and a ≈ 5.5 N box. Lifting the free front-left corner peels the hood about the BM–FR line; BL (the nearest magnet) lets go first.

## 6. Acid A1–A16
| # | Status |
|---|---|
| A1 hatch | No hatch. Cell held by two hood ribs 2.1 above it (retention check, +z travel 2.5). |
| A2 USB back stop | Insertion pushes the board onto printed back bosses on webs (compression); the shell is gripped 6.87 in the sleeve. |
| A3 PowerBoost hooks | No hooks anywhere; 4 thread-forming screws. |
| A4 TB3M wrench | Facom R.9/16 socket on an extension along the axis, hood off, all tray parts in place (zone checked). |
| A5 mass / tie-off | 309 g plate; ≈ 0.56 kg total; tie-off bar in the end wall (strap through two slots). |
| A6 plug zones | Every used board connector has a zone (Sparkle QT, OLED QT ×2, encoder QT, USB receptacle). Unused: Sparkle USB-C and D13 JST, PowerBoost micro-USB and JST, encoder's down-slope QT (listed in the report). |
| A7 OLED post | Bosses Ø3.0, 1.09 from the glass; glass 1.0 behind the hood. |
| A8 hole allowances | Harness hole check: ≥ 0.25/side and +0.2 roof on every horizontal hole. |
| A9 keying | PVB3 double-D cutout (flats horizontal) keys the switch; no star washer. |
| A10 TB3M orientation | D-flat at the bottom → latch button up. |
| A11 tolerances | Holder 1.0/side; lips 0.25 play; no snaps. |
| A12 bosses | Thread-forming bosses per the screw makers (above). |
| A13 encoder | 4 screws into 8.5 bosses. |
| A14 thermal | Inlets low in the left wall beside the cell (y 17.5..26.5, z 8..16), cell first, PowerBoost behind the 22-tall baffle, exhaust high in the back wall (x 22..44, z 38..48). |
| A15 toggle impact | Gone: the PVB3 stands 1.5 proud, flat actuator flush. |
| A16 pod-lead exit | TB3M on the end face at (37, 32.4); the lead ties to the end-wall bar and can leave in any direction. |

## 7. Not modelled (stated, not hidden)
Wire runs between parts (only their end zones are bodies), the STEMMA QT cables, the inline JST-PH cell disconnect, 0402-level detail on the PowerBoost pads. Their keep-outs are the lead/terminal/back zones in §3–4.
