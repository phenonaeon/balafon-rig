# Concept: compact two-level stack (2026-10-16)

This is a paper concept with no CAD. The part data comes from `tasks/box_requirements.md`, the draft-6 code (`enclosure/cad/box_sketch.py`) and the Adafruit STLs in `enclosure/cad/`. I measured the OLED's underside parts from `oled938.stl` for this note. † means "measure on arrival".

## 0. The idea in one paragraph
The box is a printed **body** whose **deck plate** is its bottom face as printed.
- **Above the deck (top level):** the Sparkle, the USB-C port, the earbud jack, the pod lead and the switch.
- **Under the deck (lower level):** the 18650 holder and the PowerBoost **hang from the deck's underside**, screwed on, with the cell opening facing down.
- **Bottom cup ("tub"):** a printed cup closes the lower level. It carries **nothing**: it is only a cell door. It hooks on at the front (2 tongues) and is held at the back by 2 magnets.
- **Swapping the cell:** take the tub off. The cell faces you in its holder, with every board and wire left in place. **No wire crosses the tub seam.**
- **Top cover:** a flat cover carrying the dial and the OLED. It is screwed on (opened only for service). Only the STEMMA QT plug-in cable crosses that seam.

There are 3 printed parts (tub, body, cover), each with one obvious print orientation, plus a knob.

---

## 1. Overall dimensions and why

**Outside: 93 (L) × 56 (W) × 52 (H) mm.** That is 52 without feet; 3.5 mm stick-on rubber feet add 3.5. The knob top is about 65 above the floor.

| | Draft 6 clamshell | This stack | Change |
|---|---|---|---|
| Outside | 118 × 55 × 46 | **93 × 56 × 52** | |
| Footprint | 6,490 mm² | **5,208 mm²** | **−20 %** |
| Volume | 298 cm³ | **271 cm³** | −9 % |
| Aspect (L:W) | 2.15 | **1.66** | |

**Why these numbers (the binding constraints):**
- **L = 93 is set by the cell, twice.**
  - Lower level: holder 77.7 + 2 × (3.95 lead bend + 1.5 clearance) + 2 × 2.2 wall = 93.0.
  - Top level, by coincidence, needs the same: encoder 25.4 + STEMMA plug gap 11.1 + OLED 35.56 + USB-C depth 12.8, plus clearances and walls = 93.0.
  - **Near-square is not reachable while the cell lies flat.** A 77.7 mm holder makes L ≥ 93 whatever else you do. Near-square needs the cell standing (a tower, about 60 × 60 × 100), which is a different concept.
- **W = 56 is set by the lower level:** holder 20.9 and PowerBoost 22.86 side by side, with a thermal rib between them (see §3 Y-budget).
  - Without the rib, W = 53. That is the only cheap 3 mm left.
- **H = 52** = tub floor 2.2 + foam 1.5 + holder 21.31 → deck underside at 25.0; deck 2.2; top level 22.6; cover 2.2.
  - The top level's 22.6 is the smallest height that lets the OLED pass over the jack body and the encoder pass over the pod-lead clamp (§3 Z-budget).

**Orientation in use.** It sits on the floor or a stool beside the player, flat, with the cover up.
- Axes: x along the length, y across, z up. Origin at the outside corner: instrument end, player side, floor.
- Faces:
  - **x = 0, instrument end:** pod lead (goes forward to the balafon).
  - **y = 0, player-side long face:** earbud jack (the cord goes up to the ear).
  - **x = 93, far end:** USB-C (the charge cable goes straight back, away from the player).
  - **y = 56, back face:** recessed power switch.
  - **Top:** dial at the player-side/instrument corner, OLED beside it toward the far end.
- One cable per face, so no crossings.

---

## 2. Parts, cell swap, service, closure, retention

### 2.1 Printed parts (each in one orientation, no supports)
| Part | Prints as | What's on it |
|---|---|---|
| **Tub** (cell door) | Floor on the bed, walls up | Floor 2.2 with vent slots under the PowerBoost; walls 2.2 up to the rim at z 25.0; **thermal rib** 1.6 thick from the floor to z 20.5, between the holder and the PowerBoost; **2 magnet columns** (Ø13.3) at the back, (20, 47.2) and (73, 47.2), z 16 → 25, with 45° cones below and slide-in slots behind a 1.5 skin at the rim (the draft-6 method); **2 front tongues** 8 × 1.2 × 4.5 rising above the rim at x 16 and 48.5, each with a 0.8 outward barb and 0.5 chamfered lead-ins; a thumb notch in the back rim at x 46; a 2.0 EVA foam pad under the cell; vent slots high and low in the back wall |
| **Body** (deck + top-level walls) | Deck on the bed, walls up | Deck 2.2 (z 25.0–27.2). Its underside is the flat bed face: holes only, no features. Walls up to z 49.8 |
| **Top cover** | Outside face on the bed | Plate 2.2; OLED window; shaft hole Ø7; 4 encoder posts and 4 OLED posts with heat-stake pegs (draft-6 geometry); 2 mm alignment lip; 4 countersunk M2.5 holes |
| Knob | bought or printed | 6 mm D-shaft, Ø25 |

**Body detail:**
- **Deck holes:**
  - 2 holder screws (inserts in 3 mm bosses on top)
  - 4 PowerBoost screw holes, countersunk from the top so the heads sit flush under the Sparkle
  - 1 wire slot 8 × 4 at x 66–74, y 30–34, chamfered
  - 2 tongue windows (y 2.2–3.4) with 0.8 barb recesses in the wall's inner face just above the deck
  - 2 steel-disc pockets Ø10.3 × 1.2, open on top, leaving a 1.0 skin, over the tub magnets
- **Top-level fixtures:**
  - Sparkle: 3 locating pins + 4 snap hooks (draft-5/6 design)
  - USB-C: support block and sleeve
  - Jack: pad + ribs
  - Pod lead: clamp bosses
  - Switch: cradle
  - 4 bosses for the cover's inserts. These are short (about 8 tall at the top) on 45° cones, not full height.

### 2.2 Cell swap (often) — no tools, nothing unplugged
1. Switch off on the back face.
2. Hold the box in one hand, cover up.
3. Thumb into the back notch and pull the tub's back edge down. The 2 magnets let go (about 0.3–0.5 kgf each, magnet to steel disc across 2.5 mm).
4. Swing the tub about its front tongues and lift it off.
5. The cell hangs open-side-down in its holder, retained by the holder's clips.
6. Pull the fabric ribbon under the cell; it levers out of the clip.
7. Press in the new cell with the ribbon tucked under it.
8. Tongues in, swing shut, snap.

This takes about 20 s. **Nothing on the boards moves, nothing is unplugged, no wire flexes.** The tub has no wires on it.

Borrowed from:
- the TV-remote battery door: hook at one end, latch at the other
- the bottom battery lid of the Printables "MPB Modular Power Block". That lid is held by friction and the pack's own weight; here the magnets give positive retention.

### 2.3 Service (rare)
- **PowerBoost:** take the tub off, then undo 4 screws from below. It hangs on a 60 mm service loop.
  - The cell side is a **JST-PH plug** into the PowerBoost's own battery socket (holder leads re-terminated), so it unplugs.
  - The other 6 wires (5Vo, GND, EN, LBO, USB, GND) are soldered. Desolder only to replace the board.
  - The 4 M2.5 (2 × M2 for the 2.3 holes) nylon F-F 3 mm standoffs stay screwed to the deck.
- **Sparkle:** take off 4 cover screws and lift the cover. It stays tethered by the 100 mm STEMMA cable; flip it beside the box. Then flex the snap hooks and lift the Sparkle. The pod-lead cores are on screw terminals.
- **USB-C board:** cover off, 4 thread-forming screws (see 2.5).
- **Jack:** cover off, nut off outside, lift it inward.
- **Firmware over USB:** the Sparkle's USB-C carries the #5978 5 V plug. Flashing by cable needs the cover off (or WiFi OTA if the firmware has it).

### 2.4 Closure
- **Tub ↔ body (often):** 2 magnet pairs plus 2 tongues.
  - Each pair: an Abra 10 × 5 N35 magnet in the tub (behind a 1.5 skin) and a Ø10 × 1 steel disc in the deck pocket (behind a 1.0 skin).
  - Both parts are pulled *into* their skins, the draft-6 lesson.
  - Steel instead of a second magnet because a 5 mm magnet would stand 4 mm proud of the deck under the Sparkle. The disc sits flush.
  - The tub is empty (about 32 g), so a modest hold is plenty.
  - **In use, the body's weight sits on the tub**, so the seam is closed by gravity. The magnets only matter when the box is lifted.
- **Cover ↔ body (rare):** 4 × M2.5 countersunk screws into heat-set inserts. Screws are allowed in the box; pedal-builder practice is corner inserts for the lid (Muroidea 125B and the generic printable FX box on Printables).
  - Bosses at (40, 5.2), (87.8, 5.2), (87.8, 50.8), (5.2, 50.8).
  - The front-left corner is left free for the encoder.

### 2.5 Retention of each part
| Part | Retention | Rule honoured |
|---|---|---|
| Earbud jack 35RM3LS (wear) | Front wall at x 64, z 36.7. Flange + O-ring inside on a 3.0 pad (Ø18), washer + nut outside, Ø10.1 teardrop hole, 2 anti-rotation ribs (draft-6 detail) | Nut on a wall ✓ |
| USB-C #5993 (wear) | End wall x = 93, connector centre y 28, z 35.8. Stadium slot 9.25 × 3.45 plus a 4 mm inner sleeve (≥ 6 mm grip); mouth 1 mm deep in a 13.5 × 7.5 chamfered pocket. **Board flat** against a printed **support block** that rises from the deck (not bosses sticking out of the wall, which would be horizontal cylinders and so overhangs). Back-stop ribs behind the board's edges take the push-in force. 4 × M2.5 thread-forming screws in Ø2.2 teardrop pilots | Wall + sleeve carry the plug ✓; prints vertically ✓ |
| Sparkle | 3 locating pins + 4 snap hooks, 3.0 standoff (underside parts 1.45 → 1.55 clear) | Snap-hook removable ✓ |
| PowerBoost | **Screws**, 4, on nylon standoffs under the deck. Not snap hooks: the deck's underside is the bed face and can't grow hooks | Req 3 allows screws; the brief's "snap-hook" is not met |
| Holder | 2 countersunk screws through its floor into inserts in the deck (at x 25 and 52, y 14), with the head flush under the cell. Use the holder's own holes if it has them†, else drill Ø2.7. **Not glue alone:** pulling the cell out peels an inverted glued holder | |
| Encoder, OLED | Heat-staked lid posts (draft-6 geometry) | ✓ |
| Switch | Back wall at x 50–61.6, slider 0.5 below the face in its slot, body CA-glued in a printed cradle | |
| Pod lead | Hard-wired. Ø5.5 teardrop hole in the x = 0 wall at y 23, z 32.2, a printed bend-relief boot (or heat-shrink) outside, and a **screw clamp bar** inside (2 × M2.5 into inserts) at x 2.2–8, y 18–28 | Clamp takes drag ✓ |

---

## 3. Dimensioned layout

All coordinates are outside-corner based, in mm.
- x: 0 = instrument end → 93 = charge end
- y: 0 = player face → 56 = back face
- z: 0 = tub floor underside
- Inner cavity: x 2.2–90.8, y 2.2–53.8.

### 3.1 Lower level, top view (z 2.2 → 25.0, under the deck)
```
 y
56 +-------------------------------------------------------------------------------+
   |  back wall: low vents z 4-8, high vents z 17-21, x 30-63                      |
   |          (MAG)                                                  (MAG)         |
   |   col (20,47.2) r6.65                              col (73,47.2) r6.65        |
   |    x13.4-26.7     +-------------------------------+   x66.4-79.7              |
   |                   | PowerBoost 1000C, HANGING     |                           |
   |                   | x 28.3-64.7  y 29.2-52.1      |                           |
   |                   | parts face DOWN, z 15.6-22.0  |                           |
   |                   | standoffs z 22-25 (nylon 3)   |                           |
   |                   | floor vents below x32-61      |                           |
29 |                   +-------------------------------+                           |
   |  ===== thermal rib y 26.1-27.7, x 10-83, z 2.2-20.5 (on the tub) ===========  |
   |       leads run over the rib top (z 21-24.5), taped to the deck underside     |
25 |    +-----------------------------------------------------------------+        |
   |  L | 18650 holder BH-18650-W, HANGING, open side DOWN                 | L      |
   |  e | x 7.65-85.35  y 3.7-24.6  z 3.7-25.0                             | e      |
   |  a | screws through its floor at (25,14) and (52,14)                  | a      |
   |  d | foam 2.0 under the cell on the tub floor, ribbon pull            | d      |
 4 |    +-----------------------------------------------------------------+        |
   |   tongue x12-20                    tongue x44.5-52.5                          |
 0 +-------------------------------------------------------------------------------+
   0  2.2  7.65                      46                                 85.35 90.8 93  x
```

### 3.2 Top level, top view (z 27.2 → 49.8, on the deck; cover parts dashed)
```
 y
56 +-------------------------------------------------------------------------------+
   |(B)5.2,50.8   back-hook gap 1.85     [SWITCH x50-61.6 y49.8-53.8]  (B)87.8,50.8|
   |    +----------------------------+                  (disc 73,47.2)            |
   |    |TB| Sparkle Mini            |  #5978 5V plug                            |
   |    |TB| x10-41.5  y31-50.75     |=x43-67 y33.4-47.7                         |
   |    |TB| PCB z30.2-32.2          |  z30.4-33.5                 +--USB-C #5993-+
   |    |TB| term.blk x10-18 y34-48  |                             | board on its |
   | Pod|  | to z42.6                |                             | side, x78-90.8
   | wires  (disc 20,47.2 under it)  |                             | y12.75-43.25 |
   |    +----------------------------+                             | z28.2-43.4   |
   | pod |- - - - - - - -|          :- - - - - - - - - - - - -:    | mouth x92,   |
   |clamp|ENCODER (cover)|  STEMMA   :OLED #938 (cover)        :   | y28, z35.8   |
   |x2-8 |x4-29.4 y4-29.4|  plug gap :x40.5-76.06 y10-43.02    :   |  sleeve+block|
   |y18-28 hangs to z36.8 11.1 mm    :hang: socket ends z43.3, :   |  x82.5-90.8  |
=>pod  |  shaft (16.7,16.7)          :      centre z44.8       :   +--------------+
 lead  |  knob dia 25 |    (wire slot x66-74 y30-34 in deck)   :                  |
y23 z32|- - - - - - - -|           :- - - - - - - - - - - - - -:                  |
   |                              (pad x55-73)  JACK axis y, x64:                  |
   |(B)40,5.2 >>                  body/lugs y3-27, wire to y29  (B)87.8,5.2        |
 0 +---------------------------------------- [JACK x64 z36.7] --------------------+
   0  2.2   10      29.4    40.5     55   64   73  76.06 78           90.8   93  x
       (B) = cover boss with insert, z 41.8-49.8 only
```

### 3.3 Side section A–A (cut at x = 64 through the jack and PowerBoost, looking toward +x)
```
 z
52.0 +=====================================================================+  cover top
49.8 |#####################  cover 2.2, OLED glass in window  #############|  cover inner face
48.7 |        [OLED pcb y10-43, underside parts to z44.8]                  |
45.7 |#pad#                                                                |
43.1 |#    lugs-top (dia 12.7, centre z36.7)                               |
36.7 =>==O==body====lugs======|  (jack y0 -> 27, wires to 29)             |  <- earbud plug
     |#    |                  |                 #5978 not in this cut       |
30.2 |#pad#                     [slot to PB y30-34]           [switch y50-54]|
27.2 |=====================  DECK 2.2 (bed face below)  ====================|
25.0 |--- seam ----------------------------------------- standoffs 3 -------|  tub rim / magnets
22.0 |  holder base     |  rib  |   [PowerBoost PCB, parts face down]     |
20.5 |  (screws)        |  top  |   parts to z15.6                        |
     |   18650 cell     |       |                                          |
     |   dia18.6 in clip|       |   (air: z 2.2-15.6, floor vents)        |
 3.7 |   open side down |       |                                          |
 2.2 |  foam 2.0        |       |             vents                        |
 0.0 +=====================================================================+  tub floor
     y 0  2.2 3.7      24.6 26.1 27.7 29.2                         52.1 53.8 56
```

### 3.4 Side section B–B (cut at y = 16, along the length, looking toward +y)
```
 z
62-65                ( knob dia 25 ~ z52-65 )
52.0 +=====================================================================+
49.8 |##########shaft#####################  OLED window x41-75.5  #########|
41.3 |   [encoder pcb x4-29.4]     11.1 gap    [OLED pcb x40.5-76.06]       |
36.8 |   under-parts to z36.8      (plug)      underside z44.8              |
35.2 |[pod clamp]                                          [USB blk x82.5-90.8]
32.2 =>pod lead                                     (jack body at x64 ends y27, before this cut)
27.2 |=========================== DECK =====================================|
25.0 |---lead--+----------------------------------------------------+--lead--|
     |  bend   |   18650 holder x7.65-85.35, z3.7-25.0, cell inside |  bend  |
 3.7 |         +----------------------------------------------------+        |
 2.2 |   foam                                                               |
 0.0 +=====================================================================+
     x 0 2.2  7.65                                                  85.35 90.8 93
```

### 3.5 Hand dimension budgets

Each line adds up to the outside dimension. Every rigid-to-rigid gap is ≥ 1.5 unless it says otherwise.

**X, lower level (y 3.7–24.6, holder band)**
`2.2 wall + 1.5 clr + 3.95 lead stub/bend + 77.7 holder + 3.95 lead + 1.5 clr + 2.2 wall = 93.0`

**X, lower level (y 29–53, PowerBoost band)**
`2.2 + 11.15 to column + 13.3 magnet column + 1.65 + 36.4 PowerBoost + 1.65 + 13.3 column + 11.15 + 2.2 = 93.0`
- The PowerBoost is centred at x 46.5.

**X, top level (y 4–29, dial/screen band)**
`2.2 wall + 1.8 + 25.4 encoder + 11.1 STEMMA plug + cable bend + 35.56 OLED + 1.94 + 12.8 USB-C (header wires 3.0 + board 1.6 + connector 9.5† − 1.3 inside the wall) + 2.2 wall = 93.0`
- The USB-C 12.8 is measured from the inner wall face. Its 1 mm pocket is in the wall.

**X, top level (y 31–51, Sparkle band)**
`2.2 + 7.8 terminal wire room + 31.5 Sparkle + 1.06 its USB-C + 0.4 + 24.1 #5978 + 10.9 + disc/switch zone + 12.8 USB-C zone + 2.2 = 93.0`
- The #5978 has slack: it could sit anywhere under the OLED centre.

**Y, lower level (x 28–65)**
`2.2 wall + 1.5 + 20.9 holder + 1.5 + 1.6 rib + 1.5 + 22.86 PowerBoost + 1.74 + 2.2 wall = 56.0`

**Y, top level (x 10–41.5, Sparkle band)**
`2.2 + 1.8 + 25.4 encoder (cover; the pod clamp is under it) + 0 (hook beams at y 29.4–31; 3.0 vertical clearance under the encoder) + 19.75 Sparkle + 0.2 + 1.0 back hook beam + 1.85 flex room + 2.2 = 54.4`
- That leaves 1.6 spare.

**Y, top level (x 55–74, jack band)**
`3.0 wall + pad + 1.8 flange + 22.2 body + lugs (to y 27) + 2.0 wire + 1.0 + 4.0 PowerBoost wire slot (y 30–34) + 15.8 free + switch zone y 49.8–53.8 + 2.2 = 56`
- The 35RM3LS reaches **27 from the outer face** (drawing 23.9 + 3.0 panel).

**Y, top level (x 78–90.8, USB band)**
`2.2 + 10.55 free + 30.5 #5993 board + 10.55 free (back-stop ribs at the edges; boss at y 47.8+) + 2.2 = 56`

**Z (the stack)**
| From → to | mm | Item |
|---|---|---|
| 0 → 2.2 | 2.2 | tub floor (+ 3.5 rubber feet below, optional) |
| 2.2 → 3.7 | 1.5 | EVA foam, 2.0 free, 0.5 compressed: holds the cell into its clip |
| 3.7 → 25.0 | 21.31 | holder, open side down (cell flush with the holder walls) |
| 25.0 | — | **tub seam**. PowerBoost: standoffs 25 → 22, PCB 22 → 20.4, parts down to 15.6 (13.4 of air to the floor for the vents) |
| 25.0 → 27.2 | 2.2 | deck |
| 27.2 → 49.8 | 22.6 | top level (binding items below) |
| 49.8 → 52.0 | 2.2 | cover |

**Top-level height (22.6): each candidate binding item and its clearance**
| Item over item | Clearance |
|---|---|
| Jack lugs, top 27.2 + 9.5 + 6.35 = 43.05, under the OLED centre zone (underside 49.8 − 2 glass − 1.57 PCB − 1.4 parts = 44.83) | **1.78** |
| Jack pad, top 45.7, under the bare cover (the OLED starts at y 10; the pad is at y 0–3) | 4.1 |
| Pod clamp, top 35.2, under the encoder (hangs 13 → 36.8) | **1.6** |
| Sparkle hook tops 33.7 under the encoder | 3.1 |
| Terminal block, top 42.6 (12.4 from the PCB bottom on a 3.0 standoff), under nothing (it is at y 34–48; the encoder stops at 29.4) | 7.2 to the cover |
| USB-C board, top 43.4, beside the OLED (1.94 apart in plan) | 6.4 to the cover |
| OLED STEMMA sockets (measured: 4.96 wide, at both short ends, 2.96 tall), bottom 43.27, over the #5978 (top 33.5) | 9.8 |
| Jack outside zone: nut/socket Ø20 at z 26.7–46.7 | 1.7 above the tub seam, 3.1 below the cover top |

**Plug and finger zones outside**
- **Earbud:** Ø20 nut zone plus a Ø14 × 25 plug zone on the y = 0 face at x 64. The nearest outside feature is the cord hook (open J) at x 40, z 44, which is 14 clear.
- **USB-C:** plug overmold envelope 12.34 × 6.5 (Glenair, see `survey_usbc.md`) in the 13.5 × 7.5 × 1 pocket on the x = 93 face. Nothing else is on that face.
- **Pod lead:** boot Ø9 × 12 on the x = 0 face at y 23. The face is otherwise empty.
- **Knob:** Ø25 at (16.7, 16.7). Its edge is 6.8 from the OLED glass edge (x 41.1), which leaves finger room, and it does not cover the glass.
- **Switch:** recessed 0.5 in its slot on the back face, so setting the box on that face does not toggle it.
- **Cell-swap path:** fully below z 25, nothing in the way once the tub is off. Hand room is the whole open bottom (88.6 × 51.6).

**Venting and thermal separation (1.5 W)**
- **PowerBoost bay** (y 29–53): its own chamber, separated by the rib up to z 20.5.
  - Intake: 6 floor slots 2 × 18 at x 32–61. These need the feet (3.5 air gap) when the box sits on a flat floor.
  - Also low back-wall slots at z 4–8.
  - Exhaust: high back-wall slots at z 17–21, just under the deck.
- The PowerBoost's hot face (MCP73871 charger, boost inductor) points **down into its bay**, not at the deck or the cell.
- **Estimate:** box surface about 0.0267 m², h ≈ 8 W/m²K, so the shell runs about 7 K above ambient. Air in the PowerBoost bay is perhaps +15–20 K locally.
  - The cell is 4.6 mm away behind the PETG rib, perhaps +5–8 K. At 30 °C room that puts the cell at 35–38 °C (charging limit 45 °C) and the PETG under 55 °C (HDT 70).
  - This is not measured. Verify it with a thermocouple on the first build.
- **Sparkle / ESP32** (about 0.3–0.5 W, and less with WiFi off): no top vents are needed. Optionally add 2 slots in the back wall at z 44.

**Cables between levels**
- **Lower ↔ top through the deck:** one 8 × 4 chamfered slot at (66–74, 30–34) carries 6 PowerBoost wires: 5Vo, GND to the #5978; EN to the switch; LBO via the 1N4148 to D14; USB, GND from the USB-C header.
  - Tie them to a deck post. They make 25–40 mm runs.
- **Holder leads** never leave the lower level. They run over the rib top to the PowerBoost's JST socket.
- **Top ↔ cover:** STEMMA QT 100 mm from the Sparkle to the encoder (plug-in), then the encoder to the OLED at 50 mm (inside the cover).
- **Earbud:** lugs → 1 kΩ + 10 µF → D27 pad, about 30 mm.
- **USB-C:** VBUS/GND → TVS SA5.0A at the header → slot.
- **Nothing crosses the tub seam.**

---

## 4. Cable routing to the player, and stability

**Routing.** Each cable leaves its own face in the direction it wants to go:
- **Pod lead:** x = 0 end, toward the instrument.
- **Earbud:** y = 0 face, toward the player. With a right-angle plug the cord lies along the face and goes up to the ear. The open-J cord hook at (x 40, z 44) takes small tugs; a hard yank pulls the plug.
- **Charge:** x = 93 end, straight back to the outlet.

None of them crosses the dial or the screen.

**Mass and centre of gravity (estimate).**
- Printed parts about 88 g (tub 32, body 40, cover 16).
- Contents about 107 g: cell 48, holder 8, boards and jack 26, wires, inserts, magnets and knob 25.
- **Total about 195 g, so mg ≈ 1.9 N.**
- CG height about 27 mm. The cell is low, but the deck, cover and knob are high.

**Tipping (rigid box on rubber feet, μ ≈ 0.8–1.0).**
| Event | Tips at | Compared with | Result |
|---|---|---|---|
| Knocked sideways (about the 56 mm edge) | 46° tilt | Draft 6: about 50° | |
| Pod-lead pull along x at z 32 | F = mg · 46.5 / 32 = 1.45 mg = 2.8 N | Sliding ≤ 1.9 N | **Slides first ✓** |
| Earbud yank along y at z 36.7 | F = mg · 28 / 36.7 = 0.76 mg = 1.45 N | Plug lets go at 5–10 N | **Tips before the plug releases ✗** |
| Charge-cable pull along x | | | Slides; the plug releases at 6–20 N ✓ |

The earbud case is honest: every 200 g box this size, draft 6 included, behaves the same way. In normal use the cord pulls **up**, which lifts the box rather than tipping it.

Mitigations:
- Smooth felt feet (μ ≈ 0.3), so it slides instead.
- Route the cord through the low cord hook.
- Optionally, a 40 g steel plate in the tub floor (CG down 4 mm).

---

## 5. Assumptions for the open questions (another agent resolves these)

| Question | Baseline assumed here | Effect on dimensions | If the answer changes |
|---|---|---|---|
| **5 V to the Sparkle** | **#5978 USB-C plug** in the Sparkle's USB-C (keeps its 4 A PTC). It lies at x 43–67, y 33–48, z ≤ 33.5, under the OLED centre zone, which allows up to z 43.3 | **0** | Wiring to the 5V terminal with our own polyfuse: **0** (frees x 43–67). A short right-angle USB-C cable: **0** (loop under the OLED). In this layout the #5978's 25 mm costs nothing |
| **Pod lead detachable?** | **No.** Hard-wired, screw clamp + boot | 0 | **GX12-3 aviation** (M12, about 18–20 behind the panel, Ø15 nut): on the x = 0 end it sits under the encoder (needs z ≤ 35.3) → **H +8 (52 → 60)**. Or put it on the back wall at x 44–62 with the 5V-terminal path (frees the #5978 zone): **0**, but the lead then leaves the back face. **M8 3-pin** (Ø8, about 15 deep): **H +4** at x = 0, or 0 on the back wall |
| **Power switch** | **EG1218 slide** on the back wall, glued in a cradle | 0 | **Panel-nut mini toggle** (M6 bushing, about 13 behind): back wall at x 44–60, needs the #5978 out of y 41–54 → 0 with the 5V-terminal path, else **W +6**. **12 mm latching metal pushbutton** (about 20 deep): back wall, same caveat, 0 / **W +13** |
| **Piezo** | **Dropped** (the earbud clicks) | 0 | Keep the PS1240: lie it flat at (50, 20) under the OLED centre zone (top z 34 vs 43.3 allowed), with 4 × Ø2 sound holes in the cover between the knob and the screen (x 32–38): **0**, but the sound path is weak |
| USB-C connector height 9.5† | 9.5 | | If it is 11.1 above the board, the USB zone grows 1.5 → shift the OLED −1.5 (its encoder gap 11.1 → 9.6): **0** |
| Holder lead exit / bend 3.95† | about 4 per end | L ±2 | |
| Holder mounting holes† | 2 screws through the floor | 0 | |
| Thermal rib | kept | | Drop it: **W −3.1 (56 → 53)**, cell and charger share the bay |
| Terminal-block height 12.4 measured from the PCB bottom† | | | Not binding: 7.2 spare |
| Encoder hang 13† | | | Each extra mm → **H +1** (it binds over the pod clamp, 1.6 spare) |

**Choices that change outer dimensions:**
- GX12 or M8 on the instrument end: H +8 / +4
- Panel toggle or latching button together with the #5978: W +6 / +13
- Dropping the rib: W −3
- A deeper encoder: H +1 per mm
- Everything else: 0

---

## 6. Prior art (searched live 2026-10-16) and what I borrowed

- **MPB Modular Power Block, Printables 925938.** A battery pack with a **bottom battery lid** held by friction and the pack's weight, for fast swaps. Borrowed: the cell door is the bottom, and the electronics stay in the body. Improved: magnets + tongues instead of friction. <https://www.printables.com/model/925938-mpb-modular-power-block-base-powerbank-module>
- **Compact 18650 Heltec V3 Case for Meshtastic, Printables 1339663** (replaceable 18650, kill switch, printed terminals). It shows that an ESP32 + single-18650 case with a user-swappable cell is a common, accepted pattern. The page was blocked to the fetcher, so I have only the listing summary. <https://www.printables.com/model/1339663-compact-18650-heltec-v3-case-for-meshtastic>
- **Adafruit PyPortal Case (Ruiz Bros).** PowerBoost 1000C + snap-fit backing + top, 72 × 99 × 21. Borrowed: the PowerBoost mounts to the base/back structure, not to the UI face. <https://learn.adafruit.com/pyportal-case>
- **Printy Boost** (already in `enclosure/printyboost/`). PowerBoost + cell box, for reference.
- **IoTStax stackable ESP32 enclosure, Printables 108854.** Stacked levels with module boards bolted per level. Borrowed: one board group per level, with a flat deck between them. <https://printables.com/model/108854-stackable-esp32-enclosure-iotstax>
- **Pedal enclosures.**
  - Muroidea 125B (Printables 878929): heat-set inserts in the corners for the lid, and keep walls thin enough for jack threads.
  - Printable FX pedal box (Printables 478802): 4 × M3 inserts.
  - Borrowed: the screwed service cover with corner inserts, and the jack panel ≤ 3.5.
  - <https://www.printables.com/model/878929-muroidea-guitar-pedal-enclosure-125b-w-hueforge-ar>, <https://www.printables.com/model/478802-printable-box-for-guitar-fx-effects-pedal>
- **Card-guide lead-ins** (US5641301). Chamfered lead-ins on the tub tongues and windows. <https://patents.google.com/patent/US5641301>
- **Orange Pi + UPS sliding-lid case, Printables 1213376.** Vent slots beside the power module. <https://www.printables.com/model/1213376-sliding-lid-case-for-orange-pi-zero-3-5v-ups-modul>

No search found a design that hangs the cell from a mid-deck with a bottom door. The inverted-holder idea is mine and is **unproven** (see the risks).

---

## 7. Scorecard against the requirements

| # | Requirement | Score | How it is met | Honest weaknesses |
|---|---|---|---|---|
| 1 | Wear and abuse | **Good** | Jack nut on the wall. USB-C shell in a ≥ 6 mm sleeve, board backed by ribs, 1 mm pocket on an end face, straight cable. Pod lead clamped, not soldered against pull. The tub carries nothing, so a drop that pops it loses nothing | **1 m drop:** the cell is retained only by the holder's clip and the foam. If the tub pops off on impact, the clip alone holds 48 g at perhaps 100+ g of shock: **untested**. Holder screws go through thin holder plastic |
| 2 | Ergonomics | **OK** | Dial at the player-side corner, screen beside it, both on the top. Three cables to three faces. Footprint −20 % | Flat top: the screen is read obliquely, with no wedge. **An earbud yank tips the box** (1.45 N). Total height 52 (65 to the knob top) vs 46 |
| 3 | Serviceability | **Good / mixed** | Cell swap needs no tools, about 20 s, no wires flexed, **no wire crosses a seam** except one STEMMA plug. Sparkle on snap hooks; PowerBoost on 4 screws with a JST cell plug | **PowerBoost on screws, not snap hooks** (the deck underside is the bed face). Every swap **exposes the PowerBoost's live pads and inductor** beside the cell. Optional fix: a 4th printed part, a vented clip-on PowerBoost guard, or Kapton |
| 4 | Heat | **OK** | Charger in its own ribbed, vented bay; hot face down; cell 4.6 mm away behind a rib | The lower level is still one tub of air above the rib. The floor vents need feet. Estimate only (cell +5–8 K) |
| 5 | Printability | **Good** | 3 parts, each with one orientation (tub floor-down, body deck-down, cover face-down). Overhangs are only small bridges: USB slot 9.25 flat top, jack/pod teardrops, switch slot, 0.8 barb recesses, ≤ 20 mm vent bridges. The USB-C support is a block rising from the deck, not horizontal bosses | The deck underside **can't have any features**, which is why the holder and PowerBoost need screws and standoffs. Inserts in the deck bosses must be pressed from above |
| 6 | Closure | **Good** | Often: 2 magnet–steel pairs + 2 tongues, gravity-closed in use. Rare: 4 × M2.5 screws into inserts. Only 2 of the 8 magnets are used | The magnet–steel hold at 2.5 mm (about 0.3–0.5 kgf per pair) is **an estimate**. Test a coupon. The tongues need a tilt-in motion, so check the swing path in CAD |
| 7 | Size | **Better than draft 6** | 93 × 56 × 52, footprint 5,208 mm² (−20 %), volume −9 % | **Not near-square** (1.66:1). The flat cell fixes L ≥ 93. Taller by 6 mm |
| 8 | Checks | **Plannable** | The `box_sketch.py` style carries over. Extra checks needed: (a) a sweep of the tub's tilt-off about the tongue axis against the hanging holder and PowerBoost; (b) magnet-to-disc gap = 2.5; (c) the z-stack clearances in §3.5 as assertions (jack lugs/OLED 1.78, pod clamp/encoder 1.6); (d) outside zones (jack Ø20/Ø14 × 25, USB envelope, pod boot); (e) one body ×3, overhang scan ×3 in print orientation; (f) a "nothing crosses the tub seam" check: every wire endpoint is above z 25 or attached to the body | The new geometry (inverted holder, steel discs, tongues) needs negative tests |

**Print time and material (shop PETG, 0.2 mm layers, 4 walls, 30 % infill; estimates):**
| Part | Mass | Time |
|---|---|---|
| Tub | about 32 g | about 1.8 h |
| Body | about 40 g | about 3.5 h |
| Cover | about 16 g | about 1.2 h |
| **Total** | **about 88 g** | **about 6.5 h** |

Draft 6 is 2 parts of about 95 g.

**Hardware:**
- 2 Abra magnets, 2 steel discs Ø10 × 1 (or M4 washers)
- 8 M2.5 heat-set inserts (cover 4, holder 2, clamp 2)
- 4 nylon F-F 3 mm standoffs (2 × M2.5, 2 × M2) + 8 screws
- 4 M2.5 thread-forming screws (USB-C)
- 4 M2.5 countersunk screws (cover)
- 2 M2.5 countersunk screws (holder)
- Foam pad, fabric ribbon, 4 rubber feet

---

## 8. Biggest risks
1. **The holder hangs upside down.** Pulling the cell and a 1 m drop both load the holder's thin floor and screws (no published mounting holes†), and only its clips and the foam hold the cell. **Before any CAD**, prototype a printed coupon (a deck square + holder + 2 screws + cell) and drop it from 1 m with the door off.
2. **The PowerBoost shares the lower level and is exposed at every swap.** Live pads and the inductor sit beside your fingers and the cell. It uses screws, not snap hooks. The rib and vents only partly separate the heat.
3. **The z-stack is tight and tall.** The margins are 1.6–1.8 mm (jack lugs under the OLED, pod clamp under the encoder), and three † heights (encoder hang 13, USB-C 9.5, terminal block 12.4) feed straight into H. The box is 52 tall and tips under an earbud yank. A detachable GX12 on the instrument end would add 8 mm of height.
