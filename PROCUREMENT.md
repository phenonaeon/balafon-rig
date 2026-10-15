# Parts list (current as of 2026-10-14)

Design: one magnetic clamshell control box (`enclosure/cad/box_sketch.py`, viewer: https://claude.ai/artifact/9ZMh6jHutGuBeXTXCF95yH)
holding the battery, charger, Sparkle, encoder and OLED; a 500 mm lead to 12 glued pods.
Superseded ideas, kept out of this list: Media Dial puck, round 82 mm base, USB-A → C cable, screws into a dial base.

## Round 1: arrived 2026-10-13 (bought from **DigiKey**, not Adafruit direct; shipping was slow)
Mini Sparkle Motion with terminal block (#6314), NeoPixel pods (#5975) + JST SH plug-plug cables, I2C rotary encoder (#5880).
Board flashed with CircuitPython 10.3.1, on WiFi, code deployed (see PLAN.md).

## Round 2: to order. `digikey_order.csv` (DigiKey "Upload a List")
| Qty | Part | Why |
|---|---|---|
| 2 | Adafruit **1781** 18650-size protected cell, 2200 mAh | One running, one charged spare (swap via JST plug) |
| 1 | Adafruit **2465** PowerBoost 1000C | Charges while running, 5.2 V out, no low-current cut-off, EN + LBO pins |
| 1 | Adafruit **5978** USB-C plug breakout | 5 V link: 2 wires from PowerBoost 5Vo/GND, plugs into the Sparkle's USB-C (keeps its 4 A fuse in circuit) |
| 1 | Adafruit **326** 0.96" OLED, STEMMA QT | Piece / speed / loop / low battery. ~20 mA |
| 2 | Adafruit **4210** STEMMA QT 100 mm | Sparkle → encoder → OLED, all inside the box |
| 1 | **E-Switch EG1218** slide switch (= Adafruit 805, which DigiKey had on backorder to ~Jan 2027) | On/off: centre pin to PowerBoost EN, one outer pin to GND (only those two). Body 11.6 × 4 × 5.4 mm + 2 mm slider |
| 2 | **1N4148** diode | LBO → Sparkle GPIO. LBO idles at battery voltage (up to 4.2 V), too high for the ESP32. Diode cathode toward LBO, internal pull-up on the GPIO |
| 2 | Adafruit **6406** JST SH 200 mm | One cut in half for the 500 mm lead's pod end, one spare |
| 2 | Adafruit **5975** pods | Spares |
| 2 | Panasonic **EEU-FR1A102** (DigiKey P124221-ND) 1000 µF 10 V | Across 5V/GND **at the first pod** (Adafruit best practice). Not EEU-FR1A102**L**, which is a different size |

## Suppliers (whole project)
1. **DigiKey**: all Adafruit parts, rounds 1 and 2.
2. **3D Lab Tech** (Calgary): 10 × N52 6×3 mm magnets ($2.45 each; confirm *axial* before ordering; ±0.4 mm tolerance) + M2.5 insert 50-pack ("M2.5 × 3.5 × 4").
3. **Local shop**: 10 × M2.5 × 6 mm screws + 24 AWG stranded wire (fallback for screws: Spool3D).
Plus the print shop. Remodel from **measured** parts once they arrive (magnets, inserts, switch, OLED, PowerBoost).

## Not on DigiKey
Interior Electronics' web shop (checked 2026-10-14) has none of the magnets, inserts, M2.5 screws, CA glue or knobs online; ask the Victoria counter (877-758-3131) or order online.
| Qty | Part | Note |
|---|---|---|
| 10 | **6 × 3 mm N52 magnets, AXIAL** (poles on the flat faces), e.g. JC Magnetics JCN52-DSC6-3 | 8 for 4 pairs + 2 spare. **Not** DigiKey Radial 8996 (diametric, N35). Glue with CA in 6.2 × 3.1 mm pockets. **Alternate polarity corner to corner** so the lid only closes the right way round |
| 10 | **M2.5 × 4 mm brass heat-set inserts** (CNC Kitchen-type: 4.0 mm hole, 4.6 mm OD) | Sparkle 2, PowerBoost 2, encoder 4, + spares. Model pockets: 4.0 × 5.2 mm deep, 1.6 mm walls. Print a test coupon |
| 10 | **M2.5 × 6 mm screws** | Through each board into its insert |
| 1 | Small zip tie | Pod-lead strain relief anchor. ✅ have |
| 0.5 m × 3 | **24 AWG stranded** hook-up wire, 3 colours (red/black/white to match the pods) | The 500 mm control lead. User sourcing locally (2026-10-14). Stranded, not solid: it flexes |
| 1 | Heat-shrink assortment | Lead splice, PowerBoost wiring. ✅ have |
| 1 | Round knob for a 6 mm shaft (yours) | Encoder #5880 has a plain 6 mm shaft (D-flat), no threaded bushing |
| — | micro-USB cable, soldering iron, CA glue | Charging; inserts + 2-wire jobs; magnets |

## Power budget
~240 mA total (ESP32 on WiFi + 12 dim pods + OLED). 2200 mAh × 3.7 V × 0.85 / 5 V ≈ 1.38 Ah at 5 V → **~5.7 h per cell**. The OLED dims after a minute idle.

## Decisions on record
- Battery: single protected 18650 (#1781). Rejected: paralleled loose LiPos (Adafruit staff: unsafe), pouch cell (too temperamental).
- Wiring colours on the pods: red = 5V, black = GND, white = data (Adafruit pod pinout). The cable product pages' "red = ground" refers to the Pico Debug Probe.
- Sparkle terminals: 5V, D32, D33, GND, each data line with a built-in 100 Ω resistor (Adafruit schematic). Pods on D32.
