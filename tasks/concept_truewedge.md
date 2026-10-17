# Concept: true-wedge magnetic clamshell (2026-10-17, paper only)

Status: concept on paper, with a hand budget. No CAD has been built. The rejected `wedge.py` box is used only for its verified part and connector table (`wedge.py` docstring, `wedge_budget.md` §1, `acid_dimensions.md` "Verified correct"). All lengths are in mm. **[u]** means not on a drawing; measure on arrival.

## 0. The idea in one paragraph

The box is a **steel-bottomed wedge**.
- A painted **steel plate** (2½" × 3/16" flat bar, 138 long, about 316 g) is the floor, the ballast and the magnet keeper.
- A printed **tray** is epoxied onto the plate. It carries every electronic part plus the right-hand **I/O end wall**.
- A printed **hood** is the whole wedge shell: one continuous slope, the front, back and left walls, and a 19 mm **porch** that overhangs the I/O end wall. It carries only the dial and the screen.
- The hood lifts straight up off the plate. **Three magnets in the hood land directly on the steel**, so the base has no magnets.

Only one cable crosses the seam: a 200 mm STEMMA QT cable, plug-in at both ends. Cell swap: hold the porch floor, lift the hood at its back-left corner, tip it back onto its back wall, pull the cell's ribbon tab, and put the hood back on.

Part count: **2 printed parts + 1 steel plate + 3 magnets**, plus board screws and inserts.

## 1. Prior art and practice (searched 2026-10-17)

- **Sloped consoles use 15–30°.**
  - Hammond quotes a 30° or 60° control slope ([Hammond console datasheets](https://datasheets.globalspec.com/ds/297/HammondManufacturing)).
  - Hoffman wedge consoles use 25°, Bud sloping panels 30°, and OKW makes plastic sloping-front desktop cases ([OKW](https://www.electronicspecifier.com/?p=29971)).
  - A printed audio control box was adapted from a Hoffman sloped console for printability and rigidity ([Zach Clarke](https://zachclarkeeng.myportfolio.com/3d-printed-control-box)).
  - I found no prior art that combines a printed wedge with a magnetic lid. This concept combines the two practices.
- **Printed magnetic lids** use magnets for hold-down and a fit for location:
  - a friction fit plus five magnets in recesses ([cadlab magnetic lid](https://cadlab.io/project/23443/main/files/hardware/cases/3d-printed-magnetic-lid));
  - a 0.2 offset on all holes and lips ([MakerWorld Magnetic Box](https://makerworld.com/en/models/63205-magnetic-box-v1)).
  - **Rule taken:** magnets carry pull only; printed features carry all sideways load.
- **Shear is weak.** A 15 × 8 N42 disc pulls 6.7 kg but holds only 1.45 kg in shear. Counterpart steel matters: S235 is about −5 % vs soft iron. Ratings are measured on 2 cm steel ([supermagnete FAQ](https://www.supermagnete.nl/eng/faq/What-factors-affect-the-adhesive-force-and-strength-of-a-magnet)).
- **10 × 5 N42 disc:** about 2.6 kg = 25.5 N pull, about 0.52 kg shear ([supermagnete S-10-05-N](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-10mm-5mm_S-10-05-N)).
- **Keeper thickness.** A ½" × ¼" disc reaches full pull on steel ≥ 1.85 thick and drops to 45 % on 0.6 steel ([K&J steel thickness](https://www.kjmagnetics.com/blog/steel-thickness-and-magnetic-fields)). A 4.76 plate is well past saturation for a Ø10 disc.
- **Heat-set inserts** (CNC Kitchen table, [3DJake](https://www.3djake.com/cnc-kitchen/threaded-inserts-set-standard)):

  | Insert | Length | OD | Hole | Min wall |
  |---|---|---|---|---|
  | M2.5 | 4.0 | 4.6 | 4.0 | 1.6 |
  | M2 | 3.0 | 3.6 | 3.2 | 1.3 |

  Melt-in at 10–20 °C above print temperature.
- **Steel stock** (cut lengths available):
  - A36 hot-rolled 3/16 × 2¼ in 8"/24" lengths and 3/16 × 2¾ ([Online Metal Supply via Zoro](https://www.zoro.com/online-metal-supply-316-in-x-2-14-in-x-8-in-a36-steel-flat-bar-hot-rolled-a36fbt0188w225l81/i/G523012907/));
  - 3/16 × 3 × 3 ft Everbilt ([Home Depot](https://homedepot.com/p/Everbilt-3-in-x-3-ft-3-16-in-Thick-Plain-Steel-Flat-Bar-0737/332735038)).
  - Hot-rolled bar has rounded edges, scale, and loose width tolerance.
  - **2½" was not confirmed live. Confirm it before printing** (see §11).

## 2. Axes and key decisions

- **Axes:** x runs left → right. x = 0 is the left (instrument) face; the I/O is at the right end. y runs front (player, y = 0) → rear. z runs up from the underside of the steel plate. Rubber feet add about 2.5 below z = 0.
- **Slope 20°.**
  - Assumed seated eye height is about 1.15 m above the floor, with the box about 0.5 m to the side. From the box, the eye is at 54° elevation (box on a 0.45 m stool) to 66° (box on the floor).
  - A 20° face has its normal at 70°, so the screen is **4–16° off-normal**. At 15° it was 9–21°.
  - 20° is inside the 15–30° console practice.
  - The rise (+23.1 over 63.5) gives the high back-right corner the height the TB3M and its spanner need (§5).
  - Steeper (25°) adds 3.6 to the back height for about 5° of gain, and a 20° top already sheds spills.
- **Split plane: horizontal, at the top of the steel (z 4.76).** I considered a split parallel to the slope (the lid is just the UI plate) and rejected it:
  - The steel floor could not be the keeper, so the base would need magnets or steel discs in its wall tops.
  - The base would keep four walls, so access to the cell and to tools would be worse.

  With the low split, the hood takes the front, back and left walls away. The interior is then open on three sides for cell swap, wiring and the TB3M spanner.
- **Lift-off, not hinged.** A printed hinge is moving plastic on plastic, a wear part with slop. A lift-off hood has no moving printed part. Location comes from:
  - the tray rim inside the hood walls;
  - the end wall captured in the hood's U-frame;
  - one boss in a tray notch.

  A hinge would also fight the vertical end-wall capture. **Justified: lift-off.**
- **UI in the hood, everything else in the base.** The dial and screen are the hood's UI face. The toggle, jack, TB3M and USB-C are on the base's end wall, so the toggle wires don't cross the seam. The only seam crossing is the STEMMA QT cable (Sparkle → OLED), 200 mm, plug-in at both ends.
  - It stays plugged during cell swaps. JST-SH plugs are not made for frequent cycling, and 200 mm lets the hood rest tipped back on its back wall.
  - OLED → encoder is a 100 mm QT cable inside the hood.
- **Toggle in the porch** (A15). The end wall sits 19 behind the hood's front, top and back edges. The K1 lever tip is 18.0 from the end-wall face (bushing 8.0 − base 1.4 − wall 3.0 = 3.6, plus lever 14.4), so it ends 1.0 inside the silhouette.
  - The same porch shields the USB-C plug, the jack nose and the TB3M flange (acid M8).
  - It costs 19 of length and no internal volume.

## 3. Outer dimensions and stations

| | Value |
|---|---|
| Length L | **138.0**: tray and end wall to x 119.1; porch x 119.1..138.0 |
| Depth D | **63.5** (= plate width 2½") |
| Front height Hf | **31.5** |
| Back height Hb | **54.6** (31.5 + 63.5·tan 20°) |
| Knob top | z 55.6, 1.0 above the back edge. It is the highest point, and it is not the toggle |
| Feet | +2.5 |

Shell sections:
- Hood: top 2.4 thick (2.55 vertical), walls 2.4.
- Tray: floor 2.0 (z 4.8..6.8), end wall 3.0 (x 116.1..119.1).
- Plate: z 0..4.76, epoxy line 0.04.
- **Inner floor z_f = 6.8.**
- Lid inner face: **z_in(y) = 28.95 + 0.364·y**.
- Panel frame for UI parts: (v, w), with v up the slope from the front edge on the inner face and w along the outward normal. y = 0.940v − 0.342w; z = 28.95 + 0.342v + 0.940w. The slope is 67.6 long.

### Side section at x = 20 (through encoder, PowerBoost, holder). The script in my scratchpad (`tw.py`) checked the numbers.
```
 z
55.6 .                          o knob top (32.6,55.6)
54.6 .                        .                         .------ back-top edge (63.5,54.6)
     .                 knob  |=|   (shaft v39.7 -> face 36.5,44.8)    |
     .                    ___|=|____________________                  | back wall 2.4
     .                _--  [ENCODER PCB v27..52.4, hangs to w-13]     | exhaust slots
     .            _--       lowest corner (29.8, 26.0)                 | z 38..48 (x 6..36)
31.5 +--------_--                                                     |
     |   lid inner face z = 28.95 + 0.364y                            |
     |    | rib  |  (cell-retention rib, bottom z 29.1)               |
     |  .-+------+-------.  baffle          .---------------.         |
     |  | 18650 + holder |  |  |            |  PowerBoost   |  top 18.2|
     |  | y 5.1..26.0    |  |  | z<=22      | y 29.9..52.8  |  (5.0 bosses)
     |  | top z 28.1     |  |  |            '---------------'         |
 6.8 |==rim==== TRAY FLOOR 2.0 =======================================|
 4.8 +=================== hood walls stand on the plate ===============+
 0.0 |#################### STEEL PLATE 63.5 x 4.76 ####################|
     0  2.4 4.3        26.0 26.8 28.4  29.9                   52.8  61.1 63.5  -> y
```

### Top view (plan; floor parts solid, hood UI dashed; x right, y up)
```
 y
63.5 +--------------------------------------------------------------------------+-------------------+
61.1 | back wall (hood), exhaust x6..36                                         |end| PORCH (open)  |
     | +----------------+  +--------------------------+  wires    jack lugs   |wal| (o) M-back     |
59.4 | |                |  | Sparkle  x41.8..79.45    |  (to 79.45)  x90.2..  | l | x131.6,y57.1   |
     | | PowerBoost     |  | (stub 41.8, term 73.45)  |            TB3M x99.3 |   |                |
     | | x3.9..40.3     |  | y39.6..59.35             |            high back  |116|  TB3M (51.4,37)|
     | | y29.9..52.8    |  +--------------------------+                       | . |  jack (43.2,15.7)
39.6 | | (enc above,    |   QT plug zone y27.6..39.6   small-parts bay        |119|  strap bar y31 |
     | |  dashed)       |   - - OLED x39..74.6 (lid) - x55..78,y29.5..38     | . |  toggle lever  |
29.9 | +----------------+                                                     |   |   (19.5,28.5) |
28.4 |=baffle x2.7..42==|                                    USB board y4.3..34.8, x106.9..108.5   |
26.0 | (o)M-front  +---------------------------------------------+ lead | toggle body | USB recess  |
     | (6.4,12)    | 18650 holder x14.4..92.1, y5.1..26.0         | zone | x99.6..116  | (19.5,15.9) |
 5.1 |             +---------------------------------------------+ ..98 | y13.2..25.9 |  (o) M-front |
 2.4 | front wall (hood); tray rim y2.7..4.3 (stops at x98)                           |   x131.6,y6.4 |
 0   +--------------------------------------------------------------------------+---+---------------+
     0 2.4 6.4  14.4                                               92.1 98.1 99.6  116.1 119.1    138  -> x
```
`(o)` marks a magnet: 3 × Ø10 × 5 N42, axis vertical, in hood bosses, landing on the plate. There are deliberately none at the back-left corner (the PowerBoost is there), and that corner is the lift point (§6).

### I/O end face (end wall outer face x = 119.1, seen from +x; y to the right)
```
 z
54.6                                                   ____ hood top over porch
                                             _____----     |
                                   ____-----   TB3M D-hole |  (51.4, 37.0)  flat DOWN, latch button UP
31.5  hood ____-----                 (toggle)    (O)       |   nut 14.2 A/F inside
      top  |      [K1 lever] (19.5, 28.5)                  |
           |  [USB-C recess 13.5x7.5]      strap  (O)jack   |   jack (43.2, 15.65) rear-mount, nut outside
           |   centre (19.54, 15.92)        bar   35RM3LS   |
 6.8       |________________________________|_______________|  tray floor
 4.8 ======= steel porch floor ======================================
     0 2.7                                31            60.8 63.5  -> y
```
The end wall spans y 2.7..60.8 and z 6.8..z_in(y) − 0.3. It is framed by the hood's front, top and back plates with 0.3 gaps, which captures it in y and z.

## 4. Hand dimension budget (every axis, clearance ≥ 1.5 unless stated)

### 4.1 Part data used (from the verified table; nothing new invented)

| Part | Envelope used here |
|---|---|
| BH-18650-W + 35E | 77.7 × 20.9 × 21.31, ±0.5 (MPD rev G). Leads leave both ends near the top. Lead zone 6 (4 at the left end over the magnet boss) |
| PowerBoost 1000C | 36.4 × 22.86. 6.4 tall total, nothing underneath. Holes Ø2.5 at one end, Ø2.3 at the other |
| Mini Sparkle Motion | stub 1.05 + frame 30.47 + terminal block to 30.6. 19.75 wide. Underside part 2.55. Terminal block 9.85 above the PCB bottom. Wire zone 6 |
| #5993 USB-C | PCB 30.48 × 15.24 × 1.57. Mouth 9.30 above the PCB top. Holes (2.54 \| 27.94, 2.54 \| 12.70). Inside depth 15.35 incl. wires |
| 35RM3LS jack | rear mount. 28.9 inside from the outer face (3.0 wall). Lugs r 6.35. Outside: socket Ø20 × 8 (tool), plug Ø14 × 25 |
| TB3M | front mount. Inside 19.8 from the outer face. Nut 14.2 A/F (corners r 8.2), washer Ø16. Outside: plug TA3FLX Ø10.5 × 35.9 (zone Ø18 × 45) |
| E-Switch 100SP1K1B25M1QEH | body 12.70 (throw plane) × 6.86. Inside 19.45 from the outer face. Lever tip 18.0 out (3.0 wall). Nut socket Ø13 |
| #5880 encoder | PCB 25.4². PCB 8.5 below the lid inner face; parts to 13 below. Shaft 10.7 above |
| #938 OLED | PCB 35.56 × 33.02. Glass 34.4 × 23 at PCB v 5.13..28.13. 6.6 below the lid inner face incl. QT sockets |
| Real tools | 9/16" open-end head 31 wide × 6.4 thick, jaw tips 12 from the nut centre (Facom 440.9/16, per `acid_dimensions.md`). 1/4"-drive 9/16 and 1/2 sockets Ø ≤ 22 [u] |

### 4.2 x budget

**Front row (y 5.1..26.0)**

| x | Item |
|---|---|
| 0..2.4 | hood left wall |
| 1.2..11.6 | front-left magnet pocket (boss to 12.8) |
| 12.8..14.4 | gap 1.6 |
| 14.4..92.1 | holder 77.7 (rail gaps 0.8 per side for MPD ±0.5, A11) |
| 92.1..98.1 | right lead zone 6 |
| 98.1..99.65 | gap 1.55 |
| 99.65..116.1 | toggle body + wire (19.45 from the outer face) |
| 116.1..119.1 | end wall |
| 119.1..138.0 | porch 18.9. Lever tip at 137.1, **0.9 inside** |

The USB board (y 4.3..34.8) is behind the toggle in y-z, not in x: PCB x 106.93..108.5, wire zone to x 103.75, which is 5.6 clear of the lead zone.

**Back row (y 29.9..59.6)**

| x | Item |
|---|---|
| 0..2.4 | wall |
| 2.4..3.9 | gap 1.5 |
| 3.9..40.3 | PowerBoost (2 × M2.5 at its Ø2.5 end, 2 pegs Ø2.0 at its Ø2.3 end) |
| 40.3..41.8 | gap 1.5 |
| 41.8..73.45 | Sparkle (2 × M2.5 at the USB end; 2 pegs at the terminal end, because those holes are 0.2 from the block) |
| 73.45..79.45 | terminal wire zone 6 |
| 79.45..90.2 | gap **10.75**: jack lugs start at 119.1 − 28.9 |
| 90.2..116.1 | jack (y 36.85..49.55, z 9.3..22.0) |

The TB3M insides run x 99.3..116.1 at y 43.2..59.6 and z 28.8..45.2, above the jack: z gap 6.8.

**Lid (UI)**

| x | Item |
|---|---|
| 3.9..29.3 | encoder; shaft x 16.6; knob Ø25 edge at 29.1 |
| 27..39 | OLED left QT plug zone (12), at w −2..−7. Encoder module (x ≤ 22.6) is 4.4 clear; encoder PCB is at w ≤ −8.5 |
| 39.0..74.56 | OLED; glass starts about 10.5 from the knob edge |
| 74.56..86.56 | OLED right QT plug zone 12. Jack (x ≥ 90.2) is below z 22 anyway; TB3M (x ≥ 99.3) 12.7 clear |

### 4.3 y budget

**Front row**

| y | Item |
|---|---|
| 0..2.4 | hood front wall |
| 2.4..2.7 | locating gap 0.3 |
| 2.7..4.3 | tray rim (locator + holder front rail, 3 tall) |
| 4.3..5.1 | 0.8 holder tolerance |
| 5.1..26.0 | holder |
| 26.0..26.8 | 0.8 |
| 26.8..28.4 | baffle 1.6, x 2.7..42, z to 22, with a lead notch at x 8..12. It is also the holder's rear rail |
| 28.4..29.9 | gap 1.5 |

**Back row**

| y | Item |
|---|---|
| 29.9..52.76 | PowerBoost (x 3.9..40.3) |
| 27.6..39.6 | Sparkle STEMMA QT plug zone (socket on the frame y = 0 edge, per A6's finding) |
| 39.6..59.35 | Sparkle |
| 59.35..61.1 | 1.75 to the back wall |
| 61.1..63.5 | back wall |

The PowerBoost's own JST is **unused**: the cell plugs through an inline JST-PH pair soldered to BAT/GND (m2). So it needs no plug zone (A6).

**End face (y-z placement), with checks**
- **USB board:** y 4.3..34.78, z 8.3..23.54.
- **Toggle:** body y 13.15..25.85, z 25.04..31.9. It sits 1.5 above the USB board.
- **Jack** at (43.2, 15.65):
  - Lugs reach y 36.85, 2.07 behind the USB board.
  - Outside, the plug zone (y 36.2..50.2) stays 0.5 clear of the back porch boss (y ≥ 50.7).
- **TB3M** at (51.4, 37.0): nut corners y 43.2..59.6, 1.5 clear of the back wall.
- **Centre spacings:**
  - TB3M to jack 22.9 (needs ≥ 16 inside and 16 outside).
  - Toggle to USB, socket zones: Ø13 at z 22..35 vs plug overmold z 12.67..19.17 ✓.

### 4.4 z budget (lid normal clearances computed in `tw.py`)

| Stack | Needs | Has | Spare |
|---|---|---|---|
| Holder top 28.11 + 1.5 vs lid at its front corner (y 3.6) | 29.61 | 30.26 | 0.65 |
| Cell-retention ribs (hood) at x 30 and 65, over the cell axis (y 15.55) | bottom 29.1 | cell top about 27.1 | cell can rise 2.0, needs 9.3 to escape (replaces the hatch, A1) |
| Encoder (v 27..52.4) over the holder keep-out (y ≤ 27.5, z ≤ 29.61) | lowest point with y ≤ 27.5: z 32.35 | | 2.7 |
| Encoder bottom (29.8, 26.0) vs PowerBoost top 18.2 (5.0 bosses) | | | 7.8 |
| Encoder bottom vs baffle top 22 | | | 4.0 |
| OLED (v 23.2..56.2) front-bottom (24.1, 30.7) vs holder keep-out | | | 1.1 over the keep-out (2.6 to the part) |
| OLED vs Sparkle terminal block top 21.65 | | | > 8 |
| Toggle top 31.9 vs lid z_in(13.15) = 33.73 | | | 1.83 |
| TB3M nut corner r 8.2 + 1.5 vs lid normal distance 10.01 | 9.7 | 10.01 | **0.31** |
| Jack flange top 22.0 vs TB3M spanner jaw tips (z ≥ 25.3) | | | 3.3 |
| USB board bottom 8.3 vs floor 6.8 | | | 1.5 |
| Sparkle underside part 2.55 on 5.0 bosses | | | 2.45 |

### 4.5 Plug and tool zones (A6), from real plugs and tools

**Inside, in use**
- Sparkle QT: 12 ahead of the socket.
- OLED QT: 12 on each side. Encoder QT: the board is rotated so a socket faces up-slope, with v 52.4..64.4 free.
- Cell JST-PH inline pair: in the lead zone, x 92.1..98.1 or by the baffle notch.
- **[u]** Socket edges for the OLED, encoder, Sparkle QT and PowerBoost must be taken from Adafruit CAD before modelling (LESSONS: "connectors from CAD").

**Outside, in use (in the porch)**

| Plug | Zone |
|---|---|
| USB-C | 12.34 × 6.5 × 30 |
| Earbud | Ø14 × 25 |
| TA3FLX | Ø18 × 45 |
| Toggle | lever sweep ±25° plus a pinch Ø18 at the tip |

All of them stay above the porch floor (z ≥ 4.76) and clear of the porch magnet bosses (z ≤ 12.2, y ≤ 12.8 or ≥ 50.7).

**Tools (hood off, so no hood features exist)**

- **TB3M at assembly:** 9/16" 6-point socket on a 1/4" extension, along the TB3M axis from inside. The tray is empty, and with the hood off there are no front, back or left walls, so the path is clear. Socket Ø22 at z 37 is 30 above the floor.
- **TB3M in service:** 9/16" open-end, handle up, head 31 × 6.4, in the slab x 109.2..116.1. The swept head and jaws at ±30° stay within y ≥ 35.9 and z ≥ 25.3:
  - toggle (y ≤ 25.85) and USB board (z ≤ 23.54) are clear;
  - the jack flange (top z 22.0) clears by 3.3;
  - behind y 60.8 the space is open.

  Swinging ±30° allows 15°-offset flip strokes (A4, A10).
- **Jack nut:** 1/2" socket Ø20 × 8 in the porch.
- **Toggle nut:** Ø13 socket in the porch.
- **Board screws:** a #1 Phillips from above (hood off).

## 5. Mounting details (A2, A3, A7–A9, A11–A13)

- **Bosses** (A12):
  - M2.5 boards (PowerBoost, Sparkle, encoder): Ø8.0 boss with a Ø4.0 hole 5.0 deep (insert 4.0 + 1.0 melt pocket), so the wall is 2.0 (≥ 1.6). Use M2.5 × 6 pan-head screws.
  - USB board: M2 inserts (3.0 long, Ø3.2 hole) in Ø5.8 posts (wall 1.3), with M2 × 5 screws.
- **USB-C rigid back stop** (A2):
  - The PCB top face (connector side) sits on 4 posts from the end wall, at x 108.5..116.1.
  - The shell runs through the stadium slot and sleeve (grip ≥ 6).
  - Insertion pushes the board inward, onto the **4 screw heads → steel screws → brass inserts → posts → wall**. That load path is all metal plus compression of the posts, so nothing flexes. At 20 N, each screw carries 5 N.
  - Recess depth 1.3 (minor 4).
  - **[u] Check the Ø5.8 posts against the nearest 0402s** (0.65 clear at Ø5 per the acid). Fallback: Ø5 posts with M2 thread-forming screws in a Ø1.7 pilot.
- **No snap hooks anywhere** (A3, A11). Pegs only locate: Ø2.0–2.1 in Ø2.3/2.5 holes, 0.2 per side.
- **OLED** (A7): 4 heat-staked pins with Ø3.0 shoulders. The shoulder edge is **1.09 from the glass** (≥ 1.0). The glass sits 0.3 below the lid inner face, and the window is 1.5 inside the glass edge.
- **Encoder** (A13): 4 × M2.5 screws into inserts in Ø8 × 8.5 standoffs hanging from the lid.
  - A knob press loads 4 screws in tension into brass inserts, instead of heat stakes.
  - The shaft hole is printed Ø6.8 and reamed to the measured bushing + 0.3 [u: 6.18 vs M7]. It prints vertically, so it comes out round.
- **Print allowances** (A8). Horizontal holes are truncated teardrops whose tips sit under the inside hardware.

  | Hole | Printed size |
  |---|---|
  | TB3M D-hole | Ø11.58, flat 5.23 from the axis. **Flat at the bottom** (A10: latch button up). Teardrop truncated at r 7.0, covered by the washer r 8.0 |
  | Jack | Ø10.2, truncated at r 6.0. It stays under the r 6.35 flange, so the O-ring seal survives |
  | USB slot | 9.34 × 3.56 stadium, reamed after printing |
  | Toggle | Ø6.7, truncated at r 3.9 |
  | Magnet pockets | Ø10.4 |
  | Insert holes | per the table in §1 |

- **Toggle keying** (A9):
  - The throw plane is horizontal (y), so the lever flips toward the front or back.
  - No tang hole is printed. Two Ø1.0 pilot dimples are printed on the y axis at 6.10 and 4.75 from the centre; drill the one that matches the hardware in hand.
  - Use a steel flat washer under the nut. **No star washer on PETG.**
- **Cable tie-off and strain relief** (A5): a printed strap bar on the end wall's outer face, inside the porch.
  - A vertical 3 × 3 bar from z 7.5 to 21.5 at y 31, standing 5 off the face on two 45° gussets (no overhang). It leaves a 5 × 11 loop for a 10–12 mm hook-and-loop tie.
  - Load path: strap → bar → end wall → tray → epoxy → steel.
  - The pod lead and the earbud cord tie here, so a yank loads the heavy base and never the hood.
- **Wiring:**
  - 3 floor tie bridges (at x 12 / 60 / 95, y 28–30).
  - Small-parts bay x 55..78, y 29.5..38 (MF-R110, TVS, 1N4148s).
  - Earbud 1 k + 10 µF on the jack lugs, sleeved.

## 6. Closure

- **Magnets:** 3 × Ø10 × 5 N42 (Abra MAG-N-10X5; back on the order), glued with epoxy at the bottom of Ø10.4 × 6.2 pockets in hood bosses. Each boss is Ø12.8, against the wall, and rests on the steel.

  | Magnet | Centre (x, y) |
  |---|---|
  | Front-left | (6.4, 12.0); the boss also sits in a Ø13.6 notch in the tray, which locates it |
  | Porch front | (131.6, 6.4) |
  | Porch back | (131.6, 57.1) |

  Polarity doesn't matter against steel, so the magnets can't be fitted the wrong way round.
- **Keeper:** the 3/16" plate itself. 4.76 is about 2.5 × the saturation thickness for this size (K&J). The base has **no magnets and no keeper parts**.
- **Gap:** 1.2 air gap (magnet recessed 1.2 in its pocket), ±0.2.
- **Pull estimate:**
  - Rated 25.5 N × 0.95 (A36 vs iron) = 24.2 N at contact.
  - My image-method model of a Ø10 × 5 disc on an ideal steel half-space gives 0.40 / 0.35 / 0.31 of contact pull at 1.0 / 1.2 / 1.4 gap.
  - So each magnet gives **8.5 N (7.5–9.7)**, and the three give **≈ 25 N (22–29)**.
  - **Tunable:** a shim at the pocket bottom raises it; gluing the magnet deeper lowers it. Verify on a printed test coupon with a luggage scale before printing the hood.
- **Against the loads:**

  | Load | Force | Margin |
  |---|---|---|
  | Hood weight (about 78 g printed + 22 g encoder, OLED and knob) | 1.0 N | ×25 |
  | Whole box (about 565 g) picked up by the hood | 5.5 N | ×4.6 |
  | Shear, rated about 5 N per magnet | — | taken by the locators instead (below) |

- **Opening:** one hand holds the porch's steel floor; the other lifts the hood at the **back-left corner, which has no magnet**. There's a 12 × 3 finger notch in the hood's left wall bottom edge.
  - It peels: the front-left magnet lets go first at about 9 N (moment about the porch-magnet line), then the porch pair at about 9–17 N.
  - Holding the base is needed, because the base weighs 4.5 N.
- **Locating features (all printed parts; magnets carry no shear):**
  - the tray perimeter rim (3 tall) inside the hood's front, back and left walls, 0.3 per side, with 1 × 45° lead-ins on the hood's inner bottom edges;
  - the end wall captured in the hood's U-frame (front and back edges, top edge under the slope), 0.3;
  - the front-left boss in the tray notch.

  The hood only goes on one way (poka-yoke).
- **Drops.** On any landing, the far part moves *toward* the part that hits, so magnets are never the retention in the impact itself. On a rebound, the hood (0.1 kg) can lift a few mm; the 3 mm rim keeps it located and it re-seats.

## 7. Thermal (A14)

- **Order along the airflow:**
  - Inlets: 6 slots 2 × 8 low in the **left** wall, beside the holder (y 6..28, z 8..16), so 96 mm².
  - The air passes the **cell first (cool)**, then the PowerBoost (back-left, on 5.0 bosses so air reaches both faces).
  - It rises along the slope and leaves through 8 slots 2 × 10 high in the **back** wall (x 6..36, z 38..48), so 160 mm².
- **Exhaust is not over the cell:** the cell is downslope and upstream. The baffle (to z 22) blocks the direct path between the PowerBoost and the cell.
- **No front-wall inlets:** spills run down the slope over the front face, so those slots would be on the spill path.
- **Stack effect:** height about 31 vs 22, and the effective series area is about 82 vs 35 mm². That gives about **2.8 ×** the old 0.08 W, about 15 % of 1.5 W. It is still mostly conduction, now helped by the steel floor spreading heat to the feet and stool, and by a shell about 30 % larger.
- **Estimate (unmeasured):** air rise +6–12 K, cell +2–4 K above ambient. Measure one full charge-while-playing cycle.
- **TS thermistor (required, not optional):** Adafruit #372 10 k NTC.
  - Replace the PowerBoost's 15 k THERM resistor with it, so charging is allowed only at about 6–41 °C.
  - The bead is held against the cell through the holder's side window by a foam pad, so it stays when the cell is swapped.

## 8. Assembly order

1. **Plate.** Cut 63.5 × 138 from 3/16" A36. Deburr, break the edges, paint (or clear-coat) against rust.
2. **Tray.** Heat-set the 4 M2.5 inserts (PowerBoost 2, Sparkle 2) and the 4 M2 inserts (USB). Drill the toggle tang pilot once the hardware is in hand.
3. **Glue tray to plate** with epoxy, using the hood as the jig: seat the hood on the plate, drop the tray in (the rim centres it), then lift the hood off while the epoxy cures. Inserts go in before gluing, so the plate doesn't sink the heat.
4. **TB3M** from outside, D-flat down. Washer + nut inside. Tighten with a 9/16" socket on an extension through the empty tray. CA dab, metal only. Solder 3 leads to the cups.
5. **Toggle** from inside: steel washer + nut in the porch (Ø13 socket).
6. **Jack** from inside, nose first, O-ring, nut outside (1/2" socket). Lugs pre-wired on the bench with 1 k + 10 µF.
7. **USB board.** Pre-wire VBUS/GND + TVS on the bench. Shell into the slot, then 4 × M2.
8. **Holder.** NTC pad in place. Leads end in an inline JST-PH pair. Epoxy (thin, not foam tape) between the rim and the baffle rails.
9. **PowerBoost** on 2 screws + 2 pegs. Before fitting, on the bench: THERM → NTC rework; wires to USB in, 5Vo, EN, LBO.
10. **Sparkle** on 2 screws + 2 pegs.
    - 5Vo → MF-R110 → JP1-1 (underside).
    - Pod wires in the terminals.
    - D27 → earbud network; LBO → 1N4148 → D14.
    - EN/GND to the toggle.
11. **Tie wires** to the floor bridges. Plug the 200 mm QT cable into the Sparkle.
12. **Hood:**
    - glue 3 magnets (1.2 recess) and check pull on the coupon value;
    - stake the OLED;
    - encoder on 4 × M2.5 (sockets per CAD);
    - 100 mm QT OLED → encoder;
    - knob.
13. **Close:** plug the QT cable into the OLED, lower the hood over the end wall, and the magnets seat. Stick 4 rubber feet under the plate corners.

Nothing needs three hands. Step 4 is the only one that needs the tray empty.

## 9. Cell swap (tools: none)

1. Switch off: the toggle in the porch. Pull the lever out and flip it.
2. Thumb on the porch's steel floor; lift the hood at the back-left notch (it peels off at about 9–17 N).
3. Tip the hood back and rest it on its back wall behind the box. It stays tethered by the 200 mm QT cable. The knob points away and doesn't touch.
4. Pull the ribbon tab under the cell. The cell rises out of the open holder; with no front wall, the fingers have free access from the front.
5. Insert the charged cell (polarity moulded on the tray floor beside the holder).
6. Lower the hood: U-frame over the end wall, rim lead-ins, click. About 30 s.

## 10. Mass and stability (A5)

| Item | g |
|---|---|
| Plate | 316 (138 × 63.5 × 4.76 × 7.85 g/cm³) |
| Tray | about 32 |
| Hood | about 78 |
| Cell + holder | 57 |
| Boards and connectors | 56 |
| Wires and small parts | 15 |
| **Total** | **≈ 555–565 g (5.5 N)** |

- **Slide on rubber feet:** about 3.3 N. The old box slid at 1.26 N.
- **Lift of the I/O end** (CoG x about 66, feet at x 8 and 130): about 2.5 N. The old box lifted at 0.97 N.
- **A yank** goes into the strap bar on the steel base, not into the box's balance.

## 11. Parts and hardware delta vs PROCUREMENT.md

| Change | Item | Source / note |
|---|---|---|
| **Add back** | 4 × Ø10 × 5 N42 discs (3 + 1 spare) | Abra MAG-N-10X5 (CA$4.99 per PROCUREMENT 2026-10-15). I couldn't load the live page on 2026-10-17: confirm pack size, grade and stock. Rides with the cells |
| **Add** | Steel plate 3/16" × 2½" A36 hot-rolled flat bar, cut to 138 | Local cut-to-length (Metal Supermarkets) or Online Metal Supply. Same supplier lists 2¼"/2¾" × 8" lengths; **2½" not confirmed live**. If only 3" is available, D becomes 76.2 and the rest of the layout is unchanged (more room) |
| **Add** | 4 × M2.5 heat-set inserts (L 4.0, OD 4.6), PowerBoost + Sparkle + 4 encoder = **8** | e.g. CNC Kitchen standard |
| **Add** | 4 × M2 heat-set inserts (L 3.0, OD 3.6), USB | |
| **Add** | 8 × M2.5 × 6 pan-head; 4 × M2 × 5 pan-head | |
| **Add** | Inline JST-PH 2-pin pair for the cell lead | e.g. Adafruit JST-PH extension, cut [verify part #] |
| **Add** | STEMMA QT 200 mm × 1 (seam tether), keep 1 × 100 mm (OLED → encoder) | Adafruit #4401 [verify live] |
| **Make required** | Adafruit #372 10 k NTC | was "optional" |
| **Add** | 4 rubber feet Ø12 (μ ≥ 0.6); 1 hook-and-loop tie 10–12 wide | |
| **Remove** | 2 × M3 screws + 2 × M3 × 4 inserts (UI panel); hatch | not needed |
| Keep | 5-minute epoxy (holder, tray to plate, magnets) | |

Printed: **2 parts** (hood about 78 g, tray about 32 g) in PETG, no supports.
- **Hood:** printed UI face on the bed (138 × 67.6, about 47 tall). The front and back walls lean 20° in print. Magnet pockets open upward. The OLED pins, encoder standoffs and ribs print normal to the bed.
- **Tray:** printed floor on the bed. The end wall is vertical with teardrop holes; the strap bar is on 45° gussets.

## 12. Scorecard

### User decisions (`box_requirements.md`, "do not change")

| Decision | Met? | How |
|---|---|---|
| One clam, no battery door / no hatch | **Met** | Two halves (hood + base). Opening it is the cell swap. No hatch |
| Magnets for stay-closed; no plastic latches or snap catches | **Met** | 3 magnets to the steel plate. Location by rims and the U-frame (passive fits, no flexing catch). Boards on screws, no snap hooks anywhere |
| True wedge: one continuous slope, low front to high back, no step or deck | **Met** | One 20° plane from z 31.5 to 54.6 over the full 138 length, porch included. The end wall's recess is in the end face, not the top |
| Box on the player's right; all I/O on the right end | **Met** | USB-C, earbud, TB3M and toggle are all on the right end wall (in the porch). The pod lead exits right, loops behind the box, and is tied low at the strap bar |
| Toggle where it fits | **Met** | Front-upper end face, in the porch. No knee guard |
| Never screw into the instrument | **Met** | Nothing touches the instrument. Screws only inside the box |
| Elegant and simple; size not sacred | Met, with a size cost | 2 prints + plate + 3 magnets. 138 × 63.5 × 54.6 (about 377 cm³ envelope vs about 241 for the rejected box) |
| Parts: 35RM3LS, #5993, TB3M, E-Switch toggle, no piezo, polyfuse feed | **Met** | All used as chosen. No piezo. MF-R110 on 5Vo → JP1 |
| Acid A1–A16 and B1–B9 addressed | A: see below. B: **open** | The harness has to be built before CAD (req 8) |

### Requirements 1–8

| # | Requirement | Met? | How |
|---|---|---|---|
| 1 | Wear and abuse | Met (on paper) | Every connector is held by a metal nut or flange, or by screws through the wall (USB). Plugs are recessed in the porch (drop, M8). The steel base raises drag and lift forces about 2.5 ×. Cable yanks go into the strap bar. 1 m drop: impact compresses the halves, and the cell is held by hood ribs |
| 2 | Ergonomics | Met | Screen 4–16° off the line of sight. Dial on the instrument side. The slope sheds spills, and the inlets are off the spill path. Cords go to the porch and tie down. Tip and slide resistance as in §10 |
| 3 | Serviceability | Met | Cell swap needs no tools. Boards come out on 2 screws each with the hood off and 3 sides open. Only the QT plug-in cable crosses the seam. The cell is disconnectable (JST-PH) |
| 4 | Heat | Met on paper; must be measured | Cell upstream, PowerBoost downstream behind a baffle, exhaust high at the back, NTC charge cut-off |
| 5 | Printability | Met | 2 parts, each with one obvious orientation, no supports, teardrops, overhangs ≤ 45°. The largest is 138 × 68 on the bed |
| 6 | Closure | Met | Magnetic, no plastic latches. Screws and inserts only inside |
| 7 | Size | Partly met | Driven by the porch (19, for A15 and M8) and the TB3M height. See §13 |
| 8 | Automated checks | **Not met yet** | This is a paper concept. Build the B1–B9 harness first: exact containment, mutation tests, real-tool zones, plug zones for every connector, hole-through modelling, minimum clearance and wall thickness. Then model this |

### Acid A1–A16

| # | Met? | How |
|---|---|---|
| A1 hatch escape | **Met (designed out)** | No hatch. The cell is held by 2 hood ribs 2.0 above it. The hood is located by rims and the U-frame, not by sliding |
| A2 USB back stop | Met | Screw heads, inserts and posts make a metal back stop for insertion. The sleeve takes side loads. [u] 0402 clearance |
| A3 PowerBoost hooks | Met | 2 × M2.5 into inserts + 2 pegs. No hooks anywhere |
| A4 TB3M wrench | Met | Assembly: 9/16 socket through the empty tray. Service: 31 × 6.4 open-end head, handle up ±30°, swept zone clear (§4.5). The TB3M was moved high-back for this |
| A5 too light, no tie-off | Met | 316 g steel floor, total about 0.56 kg. Strap bar on the base |
| A6 plug zones | Met in budget, [u] socket edges | Sparkle QT 12, OLED 12 + 12, encoder rotated, PowerBoost JST unused (inline JST-PH). Confirm edges from CAD |
| A7 OLED post | Met | Shoulder Ø3.0, 1.09 from the glass |
| A8 hole allowances | Met | +0.3 on diameters, truncated teardrops, reamed slot and shaft, Ø10.4 magnet pockets |
| A9 toggle keyway | Met | Throw plane on y. Tang hole drilled per the hardware in hand. Steel flat washer, no star washer |
| A10 TB3M orientation | Met | D-flat at the bottom, latch button up. The flat also prints with no bridge |
| A11 tolerances | Met | Holder 0.8 per side, locators 0.3 with lead-ins, pegs 0.2, no snap fits left |
| A12 insert bosses | Met | Ø8 / Ø4.0 × 5.0 (M2.5, wall 2.0); Ø5.8 / Ø3.2 (M2, wall 1.3), per the CNC Kitchen minimums |
| A13 encoder support | Met | 4 × M2.5 screws into inserts. Presses go into steel screws and brass, not stakes |
| A14 thermal | Met on paper | Exhaust at the back, away from and downstream of the cell. 96 / 160 mm² vents, chimney 31, baffle, NTC. Measure |
| A15 toggle impact | Met | Lever tip 0.9 inside the porch. The knob is the highest point (1.0 above the back edge). The lever is never the first contact |
| A16 pod-lead exit | Met per routing | Exits right (user routing), high-back on the end face. The loop runs behind the box, away from the player's feet, and is tied low at the strap bar |
| Minor (from the acid) | Met | Jack ribs dropped (they did nothing). O-ring seal kept. Recess 1.3. Pull tab. Tie points. Battery disconnect. Feet. Small-parts bay |

## 13. Stand back

**Is it simple?** Mostly yes.
- You lift one part, and every function is where it looks like it is: knob and screen on the face, every cable and the switch in the porch, the battery under the front of the hood.
- No part flexes, and nothing hinges. Polarity doesn't matter.
- The base is just a tray glued to steel.

**What it costs:**
- 138 long instead of 112.5, and 54.6 tall at the back. About 377 cm³ against about 241.
- The porch alone is 19 of that length. It is mostly air, and it exists for the toggle lever (A15) and plug protection (M8).

**What could be removed:**
1. **The porch (−19 L).** Only if the user accepts the toggle lever standing 18 proud on the end face as an end-drop contact (and plugs unprotected). This is the biggest simplification on offer, and it's the user's call.
2. **The baffle.** Only if the measured cell temperature is fine. The PowerBoost is downstream and already 3.9 from the holder.
3. **The strap bar.** Only if the lead is tied to the stool by its own cable. The bar is cheap, though, and it is the A5 answer.
4. **The front-left boss notch.** The rim already locates the hood. The notch is kept because it also lets the boss reach the steel.
5. **The fourth magnet is already gone.** The back-left corner is the lift point.

**What I'd watch:** several margins are thin, so the harness (B1–B9) has to prove them on real meshes:
- TB3M to lid: 0.31
- holder to lid: 0.65
- OLED to holder keep-out: 1.1
- jack plug zone to porch boss: 0.5
- USB posts to 0402s: [u]

## Summary
- **Outer:** L 138.0 × D 63.5 × H 31.5 (front) / 54.6 (back) + feet; knob top 55.6. About 0.56 kg. Slope 20°.
- **Parts:** 2 printed (hood, tray) + 1 steel plate (3/16 × 2½ × 138) + 3 N42 10 × 5 magnets. Fasteners: 8 M2.5 + 4 M2 screws and inserts.
- **Biggest risks:**
  1. The magnet pull (≈ 25 N) is a model estimate. Test a coupon and shim it.
  2. Thin margins, unverified connector-socket edges, and the M2 USB posts vs the 0402s have to be proven by the not-yet-built check harness.
  3. Size: the 19 mm porch and the 54.6 back make the box larger than the rejected one. The user may prefer to drop the porch (A15 trade).
