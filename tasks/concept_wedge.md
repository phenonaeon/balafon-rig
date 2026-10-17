# Concept: wedge console (2026-10-16, paper only)

The UI panel slopes 15° toward the seated player and carries the dial and the 1.3" OLED. Behind it a low, flat rear deck holds the 18650. The deck's lid is a **tool-free cell hatch**, separate from the UI panel. I/O sits on the two end faces: pod lead + earbud on the balafon side, USB-C + power switch on the far side.

All numbers are mm. Axes: **x** runs left to right as the player sees the box (left end = balafon side), **y** runs from front (player side, y = 0) to rear, **z** runs up from the box bottom (feet are extra). The source of every part size is `tasks/box_requirements.md` and draft-6 constants in `enclosure/cad/box_sketch.py`. † means measure on arrival.

## 1. Outside dimensions and slope

| | value |
|---|---|
| Footprint | **L 99.4 × D 69.5** (vertical edges R4) |
| Front edge height | **24.5** |
| UI panel top | 24.5 + 0.2679·y, i.e. **36.1** at its rear edge (y 43.35) |
| Rear deck (cell hatch) top | **27.5**, flat, y 43.35..69.5 |
| Step between panel and deck | 8.6 tall at y 43.35 (holds the exhaust vents) |
| Knob top (Ø25 × 14 knob on the 10.7 shaft) | ≈ z 44, the highest point |
| Feet | 4 × rubber Ø10 × 3, inset 7 |
| Envelope volume | ≈ 202 cm³ (draft 6, 118 × 55 × 46: ≈ 298 cm³, so 32 % less). Footprint +6 %, height −10..−21 |

### Why 15°
Assumed player geometry (balafon players usually sit on a low stool): seated eye height 0.95–1.10 m above the floor, box 0.40–0.60 m to the side within arm's reach. Line-of-sight elevation from the box:

| Box on | Elevation of the eye seen from the box | Ideal panel tilt (= 90 − elev.) | Off-axis angle at 15° (cos = foreshortening) | Off-axis angle, flat box |
|---|---|---|---|---|
| floor, near (0.4 m, 1.10 m) | 70° | 20° | 5° (0.996) | 20° (0.94) |
| floor, typical (0.5 m, 1.00 m) | 63° | 27° | 12° (0.98) | 27° (0.89) |
| floor, far (0.6 m, 0.95 m) | 58° | 32° | 17° (0.96) | 32° (0.85) |
| 0.45 m stool (0.5 m, 0.55 m) | 48° | 42° | 27° (0.89) | 42° (0.74) |

- The OLED is emissive, with >160° viewing angle per module vendors ([LCDWiki MC130GX](https://lcdwiki.com/1.3inch_IIC_OLED_Module_SKU:MC130GX), [BuyDisplay SH1106](https://www.buydisplay.com/1-3-inch-white-oled-display-screen-128x64-spi-i2c-sh1106)). Legibility is limited by foreshortening and glare, not by contrast.
- 15° keeps the screen within 17° of the sight line in every floor case.
- 15° is also the **lowest angle at which the OLED can hang over the holder's front zone while the encoder clears the PowerBoost** (§4 z-budget). At 12° the OLED misses by 0.65. At 20° the rear grows 5 mm and the front saves only 0.8.
- The dial shaft tilts 15° toward the player, so fingers come down onto it from the player's side.
- Prior art agrees: Hammond's 1456 consoles use a 15° panel ([Carlton-Bates](https://www.carltonbates.com/Enclosures-Racks-and-Cabinets/Electrical-Enclosures-and-Junction-Boxes/Consoles/HAMMOND-MANUFACTURING/Instrument-Sloping-Console-2-0-in-H-x-6-5-in-W-x-5-5-in-D-Aluminum-Beige-Top-and-Blue-Case/1456FE2WHBU/p/62398001409-1)). MONOSHAPE sells Digitakt stands at 15° and 30° ([15°](https://wrdtunes.com/fr/products/monoshape-digitakt-stand-15-light-oak), [30°](https://wrdtunes.com/products/monoshape-digitakt-stand-30-light-beech)).

**Dial reach:** the shaft sits 23 mm in from the front edge, so the hand lands on the near half of the box and does not cover the screen. The knob edge is 6.8 from the OLED glass.

## 2. Prior art borrowed (live search 2026-10-16)
- **Hammond 1599 "short slope" consoles**: sloped front over a flat, lower rear section (e.g. 1599E: 170 × 86, rear 34 / front ~18–19), with dedicated battery-door variants (1599K…BAT) ([Rapid 1599ESTSGY](https://rapidonline.com/31-1447), [Rapid 1599ETSBK](https://www.rapidonline.com/31-1448)). **Borrowed:** the slope + flat rear deck, and a battery door separate from the control face.
- **Mod Electronics wedge fuzz chassis**: a wedge with a hinged bottom for battery access ([Amplified Parts](https://www.amplifiedparts.com/node/46874)). **Borrowed:** keep cell access separate from the controls. Here it is a top hatch instead, so the box isn't flipped with cables attached.
- **Zach Clarke's printed "consolet"** after Hoffman sloped-cover consolets: changed for printability, heat-set inserts where a bolt can't pass ([portfolio](https://zachclarkeeng.myportfolio.com/3d-printed-control-box)). **Borrowed:** inserts for the rarely opened UI panel only.
- **Adafruit 4×4 rotary-encoder MIDI messenger**: the lid carries the encoders and OLED ([guide](https://learn.adafruit.com/4x4-rotary-encoder-midi-messenger/3d-printing)). **Borrowed:** all UI parts on one panel. Opening it exposes the boards, and only plug-in cables cross the seam.
- **DIY stompbox wedge advice**: keep the actuator near the front skirt and add an internal post or wall for stiffness ([diystompboxes](https://www.diystompboxes.com/smfforum/index.php?msg=825557)). **Borrowed:** dial on the low half; the full-height cross wall stiffens the panel under knob push (2.2 PETG span 41 × 95, 20 N press ≈ 0.2 mm deflection, plate estimate).
- Teenage Engineering / Elektron: the search turned up no sloped *enclosures*, only flat units on add-on wedges and stands ([Elektronauts "Wedges to angle gear"](https://elektronauts.com/t/wedges-to-angle-gear/209404)). Nothing to borrow beyond the 15–30° range.

## 3. Parts, split and retention

**3 printed parts** (tray, UI panel, cell hatch) + bought knob, 4 feet, 2 × M3×8 screws, 2 × M3 heat-set inserts.

| Part | Print orientation | Opens for | Retention |
|---|---|---|---|
| **Tray** | floor on bed | — | — |
| **Cell hatch** (flat, 99.4 × 25.9 × 2.2 + lips, y 43.6..69.5, z 25.3..27.5) | top face on bed | **cell swap (often), no tools** | 2 front tongues (10 wide, 1.6 long) in blind pockets in the cross wall's rear face at z 25.3..26.9, x 5..15 and 85..95. One **sprung latch** at mid-rear: cantilever 12 long × 1.2 thick on the outer face of the rear wall, hook 1.0 into a 6 × 2 window. Press the tab, the hatch pivots on its tongues and lifts out. Side-wall alignment lips. **No magnets** in the base design (see §6). Nothing electrical on it |
| **UI panel** (sloped plate 2.2, y 0..43.35, carries OLED + encoder) | **outer UI face on bed** (rotated 15°; smooth bed finish on the UI) | service (rare) | 2 hook tabs hang from its rear underside into 6 × 2 windows in the cross wall (x 6..14 and 91.1..96.6). 2 M3 screws **from underneath** through the floor into inserts in 2 panel bosses Ø6 × 21.5 at (5.7, 5.7) and (94.2, 5.2). To close: insert rear-first, swing the front down, fit the 2 screws |

What's in which part:
- **Tray (permanent):** the holder is CA-glued between rails. Wall-retained wear parts: earbud jack (nut), USB-C (wall slot + 6 mm sleeve + board in floor rails), slide switch (glued + clamp). The pod lead is held by a zip-tie anchor.
- **Tray (snap-in):** Sparkle (2 pins, 2 front-edge hooks, 1 back-edge hook at x 36..41, 1 hook at the USB end). PowerBoost (2–4 pins, hooks on the two short x edges only, so it needs no y room).
- **UI panel:** OLED and encoder on posts with heat-staked pegs (as draft 6).
- **Crossing the seams:** 1 STEMMA QT cable (Sparkle → OLED → encoder chain; only the first link crosses). Nothing crosses the hatch.
- **Cell leads:** 150 mm, from both holder ends down to the floor, through two floor-level notches (4 × 3) in the **cross wall** (an internal wall, not a seam) to the PowerBoost BAT pads.

**Cell swap path:** release the latch, lift the hatch. The opening is 95 × 23.9 directly over the holder (x 10.85..88.55, y 44.85..65.75). Nothing in the tray stands above the holder, and the corbel under the hatch's front edge ends at the holder face (1.8 diagonal clearance). Lift the cell straight up with a fabric pull ribbon under it (8.65 finger room at each end). The UI and its cable are untouched.

**Service path:** undo 2 screws from below, swing the panel up/forward and rest it face-down in front of the box. The 100 mm STEMMA cable stays plugged. The front compartment is now open: unsnap the Sparkle and PowerBoost. Sparkle terminal screws face up.

## 4. Layout and hand budgets

### Top view (floor level, not to scale; coordinates are outer-box mm)
```
 y=69.5 +-----------------------------------------------------------------+
        | rear wall 2.2   [latch window x 46.7..52.7]                     |
  67.25 |  ............................................................   |
        |  : lead :   18650 in MPD holder  x 10.85..88.55          : lead:|
        |  : zone :   y 44.85..65.75 (glued, rails)                : zone:|
  44.85 |  :......:..................................................:.....:|
  43.35 |==CROSS WALL 2.4 (full height to panel; floor notches for leads)==|  <- step face above z27.5: exhaust slots x 60..84
  40.95 |------------------------------------------------------------------|
        | JACK  lugs x 2.2..29       | free / hook | free (air path)  |USB |
        | y 26.75..39.45 z5.6..18.4  | x36..41     |                  |brd |
 (left  | axis along x, centre y33.1 |             | 28.06            |rail|
  face: +----------------------------+-------------+------------------+y8.5|
  earbud| wire  | SPARKLE PCB         |hk| POWERBOOST PCB    |hk|     |..39|
  y33.1 | room+ | x 10.2..41.7        |  | x 46.06..82.46    |  | USB-C brd
  z12;  | pod   | y 5.5..25.25        |  | y 3.7..26.56      |  | x 85.8..88.9
  pod   | anchor| term.block x10.2..17.8 |  (encoder above)  |  | conn. -> 99.4
  lead  | x3.5-8.5 y11..17           |  |                   |  | switch y24 z22.9
  y14 z8| boss(5.7,5.7)              |  |  front vents x50..80 z4..10 | boss(94.2,5.2)
 y=0    +-----------------------------------------------------------------+
        x=0                        x=42.76 44.26                 85.76   99.4
```

### UI panel (looking at the face; positions are horizontal projections)
```
 y 43.35 +--------------------------------------------------------------+  panel rear edge / step
         |                                                              |
         |        +-----------------------+      +--------------+       |
 y 37.4  |        |  OLED PCB 35.56x33.02 |      | encoder PCB  | 39.43 |
         |        |  glass window 34.4x23 |      | 25.4 x 25.4  |       |
         |        |  x 17.3..52.9         |      | x 58.9..84.3 |       |
         |        |                       |      |   (o) shaft  |       |
         |        |                       |      | (71.6, 23.3) |       |
 y 5.5   |        +-----------------------+      +--------------+ 11.56 |
 y 0     +--------------------------------------------------------------+  front edge, z 24.5
```

### Side sections (y-z)
```
 Section at x = 71.6 (encoder / PowerBoost)          Section at x = 25 (OLED / Sparkle / jack)
 z                                                    z
 36.1|                 panel /|                        36.1|                 panel /|
     |              ______/   | step 8.6                   |              ______/   |
     |       ______/ ___  :   |vents z28.5-32.5            |       ______/ OLED:    |
 27.5|______/  /ENCODER/  :   |____ hatch ______    27.5   |______/ /_____/    :    |____ hatch ______
 24.5|        /  13 hang/ :   |                  |   24.5  |       /7 hang/    :    |                  |
     |       /_________/  : X |   18650 holder   |         | TB  /_____/ JACK  : X |   18650 holder   |
     |   PowerBoost (10.1 top)  W |  top 23.51       |         |[==]Sparkle   ( o ) : W |  top 23.51       |
  2.2|__________________________|__________________|      2.2|__________________________|__________________|
     y0   3.7     26.56   40.95 43.35 44.85   65.75 69.5     y0  5.5      25.25 26.75 39.45 43.35 ...
```
(XW = cross wall. Hung boards are parallelograms in section: their bottom edge is shifted rearward by hang·sin15°, i.e. 3.36 for the encoder and 1.81 for the OLED. The y budgets below include this.)

### X budget, front band (y 2.2..40.95)
| from | to | item |
|---|---|---|
| 0 | 2.2 | left wall (pod-lead Ø5 teardrop at y 14 z 8; jack wall 3.0 at its pad) |
| 2.2 | 10.2 | pod-lead zip anchor (x 3.5..8.5, y 11..17) + terminal wire room 8.0; screw boss Ø6 at x 2.7..8.7, y 2.2..8.7 (2.3 to the anchor) |
| 10.2 | 41.7 | Sparkle PCB 31.5 (terminal block x 10.2..17.8, 1.5 from the boss) |
| 41.7 | 42.76 | Sparkle USB-C stub 1.06 (unused with the base 5 V path) |
| 42.76 | 44.26 | gap 1.5 |
| 44.26 | 46.06 | PowerBoost hook (1.6 beam + 0.2) |
| 46.06 | 82.46 | PowerBoost PCB 36.4 |
| 82.46 | 84.26 | hook |
| 84.26 | 85.76 | gap 1.5 |
| 85.76 | 88.86 | USB-C #5993 board: back parts 1.5 + PCB 1.6, in floor rails at y 8.5 / 39 |
| 88.86 | 98.36 | connector 9.5†, through a 9.25 × 3.45 slot + 6 mm sleeve; mouth 1.0 recessed in a chamfered pocket |
| 97.2 | 99.4 | right wall 2.2 → **L = 99.4** |

Jack band, left (y 26.75..39.45): jack + 2 wire room runs x 0..29, then 7 free to the Sparkle back hook (x 36..41).

### X budget, rear band (y 43.35..67.25)
2.2 wall | 8.65 lead zone (lead bends down, ≥ 4 + 1.5) | holder 77.7 (10.85..88.55) | 8.65 lead zone | 2.2 wall = 99.4. Spare 0, so **magnet piers at the rear corners don't fit** (they need 12.5 per end).

### X budget, UI panel
| x | item |
|---|---|
| 0..17.3 | free strip over the boss / pod anchor / terminal block |
| 17.3..52.9 | OLED PCB (glass 17.9..52.3) |
| 52.9..58.9 | gap 6.0 (knob Ø25 edge to glass = 6.8) |
| 58.9..84.3 | encoder PCB (shaft x 71.6); 1.5 to the USB board zone |
| 84.3..99.4 | free over the USB board / switch / boss |

The UI centre is x 50.8, the box centre 49.7.

### Y budget, left column (x ≈ 10..42: Sparkle, jack, OLED)
| from | to | item |
|---|---|---|
| 0 | 2.2 | front wall |
| 2.2 | 3.7 | gap 1.5 |
| 3.7 | 5.5 | Sparkle front hooks (beam 1.6 + 0.2) |
| 5.5 | 25.25 | Sparkle PCB 19.75 |
| 25.25 | 26.75 | gap 1.5 (back hook only at x 36..41, clear of the jack) |
| 26.75 | 39.45 | earbud jack lugs Ø12.7 (centre y 33.1, z 12); pad Ø18 in the wall y 24.1..42.1 |
| 39.45 | 40.95 | gap 1.5 |
| 40.95 | 43.35 | cross wall 2.4 |
| 43.35 | 44.85 | gap 1.5 (hatch corbel above z 23.8) |
| 44.85 | 65.75 | holder 20.9 |
| 65.75 | 67.25 | gap 1.5 |
| 67.25 | 69.45 | rear wall → **D = 69.5** |

OLED (top edge y 5.5..37.4, bottom edge 7.31..39.21): 3.3 from the front wall, 1.74 from the cross wall.

### Y budget, right column (x ≈ 46..84: PowerBoost, encoder)
- Front wall 2.2, gap 1.5, PowerBoost 3.7..26.56.
- Free air band 28.06..39.45 (inlet-to-exhaust path).
- Cross wall 40.95.
- Encoder top edge 11.56..36.09, bottom edge 14.92..**39.45** (= cross wall − 1.5: this sets y_e = 11.56).
- Front vents: z 4..10.

### Z budgets (panel inner face z_in(y) = 22.22 + 0.2679·y; plate 2.2 = 2.28 vertical)
| Stack | Needs | Has at Hf 24.5 | Spare |
|---|---|---|---|
| Encoder over PowerBoost: lowest corner (y 14.92) | PB top 10.1 (floor 2.2 + standoff 1.5 + 6.4) + 1.5 = 11.6 | z_in(11.56) − 13·cos15 = 25.32 − 12.56 = 12.76 | **1.16** |
| OLED over Sparkle terminal block (y 7.31) | 2.2 + standoff 2.0 + 9.85 = 14.05 + 1.5 = 15.55 | z_in(5.5) − 7·cos15 = 23.69 − 6.76 = 16.93 | **1.38** |
| OLED over jack lugs (y 26.75) | 18.35 + 1.5 = 19.85 | 22.14 | 2.3 |
| Switch under panel (y 18.2) | body top 25.6 + 1.5 | z_in 27.1 | 0 (meets 1.5) |
| USB-C board → switch | board top 18.2, switch 20.2..25.6 | 2.0 | 0.5 |
| Holder → hatch | holder top 23.51 + 1.5 | hatch underside 25.3 | 0.29 |
| Front compartment over PB at the front wall | 10.1 + 1.5 | z_in(3.7) = 23.2 | 11.6 |

**Hf limit:** the encoder line sets Hf ≥ 23.34. 24.5 is chosen for about 1 mm of margin on the two † heights.

### Thermal separation and venting
- The PowerBoost (≈1–1.5 W while charging and playing) is in the **front compartment**. The cell is in the **rear compartment** behind a 2.4 full-height cross wall. Air gap from PB to holder: 18.3 + wall + 1.5. Only the two lead notches connect the compartments.
- **Chimney:** inlets are 6 vertical slots 2 × 6 in the front wall at x 50..80, z 4..10, plus 3 low slots in the right wall. Air rises past the PB and along the underside of the sloping panel to the compartment's highest point (y ≈ 40, z ≈ 33).
- **Exits:** 6 slots 2 × 4 through the cross wall top at x 60..84, z 28.5..32.5, opening in the **exterior step face above the hatch**. Plus 3 slots in the right wall at y 31..39, z 24..28.8. Draft height ≈ 23.
- Exhaust leaves over the hatch top (outside), not into the cell bay.
- Estimate: sealed-box mean surface rise ≈ P/(hA) = 1.5 / (7 × 0.0233 m²) ≈ 9 K. Air near the PB maybe +8–12 K with vents; cell bay +3–5 K. PETG HDT 70 °C is fine at 35 °C ambient. The 35E charge limit is 45 °C: OK to about 40 °C ambient. **Measure with a thermocouple**; this is not a CFD result.

## 5. Cables and stability
Design case: box on the floor at the **player's right**, front edge facing the player.

| Cable | Exit | Goes to |
|---|---|---|
| Pod lead (Ø4–5, 500) | left end, y 14, z 8 (low) | forward along the floor to the balafon |
| Earbud cord | left end, y 33.1, z 12, right-angle plug | up to the player's right ear without crossing the UI face. Outside zones: Ø20 socket zone y 23.1..43.1, z 2..22; Ø14 × 25 plug zone; both on the flat face, 4.1 from the pod-lead boot zone |
| Charge cable | right end, y 23.75, z 10.6, straight plug | behind the player to the outlet or power bank. The switch slider on the same face (y 24, z 22.9) is 7.8 above the plug zone |

If the box goes on the player's **left**, print the tray mirrored and turn both boards 180°. Otherwise the pod lead must start on the far side, and 500 mm may not reach pod 1.

**Mass and centre of mass (estimate):**
- Mass ≈ 176 g: cell + holder 56, tray 56, panel 15, hatch 8.5, electronics ≈ 30, plastic knob 6. An aluminium knob raises the COM.
- COM ≈ (x 49.7, y 38.2, z 15.5), i.e. 18.5 above the floor on 3 mm feet. The cell is rear and low, as asked.
- Static tip angles over the foot lines: front 59°, rear 53°, side 67°.

**Cable pulls:**
- Horizontal pod-lead drag at z 11 above the floor: the box tips at ≈ 6.6 N but slides at ≈ 1.2 N (μ 0.7), so **it slides, never tips**.
- **Upward earbud pull at the left end lifts that end at ≈ 0.8 N** (light box, long lever).
- Mitigation options: a low J cord hook under the jack (as in draft 6), or a 33 g steel ballast strip (70 × 20 × 3) glued under the holder, which raises the lift force to ≈ 0.95 N.

## 6. Assumptions for the open questions, and how much each would change the dimensions
| Question | Assumed here | Alternative → change |
|---|---|---|
| 5 V to the Sparkle | PowerBoost 5Vo wired to the Sparkle **5V terminal** through our own inline polyfuse (radial, in the free jack-band middle x 30..44). Check whether this bypasses the onboard PTC | right-angle USB-C cable into the Sparkle's port: **L +10**. #5978 plug breakout: **L +25** (it sits between the Sparkle and the PB). Hf unchanged in both, because the encoder moves with the PB |
| Pod lead | hard-wired, zip-tie anchor + wall hole (+ optional teardrop-profile outside boot) | detachable M8 / GX12 3-pin panel connector (≈18–20 behind the panel †): **L +12** (Sparkle shifts right) |
| Power switch | EG1218 slide on the right wall, glued to a block + printed clamp | nut-retained mini toggle above the USB board: **0**. 12 mm latching push button: **D +3** or **L +10** |
| Piezo | **dropped** (the earbud covers it; D33 unused) | keep the PS1240 on its side in the right jack band behind side slots: **D +2.6** (panel rear edge +0.7) |
| Hatch closure | sprung latch + tongues, no magnets | 2 × Abra 10 × 5 N35 at the rear corners in floor-standing piers: **L +6.3** (holder end zones 8.65 → 12.5 each side incl. 1.5 to the holder) |
| † Sparkle terminal block "about 12.4" | 9.85 above the PCB bottom (draft model) | each mm above 1.38 spare → **Hf +1** (or shift the OLED 2 right, which narrows the knob gap to 4.8) |
| † encoder hang "about 13" | 13 | each mm above 1.16 spare → **Hf +1.04** |
| † USB-C #5993 connector height 9.5 | 9.5 | mm-for-mm on **L** |

## 7. Scorecard against the requirements
| # | Requirement | How this concept meets it | Weaknesses (honest) | Score |
|---|---|---|---|---|
| 1 | Wear and abuse | USB-C: wall slot + 6 mm sleeve, board in rails, no solder load. Jack: metal nut, flange on a 3.0 pad, anti-rotation ribs. Pod lead: zip anchor. Hatch latch holds in a drop (magnets wouldn't against a 48 g cell at drop decelerations) | Switch is glued (a wear part without a nut). **The knob is the highest point**: an upside-down drop lands on the shaft and the 4 heat-staked pegs. Latch PETG strain ≈ 1.25 % (fine for thousands of cycles, but not proven) | 7/10 |
| 2 | Ergonomics | 15° face: screen within 17° of the sight line on the floor. Dial near the front edge. Pod + earbud exit on the balafon end, charge behind. Slides rather than tips | 0.8 N upward earbud pull lifts the left end. The switch is on the far end (rare use). Left-side use needs a mirrored print | 7/10 |
| 3 | Serviceability | **Tool-free cell hatch with nothing attached.** Boards snap in. Service = 2 screws from below; the panel stays tethered by one plug-in cable; no soldered wires cross a seam | Service needs a screwdriver. Flashing the Sparkle by USB means unsnapping it (or OTA), and the PowerBoost must be off (never two 5 V inputs) | 8/10 |
| 4 | Heat | Full cross wall: PB and cell in separate compartments. Front-low inlet → step-face and end-wall exits; exhaust leaves over the outside of the hatch | The encoder sits 2.7 above the PB. Chimney height is only 23. The temperatures are estimates | 7/10 |
| 5 | Printability | 3 parts, one orientation each, no supports. UI face printed on the bed (best finish). Every bridge ≤ 10 (USB slot 9.25), teardrop holes, 45° corbel, tilted bosses 15° off vertical | Slender Ø6 × 21.5 bosses leaning 15° in print. Small hook-lip overhangs (as draft 6) | 8/10 |
| 6 | Closure | Frequent: latch + tongues, tool-free. Rare: 2 screws + inserts (allowed in the box) | Magnets dropped (no room without L +6.3). The latch needs a thumb press and is less "nice" than a magnetic click | 7/10 |
| 7 | Size | 99.4 × 69.5 × 24.5/36.1 (deck 27.5), ≈ 202 cm³ (−32 % vs draft 6) | Footprint 6 % larger than draft 6. The #5978 or a detachable pod connector would eat most of the gain (L +25 / +12) | 7/10 |
| 8 | Checks | Paper only. To build in `box_sketch.py` style: fit (parts vs parts **and** shell); one-body × 3; overhang scan in each print pose (panel rotated 15°); 1.5 clearance; outside zones (jack, USB plug, pod boot, switch finger). New checks this shape needs: (a) **hung boards as tilted solids** (the parallelogram shift found here), (b) **lift sweeps**: panel along its hinge arc, hatch along +z 30, cell along +z out of the holder through the opening, (c) STEMMA cable reach with the panel laid face-down in front | not implemented | n/a |

## 8. Print estimate
- Solid-equivalent volume: tray ≈ 44 cm³ (floor 15.2, walls 18.6, cross wall 7.5, features 3), panel ≈ 11.8, hatch ≈ 6.7, total ≈ 62.5 cm³.
- PETG ≈ **80 g** (≈ 90 g with purge and skirt).
- Time at 0.2 mm on a mid-speed printer (~15–20 g/h for PETG): **≈ 4–6 h** (tray 3–4 h, panel ≈ 1 h, hatch ≈ 0.5 h).
