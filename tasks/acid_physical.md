# Acid test: physical and usability review of the wedge box (2026-10-17)

Reviewed: `enclosure/cad/wedge.py` (all checks OK in `wedge_report.txt`), using the exported `wedge.glb`, `wedge_tray.stl`, `wedge_ui.stl` and `wedge_hatch.stl` (timestamps after the last `wedge.py` edit). I also read `tasks/wedge_budget.md` §8, `tasks/box_requirements.md` and the decisions in `tasks/todo.md`.

Renders are in `tasks/acid_renders/`. I made them with a numpy z-buffer rasterizer plus trimesh sections. My scripts are in the session scratchpad (`acid_phys/render.py`, `sect.py`, `hatch.py`, `mass.py`, `diag.py`).

The knob (Ø25 × 11), lever (Ø5 × 14.4), TA3F (Ø18 × 45), earbud plug and USB-C plug are drawn for illustration only.

**Orientation assumed for ergonomics:**
- The box stands at the player's right, with its front face (y = 0, the slope) turned toward the player.
- The left end (dial) points toward the instrument.
- The I/O end (x = L) points away from the instrument, which is roughly behind the player.

**Verdict: FIX THEN SHIP.** The layout, stack-up and I/O face are sound. Three things are broken by mechanism rather than by dimension:
- the hatch retention,
- the USB-C board's insertion load path,
- the box being too light for its cables.

Six more items are local fixes. None of them needs a new layout.

| # | Render | Shows |
|---|---|---|
| 01 | `01_iso.png` | Assembled, front-right-above, with plugs |
| 02 | `02_player_view.png` | From the player's eye (63° elevation, square to the front) |
| 03 | `03_right_end.png`, `03b_right_end_plugged.png` | I/O end bare / with plugs |
| 04 | `04_top_open.png` | Top view, panel and hatch removed |
| 05 | `05_iso_open.png` | Iso, panel and hatch removed |
| 06 | `06_print_tray.png`, `06_print_ui.png`, `06_print_hatch.png` | Each part in its print orientation on the bed |
| 07 | `07_section_x25_powerboost_cell.png` | Section through the PowerBoost bay, cross wall and cell bay |
| 08 | `08_section_x100_io.png` | Section through the TB3M, jack, cross wall, USB board and snap plates |
| 09 | `09_section_y56_cell_axis.png` | Section along the cell axis (holder, hatch, USB sleeve) |
| 10 | `10_section_y14_tb3m_toggle.png` | Section through the TB3M axis, toggle body, Sparkle and PowerBoost |
| 11 | `11_section_z12_plan.png` | Plan section at the connector height |
| 13 | `13_panel_subassy.png` | UI panel sub-assembly from below |
| 14 | `14_hatch_latch_defeat.png` | The hatch slides 1.0 mm rearward, then lifts off with the latch never flexed |
| 15 | `15_tb3m_wrench.png` | Real spanner heads compared with the nut and the 18 mm "wrench zone" |

## Mass, CoG, stability (mass.py)

| Item | g |
|---|---|
| Tray / UI panel / hatch (PETG 1.27 × 0.97 fill, solid model volumes) | 61 / 13 / 12 |
| 18650 protected cell + BH-18650-W holder | 57 |
| PowerBoost / Sparkle / USB board | 7 / 3 / 3 |
| Jack / TB3M / toggle (with nuts) | 6 / 6 / 9 |
| Encoder + aluminium knob / OLED | 16 / 6 |
| Wires, polyfuse, TVS, R/C, screws, inserts, feet | 15 |
| **Total** | **≈ 214 g (2.10 N)** |

- **CoG:** x 55.0, y 39.9, z 15.3 (z 18.3 on 3 mm feet). It sits almost dead centre, slightly to the rear because the cell is in the rear bay.
- **Slide force:**
  - 0.53 N bare PETG on lacquered wood (μ 0.25)
  - **1.26 N on rubber feet** (μ 0.6)
  - 1.9 N on carpet or a rubber mat (μ 0.9)
- **Tip by a horizontal pull** at the cable exits (h 14–15 mm on feet), feet 6 mm in from the edges:
  - outward 7.2–7.6 N
  - toward the player 4.8 N
  - away from the player 5.1 N
- **Lift of the I/O end by an upward pull: 0.97 N.**

A horizontal pull always slides the box before it tips, because tip/slide = 4–6 > μ. The box tips only when it's blocked (carpet edge, stool lip, chair leg). Any pull with an upward component lifts the I/O end at about 1 N.

## CRITICAL

### C1. The hatch latch is defeated by a 1.0 mm rearward slide (render 14; hatch.py)
Nothing stops the hatch moving +y:
- The tongues and step gap only stop −y.
- The side lips only stop x.
- The latch arm sits in an open-backed recess.

Collision sweep on the GLB:
- Sliding +y by 0.2 to 0.95 mm gives zero interference.
- At 1.0 mm there is 0.002 mm³ (the side-lip ends kiss the R2.9 inner corner fillets, faceted). At 1.2 mm it is 0.06 mm³, which PETG flexes past.
- After a 1.0 mm slide, lifting 3 mm or 10 mm gives zero interference. The latch lip leaves through the window's open outer side, and the arm never flexes.
- Straight lift without the slide is blocked correctly at 0.3 mm.

Consequences:
- A thumb on the deck, a gig bag, or a drop with a rearward component (the hatch keeps moving +y when the tray stops) unlatches it.
- The BH-18650-W doesn't clip the cell. It sits 1.8 mm under the hatch (cell-holder top 23.5, hatch underside 25.3).
- In a 1 m drop (v 4.43 m/s, 2.1 J, 0.5–2 mm crush, 500–2000 g) the 50 g cell carries **245–980 N** of inertia. The hatch is the only thing over it.

The current lift-path check uses `hatch_nolip`, so it never asked this question.

Fix:
- Add two rear stop ribs (about 1.2 × 2 tall) on the hatch underside, 0.3 mm inside the rear wall's inner face, outside x 49.5..58.5. They clear by rotating up before they bind: about 3.4° of rotation lifts them 2 mm, while 0.3 mm of travel takes about 5°.
- Add a negative test: "hatch +y 1.2 then +z 3 must collide". Keep the opening-path check.

### C2. USB-C insertion force goes into two free-standing snap plates loaded across layers (render 08)
The only thing behind the board is the pair of lips. The posts and pins are on the wall side, so they only take extraction.

Each plate is 1.4 (y) × 3.2 (x), standing from the floor. The lip load is at z ≈ 15.2, so the arm is about 13 mm. Bending is about y: Z = 1.4·3.2²/6 = 2.39 mm³.

The USB Type-C spec allows **5–20 N insertion**:

| Insertion | Per plate | Stress |
|---|---|---|
| 20 N | 10 N | **54 MPa** |
| 10 N | 5 N | 27 MPa |

The stress is σz, which is interlayer tension on an upright FDM plate. PETG interlayer strength is roughly 25–40 MPa.

Expect a crack within the first hard insertions, or fatigue over the 5,000-cycle requirement. After that the board walks inward and the plug no longer seats. A left-end drop adds 15–60 N of board inertia (3 g × 500–2000 g).

The snap action itself is fine: 0.6 mm at L ≈ 13 gives a strain of 0.75%.

Fix: give the board's back face a rigid stop that doesn't flex. For example:
- a drop-in printed key that slides down between the board's back and a floor rib (removable for service), or
- join the two plates with a crossbar behind the board and make them 6 mm deep in x, which cuts σ to about 15 MPa at 10 N per plate.

### C3. The box is far too light for its cables, so every cable drags it, lifts it or pulls it off the stool
At 214 g:
- it slides at 1.3 N on rubber feet;
- **the I/O end lifts at 1.0 N.**

The earbud cord runs from the I/O end up to the player's head, so it's an upward pull by geometry. A head turn or standing up puts a few newtons on it. A 3.5 mm plug typically needs several newtons to withdraw (check the 35RM3LS figure), so **the box moves before the plug lets go**.

The pod lead is latched (TA3F), so a 20–30 N foot snag can't release at the box:
- the box slides at 1.3 N and follows the cable;
- on a stool it goes over the edge, which is the drop case, with plugs attached (see M8);
- otherwise the weakest link is at the pod end (JST SH, or the removable ties).

No connector or wall is the first failure. The panel connectors are strong; see "Passes" below.

Fix:
- Ballast. A 250–300 g steel plate (for example 100 × 70 × 5) bonded under the floor or in a floor pocket brings the total to about 0.5 kg: slide about 3 N, lift about 2.4 N.
- More important: a **strain-relief tie point**. Add a printed cleat or slot on the end face or floor so the pod lead and earbud cord can be velcro-tied to the stool or stand. Then a yank loads the tie, not the box.
- Non-slip pads (μ ≥ 0.9).

## MAJOR

### M1. PowerBoost snap hooks break on first install (render 04; wedge.py `HOOKS`)
- Beam: t 1.4, from the floor (2.2) to the lip at about z 5.7, so L ≈ 3.5–4.6.
- Interference: lip 0.7 − gap 0.2 = 0.5 mm.
- Strain: ε = 3tδ/2L² = **5–9%**. That is above PETG's bulk yield (about 4–6%) and far above its interlayer limit (about 1.5–2%). Bending is across layers.

The Sparkle hooks (L ≈ 6.5) are at **2.5%**, which is marginal.

Fix: use M2.5 self-tappers into the existing posts (screws are allowed in the box), or start the hooks from a floor slot so L ≥ 10.

### M2. The TB3M nut can't be tightened with a real spanner (render 15)
- The nut is 14.2 A/F (9/16") at y 14.3 / z 12.
- Space: the front wall inner face is 12.1 away. Rearward, the jack flange is 13.8 away, or the cross wall 28 away if the jack goes in later.
- A 9/16" combination spanner head is about 33 wide; slim or ignition-style heads are about 26. Both hit the front wall with the handle vertical.
- Tilting doesn't help: you'd need tilt ≥ 43° to clear the wall and ≤ 36° to clear the floor.

The check's 18 mm "wrench zone" is narrower than any 14 mm tool. In practice you get needle-nose pliers and finger torque, and the nut loosens under cable side-load.

Fix:
- Model a 33 × 6 head envelope and move the TB3M to y ≥ 18.5, or tighten from a pre-assembly position.
- Install the TB3M before the jack.
- Add a serrated or lock washer.

### M3. Heat-set insert bosses are too thin
- Boss Ø6.0 with a Ø4.0 hole leaves **1.0 mm of wall**.
- M3 × 4 short inserts (knurl OD about 4.6–5.0) want ≥ 1.6–2 mm. Below that the boss bulges or splits during insertion, and the right boss sits on a corbel.

Fix: make the bosses Ø8–9. There's room: the corbels already reach the walls.

### M4. Every knob press and blow goes through four heat stakes in tension (render 13)
- The encoder PCB hangs 8.5 mm under the panel. There's no panel nut (the #5880 has none).
- Push-switch force, a hard press (10–20 N), a mallet (50 g at 5 m/s, about 2 ms, roughly 125 N) or a foot all push the PCB away from the panel, onto Ø2.3 pins with 1.2 mm stake heads.
- A hand-made PETG stake holds tens of newtons each.
- Lateral blows are fine: the shaft bears on the Ø7.2 panel hole after 0.6 mm.

Fix: use M2.5 screws or nuts on the four encoder posts. Keep the stakes for the OLED only.

### M5. The toggle lever is the landing gear for a top-face drop
- The lever tip is at z 46.3. The knob top is at about 42.1 (11 mm knob covering the 10.7 mm shaft). The panel rear edge is at 36.5.
- Upside down, the lever hits first and alone: 2.1 J over about 4 mm of lever bending ≈ 500 N average.
- Expect a bent lever, broken toggle internals, or a cracked 2.2 panel around the Ø6.5 hole.

This was accepted per the user; recording the number. A 3 mm collar doesn't change it. Two printed ears 19 mm proud would, but they were rejected.

### M6. The hatch latch arm flexes across layers, with a sharp root, on a frequent-use part
- The lip sits at about 12.3 mm from the root, not 14, so ε = 3·1.2·1.2/(2·12.3²) = **1.4%** (the budget says 1.1%). The root has no fillet (Kt about 2–3), so the local strain is 3–4%.
- The arm prints as a 14 mm pillar, so the bending stress is interlayer.
- Cell swaps are "often", so expect a root crack after tens to hundreds of cycles.

Fix:
- R1 root fillet.
- Lip 0.8.
- Arm 1.0 thick and as long as the recess allows.
- Or print the hatch on its side, though that loses the flat top.

### M7. Thermal: the vents are mostly symbolic; the cell runs warm on a hot stage (render 07)
**Vent areas:**
- inlets 6 × 2 × 6 = 72 mm², z 4–10, 7–13 mm above the floor on feet;
- cross-wall exhaust 5 × 2 × 4 = 40 mm², z 28.3–32.3;
- left-wall exhaust 4 × 2 × 4 = 32 mm², z 19–23.

**Stack effect (h ≈ 22 mm, Cd 0.6, inlet and outlet in series):** at a 15 K internal rise, ΔP ≈ 0.012 Pa, v ≈ 0.15 m/s, Q ≈ 4.4 cm³/s. That carries **about 0.08 W, about 5% of 1.5 W**. The walls do the rest.

**Lumped estimate:** about 0.021 m² of exposed shell, h_out ≈ 10 W/m²K (convection + radiation), PETG k 0.2. The cross wall is a good insulator: about 0.014 W/K across it, inside-air films included.
- Front-band air: **+13–18 K**.
- PowerBoost board hotspot: +35–50 K (the MCP73871 throttles at its own limit).
- PETG near the PowerBoost: about 55–60 °C on a 35 °C stage. That is below the 70 °C HDT, but the snap hooks and posts creep.
- Cell bay: **+4–7 K**. Cell self-heat is about 0.13 W at 1 A charge, plus leakage through the cross wall and floor.
- On a 35 °C stage the cell is at **39–42 °C while charging**, against the 35E's 45 °C charge limit. At 38–40 °C ambient it goes over.
- I believe the PowerBoost 1000C ties the MCP73871 THERM input to a fixed resistor, so nothing senses the cell temperature (check the schematic).

**Plume and blockage:**
- The exhaust leaves horizontally 0.8 mm above the deck, so the plume washes the hatch directly over the cell. It's outside the cell bay, but it is over the cell.
- Anything put on the deck blocks it.
- Thick carpet (10–20 mm pile) partly buries the inlets.
- The left-wall exhaust is half-masked by the encoder PCB edge, 1.5 mm away at the same height (z about 18–22).

**Add the Sparkle's about 0.4 W** if WiFi is on: all rises go up about 25%.

Recommendation:
- Charge off-stage when the ambient is above about 35 °C, or fit a 10 k NTC on the cell to THERM.
- Duct the exhaust upward, not along the deck.

### M8. A cable-attached drop lands on the plugs
The realistic drop (C3: dragged off a stool) puts the I/O end down with the TA3F (45 mm), the earbud plug and the USB-C plug sticking out. The first plug to touch carries the box's deceleration: 214 g × 500 g ≈ 1 kN, through a 45 mm lever into the TB3M wall, or into the USB board (C2).

Fix C3 first. Consider recessing the end face 5–8 mm behind a printed bumper lip.

### M9. The pod lead leaves pointing away from where it goes
The I/O end faces away from the instrument, so the lead does a 180° U-turn:
- TA3F 45 mm plus a bend radius of about 25–40 mm for a Ø4–5 cable;
- that's about 90 mm of loop beyond the end face, so the in-use footprint is about 200 mm long.

The cable's stiffness puts a constant side load on the latched plug, and the loop is a foot snag beside the player's right foot.

Option: a right-angle mini-XLR female, if available (check Switchcraft), or tie the loop to the stool (C3).

## MINOR

- **m1. Wiring knot, no tie points (renders 04, 10, 11).** These all converge at x 85–102 under the jack (only 3.4–5.6 mm under its body) and under the toggle body (bottom z 7.7):
  - holder lead (notch 2, x 88–92);
  - USB VBUS/GND (notch 3, x 97.5–101.5);
  - pod wires (TB3M cups to Sparkle terminal);
  - jack lugs with the 1 k + 10 µF;
  - polyfuse and TVS.

  The toggle body comes down onto them when the panel is installed, so there's a pinch risk. No zip-tie bridges are modelled, and solder joints take the vibration.

  Add 2–3 floor tie bridges and a declared small-parts bay. Behind the Sparkle, x 45–80 / y 27–42 / z 2–17, about 35 × 15 × 15, is free.
- **m2. Battery always live during service.** The holder leads are soldered to the PowerBoost, and EN only switches the output. Put an inline JST-PH on the cell lead so the cell can be disconnected before soldering. That also makes the PowerBoost removable without desoldering 7 wires.
- **m3. QT plugs and cables are not in the fit check.**
  - The encoder PCB's left edge is 1.6 mm from the left wall (x 3.8 vs 2.2). If a STEMMA QT socket faces that edge, as on most 1-inch Adafruit boards, it's unusable.
  - Plan the chain Sparkle → OLED → encoder (right socket), and model the plug and bend zones.
- **m4. Holes printed face-down will be undersize.** Toggle hole Ø6.5 for a 6.35 bushing (0.075 per side) and tang hole Ø2.6 for 2.38. FDM undersize (0.2–0.3) plus elephant's foot means the bushing won't enter. Note "drill 6.5 / 2.6" in the build steps, or open them to 6.7 / 2.8.
- **m5. Tongue elephant's foot.** The tongues sit on the hatch's bed face and have 0.2 per side in their 10 mm pockets. A 0.2–0.3 flare rubs. Use 0.35 per side or a 0.3 × 45° first-layer chamfer.
- **m6. Latch lip prints as a 1.2 mm ledge.** It's flat, unsupported, and is the retaining face, so the droop rounds the edge that does the latching. Give it a 0.5 mm 45° lead-in on the arm side, or print-test it.
- **m7. Holder front rail.** It's 0.9 thick with a 0.3 mm slot to the cross wall, which the slicer fuses or drops. The end stops are 1.5 × 3 and would fail in an end drop (about 560 N), so the glue line carries it. Use VHB or a structural adhesive rated for the holder plastic, not generic epoxy.
- **m8. Spill path.** A drink on the flat deck runs into the 0.6 mm hatch gap onto the cell and holder, and over the 0.8 mm dam into the exhaust slots. The deck invites setting things on it.
- **m9. OLED legibility.** The viewing angle is fine: 7–21° off-normal on the floor or a stool, and the window's 2.2 mm wall vignettes only about 0.8 mm. An 8 px glyph, though, is 1.6 mm tall, about 5–8 arcmin at 0.7–1.1 m, which is right at the acuity limit. Use a ≥ 2× font for BPM and pod state (firmware).
- **m10. Cell removal.** There's 12 mm of finger room behind the holder and 1.5 mm in front. Add a ribbon pull tab under the cell.
- **m11. Latch release needs a fingernail.** The arm is flush in its 1.6 recess, with a 2 mm gap below the arm end. It works, but say so in the README.
- **m12. Stepping and sitting.** A flat 700 N foot on the panel (2.2 thick, 44 × 108, edges supported) gives about 35 MPa: it survives, barely. The knob and lever take the foot first (M4, M5). The hatch is about 30 MPa.
- **m13. Feet.** Rubber feet are not located or modelled. Put shallow Ø10 × 0.5 recesses in the floor so they don't walk.

## Passes (checked, no action)

- **Earbud jack under yank.** It's rear-mounted: the flange bears on the 3.0 pad, the nut is outside, and the anti-rotation ribs are present. Outward or sideways 20–30 N is carried by metal and the pad. The plug pulls out first.
- **TB3M under an outward pull.** The washer annulus is 101 mm², so 25 N is 0.25 MPa. Punch-through shear is π·16·2.2·30 MPa ≈ 3 kN. A sideways 25 N on the 45 mm plug is 1.1 N·m, about 190 N at the flange rim, about 24 MPa bearing. That's fine. The flange outside takes insertion.
- **Cell lift and swap path** (hatch off) is clear, and tool-free apart from the fingernail.
- **UI panel.** The two front screws stop the forward slide, so its hooks can't self-release.
- **Print orientations** are sensible (renders 06):
  - Bridges are ≤ 10 mm.
  - Every overhang is in the allowed list.
  - The tray's first layer is 112.5 × 82.6 PETG with R4 corners; warping risk is low on textured PEI.
  - Elephant's foot on the tray only affects the outer floor edge. The tray hooks start on the internal floor, not the bed.
- **Ergonomics of the controls:**
  - The 15° slope puts the screen 7–21° off the line of sight from a seated player.
  - The dial is on the end nearest the player's natural reach (toward the instrument).
  - The toggle is about 71 mm from the knob axis, on the far end, out of the hand's and mallet's path.
  - The K1 lock prevents accidental throws by the earbud cord.

## Assembly order that works (with the fixes)
1. **Inserts first.** Heat-set the 2 inserts (needs the Ø8–9 bosses from M3).
2. **TB3M** from outside, washer and nut inside. Do it before the jack (M2). Solder the 3 pod wires to the cups from above.
3. **Holder.**
   - Feed its leads through notches 1 and 2 first, then glue it.
   - Bond the ballast plate (C3).
4. **Jack.**
   - On the bench, solder the 1 k and 10 µF on the lugs and sleeve them.
   - Insert from inside, nose first; there's room behind the boards at y 28–41.
   - Fit the nut outside (Ø20 socket zone OK).
5. **USB board.**
   - On the bench: VBUS/GND wires and the TVS on the back.
   - Wires through notch 3. Slide the shell into the sleeve and snap it.
   - Insert the back-stop key (C2).
6. **PowerBoost** on its screws (M1).
   - Solder the cell lead via JST-PH (m2), plus USB-in, 5Vo, EN and LBO.
   - The polyfuse goes inline to the Sparkle 5V terminal, heat-shrunk.
   - Tie down the wires (m1).
7. **Sparkle** on its screws.
   - Pre-wire D27 and D14 on the bench.
   - Screw terminals in place: 5V and GND each take 2 wires.
8. **Panel.**
   - Encoder on screws (M4); OLED staked.
   - Toggle with its nut on top. Drill the holes to size (m4).
   - Plug the toggle 2-pin plug and the QT chain.
   - Lower the panel 2 mm forward, slide it back, fit 2 screws. Check that the toggle body doesn't land on the wire bundle.

Nothing needs three hands except holding the PowerBoost while soldering to it in place. Pre-tinning and bench pre-wiring cover that.
