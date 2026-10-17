# Survey: earbud jack that survives heavy wear (2026-10-16)

Scope: a 3.5 mm jack in the printed PETG box (118 x 52 x 46 mm, 2.2 mm walls, shop-printed from STL) for a mono click earbud. The earbud is plugged and unplugged often, and its cord is tugged while the player moves. Sources were read live on 2026-10-16 and are listed at the bottom. **[unverified]** marks values that are not on the drawing and must be measured on arrival.

---

## 1. PCB-mount vs panel-mount

**The ordered SJ1-3525NG** (CP1-3525NG-ND, US$1.20):
- Through-hole right-angle PCB jack with an unthreaded 6.0 mm nose that sticks out 3.3 mm.
- Housing is 12.0 W x 8.5 D (+3.3 nose) x 8 H mm. The bushing is brass, the housing PBT.
- Life is 5,000 cycles. Insertion/withdrawal force is 0.3-3 kg (3-29 N) [Same Sky SJ1-352XNG datasheet].
- It has no nut. Every force on the plug goes through its five solder joints and the PCB, unless the box itself clamps the housing.

**Why it matters (lever arithmetic).**
- A cord tug acts on the plug body about 20-30 mm out from the jack face.
- A 20 N sideways tug therefore puts about 0.4-0.6 N·m of bending on the jack.
- In a PCB jack, that moment ends up in the pins and pads. Practitioners name this as the main failure of board-mounted jacks: a stepped-on or yanked plug levers the jack, the solder joints crack, and the connection goes intermittent. Their fixes are:
  - put the jacks on wires, or on a separate board;
  - or bolt the board to the chassis through the nuts, so the case takes the load [diystompboxes; homerecording.com].
- In a panel jack, a metal flange and nut clamp the wall. The wall takes the moment, and the solder lugs carry only a flexible wire.

**Metal vs plastic bushing.**
- A threaded metal bushing with a nut is clamped into the wall, so the plastic sees only spread-out bearing stress.
- A plastic bushing, or a printed thread, puts the plug's lever load into plastic threads. PETG threads strip or crack under torque; repair guides say to use metal nuts or inserts, never printed threads [QIDI PETG guide; MakerWorld Neutrik-D helper, where printed nut holders loosened after repeated connector swaps].
- All candidates below have nickel-plated brass or copper-alloy bodies and metal nuts.

**Rated life in practice.**
- Standard 3.5 mm parts are rated 5,000 cycles: Same Sky SJ1-352X, SJ-4351X, SJ2-35464B and panel MJ-63032A, plus Switchcraft 35FM3/35RM3 [Same Sky datasheets; DigiKey Switchcraft highlight].
- Premium parts go to 10,000 (Same Sky SJ2-2577X, SJ-3553A-67).
- At 4 plug cycles per day, 5,000 cycles is about 3.4 years. At 10 per day it is about 1.4 years.
- The **contact spring material** sets the wear life. Beryllium-copper (Switchcraft 35FM3/35RM3) is a better spring than the plain brass in the 35PRM3.

**Verdict: use a panel-mount jack with a metal threaded bushing, washer and nut.** Wire it to the ESP32 with 3 short flexible leads. No jack on a PCB.

---

## 2. Part pick (DigiKey, live 2026-10-16)

| | **35RM3LS (recommended)** | 35FM3 (alt 1) | 35PRM3 (alt 2, budget) |
|---|---|---|---|
| DigiKey PN | SC2589-ND | SC2591-ND | SC2590-ND |
| Price (qty 1, USD) | $15.02 | $14.05 | $3.51 |
| Stock | 1,709 | 1,236 | 6,460 |
| Mount style | **Rear** mount: flange inside the wall, hex nut outside | **Front** mount: flange outside, washer + nut inside | **Rear** mount, knurled nut outside |
| Panel thread | 3/8"-32 UNEF, plus an M6x0.5-6g locking nose (3.8 mm) | 3/8"-32 | M6 x 0.75 |
| Panel hole (mfr) | Ø 9.91 mm (0.390") | Ø 9.91 mm | Ø 6.0-6.2 mm (thread 6.0) [standard M6 clearance; not on drawing] |
| Threaded length | 7.1 mm (3/8-32) + 3.8 mm M6 nose | 13.2 mm | 3.5 mm |
| Max panel | about 3.5 mm **[unverified]**: 7.1 thread minus nut and washer | about 9 mm **[unverified]**: 13.2 minus nut/washer and 1 mm spare | about **1.5 mm**: 3.5 thread minus the 2.0 mm nut |
| Flange | Ø 12.7 x 1.8 mm (inside) | Ø 12.7 x 2.2 mm (outside) | Ø 9.5 x 2.1 mm (inside) |
| Nut | hex, copper alloy Ni; A/F about 1/2" (12.7 mm) **[unverified]**, thickness not on the drawing | same hex + steel flat washer | knurled Ø 9.5 x 2.0 mm, no flats (finger-tight only) |
| Body behind panel | about 27 mm (1.8 flange + 12.7 body + 12.7 lugs), Ø 8.4 body; lug span inside Ø 12.7 | about 33.5 mm (20.8 + 12.7), Ø 8.4 body, lugs inside Ø 12.7 | about 22.6 mm (26.1 overall minus 3.5 thread), Ø 7.9 body, Ø 9.5 flange; lugs reach 3.0 mm off-axis |
| Contacts | BeCu, silver | BeCu, silver | brass, nickel |
| Life | 5,000 min. | 5,000 min. | **not stated** on the drawing or the DigiKey page |
| Extras | Sealed IP66 when mated. A panel O-ring between flange and wall keeps clamp preload as PETG creeps. A mating O-ring grips the plug. | Flush front look; nut hidden inside | Cheapest and smallest; thin wall pocket needed |
| Anti-rotation flat/key | none (round thread) | none | none |

Sources: the DigiKey product pages for each PN, and the Switchcraft customer drawings 35RM3_Series_CD, 35FM3_Series_CD and 35PRM3_CD.

**Why 35RM3LS.**
- Rear mount puts the flange inside the wall. An outward cord tug pushes the flange against the PETG (compression, the strong direction), not against the nut threads.
- The hex nut is outside, so it can be re-tightened without opening the box.
- The panel O-ring is a compliant spring under the flange, which helps keep the clamp tight on creeping plastic.
- IP66 when mated is useful for sweat and outdoor gigs.
- It is about 6 mm shorter inside than the 35FM3.
- It accepts any standard 3.5 mm plug. The Switchcraft locking plug is optional.

**Alt 1, 35FM3:** pick it if a flush outside face matters, or if the box needs a thick (3-8 mm) boss. Its nut is inside, so it needs a 1/2" nut driver through the open box.

**Alt 2, 35PRM3:**
- Pick it only if cost or space wins.
- It needs the wall locally thinned to 1.2-1.5 mm in a Ø 14 mm spot-face.
- Its brass springs have no published life rating.

**Drop CP1-3525NG-ND** from the order. Or keep it as a $1.20 spare, but it is not the wear part.

Also checked and rejected:
- Lumberg 1503 09, Same Sky SJ1-3523N/3543/3545 and Kycon STX: PCB-mount, or not confirmed as threaded panel parts at DigiKey.
- Tensility 54-00172: threaded, nut and washer, 5,000 cycles, but no DigiKey stock confirmed.
- Neutrik NMJ: 1/4" only.

---

## 3. Retention in the printed wall (35RM3LS)

1. **Local boss.**
   - Thicken the wall at the jack from 2.2 to **3.0 mm** over a Ø 18 mm round pad on the inside. The flange (Ø 12.7) and the O-ring bear on it.
   - Total clamp stack: about 3.0 mm wall + O-ring + washer + nut, inside the 7.1 mm thread. Verify the nut thickness on arrival. If the stack is too tall, drop the pad to 2.5 mm.
   - Print the pad region solid: 100 % infill, or at least 5 perimeters around the hole.
2. **Clearance hole, no printed thread.**
   - Ø 9.91 nominal. Model it **Ø 10.1 mm**, then ream with a 10 mm or 25/64" drill by hand.
   - Printed horizontal holes droop and come out undersize by about one layer height at the top [Bambu forum; Prusa forum].
3. **Hole orientation.**
   - The hole axis is horizontal in a vertical wall, so use a **teardrop**: a 45° roof with its point about 1 mm above the circle, or a flat-top bridged cap.
   - The round thread only bears on the lower 3/4, so the void above the circle is harmless [Meltio design guide; Prusa forum].
4. **Anti-rotation.**
   - The jack has no flat, so print a **key on the inside**: two ribs 1.2 mm apart, 4 mm tall, that straddle the sleeve solder lug. Alternatively, print a U-saddle that cradles the Ø 8.4 body near the lugs.
   - This stops the body from spinning and twisting the wires even after preload relaxes.
   - Do not rely on a D-flat; none of these jacks has one.
5. **Washer and lock.**
   - Use the supplied steel flat washer under the hex nut, on the outside. Never put a split or star lock washer against PETG: it gouges the plastic and loses preload.
   - To stop the nut backing off, put a small dab of cyanoacrylate or nail varnish on the nut and thread, **metal only**.
   - **No anaerobic threadlocker** (Loctite 242/243). Henkel says these are not recommended on thermoplastics because of stress cracking [Loctite 243 TDS quoted on DJI forum; rcexplorer on ABS].
6. **Torque.**
   - Finger-tight, then **1/8-1/4 turn** with a 1/2" wrench, about **0.4-0.6 N·m**. Neither Switchcraft nor PETG makers publish a torque.
   - Check: T = K·F·d with K about 0.2 and d = 9.5 mm gives F about 260 N at 0.5 N·m. Over the flange annulus (Ø 12.7 - Ø 9.9, about 50 mm²) that is about 5 MPa.
   - Printed PETG yields at about 47-50 MPa [Prusament PETG TDS], so the margin is about 10x.
   - The limit is creep and layer splitting, not crushing, so do not crank it. Re-check the nut after the first week.

## 4. Strain relief on the cord side

Options compared:

| Option | Effect | Downside |
|---|---|---|
| **Right-angle plug on the earbud** (or a right-angle 3.5 mm adapter) | The cord leaves parallel to the wall, so the lever arm drops from about 25 mm to about 8-10 mm. That is about 1/3 the bending moment on the jack. | Plug rotation is unconstrained; fine for TRS. |
| Open cord hook printed on the box, 30-50 mm from the jack | Takes small tugs before the plug sees them. | A tight clip turns a hard yank into a yank on the earbud or box instead of a clean unplug. |
| Deep recess around the jack | Shields the plug from side hits. | Rejects fat plug bodies; collects dirt. |
| Pigtail: short cable from box to an inline socket | The box jack is never cycled; a $5 cable is the wear item. | Its own grommet/strain relief is needed; one more joint; the inline socket flops around. |

**Recommendation:**
- Use a right-angle plug on the earbud cord, or a 3.5 mm right-angle adapter if the earbud has a straight plug.
- Add an **open printed hook** (C-shape, 3 mm gap) 40 mm from the jack, to dress the cord along the box.
- A hard yank should still pull the plug out. Withdrawal force is ≤ 3 kg per the Same Sky class spec, so the plug is the designed breakaway and nothing breaks.
- The pigtail is overkill once the box jack is a 5,000-cycle metal panel part.
- Belt-pack IEM practice is the same: keep the pack close and the cable dressed so movement does not snag it [Behringer PM1].

## 5. Electrical check: ESP32 3.3 V PWM → 1 kΩ → 10 µF → tip+ring

**Firmware today** (board/code.py):
- 2.7 kHz beat, 4.0 kHz accent, 50 % duty square.
- Each beep lasts about 15-18 ms (CLICK_MS = 15, loop about 18 ms).

**Level.**
- After the DC block, the square is ±1.65 V, which is 1.65 V RMS.
- Into the earbud through 1 kΩ:

| Earbud impedance | Voltage across earbud (RMS) | Power | dBm |
|---|---|---|---|
| 32 Ω | 1.65·32/1032 = 51 mV | 82 µW | -10.9 |
| 20 Ω (e.g. Shure SE215, 107 dB SPL/mW) | 32 mV | 52 µW | -12.8 |
| 16 Ω | 26 mV | 42 µW | -13.8 |

- Typical earbuds are 100-115 dB SPL/mW, so the beep is about **86-104 dB SPL**. The SE215 lands at about **94 dB**.
- The square's harmonics and the ear-canal resonance near 3 kHz can add a few dB.

**Exposure.**
- At 200 bpm with 18 ms beeps, the beep is on 6 % of the time. The time-averaged level is the beep level minus 12 dB. At 120 bpm it is minus 14.4 dB.
- A 100 dB beep at 200 bpm therefore averages about 88 dB.
- The NIOSH limit is 85 dBA for 8 h with a 3 dB exchange, so 88 dB allows about 4 h and 91 dB about 2 h. The ceiling is 140 dB [NIOSH 98-126].
- The balafon itself also adds to the dose. The occluding earbud attenuates some of it in that ear.

**Safe maximum.**
- Target a beep at **≤ 95 dB SPL**. That keeps the average at ≤ 83 dB even at 200 bpm, so long sessions stay under the limit before counting the instrument.
- With 1 kΩ, only very sensitive 32 Ω IEMs (≥ 110 dB/mW) exceed that, and only at full duty.

**Volume by PWM duty is sensible.**
- The fundamental scales as sin(πD):

| Duty D | Level |
|---|---|
| 50 % | 0 dB |
| 25 % | -3 dB |
| 10 % | -10 dB |
| 5 % | -16 dB |
| 2 % | -24 dB |

- Make full duty the hard ceiling, set by the resistor. Default to about 10-25 % duty and let the user step up.
- If the chosen earbud is a sensitive IEM, raise the resistor to 2.2 kΩ (-6.4 dB) to lower the ceiling in hardware.

**Filter and pop.**
- The high-pass corner is 1/(2π·1032·10 µF) = **15 Hz**, which is fine.
- The 10 µF also gives τ = 10 ms, about the beep length. So each beep starts with a decaying DC step (the cap charging to D·3.3 V), heard as a soft low "tock" under the tone.
- That is acceptable for a click. A 47-100 µF cap would spread it out if it sounds thumpy.
- Keep the electrolytic's + toward the GPIO: the GPIO side is never negative.

**Shorts while plugging.**
- During insertion the tip contact wipes across the plug sleeve (GND).
- A mono TS plug shorts ring, and therefore the tied tip, to GND permanently.
- Worst case is 3.3 V / 1 kΩ = **3.3 mA**. The ESP32 pin limit is about 40 mA (Espressif forum, current datasheet), so it is harmless indefinitely.
- No extra protection is needed. The 1 kΩ also limits ESD current into the pin.
- Tying tip and ring drives both drivers of a stereo headset in parallel (16 Ω||16 Ω = 8 Ω). That is still fine: 1.6 mA, 13 mV, about 21 µW total, so each ear is about 6 dB quieter than a single earbud.

---

## Sources
- Same Sky SJ1-352XNG datasheet (life 5,000, force 0.3-3 kg, dimensions): https://www.sameskydevices.com/product/resource/sj1-352xng.pdf
- Same Sky datasheets (SJ-4351X, SJ2-2577X, MJ-63032A life ratings): https://www.sameskydevices.com/product/resource/sj-4351x.pdf , https://www.mouser.lt/datasheet/3/6118/1/sj2_2577x_smt.pdf , https://sameskydevices.com/product/resource/mj-63032a.pdf
- DigiKey Switchcraft 3.5 mm panel stereo jacks highlight (5,000 insertions, series list): https://www.digikey.com/en/product-highlight/s/switchcraft/3-5-mm-panel-mount-stereo-jacks
- DigiKey 35RM3LS: https://www.digikey.com/en/products/detail/switchcraft-inc/35RM3LS/6695850 ; drawing: https://www.switchcraft.com/assets/1/24/35RM3_Series_CD.PDF
- DigiKey 35FM3: https://www.digikey.com/en/products/detail/switchcraft-inc/35FM3/6695852 ; drawing: https://www.switchcraft.com/assets/1/24/35FM3_Series_CD.PDF
- DigiKey 35PRM3: https://www.digikey.com/en/products/detail/switchcraft-inc/35PRM3/6695851 ; drawing: https://www.switchcraft.com/assets/1/24/35PRM3_CD.PDF
- DigiKey 35FM3LS: https://www.digikey.com/en/products/detail/switchcraft-inc/35FM3LS/6695854
- PCB-jack solder-joint failures (practitioners): https://diystompboxes.com/smfforum/index.php?msg=994417 , https://homerecording.com/bbs/threads/circuit-board-mounted-jack.404692/
- PETG threads and clearance: https://qidi3d.com/ru/blogs/print-lab/petg-refrigerator-handle-repair-guide ; printed nut holders loosening: https://makerworld.com/en/models/941903
- Horizontal holes and teardrops: https://forum.prusa3d.com/forum/prusaslicer/horizontal-holes-2/ , https://meltio3d.com/wp-content/uploads/2024/02/Meltio_Whitepapers_Design-Guidelines.pdf , https://forum.bambulab.com/t/holes-are-not-printed-cleanly/190851
- Anaerobic threadlocker vs thermoplastics: https://forum.dji.com/thread-121959-1-1.html (quotes Loctite 243 TDS), https://rcexplorer.se/?p=7885
- Prusament PETG yield 46-50 MPa: https://filament2print.com/en/pet-petg-cpe/3427-prusament-petg-.html
- NIOSH REL 85 dBA / 3 dB / 140 dB: https://nonoise.org/library/niosh/criteria.htm
- Shure SE215 107 dB SPL/mW: https://www.adorama.com/shse215cl.html
- ESP32 GPIO 40 mA: https://esp32.com/viewtopic.php?p=25316
- Belt-pack cable practice: https://www.fullcompass.com/common/files/40001-PM1BEHRINGERDataSheet.pdf
