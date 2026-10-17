# Control box: clean-sheet requirements (2026-10-16)

Everything about the box is open: shape, size, split, closure, layout and fastening. The current draft 6 (`enclosure/cad/box_sketch.py`, 118 × 55 × 46 clamshell) grew by patching. Use it only as a source of measured part data, not as a starting layout.

## User decisions (do not change; quoted with dates)
- "no battery door perse, one clam" (2026-10-12): **one clamshell**; opening it is how the cell gets swapped. **No hatch.**
- "clamshell should use magnets for stay-closed" (2026-10-13); "i hate plastic on plastic latches" (2026-10-17): **magnetic closure, no plastic latches or snap catches.**
- "wedge" (2026-10-16), "That is not a wedge" (2026-10-17): **a true wedge**, one continuous sloped top face from a low front edge to a high back edge (UI on the slope). No step, no flat deck.
- Box sits on the player's **right**; **all I/O on the right end**, away from the instrument (2026-10-16). The pod lead runs right, under the instrument's right corner, up to the back-right corner (pod 1 = highest blade).
- Power toggle: "don't worry about my knee, just put it where it fits well" (2026-10-17).
- "never screw/drill into the instrument" (screws inside the box are fine).
- "everything in the box design is changeable"; size is not sacred; elegant and simple (2026-10-16/17).
- Parts chosen: Switchcraft 35RM3LS earbud jack, #5993 USB-C (plain 5 V, durable), TB3M mini-XLR pod lead, E-Switch locking toggle, no piezo, polyfuse 5 V feed (2026-10-16).
- Acid test (`tasks/acid_verdict.md`, 2026-10-17): its design defects A1–A16 and check-harness defects B1–B9 must be addressed.

## What it does
A control box sits beside a seated balafon player. It:
- drives 12 LED pods through a 500 mm lead
- has one dial (turn / press) and a small screen
- clicks the beat into an earbud (or a small piezo)
- runs about 9 h on a swappable 18650 cell and charges over USB-C

## Parts (measured from Adafruit/maker CAD or datasheets; † = measure on arrival)
| Part | Size (mm) | Interfaces / notes |
|---|---|---|
| Adafruit Mini Sparkle Motion #6314 (ESP32) | PCB 31.5 × 19.75 × 2.0; underside parts to 1.45 below; terminal block 4-pos about 12.4 tall at one end; USB-C at the other end (sticks out 1.06) | 4 × Ø2.5 holes (2.54,2.54)(2.54,17.15)(27.94,2.67)(27.94,17.08). The terminal-end holes are 0.2 mm from the terminal block. Terminals: 5V, D32 (pods), D33 (piezo), GND. Pads: D27 (earbud), D14 (LBO), TX, RX, D13 (JST). STEMMA QT I2C. Powered by 5 V into its USB-C (keeps its 4 A PTC), now via the #5978 USB-C *plug* breakout (24.1 × 14.3 × 3.1), which costs about 25 mm of length; alternatives are open (see Questions) |
| Adafruit PowerBoost 1000C | PCB 36.4 × 22.86 × 1.57; 6.4 tall total; nothing on the underside | Holes Ø2.5 (2.53,2.57)(2.53,20.35), Ø2.3 (33.9,5.13)(33.9,18.27). Pads: BAT/GND (cell), **USB** (charger input, 5 V only), 5Vo/GND, EN (switch to GND = off), LBO (open drain to BAT; through a 1N4148 to D14). Micro-USB on board, no longer used. Charges at 1 A while running (load sharing). Charging + playing ≈ 1.5 W of heat |
| 18650 cell (Samsung 35E protected button-top, ~Ø18.6 × 69.5) in MPD BH-18650-W holder | holder 77.7 × 20.9 × 21.31; 150 mm leads leave both ends near the top | User requirement: **swappable** (holder, no tools beyond opening the box), **built in**. Glue/tape mount per MPD |
| Rotary encoder #5880 (seesaw I2C, 0x36) | PCB 25.4 × 25.4 × 1.57; plain 6 mm D-shaft. In draft 6 the board sits 8.5 below the lid's inner face, the shaft stands 10.7 above the lid, and parts hang to about 13 below the lid's inner face | 4 × Ø2.5 holes on a 20.32 square. No panel nut. Takes knob torque and push |
| OLED #938 1.3" 128×64 | PCB 35.56 × 33.02 × 1.57; glass 34.4 × 23 × 2 on one face (y 5.13..28.13); 2 STEMMA QT sockets about 3 tall on the other face | 4 × Ø2.5 holes at (2.54|33.02, 2.54|30.48), outside the glass. Read at arm's length by a seated player |
| Earbud jack: Switchcraft 35RM3LS (**wear part**) | Ø10.1 hole; flange Ø12.7 × 1.8 inside; Ø8.4 body; 24–27 deep behind the panel incl. lugs; 3/8"-32 thread 7.1 (max panel about 3.5†); hex nut about 12.7 A/F + washer outside | Rear mount: flange + O-ring inside, nut outside. Anti-rotation by ribs. Needs a Ø20 socket zone and a Ø14 × 25 plug zone outside. Right-angle earbud plug |
| USB-C charge port: Adafruit #5993 vertical breakout (**wear part**) | board 30.5 × 15.2; connector stands about 9.5† above the board, centred; 4 × Ø2.5 holes on 25.40 × 10.16 | Includes 5.1 k on CC1 and CC2. Retention: the shell goes through a close slot (9.25 × 3.45) with a printed sleeve gripping about 6 mm; the board sits flat on 4 posts; recess the mouth 1 mm in a chamfered pocket. Straight cable, port on an end face. TVS SA5.0A across VBUS/GND. VBUS → PowerBoost USB pad. Never use both USB inputs at once |
| Power switch (E-Switch EG1218 slide) | body 11.6 × 4 × 5.4 + 2 mm slider | Switches PowerBoost EN to GND. It's a wear part too; alternatives are open |
| Piezo TDK PS1240 | Ø12.2 × 6.5 + 2 pins (5 mm pitch) | Optional now that the earbud exists. Sound needs an opening |
| Pod lead: 3-core 22 AWG cable (CC3-22), 500 mm, to pod 1 (JST SH) (**wear part**) | about Ø4–5 | Today it's a hard-wired cable with a zip-tie anchor. Open question: make it detachable with a panel connector |
| Small parts | 1000 µF cap (at pod 1, not in the box), TVS, 2 × 1N4148, 1 kΩ + 10 µF (earbud), STEMMA QT cables 100 mm × 2 | |

## Requirements
1. **Wear and abuse.** Every user-facing connector (USB-C, earbud, pod lead if detachable) is retained by the wall or a metal nut, so solder carries no plug force. It must survive 5,000+ plug cycles, a sideways yank, being dragged by a cable, and a 1 m drop onto the floor.
2. **Ergonomics.** The player sits at the balafon. The box sits on the floor or a stool beside them, within arm's reach. They need to:
   - read the screen and turn/press the dial without leaning in
   - have the earbud cord, the pod lead and the charge cable go to sensible places without tangling
   - not knock it over
3. **Serviceability.** Swap the cell without tools beyond opening the box. Remove the Sparkle and PowerBoost (snap hooks or screws); the rest can be permanent. Ideally no wires cross a hinge or seam except plug-in cables.
4. **Heat.** About 1.5 W while charging and playing. PETG (HDT about 70 °C). Venting; keep the charger away from the cell where possible.
5. **Printability.** Shop-printed PETG from STL, FDM, no supports. Each part prints in one obvious orientation. Few parts.
6. **Closure.** One magnetic clamshell opens for cell swaps (often) and service (rarely). No plastic latches. In the box only, screws and heat-set inserts are allowed (the never-screw rule is about the instrument).
7. **Size.** As small as the above allows, but no size is sacred.
8. **Checks.** The design is built in `box_sketch.py` style with automated fit / one-body / overhang / clearance checks.

## Questions for the concepts to answer
- Which form factor: flat clamshell, upright tower, wedge console (sloped UI face toward the player), or a chassis/sled inside a sleeve?
- Where do the I/O faces go (all ports on one rear panel, or one per function)?
- How does 5 V reach the Sparkle? Options:
  - the #5978 plug (long)
  - wire to its 5V terminal with our own polyfuse (short; does that bypass the onboard PTC? check the schematic)
  - a short right-angle USB-C cable
- Keep the piezo?
- Should the pod lead be detachable (which connector)?
- Power switch type?
