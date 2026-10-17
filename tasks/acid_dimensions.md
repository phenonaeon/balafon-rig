# Acid test: wedge box dimensions (2026-10-17)

Adversarial audit of `enclosure/cad/wedge.py` (built from `tasks/wedge_budget.md` §8) against primary sources. All lengths are in mm.

**Method**
- I rebuilt the model in a scratch folder (exec of wedge.py up to the checks, globals pickled).
- I measured the real meshes, not hulls: KD-tree distances, `contains` probes through the holes and the walls, and slices of the Adafruit STLs.
- Sources were fetched 2026-10-17:
  - Switchcraft 35RM3_SERIES rev A, TB_M SERIES rev S, TA_FX SERIES rev H
  - E-Switch 100 Series datasheet (11.4.2025)
  - E-Switch T100011 and T100002 drawings
  - MPD BH-18650-W drawing rev G
  - Adafruit #5880 and #6314 product pages
  - retailer listings for the 35E protected cell
  - USB-C supplier datasheets for mating forces
  - Facom 9/16" spanner listings

## Severity-ranked findings

### CRITICAL (fails at first assembly as modelled)

**C1. The TB3M inside nut cannot be tightened. The "9/16 wrench from above" zone is far smaller than a real wrench.**
- The model's wrench zone is 6 (x) × 18 (y): `wrench = box(L-8.2..L-2.2, XLR_Y±9, ...)`.
- A 9/16" open-end head is 30–31 wide × 6.4 thick (Facom 440.9/16: 31 / 6.4; another Facom 9/16 is 30.2; Kramp/Fabory listings).
- Free span in y at the nut, from the corner fillet (y 4.56) to the jack pad (y 25.4), is 20.8.
  - Jaws centred on y 14.3 reach y −1.2 to 29.8, hitting the front wall and the jack body (y ≥ 28.06, z 5.65..18.35).
  - The head is also 6.4 thick, but the zone in x is only 6.0.
- A socket along the axis doesn't work either:
  - A 9/16 socket has an OD of about 20, but there is only 9.7 to the fillet.
  - Axial room behind the nut to the Sparkle terminal wires (x 82.83) is 24.6, about one socket length with no driver.
- The script's check passes only because the zone was sized to fit the box, not the tool.
- Fix: flip the TB3M to rear mount (not possible: the flange is bigger than the D-hole), or design a printed thin slotted nut driver and add it to the hardware list. Otherwise the pod connector is only finger-tight.

**C2. The OLED glass is 0.15 from a UI-panel post.**
- Measured on the built mesh: glass (oled938.stl body z −2..0) to the panel features, 0.152 at (68.1, 10.6, 23.7).
- The posts (r 2.2) at holes (2.54|33.02, 30.48) sit 2.35 from the glass edge at y 28.13.
- With ±0.2–0.3 FDM XY error, the post touches or loads the glass edge when the heat stake is pressed. That risks cracking the display.
- Fix: post r ≤ 1.75 (the shoulder still exceeds the Ø2.5 hole), or a flat on the glass side.

**C3. The PowerBoost snap hooks will crack on install.**
- Each hook beam is 1.4 thick and runs from the floor (z 2.2) to z 6.77. The lip is at z 5.32..5.72, so the lever arm is about 3.3.
- To pass the PCB edge, the lip must deflect 0.5 (0.7 lip − 0.2 gap).
- Cantilever strain is ε = 1.5·t·δ/L² = 1.5·1.4·0.5/3.3² ≈ **9.6 %** (5.0 % even over the full 4.6 beam).
- The beams print vertically, so bending is across the layer lines.
- For comparison:
  - Sparkle hooks: about 2.6 %, marginal.
  - USB snap plates: about 1.0 %.
  - Hatch latch: 1.1 %.
- The allowable strain for PETG across layers is an engineering estimate of about 1–3 % (not looked up for a specific filament).
- Fix: lengthen the beams (start them in a floor slot), or use a slide-under ledge plus a single flex hook.

### MAJOR

**M1. The TB3M D-flat is on top, which puts the TA3FLX latch button toward the table.**
- In the TB_M rear view, the flat (0.196 REF from the axis) is on the pin-2 side, opposite the key.
- In TA_FX, the latch button is on the key side.
- So with `XLR_FLAT` above the axis, the key and the plug's release button face down.
  - The axis is at z 12 + 3 feet = 15 above the table.
  - The TA3FLX is Ø10.5, so the button sits about 9 above the table.
- Unplugging is a thumb-under-the-box move, and this lead is unplugged every session.
- Fix: put the flat at the bottom (no bridge needed).
  - The top arc then needs a teardrop. Its point at r 7.98 is covered inside by the Ø16 washer but not outside by the Ø11.81 flange.
  - Or truncate the teardrop at r ≈ 5.9.

**M2. The toggle anti-rotation is wrong in two ways.**
- **(a) The tang hole is turned 90°.** E-Switch p.2 shows the keyway side lying in the throw plane, which is the lug-row (12.70) axis. The model throws along v (lug row along v) but puts the tang hole at x + 6.10.
- **(b) There may be nothing to engage it.** E-Switch's T100011 "lock washer HDW11 1/4-40" drawing is a 9-tooth internal-star washer:
  - Ø10.2 OD, Ø6.6 ID, 0.46 thick, no tang.
  - T100002 (the 100-series lock ring) has a D-flat bore for flatted bushings, not the B25 keyway.
  - The contents of "H" for B25, and T100015's geometry, are not documented: **[u]**.
- The datasheet offers two tang-hole patterns: Ø2.38 at 6.10 c-c, or Ø1.98 at 4.75 c-c. The model chose one blind.
- Also, a star washer against PETG contradicts `survey_jack.md` ("never put a split or star lock washer against PETG").
- Fix: no tang hole until the hardware is in hand (drill it later on ±v), and a steel flat washer under the nut.

**M3. Printed-hole fits have no FDM allowance.** Horizontal-axis holes in the tray also have bridged roofs that sag.

| Hole | Modelled | Part | Clearance | With −0.3 FDM / roof sag |
|---|---|---|---|---|
| TB3M D-hole (measured 11.28, flat 5.08 above the axis) | 11.28 / 5.08 | 7/16-32 thread Ø11.11 / housing flat 4.98 (0.196 REF) | 0.085/side, 0.10 on the flat | **interference**; the 7.98 bridged flat sags onto the housing flat |
| USB slot (measured 9.24 × 3.44) | 9.25 × 3.45 stadium | shell 8.94 × 3.16 (STL) | 0.15/side | **3.15 < 3.16**; the 9.24 bridged roof sags |
| Toggle hole (32-gon, inscribed Ø6.47) | 6.5 | 1/4-40 bushing 6.35 | 0.06/side | interference (ream ¼") |
| Encoder shaft hole (32-gon, Ø7.17) | 7.2 | bushing: Ø6.18 in the Adafruit STL; PEC11-style parts are commonly M7 **[u]** | 0.5 or 0.08/side | interference if M7 |
| Jack teardrop | 10.1 | 3/8-32 (9.53) | 0.29/side | OK |

Fix: +0.3 on the diameter and on flat offsets, and a test coupon.

**M4. Board snap hooks have a vertical play of 0.10, which is below layer resolution.**
- Post tops are at PCB bottom − 0.05, and the lip undersides at PCB top + 0.05.
- With 0.2 layers, each face rounds by ±0.1, and the 0.7-deep lip underside is an unsupported overhang that droops.
- PCB thickness is 1.57 (±10 % is typical for FR4; 1.99 for the Sparkle per the STL).
- Result: anything from −0.1 (won't seat) to +0.3 (rattle).
- Lip engagement is 0.5 against a ±0.3 XY error, so 0.2..0.8.
- Fix: a 0.25 vertical gap and a 0.8–1.0 lip on longer beams (see C3).

**M5. The USB-C board is only held against plug insertion by the friction of the two top lips.**
- Insertion force is 5–20 N (EIA-364-13 per supplier Type-C datasheets). It pushes the board in −x.
- The only stops are the two snap-plate lips: 0.6 × 5 each, at z 12.7..17.7.
- Each plate section is 1.4 (y) × 3.2 (x) with a 13 lever arm. At 20 N that is σ ≈ 10·13/(1.4·3.2²/6) ≈ **54 MPa** per plate, bending across the layer lines.
- The shell centre (z 11.3) sits below the lip line, so the board can pivot and pull its lower Ø2.2 pins (1.3 engaged) out.
- Extraction (8–20 N) is carried by the posts, which is fine.
- Fix: a full-width back stop (a bar across the PCB back between the plates at shell height), or lips at the bottom too.

**M6. The holder fits between rails and stops with 0.3 per side, but MPD's tolerance is ±0.5.**
- MPD rev G: 77.7 × 20.9 × 21.31, decimal tolerance ±.020".
- The rail gap is 21.5 and the end-stop gap 78.3. A +0.5 holder leaves 0.05, then −0.3 FDM means interference.
- Fix: 0.8 per side.

**M7. The M3 insert bosses are Ø6.0 around a Ø4.0 hole, leaving a 1.0 wall.**
- The insert part number is not specified **[u]**.
- Common M3 short inserts are about OD 4.5–5 with a hole of 4.0–5.0. A 1.0 wall (0.5 at the knurl) will bulge or split when heat-set. Commonly cited minimum-material figures for M3 inserts are 4.6–6.5 (McMaster).
- The hole depth equals the insert length (4.0), with no melt pocket.
- Screw length is unspecified: an M3×6 bottoms at 3.8 of the 4.0, and an M3×8 bottoms out.
- Fix: boss Ø8, hole 1 deeper, specify the insert and M3×6.

### MINOR

1. **Jack anti-rotation ribs do nothing.**
   - They sit at r 6.8–9, x 106.5..110.3, but in that x range the jack is round: flange Ø12.7, body Ø8.4.
   - The lugs start at x ≤ 98.3. The ribs touch nothing.
   - The locking 3.5 plug screws onto the M6 nose, so that torque goes into nut friction on a 3.0 PETG pad.
2. **The jack teardrop tip (r 7.14) pokes 0.8 past the inside flange (r 6.35).**
   - That breaks the 35RM3LS panel-O-ring seal, which was the reason for choosing the LS.
   - Outside, the washer's scale-estimated Ø14 **[u]** barely covers it.
3. **Jack thread budget.**
   - Thread 7.1 = pad 3.0 (+0.3) + washer ≈0.5 **[u]** + nut ≈2.1 **[u]** (by drawing scale; not dimensioned). That leaves 1.2–1.5 to spare.
   - The 35RM3 drawing gives **no** maximum panel thickness. About 4.5 is a scale estimate only.
4. **The USB-C mouth is 0.1 behind the recess floor** (receptacle face at L−1.1, recess floor at L−1.0).
   - The plug overmold bottoms on the recess floor, so with −0.3 the plug could stop 0.4 short of full mating.
   - Fix: make the recess 1.3 deep.
5. **Holder-to-hatch.** The real gap is 1.79 (0.29 is the margin over the 1.5 rule).
   - Worst case is holder +0.5 tolerance, plus 1.0 foam tape, plus FDM 0.3, which gives about 0.
   - Specify thin tape or glue, not VHB foam.
6. **PowerBoost peg coordinates are 0.03–0.05 off the Adafruit CAD.**
   - Holes measured at (2.54, 2.54 / 20.32) Ø2.5 and (33.91, 5.18 / 18.32) Ø2.3.
   - The code uses (2.53, 2.57 / 20.35) and (33.9, 5.13 / 18.27), a 0.08 differential between the hole pairs.
   - Pegs Ø2.3/2.1 leave only 0.1/side.
7. **The Sparkle terminal-block top (9.85 above the PCB bottom) rests on reading Adafruit's "32.3 × 19.7 × 12.4" as including the 2.55 underside part.**
   - If 12.4 is measured from the PCB bottom, the block is 2.55 taller.
   - The real OLED-to-Sparkle clearance is now **4.50** (measured), so the worst case is 1.95. That is OK, but [u].
8. **Stale or wrong documentation numbers:**
   - The #5993 "plastic base 19.66 × 5.81 × 2.0" is **12.0 × 5.0 × 2.0** in usbc5993.stl. The shell is 8.94 × 3.16.
   - The budget z-table margins "encoder over PowerBoost 1.16" and "OLED over terminal block 1.38" are stale. The measured part distances are **6.61** and **4.50**.
9. **The PowerBoost "nothing underneath" holds only for the STL.** Through-hole wire or header leads under the 1.5 standoff must be trimmed flush.
10. **Panel hook lips** sit 1.4 tall in 1.8 windows (0.2/side) and the tongues 0.2/side. Workable, but the first things to bind at ±0.3.
11. **The USB board insertion path is not checked by the script.**
    - My 1-D check: lower the board with its back face at x 94.1, then slide +6.4 over the lip ramps.
    - At the start, the shell tip is at 105.00 and the sleeve starts at 105.09: **0.09** of margin.
    - The back-face wires come within about 0.8 of the holder's lead stub.

### Verified correct (no action)
- **35RM3LS** (rev A, Section B-B):
  - hole Ø9.91 recommended; flange Ø12.7 × 1.8 inside
  - 11.2 from the flange's panel face to the body end, then lugs 12.7, so 26.9 inside from a 3.0 pad
  - 3/8-32 × 7.1, then M6×0.5 × 3.8, 11.8 in front of the flange
  - nut, washer and O-rings come assembled
  - The pad measures 3.0 at every probe angle.
- **TB3M** (rev S):
  - D-hole 0.444 +.004 / 0.422 +.004 (flat 5.08 from the axis as modelled)
  - panel ≤ 0.250; full thread ≤ 0.078 from the flange
  - flange Ø0.465 × 0.05, body 0.49, cups 0.17
  - nut 0.56 A/F × 0.09; washer Ø0.63 × 0.02, shipped unassembled
  - Front mount is confirmed. The wall measures 2.18 at every probe angle, ≤ 6.35.
- **TA3FLX** (TA_FX rev H): 35.9 long (1.42") × Ø10.5. The Ø18 × 45 zone is conservative, so it is now verified.
- **E-Switch 100SP1K1B25M1QEH:**
  - body 12.70 × 6.86 × 8.89; M1 lugs 3.96
  - B25: 1/4-40 UNS-2A, 8.00 incl. 1.40 base; keyway 0.72 × 1.02
  - K1 lever 14.40 locked; throw ±25°; cutout Ø6.35
  - Above the UI face, 4.4 of thread stands proud (4.1 with +0.3 FDM). Lock washer 0.46 + nut 2.4 **[u]** leaves ≥ 1.2 of spare thread.
- **#5993** (STL):
  - PCB 30.48 × 15.24 × 1.57
  - mouth 10.87, so 9.30 above the PCB top
  - holes Ø2.5 at (2.54 | 27.94, 2.54 | 12.70)
  - Posts (Ø5) clear the nearest 0402s by 0.65 and 1.0, and the header holes by about 0.5.
  - Sleeve grip 6.4.
- **#938 OLED and #5880 encoder:** holes Ø2.5 at the 2.54 insets (STL). The encoder body is the 45°-rotated module.
- **MPD BH-18650-W** rev G: 77.7 × 20.9 × 21.31. The drawing says "designed for use with protected 18650 batteries (PCB)".
- **Samsung 35E protected button-top:**
  - 18.65 × 69.25 (18650batterystore), 18.6 × 69.8 (imrbatteries); unprotected button-top 66.9–67.0
  - The model's 69.5 is within the range, and MPD states protected cells fit.
- **Clearances** (measured on meshes):
  - toggle to Sparkle wires 1.50 and to TB3M wires 1.50; 1.2 under a ±0.3 panel shift
  - toggle to jack 3.55
  - jack to TB3M 5.82
  - holder to USB 7.25

## Cell fit and swap
- **Length:** 69.25–69.8 in a holder made for protected cells. It fits.
- **Lift:** straight up is clear (script plus my check: the UI panel ends at y 44.65 and the holder starts at 46.15, so nothing overhangs). Real removal compresses the spring end about 2, then tilts the cell. The open hatch bay allows that.
- **Fingers:**
  - The front side has only 1.5 to the cross wall, plus a rail.
  - The rear strip y 68.6..80.35 (11.8 wide, x 8–86, open down to the 6.2 rail tops) gives fingertip access to the holder's side relief.
  - The cell top (z 22.5) sits 1.0 below the holder rim and 5.0 below the deck. Add a ribbon pull tab under the cell.
