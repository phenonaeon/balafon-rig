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
