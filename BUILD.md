# Build guide: balafon rig control box (true wedge, 2026-10-18)

Model: `enclosure/cad/truewedge.py` (every check passes; report in `truewedge_report.txt`). 3D viewer: https://claude.ai/artifact/9ZMh6jHutGuBeXTXCF95yH
Box: 112 × 76 mm footprint, 31.5 mm high at the front, 59 at the back; it sits on your **right**, with all plugs on its right end.

## 1. Shopping list

### DigiKey (about US$128; free shipping over US$100). Paste into DigiKey's quick add:
```
1, 1528-1349-ND
1, 1528-4741-ND
1, BH-18650-W-ND
2, 1528-4210-ND
2, 1528-6406-ND
2, P124221-ND
2, 1N4148FS-ND
1, SC2589-ND
2, CF14JT1K00CT-ND
2, 399-ESK106M025AC3AA-ND
2, 1528-5993-ND
1, SA5.0ALFCT-ND
2, MF-R110-ND
1, TB3M-ND
1, TA3FLX-ND
1, 141-PVB3F230SS3R1-ND
1, 1528-5625-ND
2, 1528-4401-ND
```
These are, in order:
- PowerBoost 1000C
- 1.5" OLED
- 18650 holder
- 2 × 100 mm STEMMA QT cables
- 2 × pod-chain spare cables
- 2 × 1000 µF capacitors
- 2 × 1N4148 diodes
- earbud jack
- 2 × 1 kΩ resistors
- 2 × 10 µF capacitors
- 2 × USB-C breakouts (1 spare)
- TVS diode
- 2 × polyfuses
- mini-XLR socket + plug
- power switch
- STEMMA QT hub
- 2 × 200 mm STEMMA QT cables

### Battery, magnets, lead cable (not Abra: too pricey; buy to these specs)
| Qty | Part | Must have |
|---|---|---|
| 2 | 18650 cell ([batterycanada.com](https://www.batterycanada.com); one spare) | **Name brand** (Samsung 35E, Molicel M35A, Sony/Murata, LG), **protected, button top**, **length ≤ 70 mm** (the model has 69.5; protected cells run 68–71 mm, so check the listing), Ø18.6 max. 3000–3500 mAh. No "5000 mAh" no-name cells |
| 2 + spare | Disc magnet **10 mm Ø × 5 mm**, N42 or better, nickel plated, axially magnetised | The pocket is Ø10.4, so Ø10.0 ± 0.1. 4–5 mm thick fits; thinner pulls less (the ~17 N lid pull assumes 10 × 5 N42) |
| ~0.6 m | 3-conductor cable, **22–24 AWG** stranded, **round jacket OD 3–4.8 mm** | That's the TA3FLX clamp range. Shielded mic cable is fine (shield → pin 1 GND). 3 separate wires won't clamp |

### Local / hardware store
| Qty | Part | Notes |
|---|---|---|
| 1 | Steel flat bar 3" × 3/16" (76.2 × 4.76 mm), cut to **112 mm** | The floor, ballast and magnet keeper. Deburr and paint it |
| 11 | Pan-head thread-forming screws **2.2 × 6.5 mm** (ST2.2, "PT"/plastite style) | PowerBoost 4, Sparkle 1, encoder 3, hub 3 |
| 4 + 4 nuts | **M2 × 12** pan-head machine screws + M2 hex nuts | USB-C board, driven **from inside** (changed 2026-11-12: from outside the board can't be fitted; see ASSEMBLY.md §5.1) |
| 4 | Pan-head thread-forming screws **1.6 × 5 mm** | OLED |
| 4 | Rubber bump-on feet, about 2.5 mm | Under the plate |
| 1 | 5-minute epoxy | Tray to plate, magnets, holder |
| — | 24–26 AWG silicone hook-up wire, heat shrink, zip ties | Internal wiring |
| 1 | Single earbud with a **right-angle** 3.5 mm plug (or a right-angle adapter) | Easier on the jack |

Tools: soldering iron; PH0 screwdriver (e.g. Wiha 261 PH0 × 40); 9/16" socket on an extension (mini-XLR nut); a socket for the switch nut (size to confirm on arrival); 1/2" spanner (jack nut).

## 2. Print (PETG, not PLA)
- **One upload:** `truewedge_plate.stl` has both parts laid out on one plate, 112 × 168 × 51 mm. It fits all three UVic printers (Ultimaker 3 215 × 215, S5, Bambu X1E); all three do PETG. Ask for **PETG** and **no supports**.
- `truewedge_tray.stl`: floor down.
- `truewedge_hood.stl`: UI face down. The STL is already in print orientation.
- Settings: **0.2 mm layers** (0.4 nozzle; the overhang checks assume 0.2), 4+ walls, 25–40 % infill, **no supports**. About 33 g + 64 g.
- Before the final print, check the real parts against the model. Their sizes aren't all on drawings: the switch nut, the mini-XLR plug and the encoder bushing.

## 3. Assemble (in this order)
1. **Base:** epoxy the tray onto the painted steel plate, edges flush. Stick the 4 feet under the plate.
2. **Hood magnets:** epoxy the 2 magnets into their hood pockets (back-left, front-right). Polarity doesn't matter; they grab the steel.
3. **End-wall connectors (tray), in this order:**
   1. **Power switch (PVB3):** from outside, nut inside. **Tighten before the hub goes in** (the socket passes where the hub sits).
   2. **Mini-XLR (TB3M):** flange outside, nut inside (9/16" socket from inside). Flat of the D-hole down, so the latch button faces up.
   3. **Earbud jack:** flange inside, washer + nut outside, finger-tight + 1/8 turn. A dab of CA on the nut only (no Loctite on PETG).
   4. **USB-C board (#5993):** trim off the 4 small posts behind it if present, push its shell into the sleeve from inside, and fix it with 4 × M2 × 12 screws driven **from inside**, nuts in the outside recesses (ASSEMBLY.md §5.1). The original from-outside design can't be assembled: the shell blocks the board from dropping in.
4. **Holder:** epoxy it between its rails in the front bay.
5. **Wire it** (solder before mounting the boards; short leads, heat shrink):
   - Holder leads → PowerBoost **BAT / GND**. The holder is the cell disconnect.
   - USB-C VBUS → PowerBoost **USB** pad; USB-C GND → GND. Solder the **TVS** across VBUS/GND (band to VBUS).
   - PowerBoost **5Vo → MF-R110 polyfuse → Sparkle 5V terminal**; PowerBoost GND → Sparkle GND terminal.
   - Power switch: **C → PowerBoost EN**, **NC → GND**. Pressed in = ON.
   - PowerBoost **LBO → 1N4148 → Sparkle D14 pad** (diode band toward LBO).
   - Earbud: **Sparkle D27 pad → 1 kΩ → 10 µF (+ toward D27) → jack tip and ring lugs**; sleeve lug → GND.
   - Mini-XLR: pin **1 = GND, 2 = 5V, 3 = data**, from the Sparkle terminals GND, 5V, **D32**.
6. **Mount the boards:**
   - PowerBoost: 4 × 2.2 × 6.5.
   - Sparkle: slide its terminal end under the 2 fixed lips, then 1 × 2.2 × 6.5.
   - Hub: on its 3 posts, 3 × 2.2 × 6.5.
7. **Hood boards:**
   - OLED: landscape, glass to the window, 4 × 1.6 × 5.
   - Encoder: 3 × 2.2 × 6.5, then the knob.
   - Plug a 200 mm cable into each one's **up-slope** socket.
8. **I2C cables:**
   - Sparkle STEMMA QT → hub socket 3 (middle), 100 mm cable.
   - Encoder's 200 mm → hub socket 2.
   - OLED's 200 mm → hub socket 5.
   - Sockets 1 and 4 are spare. All three cables stay plugged in when the hood tips back.
9. **Close:** set the hood on. The magnets pull it down onto the steel. To open, lift at the **front-left corner** (no magnet there) and tip the hood back onto its back wall.

## 4. Pod lead and pods
- Make the 500 mm lead: CC3-22 cable with the **TA3FLX** plug (pins 1 GND, 2 5V, 3 data) at the box end and a JST-SH to pod 1 at the other.
- Put a **1000 µF** capacitor across 5V/GND at pod 1.
- Route it from the box's right end, under the instrument's right corner, up to the back-right corner. **Pod 1 = the highest, smallest blade**; the chain runs high → low (`chain: high-first` in `board/balafon.txt`).
- Tie each pod at its blade's **cord crossing (node)** with an O-ring or thread. **No adhesive on the wood, nothing screwed to the instrument.**

## 5. Firmware
1. Pause NordVPN, then run `python tools/deploy.py`. It installs the libraries (`adafruit_ssd1327`, `adafruit_display_text`, seesaw, neopixel) and uploads the code.
2. If the OLED text is upside down, set `OLED_ROTATION = 270` in `board/ui.py`.
3. Controls: see README "Controls". **Press the switch in = ON.** Hold the dial for more than 2 s to toggle the earbud click.

## 6. First-power checks
1. With the switch off and the cell in: nothing lights.
2. Switch on: the pods glow and the OLED shows the piece and tempo.
3. Plug in USB-C: it charges (PowerBoost LED). Check the box doesn't get warm to the touch after 30 min of charging while playing.
4. Tune the lightest blade with and without its pod tied on (should be within a few cents).
5. Lid pull with a luggage scale (expect about 17 N), and earbud volume (`EARBUD_DUTY` in `board/code.py`).

## Hybrid retrofit print (branch `hybrid-cores3`, 2026-10-28)
**This multi-screen hood is the design being built. Assemble it from `ASSEMBLY.md`**, not §3 above: it adds the CoreS3 wiring, puts the dial on 4 screws (so **12** × 2.2 × 6.5 in all, not 11) and sets a different hood order.
Only the **hood** is new; the tray you already printed is reused unchanged (checked in the model).
**Revised 2026-11-13** after the dry fit: the small screen's window is centred on its lit area, chamfered, and the screen sits 0.9 mm closer to the surface. A hood printed before that date has the old window.
- **File:** `prints/balafon_hybrid_hood_PETG.stl` (= `enclosure/cad/truewedge_hybrid_lid_hood.stl`), already in print orientation (UI face down).
- **Size:** 112.1 × 101.0 × 64.9 mm; fits every UVic printer (smallest bed 215 × 215 × 200).
- **Settings:** **PETG**, 0.2 mm layers, 0.4 nozzle, 4+ walls, 25–40 % infill, **no supports**.
- **Material:** about 78 g, so about **CA$7.80** at UVic's 10¢/g.
- **Mesh:** watertight, 0 non-manifold edges (checked at export).
- **Hardware for the hood:**
  - 2 × M2.5 × 20 button-head, 1.5 mm hex (CoreS3 front corners; decided 2026-11-12, as M5 ships an M2.5 key)
  - 4 × 2.2 × 6.5 thread-forming (dial)
  - 4 × 1.6 × 5 (OLED)
  - 2 magnets (10 × 5 mm)
- **Dial screws:** they go in through the small openings in the back wall, using a long PH0 driver (Wiha 261P PH0 × 75).
