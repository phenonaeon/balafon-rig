# Survey: power feed, pod-lead connector, power switch, piezo, heat (2026-10-16)

Scope: five open electrical and connector questions from `box_requirements.md`, for the clean-sheet control box redesign. The method is the same as `survey_jack.md` and `survey_usbc.md`. Sources were read live on 2026-10-16 and are listed at the bottom. DigiKey prices are qty 1 in USD and stock is as shown that day. **[unverified]** marks values that are not on a drawing or datasheet and must be measured on arrival.

---

## 1. How 5 V reaches the Mini Sparkle Motion

### What the schematic says
I parsed Adafruit's EAGLE files (`Adafruit Mini Sparkle Motion.sch` / `.brd`, github.com/adafruit/Adafruit-Mini-Sparkle-Motion-PCB) net by net.

| Net | What is on it |
|---|---|
| **VBUS** | USB-C X5 pins A4B9/B4A9, and **PTC1 pin 2**. Nothing else. |
| **+5V** | **PTC1 pin 1**, the **4-pos terminal JP1 pin 1 ("5V")**, CH343P VBUS, the RT9080 3.3 V regulator (IN, EN), the 74LVC2G34 level shifter VCC, R9, and C3/C5/C7 (3 × 22 µF) |
| CC1 / CC2 | separate 5.1 kΩ to GND each (R4, R2) |

- **The PTC sits between the USB-C VBUS and everything else.** The path is USB-C VBUS → PTC1 → +5V → regulator, level shifter, and the 5V terminal.
- **The 5V terminal and the "5V pad" are the same thing.** JP1 pin 1 is the only 5V pad on the board, and it is on the +5V side, **downstream of the PTC**. Adafruit's guide also describes it only as an output, to "power your 5V pixels".
- **There is no diode anywhere** between VBUS and +5V. The path conducts both ways.
- PTC1 is a 1210 part valued "6V 5A" in the schematic. The product text says "4 Amp resetting fuse".

**Consequences**
- Feeding the 5V terminal **bypasses PTC1**: current from the terminal never passes through it.
- In today's plan (a), PowerBoost → #5978 → Sparkle USB-C → PTC1 → 5V terminal → pods, so the PTC is in series with the pods. But it **cannot protect anything in this system**:
  - The PowerBoost's TPS61090 has a switch current limit of about 2.2 A (typ), up to 2.5 A at 5 V. Adafruit says "~2.5A peak limiting".
  - The datasheet also says its precharge "limits the output current under short-circuit conditions at the output".
  - So the source cannot push the 4-5 A needed to trip PTC1 quickly. The PTC is sized for a 4 A USB power bank, not for us.
- Losing PTC1 therefore loses nothing real. A fuse sized for **our** loads (pods ≤ 0.5 A, plus the ESP32 at about 0.25 A average) protects better.

### Back-feeding
The case to check: someone plugs a computer into the Sparkle's USB-C while the PowerBoost is driving 5 V.
- **(a) and (c), plug in the Sparkle's USB-C:** back-feeding is impossible. The only USB-C port is occupied, so a PC cannot be connected without first unplugging the box's own feed. It is a mechanical interlock.
- **(b), terminal feed:** with the PowerBoost **on**, its 5.2 V output reaches the PC's VBUS through PTC1 in reverse, and the two supplies fight. The rig is not at risk, but the PC port might be, depending on whether its load switch blocks reverse current.
  - With the PowerBoost **off** (EN low), it is safe. The TPS61090 datasheet says that in shutdown "the load is completely disconnected from the battery", and the high-side PMOS backgate is disconnected. A PC can then power the Sparkle (and the dark pods) for programming, and nothing flows back into the PowerBoost.
  - The fix is a rule plus a label: **switch off before plugging USB into the Sparkle.** The Sparkle's USB-C is inside the box, so this only happens during service, with the lid open.
  - Optional hard block: a Schottky in series with the PowerBoost 5Vo. Adafruit leaves room for this ("5.2V ... the addition of a diode on the output if you wish").
    - Part: 1N5822, DigiKey 497-11370-1-ND, $0.61, 14,765 in stock, but marked **Obsolete**; Vf 525 mV max at 3 A.
    - Cost: about 0.3 V at 0.3 A, so about 0.1 W, or about 6 % of the 1.4 W average draw implied by 9 h on a 12.6 Wh cell. That is about 30 min of runtime.
    - It only *mostly* blocks: the PowerBoost side ends up at about 4.9 V, which is below a typical 5.0 V VBUS.
    - Not recommended for v1.

### The three options

| | (a) #5978 plug breakout (today) | **(b) wire 5Vo → own polyfuse → 5V terminal** | (c) ≤ 10 cm right-angle USB-C plug pigtail |
|---|---|---|---|
| Length added past the Sparkle's USB-C end | **about 25 mm** (24.1 mm board) | **0**. The wire goes to the terminal end, which already has the 12.4 mm-tall block | about 10-15 mm (plug + overmould) **[unverified]** |
| Protection | PTC1 (4-5 A), useless with a ~2.2 A source | **MF-R110: 1.1 A hold / 2.2 A trip**, sized to the load, and placed at 5Vo so it covers the Sparkle, the lead and the pods | PTC1, as in (a) |
| Back-feed | impossible (port occupied) | possible only if USB is plugged in during service with the switch ON; rule + label | impossible |
| Reliability | One more mated USB-C contact pair, and a 24 mm rigid board cantilevered off the Sparkle's SMD receptacle. A 1 m drop levers that receptacle, which is the failure mode described in `survey_usbc.md` §1. Needs a cradle. | Soldered joints only, no mated contact. Use 22 AWG flexible wire with a tie-down near each end. | One more mated contact pair. The overmould is lighter than (a) but still loads the receptacle. Only marketplace sources (Newegg/Best Buy: 25 cm, 22 AWG, CC wiring unknown). No DigiKey or Adafruit part found. |
| USB programming | Unplug the #5978 to program | **The Sparkle's USB-C is free**: plug in with the switch OFF | Unplug to program |
| Cost | already bought | MF-R110 $0.47 | about $2-9, unknown quality |

**MF-R110 (Bourns, radial PTC)**
- DigiKey **MF-R110-ND**, **$0.47**, 11,070 in stock.
- Rated 30 V. I_hold 1.1 A, I_trip 2.2 A. R 100-270 mΩ, so about 0.03-0.08 V drop at 0.3 A.
- Size Ø8.9 × 3.0 mm, 5.1 mm lead pitch.
- Heat reduces I_hold. At about 40 °C inside the box, expect roughly 0.9 A hold [derating curve not read], which is still above the ~0.8 A worst-case load.
- If the lead must be held under the JST SH's 1 A rating, MF-R090 (0.9 A hold) is the next size down [not looked up].

**Wiring for (b)**
- PowerBoost 5Vo → MF-R110 (in a heat-shrink sleeve) → solder to the **underside of JP1 pin 1** (5V).
- The pod-lead 5V wire goes in the screw terminal above it. Do not put two wires under one screw.
- GND: same arrangement on JP1 pin 4.

**Recommendation: (b).** It removes 25 mm from the layout, removes a mated contact and a drop-sensitive lever, and replaces a fuse that can never trip with one sized for this system. It also frees the Sparkle's USB-C for programming. Rule: **power switch OFF before USB into the Sparkle**. Put that on a label inside the lid.

---

## 2. Detachable pod lead: which connector

Load: 3 wires (5 V, 800 kHz data, GND), ≤ 0.5 A, 500 mm, 22 AWG, cable about Ø4-5 mm [measure CC3-22]. Requirement: 5,000+ cycles, retained by a nut or the wall, survives yanks and drops.

| | Mini-XLR, Switchcraft Tini Q-G (TB3M + TA3FLX) | GX12 3-pin "aviation" | M8 3-pin A-coded | 3.5 mm TRS | JST locking wire-to-board |
|---|---|---|---|---|---|
| Rated mating life | **5,000 operations min** (Tini Q-G spec); after life ≤ 10 mΩ, insertion 2.77 kgf / withdrawal 2.54 kgf | "500 cycles", seller listings only, no maker datasheet | **≥ 100** (IEC 61076-2-104 class: P+F V3S-GM, HARTING M8) | 5,000 (jack survey) | not rated for repeated use [JST spec not read] |
| Retention / lock | latch with push-button release; panel part held by a hex nut | threaded coupling ring | threaded coupling | friction only | friction latch; no panel retention |
| Insertion shorting | **none**: keyed latch and groove, pins enter their own sockets, "scoop-proof" fully recessed male pins | keyed; pins are exposed and can be bent | keyed | **yes**, see below | keyed, but the header is board-mounted |
| Panel cutout | **D-hole Ø11.28 with a 10.72 flat** (built-in anti-rotation); 7/16-32 thread; panel ≤ 6.35 mm; nut 14.2 A/F × 2.3, washer Ø16 | Ø12 thread, round hole (needs ribs) | M8, round hole, often front-nut-only | Ø10 | rectangular slot, no nut |
| DigiKey | **TB3M-ND $13.24 (1,567 stock); TA3FLX-ND $14.22 (643)** | none found; marketplace only; Abra listing not found | panel parts 0 stock / 12-40 wk lead (Attend 219A-03FAF, Tensility 54-00296) | — | — |
| Cable-side assembly | solder 3 cups (rated #22 solid / #24 stranded, so 22 AWG stranded is tight [unverified]); internal steel cable clamp; TA3FLX takes 2.92-4.83 mm cable | solder cups + clamp nut; sizes vary by seller | screw terminals, cable 3.5-5 mm (V3S-GM) | easy | crimp tool |
| Precedent | wireless lav packs: the body pack's male TA4M input feeds bias voltage to the mic | hobby | industrial sensors | — | inside devices |

**Why 3.5 mm TRS is bad for power.**
- While the plug slides in, its tip passes over the ring spring and then the sleeve spring. Its ring passes over the sleeve spring.
- So for a moment each pole touches the wrong contacts. A jack patent describes the plug pole "simultaneously brought into contact" with two jack contacts and "short-circuited through the plug pole". Forum practice says use mono or barrel connectors for DC for this reason.
- With 5 V on one pole, that means 5 V → GND shorts (the 1000 µF cap at pod 1 dumps through the contacts), and 5 V on the data input of pod 1. Pod 1 is the part that dies.
- It is also easy to plug an earbud into the wrong socket, which puts the click output into the pods or 5 V into the earbud. Two identical 3.5 mm jacks on one box invite this.

**Hot-plug rule (applies to every connector here).**
- Adafruit: "Avoid connecting NeoPixels to a live circuit. If you simply must, always connect ground first, then +5V, then data."
- Mini-XLR pins are all the same length, so there is no ground-first.
- Rule: **switch off before plugging or unplugging the lead.**
- Keep the 300-500 Ω series resistor at the pod 1 end of the data line, as Adafruit advises.

**Gender.**
- Normally a supply has the female part. Here, use the **male TB3M on the box**:
  - it has a nut mount and a D-hole with built-in anti-rotation;
  - its pins are recessed inside the metal shell;
  - a short is limited by the TPS61090 and the MF-R110.
- The female alternative is TY3F (SC2577-ND, $19.66, 85 stock). It is a flange plate held by 2 × #3-48 screws on 17.15 mm centres, with rear-mount hole 14.27 and panel ≤ 2.3 mm (rear). Its cable mate would be TA3MLX (SC2565-ND, $15.67, 334 stock). It is bulkier and needs screws.

**Pinout:** 1 = GND, 2 = 5 V, 3 = data. Tie the TA3FLX shell/clamp to nothing. Optionally tie the TB3M shell to GND.

**Fallback: keep it hard-wired.**
- Use a printed bend-relief boot (a tapered sleeve about 3 × cable Ø long) plus an internal clamp (cable tie through a printed anchor), so solder carries nothing.
- No plug cycles at all. But the lead is a wear part: replacing it means opening the box and soldering. The box also can't be separated from the instrument for charging or travel.

**Recommendation: detachable, Switchcraft TB3M (box, TB3M-ND, $13.24) + TA3FLX (cable, TA3FLX-ND, $14.22).**
- It is the only small option rated 5,000 cycles.
- It is latching, nut-retained, anti-rotation D-hole, and has no insertion shorting.
- Panel D-hole 11.28/10.72 in a wall ≤ 6.35 mm. Leave about 16 mm behind the wall for body and cups [unverified: body 11.8 REF + cups]. Outside, leave a Ø16 washer zone and about 40 mm in line for the plug [unverified].
- Measure the CC3-22 OD before ordering: TA3FLX needs 2.92-4.83 mm.
- The sealed versions (TB3MS / TA3FS) are not stocked: TB3MS shows 0 stock and is past due; TA3FS20 has a 150-piece minimum.

---

## 3. Power switch (EN to GND, microamps)

| | EG1218 slide in printed pocket | **E-Switch 100SP1K1B25M1QEH locking-lever sub-mini toggle** | E-Switch 100SP1T1B1M1QEH standard toggle | PV0H240SS anti-vandal momentary + soft latch | RA1113112R snap-in rocker | Encoder button soft power |
|---|---|---|---|---|---|---|
| Mechanical life | 10,000 (distributors; no E-Switch figure) | **40,000** make-and-break (100 Series datasheet) | 40,000 | **1,000,000** | 10,000 electrical | n/a |
| Retention | glue or pocket only; force goes into the PCB pins; 2 mm plastic nub snaps on a drop | **1/4-40 brass bushing + hex nut + keyed lock washer** | same | M12 × 0.75 nut, panel 1-6 mm | snap-in; PETG wall fit unknown | — |
| Accidental switching | easy | **lever must be pulled out before it moves**, so a knee or mallet can't switch it off mid-song | easy (bat sticks out) | needs a deliberate press | easy | — |
| State visible | yes | yes (lever direction) | yes | no (screen only) | yes | no |
| Cutout | slot | Ø6.35 + keyway (1/4 in bushing, thread 8.0 long) | same | Ø12.2 round | 19.4 × 13.1 rectangle | — |
| DigiKey | EG1903-ND $0.72 (15,122) | **100SP1K1B25M1QEH-ND $6.00 (1,106)** | EG2350-ND $3.08 (8,602) | EG5385-ND $10.28 (4,820) | EG5619-ND $0.64 (**0 stock**) | — |
| Notes | at 2 cycles/day, cycle life is fine (13 yr); the weak points are mounting and knocks | lever 14.4 mm long; set it in a guarded pocket or on a side face | | needs a latch circuit (MOSFET, or a Pololu-style pushbutton power switch module [not verified]) with standby drain. Its gain is auto-off by firmware. | big hole, sticks out | the #5880 switch goes to the seesaw chip, which is unpowered when off. A hardware tap would be needed, and it clashes with UI presses. **Reject.** |

**Recommendation: E-Switch 100SP1K1B25M1QEH** (DigiKey 100SP1K1B25M1QEH-ND, $6.00).
- Wire the common lug to EN and one throw lug to GND. Off = EN to GND. The other throw is unconnected.
- 40,000-cycle rating, metal nut retention, and the locking lever prevents accidental switching.
- Keep the lever inside a raised guard, or below the top face.
- Soft power (PV0H240SS + latch) is the upgrade path if auto-off becomes a requirement.

---

## 4. Piezo: keep or drop

- The TDK PS1240 is rated 70 dB(A) min at **10 cm** (survey_firmware). The box sits about 0.5-1 m from the player's ear, so inverse-square loss gives about −14 to −20 dB: roughly **50-56 dB(A) at the ear**.
- Bar percussion is far louder:
  - Percussion Play measured marimba-type bars at about 90 dB(A) under 3 m, with vigorous play.
  - Orchestral percussionists see Leq 86-92 dB(A).
  - So a balafon at the player's ear is **about 35 dB above the piezo**. The buzzing gourds are broadband, so the 4 kHz tone has no clear spectral gap to poke through.
- It is masked. The design review's reasoning (todo.md "Why: a piezo in the box is likely masked by the balafon") holds.
- Value as a no-earbud fallback: only when the player is not playing (setup, tempo preview, low-battery beep). The OLED and the pods already give visual beat and alerts.
- Cost of keeping it: $0.73 (445-2525-1-ND, round 2, not yet ordered), a sound opening (holes or slots that also let in dust and sweat), a saddle, and a third click mode in firmware.

**Recommendation: drop it.**
- Remove 445-2525-1-ND from round 2.
- Leave D33 free on the terminal.
- Firmware: the click cycle becomes earbud ↔ off. Low-battery and alerts become pod/OLED flashes.

---

## 5. Heat: 1.5 W in a small PETG box

**Where the heat comes from.**
- The MCP73871 is a linear charger, so it dissipates (V_in − V_bat) × I_charge. Microchip's worked example is (5.5 V − 2.7 V) × 550 mA = **1.54 W**.
- The PowerBoost sets 1 A (R16 = 1.0 kΩ on PROG1), so at V_bat 3.6 V it dissipates about 1.4 W.
- θJA is 50 °C/W (QFN-20, Microchip's board), so the **die runs about 70 °C above the air next to it**.
- The chip **limits charge current based on die temperature** and suspends charging at 150 °C. It will slow down rather than fail, but it heats the PCB and the air around it.
- The TPS61090 boost adds about 0.2-0.3 W while playing (about 90 % efficient).

**Box air rise (sealed estimate).**
- ΔT = P / (U·A), with U about 3-6 W/m²K for natural convection in still air.
- For a box about 120 × 60 × 50 mm, A ≈ 0.032 m², so ΔT ≈ **8-15 °C** average.
- On a warm stage (30 °C) the inside reaches 38-45 °C, with hot spots near the PowerBoost.

**Limits.**
- Samsung 35E: charge **0-45 °C**, discharge −10-60 °C (cell surface).
- PETG HDT about 70 °C.
- So the cell, not the plastic, is the binding limit while charging.

**Guidance**
1. **Separate the charger from the cell.**
   - Put the PowerBoost at the **top/outlet end** of the box and the 18650 at the **bottom/inlet end**.
   - Use a printed baffle wall, or at least about 10 mm of air, between them. Never put the PowerBoost directly over the cell.
   - The PowerBoost has nothing on its underside, so stand it off its posts by 3+ mm so air reaches both faces.
   - Face the MCP73871 side toward the outlet vent.
2. **Chimney venting.**
   - Inlet slots low on one face, outlet slots high on the opposite or top face. The height between them drives the flow (the electronics-cooling ventilated-enclosure formula uses "chimney height" and vent area as inputs).
   - The outlet goes right above or beside the PowerBoost.
   - The vents also act as the gas-release path the design review asked for.
   - Keep the slots ≤ 2 mm wide (finger and dust safe) and bridge-printable.
3. **Cell temperature cut-off for about $4.**
   - The PowerBoost's MCP73871 THERM pin goes to a fixed **15 kΩ 0805** (part "THERM") to GND.
   - Replace it with a **10 kΩ NTC taped to the cell** (Adafruit #372, B 3950, $4.00, 457 mm leads).
   - THERM sources 50 µA, and its trip thresholds are 1.24 V (cold) and 0.25 V (hot), i.e. 24.8 kΩ and 5 kΩ.
   - So charging is allowed only between about **6 °C and 41 °C** with B 3950 (3-44 °C with B 3435). This sits inside the 35E's 0-45 °C window.
   - It is a hand rework of one SMD resistor. Locate it on the board and measure first **[unverified]**.
4. **Optional:** halve the charge heat by changing R16 from 1 kΩ to 2 kΩ (I_REG about 500 mA). The cost is about twice the charge time (about 7 h for 3.5 Ah).
5. Keep the design review's rule: measure the inside temperature through one full charge-while-playing cycle before charging unattended in the closed box.

---

## Decisions (one line each)
1. **5 V feed:** (b): PowerBoost 5Vo → Bourns **MF-R110** (DigiKey MF-R110-ND, $0.47) → Sparkle 5V terminal (JP1-1, which is downstream of PTC1). Drop the #5978. Rule: switch OFF before USB into the Sparkle. No diode.
2. **Pod lead:** detachable mini-XLR. **Switchcraft TB3M** on the box (TB3M-ND, $13.24, D-hole 11.28/10.72, nut) + **TA3FLX** on the cable (TA3FLX-ND, $14.22, cable 2.92-4.83 mm). Pins 1 = GND, 2 = 5V, 3 = data. Plug only with power off.
3. **Power switch:** **E-Switch 100SP1K1B25M1QEH** locking-lever toggle (100SP1K1B25M1QEH-ND, $6.00, 40k cycles, 1/4-40 nut, Ø6.35 + key), in a guarded pocket.
4. **Piezo:** drop it. Remove TDK PS1240 445-2525-1-ND from round 2. Leave D33 free. Click = earbud/off.
5. **Heat:** PowerBoost high at the outlet end, cell low at the inlet end, with a baffle or ≥ 10 mm air between them. Low-in/high-out slot vents. Replace the PowerBoost THERM 15 k with an **Adafruit #372** 10 k NTC on the cell (charges only at about 6-41 °C).

---

## Sources
- Mini Sparkle Motion EAGLE schematic/board (nets VBUS, +5V, PTC1, JP1, X5): https://github.com/adafruit/Adafruit-Mini-Sparkle-Motion-PCB ; raw files `Adafruit Mini Sparkle Motion.sch` / `.brd`
- Mini Sparkle Motion pinouts (USB-C 5 V 4 A, "4 Amp resetting fuse", 5V pad to power pixels): https://learn.adafruit.com/adafruit-sparkle-motion-mini/pinouts
- TPS61090 datasheet SLVS484C (load disconnect in shutdown, 2200 mA typ switch limit, short-circuit limiting in precharge): https://www.ti.com/lit/ds/symlink/tps61090.pdf
- PowerBoost 1000C guide (EN disconnect, ~2.5 A peak limiting, "addition of a diode on the output"): https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost?view=all
- PowerBoost 1000C EAGLE schematic (THERM = 15 k 0805, R16 1.0 k on PROG1, EN 200 k to VBAT): https://github.com/adafruit/Adafruit-PowerBoost-1000C
- Bourns MF-R110: https://www.digikey.com/en/products/detail/bourns-inc/MF-R110/259970
- ST 1N5822: https://www.digikey.com/en/products/detail/stmicroelectronics/1N5822/1037332
- Right-angle USB-C pigtails (marketplace only): https://www.newegg.com/p/181-08GT-00518 , https://www.bestbuy.ca/en-ca/product/right-angle-usb-c-to-2-pin-bare-wire-open-end-wire-2m-6ft-90-degree-usb-type-c-male-plug-pigtail-power-cable-22awg-5v-3a-for-usb-c-equipment-installed-or-replacement-repair-diy-c/19689844 ; Adafruit slim right-angle C-C cables: https://www.jameco.com/z/6367-Adafruit-Industries-Slim-Right-Angle-USB-C-to-USB-C-Cable-23mm_2884743.html
- Switchcraft Tini Q-G catalogue pages (life 5,000 operations, forces, wire size, TB panel ≤ 6.35 mm, scoop-proof, cable ≤ 4.32 mm for FL): https://static.chipdip.ru/lib/310/DOC018310934.pdf
- Switchcraft TB3M drawing (D-hole 0.444/0.422, 7/16-32, nut 0.56 flats, washer 0.63): https://www.switchcraft.com/assets/1/24/TB_M_SERIES_CD.PDF ; DigiKey: https://www.digikey.com/en/products/detail/switchcraft-inc/TB3M/137715
- TA3FLX: https://www.digikey.com/en/products/result?keywords=TA3FLX ; TA3FX: https://www.digikey.com/en/products/detail/switchcraft-inc/TA3FX/1290046 ; TA3MLX: https://www.digikey.com/en/products/result?keywords=TA3MLX
- TY3F (drawing + DigiKey): https://www.switchcraft.com/assets/1/24/TY_F_SERIES_CD.PDF , https://www.digikey.com/en/products/detail/switchcraft-inc/TY3F/165286
- Sealed TB3MS / TA3FS (5,000 cycles, IP66; stock problems): https://www.digikey.com/en/products/detail/switchcraft-inc/TB3MS/6221174 , https://www.switchcraft.com/assets/1/24/TB_MS_CD.pdf , https://www.digikey.com/en/products/result?keywords=TA3FS20 , https://www.switchcraft.com/assets/1/24/TA_FS_CD.pdf
- GX12 "500 cycles" (seller listings): https://hubtronics.in/round-shell-connectors/gx12-4pin , https://ifuturetech.org/product/m12-gx12-3-pin-male-female-aviation-plug-connector/
- M8 ≥ 100 cycles: https://files.pepperl-fuchs.com/selector_files/navi/productInfo/edb/206677_eng.pdf , https://harting.com/en-SG/p/M8-Screw-3P-M-ANG-21023593301 ; panel parts: https://digikey.cn/en/products/detail/attend-technology/219A-03FAF/21284912 , https://azcus.digikey.com/en/products/detail/tensility-international-corp/54-00296/16604944
- TRS insertion short: https://patents.justia.com/patent/6672906 , https://forum.allaboutcircuits.com/threads/stereo-jack-as-power-cable-wiring.151816/
- NeoPixel best practices (ground first, 300-500 Ω, 500-1000 µF): https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices
- EG1218: https://www.digikey.com/en/products/detail/e-switch/EG1218/101726 ; life 10,000: https://www.tme.com/il/en/details/eg1218/slide-switches/e-switch/ , https://jp.farnell.com/en-JP/e-switch/eg1218/slide-switch-spdt-0-2a-30vdc-tht/dp/2787232
- E-Switch 100 Series datasheet (40,000 mech, K1 locking lever, bushings): https://configured-product-images.s3.amazonaws.com/Datasheets/100.pdf ; 100SP1K1B25M1QEH: https://www.digikey.com/en/products/detail/e-switch/100SP1K1B25M1QEH/1803136 ; 100SP1T1B1M1QEH: https://www.digikey.com/en/products/result?keywords=100SP1T1B1M1QEH
- PV0H240SS (1M cycles, 12 mm, M12 × 0.75, panel 1-6 mm): https://www.digikey.com/en/products/detail/e-switch/PV0H240SS/5964412 , https://configured-product-images.s3.amazonaws.com/Datasheets/PV0.pdf
- RA1113112R: https://www.digikey.com/en/products/result?keywords=RA1113112R
- Percussion levels: https://www.externalworksindex.co.uk/Docs/1679409205821/preview/Percussion-Play-Sound-Level-Data.pdf , https://orbit.dtu.dk/en/publications/sound-exposure-of-symphony-orchestra-musicians/
- MCP73871 datasheet DS20002090C (thermal regulation, TSD 150 °C, θJA 50 °C/W, 1.54 W example, THERM 50 µA, 1.24/0.25 V): https://cdn.sparkfun.com/assets/0/8/4/4/d/mcp73871_datasheet.pdf
- Samsung INR18650-35E (charge 0-45 °C, discharge −10-60 °C): https://git.wmi.amu.edu.pl/s442333/EmpatycznyRobot_v2/raw/branch/master/datasheets/SAMSUNG-INR18650-35E.pdf
- Enclosure ΔT = P/(U·A), U 3-6 W/m²K: https://industrialmonitordirect.com/blogs/knowledgebase/enclosure-heat-dissipation-formula-control-panel-surface-area-calculation ; ventilated-enclosure formula (chimney height, vent area): https://www.electronics-cooling.com/1997/09/a-practical-formula-for-air-cooled-boards-in-ventilated-enclosures/ ; natural-draft inlet-low/outlet-high: https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9226426
- Adafruit #372 10 k 3950 NTC: https://www.adafruit.com/product/372
