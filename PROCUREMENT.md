# Procurement round 2 (checked live 2026-10-13)

Goal: nothing fried, no parts bottleneck mid-build. ✅ = needed, ◻ = depends on a decision.

## A. Protect the electronics
| ✅ | Item | Why | Where |
|---|---|---|---|
| ✅ | **1000 µF electrolytic, ≥6.3 V** (10 V / 16 V fine), buy 2 | Adafruit best practice across 5V/GND at the first pod. **Adafruit doesn't stock it.** | Local electronics shop, DigiKey, Mouser (< $1) |
| ✅ | **5V USB-C wall supply, ≥2 A** | Runs the board + 12 pods. The Sparkle has USB-C 5.1 kΩ CC resistors (R2/R4 in Adafruit's schematic), so any normal USB-C charger supplies 5V. Adafruit's own #5801/#5802 ($5.95) are **out of stock**. A decent phone charger works. | Any |
| ✅ | Multimeter with continuity beep | Check the cut lead (red / black / white) before power | You likely have one |

## B. Wiring (pods + dial)
| ✅ | Item | Qty | Price / stock |
|---|---|---|---|
| ✅ | JST SH 3-pin plug-plug **100 mm** [#6404](https://www.adafruit.com/product/6404) | depends on blade spacing (measure!) | $1.50, in stock |
| ✅ | JST SH 3-pin plug-plug **200 mm** [#6406](https://www.adafruit.com/product/6406) | + 2 spares, one gets cut for the board lead | $1.75, in stock |
| ✅ | Spare pods [#5975](https://www.adafruit.com/product/5975) | 2 (if not already 14) | $1.50, in stock |
| ◻ | STEMMA QT cable 100 mm [#4210](https://www.adafruit.com/product/4210) / 200 mm #4401 / 300 mm #5384 / 400 mm #5385 | 1–2, by layout (dial ↔ board ↔ OLED). Keep I2C short. | 100 mm: $0.95, in stock |
| ◻ | If the board sits more than ~20 cm from the first pod: 3-conductor silicone wire + heat-shrink, soldered to the cut lead | 1 m | — |

## C. Dial hardware
| ✅ | Item | Note |
|---|---|---|
| ✅ | **4 × M2.5 × 6 mm steel machine screws** | Encoder → dial base (Adafruit's build guide). Into the printed case, never the balafon. Steel bites printed plastic better than nylon. |
| ◻ | Fallback: Adafruit nylon M2.5 kit [#3299](https://www.adafruit.com/product/3299) | $16.95, in stock, includes 80 × M2.5×6 |

## D. Display (decision pending)
| ◻ | [0.96" 128×64 OLED #326](https://www.adafruit.com/product/326) | $17.50, in stock. Needs the add-on base (to be designed) + 1 STEMMA QT cable. |

## E. Pod covers + mounting
- Covers: **designing a custom snap-over cap** from Adafruit's own pod 3D model (`Adafruit_CAD_Parts/5975 NeoPixel Breakout`, 12.2 × 11.4 × 5.9 mm). Thin diffusing top, slots for both JST SH plugs, flat base for gluing. **Printables has no cap made for these pods** (searched 2026-10-13). Print in white or translucent PLA/PETG on the same plate as the cases.
- Removable adhesive to test (M2): low-temp hot glue sticks, silicone gel pads, painter's tape + VHB. Test on a hidden spot first.

## Before ordering, measure
1. **Blade centre-to-centre spacing** (12 blades): sets how many 100 mm vs 200 mm cables.
2. **Where the board/dial will sit** relative to blade 1: sets the lead length and the STEMMA QT cable length.

## F. Battery (DECIDED 2026-10-13: single 18650)
- **Cell:** Adafruit protected Li-ion 18650-size [#1781](https://www.adafruit.com/product/1781), 2200 mAh, 69 × 18 mm, over-charge, over-discharge and over-current protection, JST-PH lead. $9.95, in stock. **Buy 2** so a charged spare can be swapped in by unplugging the JST plug.
- **Charger + 5V boost:** Adafruit PowerBoost 1000C [#2465](https://www.adafruit.com/product/2465): load-sharing charger (runs while charging), 5.2 V up to 1 A, no low-current cut-off, LBO LED, EN pin. $19.95, 94 in stock. The USB-A output jack ships loose (6 solder joints).
- On/off: small slide switch on the EN pin. Lead: short USB-A → USB-C into the Sparkle (keeps its 4 A fuse in circuit).
- Runtime estimate: 2200 mAh × 3.7 V × 0.85 / 5 V ≈ 1.38 Ah at 5 V → **~6 h at ~220 mA**.
- **Rejected:** stacking/paralleling loose LiPo cells (Adafruit staff: unsafe, cells unmatched), pouch cell (user: too temperamental).
- Enclosure: the add-on base under the dial grows to **~82 mm** across to fit the 69 mm cell. Board + PowerBoost (+ optional OLED) go in it too.

## G. DigiKey order (2026-10-13), `digikey_order.csv` (upload via DigiKey "Upload a List")
Built from manufacturer part numbers; DigiKey shows live stock/price on upload. Adafruit's DigiKey numbers follow `1528-<id>-ND` (e.g. 6406 → 1528-6406-ND, 176 in stock 2026-10-13).
- Capacitor: Panasonic **EEU-FR1A102** (DigiKey P124221-ND), 1000 µF 10 V radial, 10 mm dia. Don't swap in EEU-FR1A102**L**: it's a different size.
- OLED power: Adafruit lists ~20 mA typical → rig ≈ 240 mA → ~5.7 h per 18650. Software dims the OLED after inactivity (also prevents burn-in) and redraws only on change (I2C refresh would otherwise stall LED timing).
- **Not on DigiKey:** 4 × M2.5 × 6 mm steel pan-head screws (dial encoder posts). Get them at a hardware store, or the uxcell pack Adafruit's guide links. Fallback: Adafruit nylon kit #3299.
- **Also needed, probably already owned:** a micro-USB cable (the PowerBoost's charge input is micro-USB), a soldering iron (PowerBoost USB-A jack, switch, lead splice).

## H. Control box hardware (2026-10-14, from the modelled clamshell)
- **Magnets:** 8 (+2 spare) × **6 × 3 mm N52, AXIAL** (poles on the flat faces), e.g. JC Magnetics JCN52-DSC6-3. **Not** DigiKey Radial 8996: that one is diametric N35. Pockets 6.2 × 3.1 mm for CA glue; print a test coupon first; mark polarity.
- **M2.5 brass heat-set inserts** × 8 (+spares): Sparkle 2, PowerBoost 2, encoder 4. Pocket 3.4 mm × 4.2 mm deep in the model; adjust to the insert you buy.
- **M2.5 × 6 mm screws** × 8 (+4 for the old dial plan, if still wanted).
- **Adafruit USB-C plug breakout #5978** ($2.95, in stock): replaces the USB-A jack + #4472 cable. 2 wires from PowerBoost 5Vo/GND. *Drop #4472 from the DigiKey list.*
- 1 small zip tie (pod-lead strain relief).
