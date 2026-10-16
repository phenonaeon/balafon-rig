# Box survey: facts for draft 5 (section 1 "Box" of tasks/todo.md)

Source: `enclosure/cad/survey.py` (run from `enclosure/cad`, about 80 s). It runs the committed `box_sketch.py` (draft 4, ece1f21) in a scratch folder, so the repo's STL/GLB/fit report are not rewritten. Board meshes are used at full resolution. The full output is below the conclusions. Coordinates are world mm: x 0..118 runs from the pod-lead end to the switch / micro-USB end, y 0..52 runs from the front (holder side), floor top z 2.2, split z 32.0, lid inner face z 43.8.

Cross-checks: the free radii reproduce the numbers already in box_sketch.py (Sparkle underside 2.0 / 5.1 / 4.4 / 7.1, terminal-end holes about 0.2 mm from the terminal block). The best piezo spot was re-checked with exact booleans: no overlap there, while 2 mm to either side hits the cone or the anchor. The encoder clears the shell by exact boolean, with 0.21 mm to spare in plan at the right-hand columns.

## Conclusions

1. **PCB thickness.** Sparkle 1.99, PowerBoost 1.57, encoder #5880 **1.57** (measured with 16 rays each, spread 0.000), OLED 1.57. box_sketch uses PCB_T = 1.60 for every peg. Because of that, the Sparkle pegs stand only 1.01 mm proud instead of 1.4, and all the other pegs stand 1.43. Draft 5 should use each board's own thickness.
2. **Hole clearance.** The free radius is the largest stake head, post or pin collar that fits.

   | board | holes (world) | free r on the upper side | free r on the lower side |
   |---|---|---|---|
   | Sparkle | USB end (42.14, 45.26) / (42.14, 30.65) | 2.83 / 2.84 | **2.04** / 5.08 |
   | Sparkle | terminal end (16.74, 45.13) / (16.74, 30.72) | **0.23 / 0.18** (terminal block) | 4.41 / 7.12 |
   | PowerBoost | (110.69, 46.63) / (110.69, 28.85) / (79.32, 44.07) / (79.32, 30.93) | 2.55 / 2.29 / 2.96 / 2.31 | >15 / 8.9 / >15 / 7.2 |
   | Encoder | (82.54 or 102.86, 15.84 or 36.16) | 6.87..8.22 (lid side, posts) | **3.03..3.65** (stake side) |
   | OLED | (22.54 or 53.02, 12.03 or 39.97) | **2.35..2.59** (lid side, glass) | 4.72..7.46 (stake side) |

   - Sparkle terminal-end holes: no head of any kind fits above them, so they can only take a pin from below.
   - OLED: the lid-side radius limits its posts to r ≤ 2.35 (draft 4 uses 2.2).
   - Encoder: stake heads must stay within r 3.0.
3. **Snap hooks.** The table lists free intervals (a 5 mm hook fits anywhere inside them) and the room behind the beam for it to flex. Releasing a 0.7 mm lip needs about 0.9 mm of flex room.

   | board | edge (line) | free intervals | flex room |
   |---|---|---|---|
   | Sparkle | front, y 28.06 | **x 14.2..44.2 (whole edge)** | 1.26 (rail, x > 31) to 2.75 (x 14..19) |
   | Sparkle | back, y 47.80 | x 14.2..21.7, x 34.2..44.2 | **0.39: wall too close, the hook can't flex** |
   | Sparkle | left (terminal end) and right (USB-C + plug) | none | |
   | PowerBoost | front, y 26.34 | x 85.2..98.7, **x 106.2..113.2** | 1.04 (holder) / **3.54** |
   | PowerBoost | left, x 77.16 | **y 32.3..42.8** (between posts 3 and 4; the whole edge if the posts shrink) | **5+** |
   | PowerBoost | right, x 113.20 | y 26.3..33.3, y 41.8..48.8 | 1.00 / 0.23 (wall) |
   | PowerBoost | back | none: the wall is 0.6 mm away | |

   Good pairs:
   - Sparkle: two hooks on the front edge, plus the posts and pins. The back edge has no flex room.
   - PowerBoost: one hook on the left edge (y about 35..40) and one on the front edge (x about 106..113). Both have the most flex room.
   - Edges with less than 0.9 mm of flex room need the wall or rail moved, or a hook that releases differently.
4. **Lid boards.**
   - Encoder:
     - The PCB spans z 33.73 (lower face) to 35.30, so the lower face is **only 1.73 mm above the split**.
     - Room left below a stake: 1.4 mm stake leaves 0.33, 1.5 mm stake leaves 0.23.
     - Draft 4's peg tip is at 32.30.
     - The encoder's own pins and body already hang down to z 30.77 (1.23 mm below the split; x 80.06..105.34, y 14.33..33.35). The fit check passes, but nothing printed can go there.
   - OLED: the PCB spans z 40.18 to 41.75, which is 8.18 mm above the split, so it has plenty of room.
   - Below any lid-board hole, the nearest thing is at least 10.2 mm down: the holder top (z 23.51) under the front holes, and the PowerBoost or Sparkle under the back holes. A peg tip can't hit anything.
5. **Piezo.** Ranked spots, all checked with the body, the 3 mm saddle and the sound-hole disc:
   1. **Left end wall (x 2.2), centre y 15.4 (run y 13.9..16.6), resting on the floor (centre z 8.2).**
      - Margins: body 4.2, saddle 1.2, sound face 7.1 from the lead hole.
      - Hemmed in by the front-left cone (y < 13.9) and the zip-tie anchor (y > 16.6).
      - Also close to the holder's left lead stub (x 15..19, y 11.9..14.9, z 17.5..20.5). Wires aren't modelled.
   2. Left end wall, y 21.8..27.0, raised (bottom 9.65 above the floor, centre z 17.8). It sits above the anchor. Its sound-face margin to the lead hole is only 1.76.
   3. Back wall, x 48.8..94.9, centre z ≥ 19.6. It sits above the boards and needs a cantilevered saddle.
   4. Right end wall, y about 26.6, centre z 18.1. Margin only 0.03, so it is not recommended.
   - The front wall never fits a saddle: the holder sits 0.6 mm from it.
   - Moving the holder +1..+3 mm in x touches nothing. It only frees body-only spots on the front wall at x 12.1..15.0 (and loses x 103.7). **It frees no saddle spot, so the shift isn't worth it.**
6. **Magnet columns.**
   - Heights (all four corners):
     - Column bottom z 24.40, top z 39.60 (draft 4).
     - Cone tip z 9.05.
     - The lid column runs up to 43.8.
   - Slot bands:
     - The tray slot (25.3..30.5) leaves only **0.90 mm** of column floor. Lower the column bottom to 23.8 for 1.5 mm.
     - Lid slot: 33.5..38.7.
   - Tray slots: each corner's 90° fan pointing into the box works, 7 directions each, all one body, with at least 21 mm of room:

     | corner | directions |
     |---|---|
     | front-left | 0..90 |
     | front-right | 90..180 |
     | back-left | 270..360 |
     | back-right | 180..270 |

     The other 17 directions run into a wall or the corner round.
   - Lid slots:
     - **Left corners:** the same fans work (front-left 0..90, back-left 270..360). Room is at least 21 mm counting printed parts only. Counting the boards, the OLED limits it to 11.4..12.8 at 30..60° and 300..330°.
     - **Right corners: none.** Encoder posts 3 and 4 (r 2.6 at (102.86, 15.84) and (102.86, 36.16), z 35.3..43.8) and the encoder PCB (x up to 105.4, z 33.73..35.30) sit in the slot band. Only 135° (front-right) and 225° (back-right) survive, with 0.1 mm of room.
     - To open the 90° and 270° channels (along the right wall, 21 mm of room), the encoder and its posts must clear x 104.0, the channel edge. That means a shift of at least 1.5 mm in -x plus clearance (or slimmer or moved posts). Changing the lid slot height can't avoid them.
7. **Other facts.**
   - Overhangs past the PCB outline:
     - Sparkle USB-C: 1.06 mm over the x+ edge (y 33.5..42.4).
     - Terminal block: 0.13 mm over the x- edge.
     - PowerBoost micro-USB: 0.30 mm over the x+ edge (y 33.8..41.8).
     - OLED: a 0.48 mm sliver.
   - OLED PCB edge:
     - It has a flex-cable notch on its frame y- edge (world: the back side, y 37..42, x about 25..50.5), up to 5.1 mm deep.
     - At the hole corners the PCB edge is at frame y 0.5, so those holes are 2.06 mm from the edge.
   - The encoder PCB's rounded corner is **0.21 mm** from the right-hand magnet columns in plan.
   - Sparkle components hang 2.55 mm below its PCB (to z 3.65, 1.45 mm above the floor). The PowerBoost has nothing below its PCB.
   - The tallest parts on the tray boards: Sparkle at z 16.05 (terminal block), PowerBoost at z 12.57.

---

# Full survey output (box_sketch.py draft 4, generated by enclosure/cad/survey.py)

World axes: x 0..118 (left end = pod-lead wall, right end = switch / micro-USB wall), y 0..52 (front = holder side), z 0..46; floor top z=2.2, split z=32.0, lid inner face z=43.8.

## 1. PCB thickness and faces

| board | PCB t (mm) | measured | frame z faces | world lower face z | world upper face z | PCB outline (frame) | PCB outline (world) |
|---|---|---|---|---|---|---|---|
| Sparkle | 1.99 | 16 rays, spread 0.000 | 0.00..1.99 | 6.20 | 8.19 | x 0.01..30.47, y 0.00..19.74 | x 14.21..44.67, y 28.06..47.80 |
| PowerBoost | 1.57 | 16 rays, spread 0.000 | 0.00..1.57 | 6.20 | 7.77 | x 0.02..36.06, y 0.00..22.86 | x 77.16..113.20, y 26.34..49.20 |
| Encoder | 1.57 | 16 rays, spread 0.000 | 0.00..1.57 | 33.73 | 35.30 | x 0.00..25.40, y 0.00..25.40 | x 80.00..105.40, y 13.30..38.70 |
| OLED | 1.57 | 16 rays, spread 0.000 | 0.00..1.57 | 40.18 | 41.75 | x -0.00..35.56, y 0.48..33.02 | x 20.00..55.56, y 9.49..42.03 |

box_sketch.py uses PCB_T = 1.60 for every peg.

## 2. Mounting holes: world position and free radius

Free radius = horizontal distance from the hole centre to the nearest part (any part in `parts`, incl. the board's own components, excl. its PCB slab) within 0.05..3 mm above the upper PCB face (`up`) or below the lower face (`down`). Copper/silk thinner than 0.05 mm is ignored. `edge` = distance to the nearest PCB edge.

| board | hole (frame) | hole (world x, y) | dia | edge | free r up (nearest) | free r down (nearest) |
|---|---|---|---|---|---|---|
| Sparkle | (2.54, 2.54) | (42.14, 45.26) | 2.5 | 2.53 | 2.83 (Sparkle Motion Mini) | 2.04 (Sparkle Motion Mini) |
| Sparkle | (2.54, 17.15) | (42.14, 30.65) | 2.5 | 2.53 | 2.84 (Sparkle Motion Mini) | 5.08 (Sparkle Motion Mini) |
| Sparkle | (27.94, 2.67) | (16.74, 45.13) | 2.5 | 2.53 | 0.23 (Sparkle Motion Mini) | 4.41 (Sparkle Motion Mini) |
| Sparkle | (27.94, 17.08) | (16.74, 30.72) | 2.5 | 2.53 | 0.18 (Sparkle Motion Mini) | 7.12 (Sparkle Motion Mini) |
| PowerBoost | (2.53, 2.57) | (110.69, 46.63) | 2.5 | 2.51 | 2.55 (PowerBoost 1000C) | >15 |
| PowerBoost | (2.53, 20.35) | (110.69, 28.85) | 2.5 | 2.51 | 2.29 (PowerBoost 1000C) | 8.92 (Slide switch) |
| PowerBoost | (33.90, 5.13) | (79.32, 44.07) | 2.3 | 2.16 | 2.96 (PowerBoost 1000C) | >15 |
| PowerBoost | (33.90, 18.27) | (79.32, 30.93) | 2.3 | 2.16 | 2.31 (PowerBoost 1000C) | 7.23 (18650 in holder) |
| Encoder | (2.54, 2.54) | (82.54, 36.16) | 2.5 | 2.54 | 8.22 (Rotary encoder) | 3.03 (Rotary encoder) |
| Encoder | (2.54, 22.86) | (82.54, 15.84) | 2.5 | 2.54 | 6.87 (Rotary encoder) | 3.49 (Rotary encoder) |
| Encoder | (22.86, 2.54) | (102.86, 36.16) | 2.5 | 2.54 | 7.09 (Rotary encoder) | 3.23 (Rotary encoder) |
| Encoder | (22.86, 22.86) | (102.86, 15.84) | 2.5 | 2.54 | 8.22 (Rotary encoder) | 3.65 (Rotary encoder) |
| OLED | (2.54, 2.54) | (22.54, 39.97) | 2.5 | 2.06 | 2.59 (OLED 1.3in) | 7.17 (OLED 1.3in) |
| OLED | (2.54, 30.48) | (22.54, 12.03) | 2.5 | 2.54 | 2.35 (OLED 1.3in) | 4.72 (OLED 1.3in) |
| OLED | (33.02, 2.54) | (53.02, 39.97) | 2.5 | 2.06 | 2.59 (OLED 1.3in) | 7.46 (OLED 1.3in) |
| OLED | (33.02, 30.48) | (53.02, 12.03) | 2.5 | 2.54 | 2.35 (OLED 1.3in) | 5.28 (OLED 1.3in) |

(_t 35 s_)

## 3. Snap-hook spots (Sparkle, PowerBoost)

Hook = beam 1.4 mm thick standing 0.2 mm outside the PCB edge, from the floor (z 2.25) to 1.5 mm above the PCB top, plus a lip from the beam 0.7 mm in over the PCB top (z top+0.05..top+1.5), 5 mm wide. Segments slid along each edge in 0.5 mm steps; a segment is free when no triangle of any part, tray feature or wall/floor touches the beam or lip box (exact separating-axis test, plus inside-solid check).

| board | edge | edge line | edge span | free hook intervals (5 mm hook fits anywhere inside) | free if the board's own posts are ignored | beam alone free (no lip) |
|---|---|---|---|---|---|---|
| Sparkle | front (y-) | y = 28.06 | x 14.21..44.67 | x 14.2..44.2 | x 14.2..44.2 | x 14.2..44.2 |
| Sparkle | back (y+) | y = 47.80 | x 14.21..44.67 | x 14.2..21.7, x 34.2..44.2 | x 14.2..21.7, x 34.2..44.2 | x 14.2..44.2 |
| Sparkle | left (x-) | x = 14.21 | y 28.06..47.80 | none | none | y 28.1..47.6 |
| Sparkle | right (x+) | x = 44.67 | y 28.06..47.80 | none | none | none |
| PowerBoost | front (y-) | y = 26.34 | x 77.16..113.20 | x 85.2..98.7, x 106.2..113.2 | x 85.2..98.7, x 106.2..113.2 | x 85.2..113.2 |
| PowerBoost | back (y+) | y = 49.20 | x 77.16..113.20 | none | none | none |
| PowerBoost | left (x-) | x = 77.16 | y 26.34..49.20 | y 32.3..42.8 | y 26.3..48.8 | y 32.3..42.8 |
| PowerBoost | right (x+) | x = 113.20 | y 26.34..49.20 | y 26.3..33.3, y 41.8..48.8 | y 26.3..33.3, y 41.8..48.8 | y 26.3..33.8, y 41.8..48.8 |

What blocks each edge (span of blocked segment positions, segment start..start+5):

| board | edge | blocker | blocked span |
|---|---|---|---|
| Sparkle | back (y+) | Sparkle Motion Mini | x 17.2..38.7 |
| Sparkle | left (x-) | Sparkle Motion Mini | y 28.1..47.6 |
| Sparkle | right (x+) | USB-C plug (5 V link) | y 28.1..47.6 |
| Sparkle | right (x+) | Sparkle Motion Mini | y 28.6..47.1 |
| PowerBoost | front (y-) | holder rail (behind) | x 77.2..89.7 |
| PowerBoost | front (y-) | PowerBoost 1000C | x 94.2..110.7 |
| PowerBoost | back (y+) | wall/floor | x 77.2..113.2 |
| PowerBoost | back (y+) | PowerBoost 1000C | x 97.7..112.7 |
| PowerBoost | left (x-) | PowerBoost post 4 | y 26.3..36.8 |
| PowerBoost | left (x-) | PowerBoost post 3 | y 38.3..48.8 |
| PowerBoost | right (x+) | PowerBoost 1000C | y 28.8..46.3 |

Room behind the beam (outward from its outer face, over its full height) for it to flex while the board goes in; the lip needs about 0.9 mm (5 mm = capped):

| board | edge | free interval | least room in the interval (what) | most room (segment) |
|---|---|---|---|---|
| Sparkle | front (y-) | x 14.2..44.2 | 1.26 (holder rail (behind)) | 2.75 at x 14.2..19.2 |
| Sparkle | back (y+) | x 14.2..21.7 | 0.39 (wall/floor) | 0.39 at x 14.2..19.2 |
| Sparkle | back (y+) | x 34.2..44.2 | 0.39 (wall/floor) | 0.39 at x 34.2..39.2 |
| PowerBoost | front (y-) | x 85.2..98.7 | 1.04 (18650 in holder) | 1.04 at x 85.2..90.2 |
| PowerBoost | front (y-) | x 106.2..113.2 | 3.54 (switch block) | 3.54 at x 106.2..111.2 |
| PowerBoost | left (x-) | y 32.3..42.8 | 5.00 (-) | 5.00 at y 32.3..37.3 |
| PowerBoost | right (x+) | y 26.3..33.3 | 1.00 (wall/floor) | 1.00 at y 26.3..31.3 |
| PowerBoost | right (x+) | y 41.8..48.8 | 0.23 (wall/floor) | 1.00 at y 41.8..46.8 |

(_t 66 s_)

## 4. Lid boards (encoder, OLED)

| board | upper face z | lower face z | lower face - split | room below a stake of 1.4 / 1.5 mm, to split | draft-4 peg tip z | lowest point of the board's parts z | lowest point - split |
|---|---|---|---|---|---|---|---|
| Encoder | 35.30 | 33.73 | 1.73 | 0.33, 0.23 | 32.30 | 30.77 | -1.23 |
| OLED | 41.75 | 40.18 | 8.18 | 6.78, 6.68 | 38.75 | 37.22 | 5.22 |

What lies below each lid-board hole (ray straight down from just under the lower face; `r<=2.5` = highest hit of rays within 2.5 mm of the hole centre):

| board | hole (world) | below centre: z (what) | below r<=2.5: highest z (what) | vertical room (mm) |
|---|---|---|---|---|
| Encoder | (82.54, 36.16) | 7.77 (PowerBoost 1000C) | 8.62 (PowerBoost 1000C) | 25.11 |
| Encoder | (82.54, 15.84) | 23.51 (18650 in holder) | 23.51 (18650 in holder) | 10.22 |
| Encoder | (102.86, 36.16) | 7.77 (PowerBoost 1000C) | 8.77 (PowerBoost 1000C) | 24.96 |
| Encoder | (102.86, 15.84) | 2.20 (tray (any feature)) | 20.51 (18650 in holder) | 13.22 |
| OLED | (22.54, 39.97) | 9.19 (Sparkle Motion Mini) | 16.05 (Sparkle Motion Mini) | 24.13 |
| OLED | (22.54, 12.03) | 23.51 (18650 in holder) | 23.51 (18650 in holder) | 16.67 |
| OLED | (53.02, 39.97) | 9.50 (USB-C plug (5 V link)) | 9.50 (USB-C plug (5 V link)) | 30.68 |
| OLED | (53.02, 12.03) | 23.51 (18650 in holder) | 23.51 (18650 in holder) | 16.67 |

Other things under each lid board's PCB outline:

| lid board | thing under its footprint | its top z (sampled) | gap to lower face |
|---|---|---|---|
| Encoder | 18650 in holder | 23.51 | 10.22 |
| Encoder | PowerBoost 1000C | 12.57 | 21.16 |
| Encoder | PowerBoost post 4 | 9.20 | 24.53 |
| Encoder | holder rail (behind) | 6.20 | 27.53 |
| Encoder | holder end stop (right) | 5.20 | 28.53 |
| OLED | 18650 in holder | 23.51 | 16.67 |
| OLED | Sparkle Motion Mini | 16.05 | 24.13 |
| OLED | USB-C plug (5 V link) | 9.50 | 30.68 |
| OLED | Sparkle post 2 | 9.20 | 30.98 |
| OLED | holder rail (behind) | 6.20 | 33.98 |

(_t 70 s_)

_(point clouds: 1663087 points, 74 s)_

## 5. Piezo (11.9 dia x 6.53) on its side, face against a tray wall

Body = cylinder r 5.95, axis normal to the wall, from 0.05 to 6.53 mm in from the inner wall face; must miss everything (parts, tray features, other walls / corner rounds, lid lip). Saddle envelope = r 8.95, 0.05..8.03 mm in (3 mm round, 1.5 mm behind), clipped at the floor; must miss parts, tray features (posts, cones, columns, rails, anchor, switch pocket) and the lid; it may fuse with walls / floor. Face = the r 5.95 disc on the wall where sound holes go; it must miss the wall cut-outs (lead hole, thumb notch, micro-USB, slider). Grid 0.1 mm; `u` = x along front/back walls, y along end walls; `dz` = piezo bottom above the floor top.

| wall | dz | centre z | body fits, centre u in | body + saddle + sound holes fit, centre u in |
|---|---|---|---|---|
| front (y=2.2) | 0.00 | 8.15 | 10.5..12.0, 103.7..103.8 | none |
| front (y=2.2) | 1.00 | 9.15 | 10.9..12.7, 103.0..103.8 | none |
| front (y=2.2) | 2.00 | 10.15 | 11.7..13.0, 102.7..103.8 | none |
| front (y=2.2) | 3.00 | 11.15 | 12.4..13.0, 102.7..103.8 | none |
| front (y=2.2) | 5.00 | 13.15 | 102.7..103.9 | none |
| front (y=2.2) | 8.00 | 16.15 | none | none |
| front (y=2.2) | 12.00 | 20.15 | none | none |
| back (y=49.8) | 0.00 | 8.15 | none | none |
| back (y=49.8) | 1.00 | 9.15 | none | none |
| back (y=49.8) | 2.00 | 10.15 | none | none |
| back (y=49.8) | 3.00 | 11.15 | none | none |
| back (y=49.8) | 5.00 | 13.15 | none | none |
| back (y=49.8) | 8.00 | 16.15 | 37.2..101.5 | none |
| back (y=49.8) | 12.00 | 20.15 | 26.1..98.3 | 29.7..37.4, 46.7..94.6 |
| left end (x=2.2) | 0.00 | 8.15 | 10.6..19.6 | 13.9..16.6 |
| left end (x=2.2) | 1.00 | 9.15 | 10.9..19.8 | 14.7..16.7 |
| left end (x=2.2) | 2.00 | 10.15 | 11.7..20.3 | 15.6..17.0 |
| left end (x=2.2) | 3.00 | 11.15 | 12.4..21.0 | 16.3..17.4 |
| left end (x=2.2) | 5.00 | 13.15 | 14.1..24.7, 37.3..37.9 | 17.9..18.7 |
| left end (x=2.2) | 8.00 | 16.15 | 16.5..35.5 | 20.4..24.5 |
| left end (x=2.2) | 12.00 | 20.15 | 19.8..32.3 | 23.4..28.6 |
| right end (x=115.8) | 0.00 | 8.15 | none | none |
| right end (x=115.8) | 1.00 | 9.15 | none | none |
| right end (x=115.8) | 2.00 | 10.15 | none | none |
| right end (x=115.8) | 3.00 | 11.15 | none | none |
| right end (x=115.8) | 5.00 | 13.15 | none | none |
| right end (x=115.8) | 8.00 | 16.15 | 24.1..32.6 | none |
| right end (x=115.8) | 12.00 | 20.15 | 19.8..32.3 | 23.4..28.6 |

Holder moved +x (holder, its stubs, rail and end stops together): centre positions it frees or loses, compared with no shift:

| holder shift | wall | dz | check | newly free centre u | no longer free |
|---|---|---|---|---|---|
| +1 | front (y=2.2) | 0.00 | body only | 12.1..13.0 | 103.7..103.8 |
| +1 | front (y=2.2) | 1.00 | body only | 12.8..13.7 | 103.0..103.8 |
| +1 | front (y=2.2) | 2.00 | body only | 13.1..14.0 | 102.7..103.6 |
| +1 | front (y=2.2) | 3.00 | body only | 13.1..14.0 | 102.7..103.6 |
| +1 | front (y=2.2) | 5.00 | body only | 14.0..14.0 | 102.7..103.6 |
| +2 | front (y=2.2) | 0.00 | body only | 12.1..14.0 | 103.7..103.8 |
| +2 | front (y=2.2) | 1.00 | body only | 12.8..14.7 | 103.0..103.8 |
| +2 | front (y=2.2) | 2.00 | body only | 13.1..15.0 | 102.7..103.8 |
| +2 | front (y=2.2) | 3.00 | body only | 13.1..15.0 | 102.7..103.8 |
| +2 | front (y=2.2) | 5.00 | body only | 14.0..15.0 | 102.7..103.9 |
| +3 | front (y=2.2) | 0.00 | body only | 12.1..15.0 | 103.7..103.8 |
| +3 | front (y=2.2) | 1.00 | body only | 12.8..15.7 | 103.0..103.8 |
| +3 | front (y=2.2) | 2.00 | body only | 13.1..16.0 | 102.7..103.8 |
| +3 | front (y=2.2) | 3.00 | body only | 13.1..16.0 | 102.7..103.8 |
| +3 | front (y=2.2) | 5.00 | body only | 14.0..16.0 | 102.7..103.9 |

| holder shift | shifted holder / stubs / rails then touch |
|---|---|
| +1 | nothing |
| +2 | nothing |
| +3 | nothing |

Ranked candidates (lowest dz first, then margin; margins are extra clearance beyond the body / saddle / face radius):

| holder shift | wall | lowest dz | centre u run at that dz | best u | centre z | body margin | saddle margin | sound-face margin to cut-outs |
|---|---|---|---|---|---|---|---|---|
| +0 | left end (x=2.2) | 0.05 | 13.9..16.6 | 15.40 | 8.20 | 4.19 | 1.19 | 7.14 |
| +0 | left end (x=2.2) | 1.35 | 15.0..16.8 | 16.00 | 9.50 | 3.82 | 0.82 | 6.45 |
| +0 | left end (x=2.2) | 6.75 | 19.4..20.9 | 20.00 | 14.90 | 3.50 | 0.50 | 3.37 |
| +0 | back (y=49.8) | 9.25 | 74.5..74.8 | 74.60 | 17.40 | 3.09 | 0.09 | inf |
| +0 | back (y=49.8) | 9.55 | 91.4..92.2 | 91.70 | 17.70 | 3.08 | 0.08 | inf |
| +0 | left end (x=2.2) | 9.65 | 21.8..27.0 | 24.00 | 17.80 | 4.76 | 1.76 | 1.76 |
| +0 | back (y=49.8) | 9.65 | 82.8..82.9 | 82.90 | 17.80 | 3.03 | 0.03 | inf |
| +0 | right end (x=115.8) | 9.95 | 26.6..26.8 | 26.60 | 18.10 | 3.03 | 0.03 | 1.17 |
| +0 | back (y=49.8) | 11.45 | 48.8..94.9 | 84.30 | 19.60 | 4.45 | 1.45 | inf |
| +0 | back (y=49.8) | 11.75 | 35.6..36.2 | 36.00 | 19.90 | 3.10 | 0.07 | inf |
| +0 | back (y=49.8) | 11.85 | 34.9..36.7 | 35.90 | 20.00 | 3.17 | 0.17 | inf |
| +3 | left end (x=2.2) | 0.05 | 13.9..16.6 | 15.40 | 8.20 | 4.19 | 1.19 | 7.14 |
| +3 | left end (x=2.2) | 1.35 | 15.0..16.8 | 16.00 | 9.50 | 3.82 | 0.82 | 6.45 |
| +3 | left end (x=2.2) | 6.75 | 19.4..20.9 | 20.00 | 14.90 | 3.50 | 0.50 | 3.37 |
| +3 | back (y=49.8) | 9.25 | 74.5..74.8 | 74.60 | 17.40 | 3.09 | 0.09 | inf |
| +3 | back (y=49.8) | 9.55 | 91.4..92.2 | 91.70 | 17.70 | 3.08 | 0.08 | inf |
| +3 | left end (x=2.2) | 9.65 | 21.8..27.0 | 24.00 | 17.80 | 4.76 | 1.76 | 1.76 |
| +3 | back (y=49.8) | 9.65 | 82.8..82.9 | 82.90 | 17.80 | 3.03 | 0.03 | inf |
| +3 | right end (x=115.8) | 9.95 | 26.6..26.8 | 26.60 | 18.10 | 3.03 | 0.03 | 1.17 |
| +3 | back (y=49.8) | 11.45 | 48.8..94.9 | 84.30 | 19.60 | 4.45 | 1.45 | inf |
| +3 | back (y=49.8) | 11.75 | 35.6..36.2 | 36.00 | 19.90 | 3.10 | 0.07 | inf |
| +3 | back (y=49.8) | 11.85 | 34.9..36.7 | 35.90 | 20.00 | 3.17 | 0.17 | inf |

(_t 76 s_)

## 6. Magnet columns and slot channels

| corner | centre (x, y) | column r | column bottom z (tray) | column top z (draft 4) | cone tip z | tray slot z | column floor under the tray slot | lid slot z | lid column runs up to z |
|---|---|---|---|---|---|---|---|---|---|
| front-left | (8.85, 8.85) | 6.65 | 24.40 | 39.60 | 9.05 | 25.30..30.50 | 0.90 | 33.50..38.70 | 43.80 |
| front-right | (109.15, 8.85) | 6.65 | 24.40 | 39.60 | 9.05 | 25.30..30.50 | 0.90 | 33.50..38.70 | 43.80 |
| back-left | (8.85, 43.15) | 6.65 | 24.40 | 39.60 | 9.05 | 25.30..30.50 | 0.90 | 33.50..38.70 | 43.80 |
| back-right | (109.15, 43.15) | 6.65 | 24.40 | 39.60 | 9.05 | 25.30..30.50 | 0.90 | 33.50..38.70 | 43.80 |

The tray slot needs the column bottom at or below z 24.40 for the same 0.9 mm under it, or 23.80 for 1.5 mm.

Channel = 10.3 mm wide, 5.2 mm tall, from the column centre along the direction (0 deg = +x, 90 deg = +y), in each slot band. `exit` = where the channel leaves the column (own column / cone / lid column material); `walls` = the channel inside the column reaches a wall (or the corner round); `cut` = something else inside the channel rectangle before the exit; `room` = free run beyond the exit before the first obstacle (printed: tray / lid features, lip / bridge ring, walls; parts: boards, holder...), measured on the channel's full width and the slot's height. One-body check = the half (draft-4 shell without pockets) minus the slot (r 5.15 disc + channel to exit + 0.5) is still one piece.

Directions whose channel stays clear of the walls (every other 15-deg direction runs into a wall or the corner round inside the column):

| corner | half | dir (deg) | exit (mm) | printed feature cut | room beyond exit, printed only (first) | room incl. parts (first) | one body | usable |
|---|---|---|---|---|---|---|---|---|
| front-left | tray | 0 | 6.65 | - | 87.0 (column front-right) | 87.0 (column front-right) | 1 body | OK |
| front-left | tray | 15 | 6.64 | - | 92.8 (column back-right) | 92.8 (column back-right) | 1 body | OK |
| front-left | tray | 30 | 6.64 | - | 63.6 (lid lip + bridge ring) | 63.6 (lid lip + bridge ring) | 1 body | OK |
| front-left | tray | 45 | 6.65 | - | 44.2 (lid lip + bridge ring) | 44.2 (lid lip + bridge ring) | 1 body | OK |
| front-left | tray | 60 | 6.64 | - | 36.1 (lid lip + bridge ring) | 36.1 (lid lip + bridge ring) | 1 body | OK |
| front-left | tray | 75 | 6.64 | - | 21.0 (column back-left) | 21.0 (column back-left) | 1 body | OK |
| front-left | tray | 90 | 6.65 | - | 21.0 (column back-left) | 21.0 (column back-left) | 1 body | OK |
| front-left | lid | 0 | 6.65 | - | 65.2 (encoder post 1) | 65.2 (encoder post 1) | 1 body | OK |
| front-left | lid | 15 | 6.64 | - | 70.2 (encoder post 2) | 37.7 (OLED 1.3in) | 1 body | OK |
| front-left | lid | 30 | 6.63 | - | 65.7 (lid lip + bridge ring) | 12.8 (OLED 1.3in) | 1 body | OK |
| front-left | lid | 45 | 6.65 | - | 45.8 (lid lip + bridge ring) | 11.5 (OLED 1.3in) | 1 body | OK |
| front-left | lid | 60 | 6.63 | - | 37.5 (lid lip + bridge ring) | 11.4 (OLED 1.3in) | 1 body | OK |
| front-left | lid | 75 | 6.63 | - | 21.0 (column back-left) | 21.0 (column back-left) | 1 body | OK |
| front-left | lid | 90 | 6.65 | - | 21.0 (column back-left) | 21.0 (column back-left) | 1 body | OK |
| front-right | tray | 90 | 6.65 | - | 21.0 (column back-right) | 21.0 (column back-right) | 1 body | OK |
| front-right | tray | 105 | 6.64 | - | 21.0 (column back-right) | 21.0 (column back-right) | 1 body | OK |
| front-right | tray | 120 | 6.64 | - | 36.1 (lid lip + bridge ring) | 36.1 (lid lip + bridge ring) | 1 body | OK |
| front-right | tray | 135 | 6.65 | - | 44.2 (lid lip + bridge ring) | 44.2 (lid lip + bridge ring) | 1 body | OK |
| front-right | tray | 150 | 6.64 | - | 63.7 (lid lip + bridge ring) | 63.7 (lid lip + bridge ring) | 1 body | OK |
| front-right | tray | 165 | 6.64 | - | 92.8 (column back-left) | 92.8 (column back-left) | 1 body | OK |
| front-right | tray | 180 | 6.65 | - | 87.0 (column front-left) | 87.0 (column front-left) | 1 body | OK |
| front-right | lid | 90 | 6.65 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (Rotary encoder) | - | no |
| front-right | lid | 105 | 6.64 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (Rotary encoder) | - | no |
| front-right | lid | 120 | 6.64 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (encoder post 3) | - | no |
| front-right | lid | 135 | 6.65 | - | 0.1 (encoder post 3) | 0.1 (encoder post 3) | 1 body | OK |
| front-right | lid | 150 | 6.64 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (Rotary encoder) | - | no |
| front-right | lid | 165 | 6.64 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (Rotary encoder) | - | no |
| front-right | lid | 180 | 6.65 | encoder post 3 | 0.0 (encoder post 3) | 0.0 (Rotary encoder) | - | no |
| back-left | tray | 0 | 6.65 | - | 87.0 (column back-right) | 87.0 (column back-right) | 1 body | OK |
| back-left | tray | 270 | 6.65 | - | 21.0 (column front-left) | 21.0 (column front-left) | 1 body | OK |
| back-left | tray | 285 | 6.64 | - | 21.0 (column front-left) | 21.0 (column front-left) | 1 body | OK |
| back-left | tray | 300 | 6.64 | - | 36.1 (lid lip + bridge ring) | 36.1 (lid lip + bridge ring) | 1 body | OK |
| back-left | tray | 315 | 6.65 | - | 44.2 (lid lip + bridge ring) | 44.2 (lid lip + bridge ring) | 1 body | OK |
| back-left | tray | 330 | 6.64 | - | 63.7 (lid lip + bridge ring) | 63.7 (lid lip + bridge ring) | 1 body | OK |
| back-left | tray | 345 | 6.64 | - | 92.8 (column front-right) | 92.8 (column front-right) | 1 body | OK |
| back-left | lid | 0 | 6.65 | - | 65.2 (encoder post 2) | 65.2 (encoder post 2) | 1 body | OK |
| back-left | lid | 270 | 6.65 | - | 21.0 (column front-left) | 21.0 (column front-left) | 1 body | OK |
| back-left | lid | 285 | 6.64 | - | 21.0 (column front-left) | 21.0 (column front-left) | 1 body | OK |
| back-left | lid | 300 | 6.64 | - | 37.3 (lid lip + bridge ring) | 11.4 (OLED 1.3in) | 1 body | OK |
| back-left | lid | 315 | 6.65 | - | 45.9 (lid lip + bridge ring) | 11.5 (OLED 1.3in) | 1 body | OK |
| back-left | lid | 330 | 6.64 | - | 65.8 (lid lip + bridge ring) | 12.8 (OLED 1.3in) | 1 body | OK |
| back-left | lid | 345 | 6.64 | - | 70.2 (encoder post 1) | 37.7 (OLED 1.3in) | 1 body | OK |
| back-right | tray | 180 | 6.65 | - | 87.0 (column back-left) | 87.0 (column back-left) | 1 body | OK |
| back-right | tray | 195 | 6.64 | - | 92.8 (column front-left) | 92.8 (column front-left) | 1 body | OK |
| back-right | tray | 210 | 6.64 | - | 63.7 (lid lip + bridge ring) | 63.7 (lid lip + bridge ring) | 1 body | OK |
| back-right | tray | 225 | 6.65 | - | 44.2 (lid lip + bridge ring) | 44.2 (lid lip + bridge ring) | 1 body | OK |
| back-right | tray | 240 | 6.64 | - | 36.1 (lid lip + bridge ring) | 36.1 (lid lip + bridge ring) | 1 body | OK |
| back-right | tray | 255 | 6.64 | - | 21.0 (column front-right) | 21.0 (column front-right) | 1 body | OK |
| back-right | tray | 270 | 6.65 | - | 21.0 (column front-right) | 21.0 (column front-right) | 1 body | OK |
| back-right | lid | 180 | 6.65 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (Rotary encoder) | - | no |
| back-right | lid | 195 | 6.64 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (Rotary encoder) | - | no |
| back-right | lid | 210 | 6.64 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (Rotary encoder) | - | no |
| back-right | lid | 225 | 6.65 | - | 0.1 (encoder post 4) | 0.1 (encoder post 4) | 1 body | OK |
| back-right | lid | 240 | 6.64 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (encoder post 4) | - | no |
| back-right | lid | 255 | 6.64 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (Rotary encoder) | - | no |
| back-right | lid | 270 | 6.65 | encoder post 4 | 0.0 (encoder post 4) | 0.0 (Rotary encoder) | - | no |

Summary. `room` = free run past the column on the full channel width and slot height; a magnet (10 mm) laid in front of the mouth needs about 10.3 mm. Printed-only room applies if magnets go in before the boards.

| corner | half | usable (no wall / printed cut, one body) | ...with >= 10.3 mm printed-only room | ...with >= 10.3 mm room incl. parts | directions that hit a wall |
|---|---|---|---|---|---|
| front-left | tray | 0, 15, 30, 45, 60, 75, 90 | 0, 15, 30, 45, 60, 75, 90 | 0, 15, 30, 45, 60, 75, 90 | 105, 120, 135, 150, 165, 180, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345 |
| front-left | lid | 0, 15, 30, 45, 60, 75, 90 | 0, 15, 30, 45, 60, 75, 90 | 0, 15, 30, 45, 60, 75, 90 | 105, 120, 135, 150, 165, 180, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345 |
| front-right | tray | 90, 105, 120, 135, 150, 165, 180 | 90, 105, 120, 135, 150, 165, 180 | 90, 105, 120, 135, 150, 165, 180 | 0, 15, 30, 45, 60, 75, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345 |
| front-right | lid | 135 | none | none | 0, 15, 30, 45, 60, 75, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345 |
| back-left | tray | 0, 270, 285, 300, 315, 330, 345 | 0, 270, 285, 300, 315, 330, 345 | 0, 270, 285, 300, 315, 330, 345 | 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180, 195, 210, 225, 240, 255 |
| back-left | lid | 0, 270, 285, 300, 315, 330, 345 | 0, 270, 285, 300, 315, 330, 345 | 0, 270, 285, 300, 315, 330, 345 | 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180, 195, 210, 225, 240, 255 |
| back-right | tray | 180, 195, 210, 225, 240, 255, 270 | 180, 195, 210, 225, 240, 255, 270 | 180, 195, 210, 225, 240, 255, 270 | 0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 285, 300, 315, 330, 345 |
| back-right | lid | 225 | none | none | 0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 285, 300, 315, 330, 345 |

(_t 83 s_)

## 7. Other facts

Parts of each board that reach past its PCB outline (vertices more than 0.05 mm outside; world coords):

| board | side | max overhang | along | z range |
|---|---|---|---|---|
| Sparkle | x- | 0.13 | y 30.90..44.90 | 7.80..16.05 |
| Sparkle | x+ | 1.06 | y 33.49..42.43 | 8.18..11.39 |
| PowerBoost | x+ | 0.30 | y 33.77..41.77 | 7.52..10.52 |
| OLED | y+ | 0.48 | x 21.36..54.20 | 40.18..41.75 |

Peg length vs real PCB thickness (box_sketch uses PCB_T = 1.60, STAKE = 1.40):

| board | peg at | peg sticks out past the far PCB face (mm) | post r |
|---|---|---|---|
| Sparkle | (42.14, 45.26) | 1.01 | 1.90 |
| Sparkle | (42.14, 30.65) | 1.01 | 2.60 |
| Sparkle | (16.74, 45.13) | -0.59 | 2.60 |
| PowerBoost | (110.69, 46.63) | 1.43 | 2.60 |
| PowerBoost | (110.69, 28.85) | 1.43 | 2.60 |
| PowerBoost | (79.32, 44.07) | 1.43 | 2.60 |
| PowerBoost | (79.32, 30.93) | 1.43 | 2.60 |
| Encoder | all 4 | 1.43 | 2.6 |
| OLED | all 4 | 1.43 | 2.2 |

- Encoder parts below its PCB: z 30.77..33.68, x 80.06..105.34, y 14.33..33.35 (the lowest 1.23 mm hang below the split).
- Sparkle: highest part z 16.05 (7.86 above the PCB top), lowest z 3.65 (2.55 below the PCB bottom; floor top 2.20).
- PowerBoost: highest part z 12.57 (4.80 above the PCB top), lowest z 6.20 (0.00 below the PCB bottom; floor top 2.20).
- Encoder PCB (rounded corner) in plan is 0.21 mm from the back-right magnet column (r 6.65); the column runs past the board's z.
- OLED PCB (rounded corner) in plan is 4.86 mm from the front-left magnet column (r 6.65); the column runs past the board's z.
- OLED PCB outline (frame) starts at y 0.48 although the model starts at y -0.00 (the model has a sliver there; the PCB also has a flex-cable notch in that edge, frame x ~5..30.5, up to y ~5.1); holes at frame y 2.54 are therefore 2.06 mm from that PCB edge.
- Pod-lead hole: left wall, y 31.0, z 10.2, r 2.6. Zip-tie anchor x 4.2..9.2, y 25.5..36.5, z up to 7.2.
- Holder box x 19.00..96.70, y 2.80..23.70, z 2.25..23.51; lead stubs x 15.00..19.00 and 96.70..100.70.

_total 83 s_
