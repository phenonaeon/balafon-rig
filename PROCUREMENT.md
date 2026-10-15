# Parts list (current as of 2026-10-14)

Design: one magnetic clamshell control box (`enclosure/cad/box_sketch.py`, viewer: https://claude.ai/artifact/9ZMh6jHutGuBeXTXCF95yH)
holding the battery, charger, Sparkle, encoder and OLED; a 500 mm lead to 12 glued pods.
Superseded ideas, kept out of this list: Media Dial puck, round 82 mm base, USB-A → C cable, screws into a dial base.

## Round 1: arrived 2026-10-13 (bought from **DigiKey**, not Adafruit direct; shipping was slow)
Mini Sparkle Motion with terminal block (#6314), NeoPixel pods (#5975) + JST SH plug-plug cables, I2C rotary encoder (#5880).
Board flashed with CircuitPython 10.3.1, on WiFi, code deployed (see PLAN.md).

## Round 2: all-Canadian plan (checked live 2026-10-15)
DigiKey refused to ship the 18650 cell (lithium). Abra (Montreal) has nearly the whole order **in stock in CAD**, including the cell,
so round 2 moves to Canadian shops (no customs). The old DigiKey list stays in `digikey_order.csv` as a fallback.

### Abra Electronics (abra-electronics.com, Montreal; ships across Canada)
| Qty | Abra code | Part | CA$ each | Stock |
|---|---|---|---|---|
| 2 | 1781-ADA | Adafruit 18650 protected cell 2200 mAh, JST-PH | 19.14 | in stock (confirm lithium shipping at checkout) |
| 1 | 2465-ADA | Adafruit PowerBoost 1000C | 38.37 | in stock |
| 1 | 5978-ADA | Adafruit USB-C plug breakout | 5.95 | in stock |
| 2 | 4210-ADA | STEMMA QT cable 100 mm | 2.45 | in stock |
| 1 | 1641-ADA | 1N4148 diode, 10-pack | 2.89 | in stock |
| 2 | 1000AX10 | 1000 µF 10 V electrolytic, **axial** (fine inline at the first pod) | 0.54 | in stock |
| 1 | SSW-120-BB | SPDT slide switch for breadboards (replaces EG1218; **measure it**, the pocket is sized for 11.6 × 4 × 5.4) | 1.53 | listed |
| 1 | CON-JST-SH-3 | JST SH 3-pin pigtail pair, 100 mm, 26 AWG (pod end of the 500 mm lead; replaces cutting a 6406) | 1.49 | listed |
| 2 | CON-JST-SH-3-FF | JST SH 3-pin female-female 20 cm (pod-to-pod spares; = Adafruit 6406) | 1.09 | listed |
| 3 × 1 m | W-S-24-1M | 24 AWG silicone wire (pick red / black / white if offered) | 7.68 | listed |
| 1 | OLED, choose: | **(a)** Adafruit 4440 0.91" 128×32 STEMMA QT, CA$21.92, plug-and-play, one line of text; or **(b)** LCD-OLED-0.96 generic 0.96" I2C SSD1306, CA$12.03 + CON-STQDF-200 STEMMA-to-female cable CA$2.29. **(b): check the header pin order (VCC/GND are swapped on some generic boards) before powering.** | | |

**Not suitable at Abra:** their "326" OLED is the *old* 3.3 V non-STEMMA version (description: "require a 3.3V power supply", SPI wiring). Magnets: smallest disc 10 × 5 mm N35, no 6 × 3. Screws: no M2.5 × 6. Their M2.5 insert kit (H-KIT-BI150-M2, CA$19.75) is "delivery within 2–3 weeks".

### 3D Lab Tech (3dlabtech.ca, Calgary)
- 10 × N52 6 × 3 mm magnets, CA$2.45 each, in stock: **confirm axial**; ±0.4 mm tolerance.
- 1 × M2.5 heat-set inserts, 50-pack ("M2.5 × 3.5 × 4"), CA$6.45–6.95: in their store now, unlike Abra's kit.

### Spool3D (spool3d.ca)
- 10 × M2.5 socket-head screws, 6 mm (CA$0.25–0.45 each).

### Not needed
- Spare pods (#5975): you already have 14 from round 1.
- BC Robotics (Nanaimo) checked too: no PowerBoost 1000C (only the 500), no 0.96" OLED, no USB-C plug breakout; their 18650 cell (BAT-015) is out of stock.

## Suppliers (whole project)
1. **DigiKey**: round 1 (arrived). Round 2 fallback only.
2. **Abra Electronics** (Montreal): round 2 electronics + battery + wire.
3. **3D Lab Tech** (Calgary): magnets + inserts.
4. **Spool3D**: M2.5 screws.
(Interior Electronics Victoria has closed.)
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
