# Parts survey: click piezo and magnet epoxy

Gathered 2026-10-15. Nothing was bought. Prices and stock are what the pages showed on that day.

The DigiKey product and search pages on digikey.com loaded fine through a plain fetch with no Cloudflare check. The Canadian site digikey.ca uses the same part numbers.

## 1. DigiKey part numbers

| Item | DigiKey PN | Price (USD) | Stock | Source | Status |
|---|---|---|---|---|---|
| **TDK PS1240P02BT** (the bare part inside Adafruit #160) | **445-2525-1-ND** (Cut Tape, min 1) | **$0.73** at 1, $0.546 at 10 | **36,840** in stock | [digikey.com product 935924](https://www.digikey.com/en/products/detail/tdk/PS1240P02BT/935924); same PN and stock on [digikey.com.au](https://www.digikey.com.au/en/products/detail/tdk/PS1240P02BT/935930) | **Verified** |
| TDK PS1240P02BT, reel | 445-2525-3-ND (Tape & Box, min 500) | $0.3496 at 500 | same | same pages | Verified, but not wanted |
| TDK PS1240P02CT3 (thin 3.5 mm version, 60 dB min) | 445-5229-1-ND (Cut Tape) | $0.82 at 1 | 13,021 | [digikey.com product 2179628](https://www.digikey.com/en/products/detail/tdk/PS1240P02CT3/2179628) | Verified. A quieter fallback |
| **Adafruit #160** "Piezo Buzzer PS1240" | **Not found on DigiKey** | — | — | Adafruit's [product page](https://www.adafruit.com/product/160) lists Jameco, Mouser and others as distributors, but not DigiKey. A DigiKey search for "BUZZER PIEZO 3V 12.2MM TH" returns only the two TDK parts. Findchips has no listing for it. | **Not on DigiKey**. Buy the TDK part instead: it is the same component for about half the price. |
| Adafruit #1740 "Small Enclosed Piezo w/Wires" (14 mm, 8 kHz, 9 V rated, 9–40 V range, 2.5 mm thick) | **1528-2219-ND** | $0.95 | **0, non-stock**, 4-week lead time | [digikey.com product 7241464](https://www.digikey.com/en/products/detail/adafruit-industries-llc/1740/7241464) | Verified. Not useful now because there is no stock. |
| Adafruit #1739 | 1528-1566-ND | $0.95 | 1,199 | [digikey.com product 5824413](https://www.digikey.com/en/products/detail/adafruit-industries-llc/1739/5824413) | Verified. **Correction:** #1739 is the **Large** 30 mm flange piezo (2.65 kHz, 12 V), not the small one. The small one is **#1740**. Too big for the box. |

One aggregator (electronicsdatasheets.com) listed 1528-1501-ND for "Adafruit 160". That is **wrong**: DigiKey shows 1528-1501-ND as an Adafruit 2442 servo.

**Recommendation:** add `445-2525-1-ND` to digikey_order.csv, qty 2 (one spare), US$1.46.

## 2. PS1240P02BT specs (TDK datasheet)

Source: TDK "Piezoelectronic buzzers PS series", April 2019 (`20190411 / piezoelectronic_buzzer_ps_en`). I read [a mirrored copy](https://hedberg.ccnysites.cuny.edu/PHYS371/tutorials/kits/datasheets/2820462.pdf); TDK's own [catalogue PDF](https://product.tdk.com/info/en/catalog/datasheets/piezoelectronic_buzzer_ps_en.pdf), dated Feb 2022, returned 403 to the fetch.

- **Diameter:** Ø12.2 ±0.5 mm
- **Height:** 6.5 ±0.5 mm, not counting the pins. DigiKey gives the seated height as 7.8 mm max.
- **Pin spacing:** 5 ±0.5 mm. Two PC pins with a top sound port. The drawing appears to show flat pins about 0.65 × 0.35 mm, but that reading is **unverified**. The "12.7 mm pitch" in the datasheet is the radial-tape pitch, not the pin spacing.
- **Sound pressure:** **70 dB(A) at 10 cm, minimum**, at **4 kHz with a 3 V0-P rectangular wave**, measured at 25 °C. DigiKey's listing says "60 dB @ 3 V, 10 cm"; the TDK datasheet's 70 dB(A) min is the figure to trust. 60 dB min belongs to the thin PS1240P02CT3.
- **At 5 V:** TDK publishes **no figure**. It gives only the 3 V0-P spec and a frequency-response curve at 3 V0-P.
  - Estimate (unverified): sound pressure scales roughly with drive voltage, so 5 V0-P would be about 20·log(5/3) ≈ **+4 dB**.
  - Watch the units. A 0–5 V unipolar square wave is 5 V peak-to-peak, which is only **2.5 V0-P**. That is slightly *below* TDK's 3 V0-P test condition, so expect about 68–69 dB(A) at 10 cm, about 1.6 dB under the rated minimum (estimate).
  - Driving both pins in opposite phase (Adafruit's "differential drive") gives 10 V p-p, i.e. 5 V0-P. That is about 6 dB more and needs a second buffered GPIO.
- **Maximum input:** 30 V0-P, with no DC bias.
- **Capacitance:** **Not published** in the TDK PS-series datasheet, and the distributor spec tables leave it blank. Comparable 12 mm passive piezos are roughly 10–20 nF; for example, Electrokit's 12 mm SMD piezo lists 16 nF. Treat the PS1240's value as **unknown**. With a 100 Ω series resistor, the RC time constant would be about 1–2 µs, negligible at 2–4 kHz.
- **Resonance:** 4 kHz. Adafruit recommends 2–10 kHz, loudest around 4 kHz.
- **Operating temperature:** −10 to +70 °C.

## 3. Abra Electronics: small passive piezo

I went through all 5 pages of [Abra's Buzzers category](https://abra-electronics.com/electromechanical/audible-devices/buzzers/).

| Code | What it is | Price (CAD) | Verdict |
|---|---|---|---|
| **BUZ-100** | "5VDC Miniature Piezo Passive Buzzer", **14×4 mm**, wire leads. The page says it needs "a 100 ohm resistor on the red wire to a PWM source". | **CA$1.03**, in stock | **Best Abra match**: an enclosed passive piezo with wires, the same class as Adafruit #1740. No frequency or sound-pressure spec is given. [page](https://abra-electronics.com/electromechanical/audible-devices/buzzers/buz-100-5vdc-miniature-piezo-passive-buzzer.html) |
| BUZ-200-12MM / BUZ-200-10MM | 12 mm / 10 mm piezo **element**, with red and black wires pre-soldered | CA$1.01 / CA$0.88, in stock | A bare disc meant as a knock sensor. It is quiet unless glued into a resonant cavity. Fallback only. |
| COM-07950 | SparkFun "Piezo Speaker – PC Mount 12mm 2.048kHz" | CA$4.68 | **Magnetic, despite the name.** The page lists coil resistance 42 Ω and 35 mA max. Avoid. |
| BUZ-101 | "PCB Mount Passive Buzzer With Needle" | CA$1.49 | **Magnetic, despite the "piezoelectric" wording.** The page lists coil 42 Ω and 50 mA max. Avoid. |
| BUZ-122 / BUZ-120 | Magnetic, active or self-drive | ~CA$1.3–1.5 | Not wanted. |

Abra does not appear to stock the TDK PS1240 itself.

## 4. Abra Electronics: 2-part fast epoxy

I went through all 3 pages of [Abra's Adhesives category](https://abra-electronics.com/chemicals/adhesives/). Abra has no consumer "5-minute epoxy" tube. The closest match is MG Chemicals Fast Set:

| Code | Product | Price (CAD) | Specs |
|---|---|---|---|
| **8332-25ML** | MG Chemicals 8332 Fast Set Epoxy, 25 mL dual syringe, with mixing cup and paddle | **CA$28.08**, in stock | **5 min working time, full cure in 1 h**, 1500 psi, bonds metal, wood and ceramics. [page](https://abra-electronics.com/chemicals/adhesives/8332-25ml-mg-fast-set-epoxy-25-ml-1-oz-dual-syringe-8332-25ml.html) |
| 8332-50ML | same, 50 mL | CA$42.13 | [page](https://abra-electronics.com/chemicals/adhesives/8332-50ml-mg-fast-set-epoxy-50-ml-1.5-oz.html) |

These are pricey for a few magnets. A hardware-store 5-minute epoxy (Devcon, LePage, Gorilla) costs about CA$8–12, if the user can pick one up locally.
