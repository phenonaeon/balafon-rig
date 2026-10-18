# Survey: flush, nut-mounted power switch (2026-10-17)

Replaces the E-Switch 100SP1K1B25M1QEH locking-lever toggle (`survey_interfaces.md` §3). Its lever tip is 18.0 from the end-wall face, and with the porch dropped (`concept_truewedge.md`) nothing on the I/O end face may stand more than about 2-3 mm proud.

**Duty:** switch PowerBoost EN to GND (microamps, so any rating works). EN is pulled up on the board: **contact closed = box OFF**.

**Wall:** 3.0 mm printed PETG, vertical I/O end face, z 31.5 (front) to 54.6 (back). The TB3M, 35RM3LS and #5993 share it.

**Sources:** all prices and stock are DigiKey product pages fetched 2026-10-17. All dimensions are from the manufacturers' datasheets (links at the end).

## 1. What the market offers
- **12 mm latching anti-vandal switches are rare at franchised distributors.** E-Switch's 12 mm parts (PV0, PV5) are momentary only, per the PV0 and PV5 datasheets. The many 12 mm latching parts on Amazon and AliExpress (URTONE, RJS, Daier) have no traceable datasheet or distributor. The one 12 mm latching part at DigiKey is the **CIT Relay & Switch FH series (FHL…)**.
- **The 16 mm latching options at DigiKey** are E-Switch PVB3 (successor of the obsolete PVA3), PVA6L (domed and illuminated only), APEM AV 16 latching and Bulgin MP0045/1E.
- **Schurter MSM LA** comes only in 19 and 22 mm. It is 46 deep, and its actuator stands proud when OFF (DigiKey highlight). Rejected.

## 2. Comparison

| | **CIT FHLASBX** | E-Switch PVB3F230SS3R1 | Bulgin MP0045/1E0NN000 | APEM AV0611A200 | (old) E-Switch 100SP1K1B25M1QEH |
|---|---|---|---|---|---|
| DigiKey PN | **2449-FHLASBX-ND** | 141-PVB3F230SS3R1-ND | 708-1615-ND | AV0611A200 (DK 1798662) | 100SP1K1B25M1QEH-ND |
| Price (qty 1) | **$9.47** ($8.17 @10) | $20.47 | $38.74 | $68.77 | $6.00 |
| Stock | **173** (9 wk lead) | 238 (10 wk) | 56 (17 wk) | 36 | 1,106 (§3) |
| Action / contacts | latching push-push, **SPST-NO only** ("On-Off") | latching, **SPDT** On-On | latching, DPDT | latching, SPST Off-On | locking lever SPDT |
| Size / cutout | **Ø12.0 round**, M12×0.75 thread 17.25 long | Ø16.0 with **D-flat 14.6** (anti-rotation), M16×1.0 | Ø16.2 round, M16 | Ø16.2 round, M16×1.0 | Ø6.35 + keyway |
| Anti-rotation | none (round thread, no flat) | **yes: 14.6 flats on the thread** | none shown | none shown | keyed washer |
| Panel thickness | not stated; 17.25 thread, so 3.0 (or pad-thickened to ~8) is fine | 1-7 | ≤10 | 1-6 | — |
| Bezel Ø × proud | **Ø14 × 1.5**, actuator Ø9 flush in bezel (worst case 2.25 if the unlabelled 0.75 is actuator rise) | Ø18 × 1.5, flat actuator flush with bezel | Ø18 × 2.0 (low profile) | Ø18 × 1.5 **+ 3.0 actuator = 4.5** ✗ | lever 18.0 ✗ |
| Depth behind 3.0 wall, terminals included | **25.1** (28.10 from bezel underside; 32 max with LED) | 30.0 (33.0 from bezel underside) | ≈33.5 (29.5 body + 7.0 tags) | ≈23.5 (9.0 + 15.2 + 2.3) | 19.45 |
| Nut | **hex 14 A/F**, 16 across corners | **not on datasheet†** | ≈19 A/F (21.9 across corners) | 19 A/F | Ø13 socket |
| Mech. life | 100,000 | **500,000** (latching) | 200,000 | 200,000 | 40,000 |
| IP (front) | IP60 (latching; momentary is IP67) | **IP67** | IP40 | IP65 option | — |
| Illumination | none (X = no LED) | RGB ring fitted (in-stock part); the plain PVB3F230SS is 0 stock, 40-pc bulk | none | none | — |
| Verdict | **Pick** | Runner-up (IP67, SPDT, keyed, but larger and deeper) | Too deep, pricey, IP40 | Fails ≤3 mm proud; price | Fails, porch gone |

IP rating hardly matters here. The box already has an open USB-C mouth, a jack and exhaust slots, so IP60 vs IP67 at the switch changes nothing.

## 3. Recommendation: CIT FHLASBX (latching, flush non-illuminated actuator, brushed stainless, solder lugs, no LED)

Part code from the FH datasheet: FH | L latching | A flush, non-illuminated | S stainless | B solder lugs | X no LED. The black anodised version is FHLABBX (2449-FHLABBX-ND, $9.24, 32 in stock).

**Why**
- It is the smallest real-datasheet latching metal switch at DigiKey: Ø14 bezel, 25.1 deep behind the wall.
- Nothing stands more than 1.5 proud (2.25 worst case).
- It has a metal M12 thread and nut, 100k cycles (about 137 years at 2 per day), solder lugs and $9.47 in stock.
- It fits close to the old K1 spot. Its Ø14 bezel and 16 mm nut corners are smaller than the PVB3's Ø18 bezel and nut of about 22 mm corners. The PVB3 would need re-placing on the front (low) end of the end face, where the height is only 31.5-38.

**Polarity: what you must accept.** The FH is SPST-NO only.
- Button latched **in** = contact closed = EN to GND = **OFF**.
- Button **out**, flush with the bezel = **ON**.
- State is visible and tactile as button height: sunk = off, flush = on. Mark the bezel or the wall "IN = OFF".
- If "press in = on" is a must, take the **PVB3F230SS3R1** instead and wire C → EN and **NC** → GND. Pressed in, NC opens and the box is ON. You get IP67, 500k cycles and a keyed D-cutout, but it costs $20.47, needs about 30 depth and a Ø18 head, and has unused RGB LEDs.
- **Either way, a hard knock on the button toggles it.** It is a push-push action, so the knock can switch the box off, or on inside a bag. The user accepted this ("don't worry about my knee").

### CAD data (FH datasheet Rev D 03/2025, latching drawing, page 4; † = not on the datasheet, measure on arrival)

| Item | Value |
|---|---|
| Panel cutout | **Ø12.0** round, no keyway. Print Ø12.2 for PETG shrink |
| Thread | **M12 × 0.75**, 17.25 long from the bezel underside |
| Front bezel | **Ø14.0 × 1.50**, actuator Ø9.0 in the bezel (O-ring under the bezel, supplied). Outside zone: Ø14 × 1.5 (allow 2.25) |
| Mounting | front mount: insert from outside, **hex nut inside** |
| Nut | **14 A/F**, 16.0-16.2 across corners. Thickness not given† (assume 2.5 for CAD). One hex nut and one O-ring are supplied |
| Body behind the outer face (3.0 wall) | thread Ø12 for 14.25 (minus nut), then the switch housing (≤ Ø12†) to **25.1 total incl. terminals** |
| Terminals | 2 × solder tab, **2.00 × 0.50**, at the rear end. Contact 1 = EN, contact 2 = GND. Keep-out for wires and solder: +6 behind the tabs, so plan for **≈31** of axial room |
| Envelope for checks.py | cylinder Ø16.2 (nut corners) × (3.0 wall + nut 2.5†) at the wall, then Ø12 × 22.6 to the tab tips, then a wire zone of 6 |
| Torque | not stated for FH. Use **hand-tight, ≈0.6 Nm** (E-Switch's spec for its M12 anti-vandal PV0/PV5) so the PETG doesn't creep. Add a thin **printed boss or flat land** around the hole so the nut seats flat |
| Anti-rotation | **none on the part.** A push-push button carries axial load, not torque, so the nut clamp holds. For extra grip, print the cutout with a 0.2 crush rib or use thread-lock on the nut. Do not glue it to the wall: it is a wear part |
| Tool | **14 mm hex socket**, 1/4" drive, OD about 19-20. It goes on from inside, along the switch axis, **before soldering** (a deep socket is needed to pass over the 25 mm body). Or use a **14 mm open-end spanner**: head about 6-7 thick × 30 wide, swung in a slab just behind the wall. A 14 mm combination spanner is standard in any metric set |

### Wiring
- Contact 1 → PowerBoost EN, contact 2 → PowerBoost GND. Contacts are interchangeable (SPST).
- Box ON = button out. Box OFF = button latched in.

## Sources
- CIT FH datasheet Rev D 03/2025: https://www.citrelay.com/wp-content/uploads/2025/05/FH.pdf (ordering code p.2, latching dimensions p.4, specs p.1, schematic and cutout p.6)
- DigiKey FHLASBX: https://www.digikey.com/en/products/detail/cit-relay-and-switch/FHLASBX/12503640
- DigiKey FHLABBX: https://www.digikey.com/en/products/detail/cit-relay-and-switch/FHLABBX/12503511
- DigiKey FH series list: https://www.digikey.com/en/product-highlight/c/cit/fh-series-anti-vandal-pushbutton-switch
- E-Switch PVB3 datasheet (7/1/2026): https://configured-product-images.s3.amazonaws.com/Datasheets/PVB3.pdf
- DigiKey PVB3F230SS3R1: https://www.digikey.com/en/products/detail/e-switch/PVB3F230SS3R1/22237115
- DigiKey PVB3F230SS: https://www.digikey.com/en/products/detail/e-switch/PVB3F230SS/24614880
- E-Switch PV0 / PV5 / PVA3 / PVA6 datasheets (M12 momentary only; PVA6L domed and illuminated): https://configured-product-images.s3.amazonaws.com/Datasheets/PV0.pdf, …/PV5.pdf, …/PVA3.pdf, …/PVA6.pdf
- DigiKey PVA6LRE212G1: https://www.digikey.com/en/products/detail/e-switch/PVA6LRE212G1/7423422
- E-Switch PV series overview: https://www.e-switch.com/news-events/blog/new-product/pv-series-antivandal-switch-stainless-steel-pushbutton-tamper-proof/
- APEM AV catalogue (B-133, 16 mm latching): https://www.farnell.com/datasheets/1564503.pdf. AV-16 latching page: https://www.apem.com/en-us/panel-switches/pushbutton-switches/av-16-latching. DigiKey: https://www.digikey.com/en/products/detail/apem-inc/AV0611A200/1798662
- Bulgin MP switches datasheet: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/359/MP_Switches.pdf. DigiKey: https://www.digikey.com/en/products/detail/bulgin/MP0045-1E0NN000/3904765
- Schurter MSM LA: https://www.schurter.com/en/datasheet/typ_MSM_LA.pdf. DigiKey highlight: https://www.digikey.com/en/product-highlight/s/schurter/metal-pushbutton-switch-with-latching-action
