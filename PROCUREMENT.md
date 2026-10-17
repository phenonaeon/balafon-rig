# Parts list (current as of 2026-10-15)

Design: one magnetic clamshell control box (`enclosure/cad/box_sketch.py`, viewer: https://claude.ai/artifact/9ZMh6jHutGuBeXTXCF95yH)
holding the battery, charger, Sparkle, encoder and OLED; a 500 mm lead to 12 glued pods.
Superseded ideas, kept out of this list: Media Dial puck, round 82 mm base, USB-A → C cable, screws into a dial base.

## Round 1: arrived 2026-10-13 (bought from **DigiKey**, not Adafruit direct; shipping was slow)
Mini Sparkle Motion with terminal block (#6314), NeoPixel pods (#5975) + JST SH plug-plug cables, I2C rotary encoder (#5880).
Board flashed with CircuitPython 10.3.1, on WiFi, code deployed (see PLAN.md).

## Round 2: two orders (checked live 2026-10-15)
Battery stays **built in**, in a holder so cells swap without tools. No external power bank.
DigiKey won't ship lithium cells and Amazon.ca only lists no-name cells with impossible capacity ratings,
so the cells come from Abra. Everything else comes from DigiKey.

### DigiKey (`digikey_order.csv` / `digikey_quick_add.txt`): prices in USD, free shipping over US$100
Revised 2026-10-16 for the clean-sheet wedge box (decisions in `tasks/survey_interfaces.md`, `survey_jack.md`, `survey_usbc.md`).
| Qty | DigiKey # | Part | US$ each |
|---|---|---|---|
| 1 | 1528-1349-ND | Adafruit PowerBoost 1000C | 19.95 |
| 1 | 1528-1512-ND | Adafruit 938 OLED 1.3" 128×64, STEMMA QT | 19.95 |
| 1 | BH-18650-W-ND | MPD BH-18650-W holder, for protected cells, 6" leads | 3.64 |
| 2 | 1528-4210-ND | STEMMA QT cable 100 mm | ≈0.95 |
| 2 | 1528-6406-ND | JST SH 3-pin plug-plug 200 mm (pod chain spares) | ≈0.95 |
| 2 | P124221-ND | 1000 µF 10 V, at pod 1 | ≈0.60 |
| 2 | 1N4148FS-ND | 1N4148, LBO → D14 | ≈0.15 |
| 1 | SC2589-ND | Switchcraft 35RM3LS panel jack: **earbud click** (5,000 cycles, nut) | 15.02 |
| 2 | CF14JT1K00CT-ND | 1 kΩ, earbud series | 0.10 |
| 2 | 399-ESK106M025AC3AA-ND | 10 µF 25 V, earbud DC block | 0.21 |
| 2 | 1528-5993-ND | Adafruit #5993 USB-C vertical breakout: **charge port** (5.1 kΩ on CC1+CC2, plain 5 V); 1 spare | 2.95 |
| 1 | SA5.0ALFCT-ND | SA5.0A TVS across charge VBUS/GND | 0.64 |
| 2 | MF-R110-ND | Bourns MF-R110 polyfuse: PowerBoost 5Vo → Sparkle 5V terminal (replaces the #5978 plug link) | 0.47 |
| 1 | TB3M-ND | Switchcraft TB3M mini-XLR panel male: **detachable pod lead** (5,000 cycles, latching, D-hole) | 13.24 |
| 1 | TA3FLX-ND | Switchcraft TA3FLX mini-XLR cable female (pins 1 = GND, 2 = 5V, 3 = data) | 14.22 |
| 1 | 100SP1K1B25M1QEH-ND | E-Switch locking-lever sub-mini toggle: **power** (40,000 cycles, nut) | 6.00 |

Total ≈ US$105, **over the free-shipping line**.
Dropped from earlier lists: #5978 USB-C plug link, EG1218 slide switch, PS1240 piezo (masked by the balafon), the 18650 (DigiKey won't ship it), spare pods.
Optional: Adafruit #372 10 kΩ thermistor to replace the PowerBoost's 15 kΩ TS resistor (charging only allowed when the cell is about 6–41 °C).

### Abra Electronics (CA$50 minimum, Canada Post rates at checkout)
| Qty | Abra code | Part | CA$ each |
|---|---|---|---|
| 2 | BAT-18650-S35E-BP | Samsung 35E 3500 mAh **protected button-top** 18650 (one in, one charged spare) | 24.95, in stock |
| 1 | MAG-N-10X5 | 10 × 5 mm N35 magnets, pack of 10 (2.6 kg pull each); 8 used | 4.99, in stock |
| 1 | CC3-22 | 3-conductor 22 AWG cable for the 500 mm pod lead | 0.79, in stock |

Total CA$55.68 + shipping. Holder leads solder to the PowerBoost's BAT/GND pins.
Runtime with the 35E: 3500 mAh × 3.7 V × 0.85 / 5 V ≈ 2.2 Ah → **≈9 h**.

**Magnet alternative (Amazon.ca, only if you want 6 × 3):** N52 6 × 3 only comes in a 150-pack (AplysiaTech, CA$43.30).
The 40-pack at CA$11.99 (MEALOS) is really 6 × 2.6 mm and doesn't state a grade. Abra's 10 × 5 rides along with the cells for CA$4.99.

### Box (draft 6, 2026-10-16): 118 × 55 × 46 mm, PETG
No inserts or screws. The Sparkle and PowerBoost clip under printed snap hooks (removable); the encoder and OLED are heat-staked.
The magnets and holder go in with **5-minute epoxy** (hardware store, ~CA$8–12; Abra only has MG Chemicals 8332-25ML at CA$28.08).
The earbud jack's own washer and nut clamp it to the wall. See `enclosure/README.md`.

### Checked and rejected
- Abra for the Adafruit boards: PowerBoost CA$38.37 vs US$19.95 at DigiKey. PiShop.ca CA$30.95.
- BC Robotics: no PowerBoost 1000C; cell out of stock.
- Amazon.ca cells: only unbranded "3500/3800/5200 mAh" cells. Don't put those in a closed box.
- Pi Supply (UK): not checked; international shipping on UK prices.
- Spare pods: you already have 14.

## Suppliers (whole project)
1. **DigiKey**: round 1 (arrived) and round 2 electronics.
2. **Abra Electronics** (Montreal): cells, magnets, lead cable.
(Interior Electronics Victoria has closed.) Plus the print shop.

## Already have / user supplies
Zip ties, heat shrink, round knob (printed, 6 mm D-shaft), micro-USB cable, soldering iron, CA glue.

## Power budget
~240 mA total (ESP32 on WiFi + 12 dim pods + OLED). Samsung 35E: 3500 mAh × 3.7 V × 0.85 / 5 V ≈ 2.2 Ah at 5 V → **~9 h per cell**. The OLED dims after a minute idle.

## Decisions on record
- Earbud jack: panel-mount Switchcraft 35RM3LS, not a PCB jack: plug-in and cord forces go into the wall via flange + nut, not solder joints (tasks/survey_jack.md). Use a right-angle earbud plug.
- Display: Adafruit 938 1.3" OLED for instant compatibility (STEMMA QT plug-in like the encoder, SSD1306 like the code, in the DigiKey order, Adafruit CAD for the lid). Waveshare not compared on price.
- Battery: single protected button-top 18650 (Samsung 35E) in an MPD holder, built in and swappable. Rejected: external power bank (bulky), Adafruit #1781 (DigiKey won't ship it). Rejected: paralleled loose LiPos (Adafruit staff: unsafe), pouch cell (too temperamental).
- Wiring colours on the pods: red = 5V, black = GND, white = data (Adafruit pod pinout). The cable product pages' "red = ground" refers to the Pico Debug Probe.
- Sparkle terminals: 5V, D32, D33, GND, each data line with a built-in 100 Ω resistor (Adafruit schematic). Pods on D32.
