# Jack survey: where a panel-mount 3.5 mm earbud jack fits (box draft 5)

Source: `enclosure/cad/survey_jack.py`, run from `enclosure/cad` (about 7 min). It runs the committed `box_sketch.py` (draft 5) in a scratch folder, so the repo's STL, GLB and fit report are not rewritten. It does not change the design. The full output is below the conclusions.

Coordinates are world mm: x 0..118 runs from the lead end to the charge/switch end, and y 0..52 from the front (holder side) to the back (boards side). The tray floor top is at z 2.2, the split at z 32.0 and the lid's inner face at z 43.8. "u" means the position along a wall: x on the front and back walls, y on the end walls.

## Envelope tested
The exact part isn't chosen yet, so the survey tests the largest envelope in the requested range:
- **Hole:** dia 6.5 through the wall.
- **Outside:** nut + washer dia 11. The plug and fingers take dia 14 x 25 mm, straight out from the wall.
- **Inside:**
  - a printed boss, dia 16 x 0.8 mm, that brings the wall to 3.0 mm;
  - then the body, 14 wide x 12 tall x 18 deep, with the lugs counted in the depth;
  - then 4 mm of wire room behind the body.
- The body is centred on the bushing axis. Both rotations are tried: 14w x 12h and 12w x 14h.

**Rules applied at each spot (box closed):**
- **Inside clearance ≥ 1.5 mm** from the boss, body and wire room to all of these:
  - every part and both magnets of each pair;
  - every printed feature of both halves: columns, cones, posts and pins, hooks, holder rails and stops, switch block and cheeks, zip anchor, piezo saddle, the lid's lip and bridge ring;
  - the magnet slots plus their insertion runs, in both halves;
  - an **assumed** pod-lead path from the lead hole past the zip anchor to the Sparkle terminals. box_sketch doesn't model this wire, so I added it.
- **Cavity:** ≥ 0.5 mm from the floor, the ceiling and the side walls.
- **Same wall:** the dia-16 boss stays ≥ 1.5 mm from every other opening on that wall.
- **One half only:** the boss (or the nut) sits wholly in one half. In the tray the top of the boss must be at or below z 32.
- **Outer face:** the nut lies on the flat part of the face, clear of the r 4 corner rounds.
- **Plug outside:**
  - it stays above the table (centre z ≥ 7);
  - it stays ≥ 1.5 mm from these outside keep-outs: the pod lead and its bend, the piezo sound holes, the micro-USB plug and cable, a finger on the slider, and a finger in the thumb notch.

**Method:**
- Each obstacle is sampled at about 0.2 mm spacing.
- The scan steps 0.5 mm along each wall and in z, using a conservative 0.25 mm occupancy grid.
- The spots reported are re-measured exactly: point-to-box and point-to-disc distances.

## Conclusions

1. **Only one wall works: the tray's back wall (y = 52), above the boards.** It is the only spot where the whole envelope fits.
   - Free region for the hole centre: **x 33.5..84, z 17.5..20** with the body 14 wide x 12 tall, or x 32.5..85, z 18.5..20 with it turned 90°.
   - The z window is only 2.5 mm tall:
     - below, the boards and the USB-C link plug;
     - above, the lid's lip and bridge ring at z 30. The boss reaches z + 8.
2. **The other walls fail, for these reasons:**
   - **Lid (all walls):** impossible by arithmetic.
     - The lid cavity is z 32..43.8, which is 11.8 mm. A 12 mm body doesn't fit, and neither does a dia-16 boss (it needs 16 mm).
     - The lip and bridge ring also line the wall from z 30 to 33.6.
     - A jack could hang from the lid wall below the split, but the ring sits exactly where the boss would go.
   - **Front (y = 0):**
     - The 18650 holder is 0.6 mm from the wall along x 19..97 and is 21 mm tall. It blocks 100 % of the positions that are otherwise valid.
     - Past its ends there are the column cones, the piezo, the holder stubs and stops, the switch, and the PowerBoost hooks.
     - No variant fits, even with no boss and a 10 mm deep body.
   - **Lead end (x = 0):** blocked everywhere by six things:
     - the pod lead, inside (assumed path) and outside;
     - the piezo, its saddle and its sound holes;
     - the holder's end;
     - the zip anchor;
     - the left column cones;
     - the magnet runs.
     - No variant fits.
   - **Charge end (x = 118):** a near miss.
     - With the full envelope it fails everywhere. The blockers are the 18650 holder end (depth), the tray magnet slots and their insertion runs, the back-right column and cone, the lid lip, the micro-USB cable, and the slider finger.
     - One spot opens only if all three of these hold:
       1. **no boss** (a plain 2.2 mm wall);
       2. **body + wire room ≤ 17 mm**, 14 wide x 12 tall;
       3. **the magnets go in before the jack**, so their insertion runs no longer count.
     - That spot is (y 28, z 22.5), with exactly 1.5 mm to the back-right column, its cone and the lid lip, and 1.6 to the slider finger. It has no tolerance in any direction.
     - The wire to the Sparkle is about 68..88 mm.
3. **Clearance along the back-wall region** (exact, z 19, body 14w x 12h):

   | x | 34..50 | 54 | 58..74 | 78 | 82 |
   |---|---|---|---|---|---|
   | clearance | 1.61 | 1.78 | **3.00** | 2.40 | 1.73 |

   - At x 34..54 the limit is the Sparkle (components and terminal block), its back hook, and the back-left magnet run.
   - At x 78..84 it is the PowerBoost and its hooks.
   - On the x 58..74 plateau, the 3.0 limit is the lid lip above the boss. Next come the holder top (3.3) at the end of the wire room and the USB-C link plug below (3.5).
   - **Turned 90° (12w x 14h):** 2.5 mm at x 56..76, z 19.5.
4. **The USB-C link plug sits under the plateau.** It is the 5 V link breakout plugged into the Sparkle. From box_sketch it spans about x 46..70, y 31..45 and z 6.4..9.5.
   - With the jack at x 58..74 the plug is 3.5 mm below the jack body and overlaps it in plan.
   - Servicing (unplugging it to lift the Sparkle out) means sliding it +x out of the socket, then tilting it out. It can't lift straight up.
   - A jack at x ≥ 78 clears it in plan, but the clearance drops to 2.4 (x 78) and 1.7 (x 82) because of the PowerBoost.
5. **Split, table and wrench (best spot, x 66, z 19):**
   - The boss spans z 11..27 and the nut z 13.5..24.5, so the nut is 7.5 mm below the split. The jack is wholly in the tray.
   - The plug's underside is 12 mm above the table.
   - The flat outer face around the hole is free to **r 13**. The limit is the split; there are no other openings on the back wall. A 9.5 AF socket (OD about 14) or a thin spanner fits.
   - Inside, the body can be held by hand with the lid off. The space above the jack is open (only lid-side parts are over it, and they leave with the lid).
6. **Wiring and soldering:**
   - Distance from the lug end to the Sparkle: about 20 mm in a straight line, and 31 mm routed to the Sparkle's front long edge (y 28.1) or 44 mm to its back long edge (y 47.8).
   - The exact D27 pad isn't in Adafruit's CAD. Check it on the board.
   - Suggested order:
     - solder the two leads (tip and ring tied together, plus sleeve) on the jack before fitting it;
     - fit the jack and tighten the nut from outside;
     - solder the D27/GND end with the Sparkle lifted out on a service loop of about 60 mm (it unclips from its hooks).
   - Nothing fixed (glued or printed in the tray) is above the envelope, so there is open sky with the lid off.
7. **Body offset tolerance.** At x 66 on the 3.0 plateau, the body can sit up to about 8 mm off-centre in x either way and still keep 3.0. In z there is no spare: the window is 2.5 mm tall, so the hole must be at z 17.5..20.
   - **Check the chosen part's body offset from the bushing in z.**
   - **Check its panel thickness range.** The boss makes the wall 3.0 mm thick; the back wall is 2.2 mm without it.

## Ergonomics (assumptions)
- The player faces the balafon, and the pod lead (x = 0 end) points toward the instrument.
- **With the box beside the player and its lead end forward:**
  - The long sides face sideways: y points to the player's right.
  - **On the player's left, the back wall (y = 52) faces the player.** On the player's right, the front wall faces the player, and the front has no spot.
  - So the back-wall jack faces the player when the box sits on the player's **left**.
  - In that case:
    - the charge end points behind the player;
    - the earbud cord leaves 66 mm from the lead end, at a right angle to the pod lead;
    - the cord exits at z 19, below a hand on the dial (dial axis at x 89.7, top of the lid at z 46).
- **If the box must sit on the player's right**, the back wall faces away. The cord then has to go round the charge end or over the lid past the dial hand.
  - The charge end would be the ergonomic choice there, but it is a no-tolerance near miss with no boss and a short body.
- **If the box sits in front of the player** with the lead end toward the instrument, the charge end faces the player and the back wall faces sideways. That is acceptable: the cord goes sideways toward one ear, away from the pod lead.
- **The OLED's reading side is a free choice.** `board/ui.py` builds the SSD1306 with no `rotation`, and displayio can set `rotation=180`. If the player sits on the back side, the text may need flipping. Check on the real panel.

## Ranked candidates

| rank | spot (hole centre) | half / wall | body | inside clearance (limit) | outside | wire to Sparkle | faces the player when | notes |
|---|---|---|---|---|---|---|---|---|
| **1** | **x 66 (58..74), z 19** | tray / back | 14w x 12h | **3.00** (lid lip 3.00, holder 3.3, USB-C link plug 3.5) | no openings on the wall; face free r 13; plug 12 above the table | ~20 straight / 31..44 routed | box on the player's left, lead end forward | widest margin; the body may sit ±8 off-centre in x; the USB-C plug lies under it (servicing: slide it out +x) |
| **2** | **x 66 (56..76), z 19.5** | tray / back | 12w x 14h (turned) | **2.50** (lid lip 2.5, USB-C plug 3.0, holder 3.3) | as rank 1 | ~22 / 33..46 | same | for a jack whose body is taller than it is wide |
| 3 | x 78..82, z 19 | tray / back | 14w x 12h | 2.40..1.73 (PowerBoost and its hooks) | as rank 1 | ~30..35 / 45..55 | same | clears the USB-C link plug in plan |
| 4 | x 34..54, z 19 | tray / back | 14w x 12h | 1.61..1.78 (Sparkle, its back hook, back-left magnet run) | as rank 1; at x < 40 the plug starts to approach the lead end (x 34: 34 mm from it) | shortest, ~10..15 | same | over the Sparkle, so the Sparkle can't lift out without unplugging the jack wires |
| 5 | y 28, z 22.5 | tray / charge end | 14w x 12h, **no boss, ≤ 17 deep** | 1.50 exactly (back-right column and cone, lid lip); slider finger 1.6, micro-USB cable 2.8 | sits between the slider and the charge cable | 68..88 | box in front of the player, or on the player's right | only if the magnets go in first and the jack fits a 2.2 mm wall; zero tolerance; the cord shares the end with the charge cable |
| - | anywhere | lid / any wall | - | impossible: cavity 11.8 tall, plus the lip and ring | - | - | - | - |
| - | anywhere | tray / front | - | holder 0.6 mm from the wall (x 19..97); everything else blocked | - | - | box on the player's right | no variant fits |
| - | anywhere | tray / lead end | - | pod lead, piezo, anchor, cones | - | - | never (faces the instrument) | worst ergonomically too |

**Best two:**
1. **Back wall, x ≈ 66, z 19, body 14w x 12h.**
   - It has the most clearance of any spot (3.0 mm on all sides), and the body can be ±8 mm off-centre along x.
   - Nothing else is on that wall, so the cord can't collide with the pod lead, the charge cable or the slider.
   - The nut is wholly in the tray, 7.5 mm below the split, and the face is free to r 13 for a wrench.
   - The wire to the Sparkle is short (~20..31 mm), and the space above is open for fitting and soldering.
   - It faces the player when the box sits on the player's left with its lead end pointing to the instrument.
2. **The same place turned 90° (x ≈ 66, z 19.5, 12w x 14h), with 2.5 mm clearance.**
   - Use it if the chosen jack's body is taller than it is wide.
   - Effectively there is one location. The second choice is about how the body is turned, not where it goes.
   - The only other wall that can work is the charge end, and only with no boss, a body of 17 mm or less, and the magnets fitted first. It is a fallback, not a candidate.

**Facts to confirm once the part is picked:**
- the body's offset from the bushing in z, since the window is only 2.5 mm;
- the maximum panel thickness: 2.2 mm with no boss, 3.0 with the boss;
- whether the jack has an anti-rotation tab, which needs a keyed boss or a 9.5 AF nut torqued against the boss;
- the total depth with the lugs bent.

---

# Jack survey output (box_sketch.py draft 5, enclosure/cad/survey_jack.py)

Envelope: hole r 3.25, nut/washer r 5.5 outside, boss r 8.0 x 0.8 proud inside, body 14 x 12 x 18 + 4 wire, plug r 7.0 x 25. Clearance 1.5 to parts / features / openings / outside keep-outs, 0.5 to cavity walls. Scan step 0.5 mm, grid 0.25 mm.

Lid, by arithmetic: lid cavity z 32.0..43.8 is 11.8 mm tall; a 12 mm body needs 12 + 2 x 0.5, and the dia-16 boss needs 16 between the split and the ceiling. The lid's lip / bridge ring also lines the wall from z 30.0 to 33.6.

Openings per wall (u along the wall, z):
- front (y=0): thumb notch u 50.0..68.0 z 29.5..32.0
- back (y=W): none
- lead end (x=0): pod-lead hole u 28.4..33.6 z 7.6..12.8; piezo sound holes u 11.6..19.2 z 4.6..12.1
- charge end (x=L): micro-USB port u 32.2..44.2 z 5.2..13.7; slider slot u 10.6..17.8 z 6.8..9.6

## front (y=0), body 14 wide x 12 tall

First failing check over the scan (count of positions): cavity z 8532, body 6107, split 5122, cavity side 2280

**No position fits.**

## front (y=0), body 12 wide x 14 tall (turned 90)

First failing check over the scan (count of positions): cavity z 9480, body 5771, split 4824, cavity side 1908, nut off flat 58

**No position fits.**

## back (y=W), body 14 wide x 12 tall

First failing check over the scan (count of positions): cavity z 8532, body 5252, split 5122, cavity side 2280, boss 437

| region | u range | z range | positions | best (u, z) | grid margin at best |
|---|---|---|---|---|---|
| 1 | 33.5..84.0 | 17.5..20.0 | 418 | (61.5, 19.0) | >= 2.0 |

## back (y=W), body 12 wide x 14 tall (turned 90)

First failing check over the scan (count of positions): cavity z 9480, body 5298, split 4824, cavity side 1908, boss 214, nut off flat 58

| region | u range | z range | positions | best (u, z) | grid margin at best |
|---|---|---|---|---|---|
| 1 | 32.5..85.0 | 18.5..20.0 | 259 | (63.0, 19.5) | >= 2.0 |

## lead end (x=0), body 14 wide x 12 tall

First failing check over the scan (count of positions): cavity z 3780, cavity side 2280, body 2015, split 1690

**No position fits.**

## lead end (x=0), body 12 wide x 14 tall (turned 90)

First failing check over the scan (count of positions): cavity z 4200, body 1943, cavity side 1908, split 1656, nut off flat 58

**No position fits.**

## charge end (x=L), body 14 wide x 12 tall

First failing check over the scan (count of positions): cavity z 3780, cavity side 2280, body 2015, split 1690

**No position fits.**

## charge end (x=L), body 12 wide x 14 tall (turned 90)

First failing check over the scan (count of positions): cavity z 4200, body 1943, cavity side 1908, split 1656, nut off flat 58

**No position fits.**

## Exact numbers at each region's best spot

### back (y=W), rot 0, region 1: centre (u 61.5, z 19.0); world [61.5, 49.8, 19.0]
- inside clearance 3.00; nearest: lid lip / bridge ring 3.00, 18650 in holder 3.30, USB-C plug (5 V link) 3.50, holder rail (back) 7.04
- boss to nearest openings on this wall: none on this wall
- plug to outside keep-outs: micro-USB plug + cable 50.36, thumb-notch finger 52.00
- wire, lug end to Sparkle PCB top (Manhattan): front edge 31, back edge 44 (straight line to nearest edge point 20)
- fixed things above the envelope up to the split (solder / install access): none (open sky)
- free radius round the hole on the outer face (to the face's flat edge, the split or the table, and openings): 13.0

### back (y=W), rot 90, region 1: centre (u 63.0, z 19.5); world [63.0, 49.8, 19.5]
- inside clearance 2.50; nearest: lid lip / bridge ring 2.50, USB-C plug (5 V link) 3.00, 18650 in holder 3.30, holder rail (back) 6.55
- boss to nearest openings on this wall: none on this wall
- plug to outside keep-outs: micro-USB plug + cable 48.93, thumb-notch finger 52.00
- wire, lug end to Sparkle PCB top (Manhattan): front edge 33, back edge 46 (straight line to nearest edge point 22)
- fixed things above the envelope up to the split (solder / install access): none (open sky)
- free radius round the hole on the outer face (to the face's flat edge, the split or the table, and openings): 12.5

## Clearance along each region (exact, every 4 mm in u at the region's best z)

- back (y=W) rot 0 region 1 (z 19.0): u 34: 1.61; u 46: 1.61; u 50: 1.61; u 54: 1.78; u 58: 3.00; u 62: 3.00; u 66: 3.00; u 70: 3.00; u 74: 3.00; u 78: 2.40; u 82: 1.73
- back (y=W) rot 90 region 1 (z 19.5): u 56: 2.50; u 60: 2.50; u 64: 2.50; u 68: 2.50; u 72: 2.50; u 76: 2.50

## Depth room per wall (body section only; boss, openings, outside keep-outs, one half, table all pass)

Max depth behind the boss (body + wire room) before the body comes within 1.5 of anything; full envelope needs 22.

| wall | body | positions passing frame + boss | max depth | at (u, z) | positions with depth >= 10 / 14 / 18 / 22 | boss-stage failures |
|---|---|---|---|---|---|---|
| front (y=0) | 14w x 12h | 0 | - | - | - | cavity z 8532, body 6107, split 5122, cavity side 2280 |
| front (y=0) | 12w x 14h | 0 | - | - | - | cavity z 9480, body 5771, split 4824, cavity side 1908, nut off flat 58 |
| back (y=W) | 14w x 12h | 1226 | 23 | (33.5, 19.0) | 479 / 418 / 418 / 418 | cavity z 8532, split 5122, body 4041, cavity side 2280 |
| back (y=W) | 12w x 14h | 1126 | 23 | (32.5, 20.0) | 335 / 259 / 259 / 259 | cavity z 9480, split 4824, body 4185, cavity side 1908 |
| lead end (x=0) | 14w x 12h | 0 | - | - | - | cavity z 3780, cavity side 2280, body 2015, split 1690 |
| lead end (x=0) | 12w x 14h | 0 | - | - | - | cavity z 4200, body 1943, cavity side 1908, split 1656, nut off flat 58 |
| charge end (x=L) | 14w x 12h | 0 | - | - | - | cavity z 3780, cavity side 2280, body 1911, split 1690, boss 76 |
| charge end (x=L) | 12w x 14h | 0 | - | - | - | cavity z 4200, cavity side 1908, body 1875, split 1656, nut off flat 58 |

## What blocks the full envelope at each wall's deepest spot (exact; 0.00 = overlap)

- back (y=W) rot 0 at (u 33.5, z 19.0), depth room 23: Sparkle Motion Mini 1.61, back-left tray magnet slot + insertion run 1.70, hook Sparkle back 2 1.78, lid lip / bridge ring 3.00; wire Manhattan to Sparkle front/back edge 14/28
- back (y=W) rot 90 at (u 32.5, z 20.0), depth room 23: Sparkle Motion Mini 1.61, back-left tray magnet slot + insertion run 1.67, lid lip / bridge ring 2.00, hook Sparkle back 2 3.06; wire Manhattan to Sparkle front/back edge 15/29

## Blockers per wall at frame-valid positions (full envelope, 14w x 12h, exact, 2 mm grid)

Share of frame-valid positions each thing blocks (within 1.5 mm), and the least-blocked spot.

- **front (y=0)** (400 positions): 18650 in holder 100%, lid lip / bridge ring 25%, outside thumb-notch finger 23%, holder rail (back) 18%, PowerBoost 1000C 14%, front-left column cone 14%, front-right column cone 14%, magnet 14%, front-left tray magnet slot + insertion run 12%, front-right tray magnet slot + insertion run 12%, hook PowerBoost front 1 11%, hook Sparkle front 1 10%, hook Sparkle front 2 10%, front-left magnet column (tray) 8%, front-right magnet column (tray) 8%, Piezo PS1240 8%, opening thumb notch 8%, Rotary encoder 5%, hook PowerBoost front 2 5%, switch cheek 5%, holder end stop (left) 4%, holder end stop (right) 4%, Slide switch 4%, piezo saddle 3%, zip-tie anchor 3%, switch block 2%, PowerBoost pin/post 2%
  - least blocked: (u 34, z 18) by 18650 in holder; nearest: 18650 in holder 0.00, front-left tray magnet slot + insertion run 2.53, hook Sparkle front 2 2.73, lid lip / bridge ring 4.00
- **back (y=W)** (400 positions): Sparkle Motion Mini 34%, PowerBoost 1000C 26%, lid lip / bridge ring 25%, USB-C plug (5 V link) 21%, Sparkle pin/post 14%, back-left column cone 14%, back-right column cone 14%, magnet 14%, hook Sparkle back 2 13%, pod-lead path (assumed) 12%, back-left tray magnet slot + insertion run 12%, back-right tray magnet slot + insertion run 12%, hook Sparkle back 1 12%, PowerBoost pin/post 12%, hook PowerBoost front 1 11%, hook Sparkle front 1 10%, hook Sparkle front 2 10%, hook PowerBoost left 10%, back-left magnet column (tray) 8%, back-right magnet column (tray) 8%, Rotary encoder 5%, hook PowerBoost front 2 5%, zip-tie anchor 3%
  - least blocked: (u 56, z 18) by nothing; nearest: USB-C plug (5 V link) 2.50, 18650 in holder 3.30, Sparkle Motion Mini 3.33, lid lip / bridge ring 4.00
- **lead end (x=0)** (136 positions): pod-lead path (assumed) 74%, outside pod lead + bend (outside) 74%, 18650 in holder 71%, Sparkle Motion Mini 56%, opening pod-lead hole 51%, Piezo PS1240 50%, outside piezo sound holes (outside) 49%, opening piezo sound holes 41%, front-left column cone 40%, magnet 40%, back-left column cone 38%, front-left tray magnet slot + insertion run 35%, back-left tray magnet slot + insertion run 35%, zip-tie anchor 33%, piezo saddle 32%, hook Sparkle front 1 29%, lid lip / bridge ring 25%, front-left magnet column (tray) 24%, back-left magnet column (tray) 24%, holder end stop (left) 15%, Sparkle pin/post 9%, hook Sparkle back 1 6%
  - least blocked: (u 10, z 14) by 18650 in holder, Piezo PS1240, front-left column cone, piezo saddle, opening piezo sound holes, outside piezo sound holes (outside); nearest: 18650 in holder 0.00, Piezo PS1240 0.00, front-left column cone 0.00, piezo saddle 0.00
- **charge end (x=L)** (136 positions): 18650 in holder 71%, outside slider finger 61%, PowerBoost 1000C 54%, opening micro-USB port 49%, outside micro-USB plug + cable 46%, Slide switch 42%, switch cheek 42%, front-right column cone 40%, magnet 40%, back-right column cone 38%, front-right tray magnet slot + insertion run 35%, back-right tray magnet slot + insertion run 35%, opening slider slot 31%, PowerBoost pin/post 28%, hook PowerBoost front 1 26%, hook PowerBoost front 2 26%, front-right magnet column (tray) 24%, back-right magnet column (tray) 24%, lid lip / bridge ring 22%, switch block 21%, holder end stop (right) 15%, Rotary encoder 8%
  - least blocked: (u 26, z 22) by 18650 in holder, back-right tray magnet slot + insertion run, front-right tray magnet slot + insertion run, lid lip / bridge ring, outside slider finger; nearest: 18650 in holder 0.00, back-right tray magnet slot + insertion run 0.00, front-right tray magnet slot + insertion run 0.00, lid lip / bridge ring 0.00

## Variants on the walls with no full-envelope spot (smaller / no boss, shorter body)

Boss r 6.5 = dia 13 boss; 'no boss' = plain 2.2 mm wall, the nut's dia 11 is the face footprint. Depth = body + wire room.

| variant | wall | body | regions (u range, z range, positions, best u/z, grid margin) |
|---|---|---|---|
| boss dia 13, depth 22 | front (y=0) | 14w x 12h | none (first fails: body 6698) |
| boss dia 13, depth 22 | front (y=0) | 12w x 14h | none (first fails: body 6368) |
| boss dia 13, depth 22 | lead end (x=0) | 14w x 12h | none (first fails: body 2210) |
| boss dia 13, depth 22 | lead end (x=0) | 12w x 14h | none (first fails: body 2144) |
| boss dia 13, depth 22 | charge end (x=L) | 14w x 12h | none (first fails: body 2210) |
| boss dia 13, depth 22 | charge end (x=L) | 12w x 14h | none (first fails: body 2144) |
| boss dia 13, depth 14 | front (y=0) | 14w x 12h | none (first fails: body 6698) |
| boss dia 13, depth 14 | front (y=0) | 12w x 14h | none (first fails: body 6368) |
| boss dia 13, depth 14 | lead end (x=0) | 14w x 12h | none (first fails: body 2210) |
| boss dia 13, depth 14 | lead end (x=0) | 12w x 14h | none (first fails: body 2144) |
| boss dia 13, depth 14 | charge end (x=L) | 14w x 12h | none (first fails: body 2210) |
| boss dia 13, depth 14 | charge end (x=L) | 12w x 14h | none (first fails: body 2144) |
| no boss, depth 14 | front (y=0) | 14w x 12h | none (first fails: body 7092) |
| no boss, depth 14 | front (y=0) | 12w x 14h | none (first fails: body 6766) |
| no boss, depth 14 | lead end (x=0) | 14w x 12h | none (first fails: body 2340) |
| no boss, depth 14 | lead end (x=0) | 12w x 14h | none (first fails: body 2278) |
| no boss, depth 14 | charge end (x=L) | 14w x 12h | none (first fails: body 2340) |
| no boss, depth 14 | charge end (x=L) | 12w x 14h | none (first fails: body 2278) |
| no boss, depth 10 | front (y=0) | 14w x 12h | none (first fails: body 7092) |
| no boss, depth 10 | front (y=0) | 12w x 14h | none (first fails: body 6766) |
| no boss, depth 10 | lead end (x=0) | 14w x 12h | none (first fails: body 2340) |
| no boss, depth 10 | lead end (x=0) | 12w x 14h | none (first fails: body 2278) |
| no boss, depth 10 | charge end (x=L) | 14w x 12h | none (first fails: body 2340) |
| no boss, depth 10 | charge end (x=L) | 12w x 14h | none (first fails: body 2278) |


## Charge end with the magnet insertion runs ignored (magnets fitted before the jack), exact, 1 mm / 0.5 mm grid

- boss r 8.0, 14w x 12h: nothing fits
- boss r 8.0, 12w x 14h: nothing fits
- boss r 6.5, 14w x 12h: max depth 2 mm (body + wire) at (u 29, z 22.0); nearest lid lip / bridge ring 1.50, back-right magnet column (tray) 1.50, back-right column cone 1.53; outside micro-USB plug + cable 1.91, slider finger 1.98; opening micro-USB port 2.40; wire Manhattan 83/101; above: open sky
- boss r 6.5, 12w x 14h: nothing fits
- boss r 0.0, 14w x 12h: max depth 17 mm (body + wire) at (u 28, z 22.5); nearest back-right column cone 1.50, back-right magnet column (tray) 1.50, lid lip / bridge ring 1.50; outside slider finger 1.60, micro-USB plug + cable 2.79; opening micro-USB port 4.25; wire Manhattan 68/88; above: open sky
- boss r 0.0, 12w x 14h: nothing fits

(survey_jack.py ran in 403 s)
