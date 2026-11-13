# Design list: HYBRID fork (branch `hybrid-cores3`, 2026-10-21)
> **Superseded in parts (2026-11-09). The built design is the multi-screen hood (`tasks/hybrid_lid_budget.md`, `ASSEMBLY.md`):**
> - The **hub #5625 and both 200 mm cables are back** (Sparkle → hub → OLED + dial), and the **1.5" OLED stays** next to the CoreS3. All were ordered.
> - The link protocol is **compact text lines, not JSON** (`tasks/timing_protocol_plan.md`, 2026-10-27).
> - The CoreS3 5 V comes from its **own MF-R110** (the second one ordered), not a shared branch, so a CoreS3 fault can't drop the pods (`ASSEMBLY.md` §3.1).
> - The CoreS3 power button is inside the box. **Confirmed on the bench 2026-11-09: it boots as soon as USB 5 V is applied**, so the rig switch turns it on and off.
Base: `tasks/design_list.md` (main). Everything there still applies **except** the changes below.

## Changes vs main
- **Screen and touch UI: M5Stack CoreS3 SE (K128-SE, DigiKey US$38.90)**, docked in a pocket on the slope with its screen flush to the hood surface. It replaces the 1.5" OLED #4741 and its window.
  - 54.0 × 54.0 × 15.5 mm, 37.8 g; 2" 320×240 IPS with FT6336U capacitive touch at 0x38 (supported by `adafruit_focaltouch`); 1 W speaker; no battery (it is powered from the box).
  - Sources: M5 SE docs, circuitpython.org/board/m5stack_cores3 (CircuitPython 10.3.1 with `busio.UART`, `espnow`, `displayio`).
- **Link: UART.** Sparkle TX/RX pads (GPIO25/26) ↔ CoreS3 SE Grove **PORT.A (G1/G2)**, the SE's only Grove socket, with the UART opened on G1/G2 in firmware. Wire GND/TX/RX only, not the Grove 5 V. Both sides are 3.3 V logic. The CoreS3 sends commands (piece, tempo, mode, click); the Sparkle sends state (position, battery).
- **CoreS3 power:** PowerBoost 5Vo → the polyfuse branch → an Adafruit #5978 USB-C *plug* breakout into the CoreS3's USB-C. The box's 18650 runs everything.
- **Dial #5880 stays** (mallet-hand control). It is now the Sparkle's only I2C device, so the **hub and the 2 × 200 mm cables are dropped**; one 200 mm STEMMA QT cable runs Sparkle → dial across the seam.
- **Cables crossing the seam:** STEMMA QT (dial), Grove UART (CoreS3), USB-C 5 V (CoreS3). All plug-in, all stay connected when the hood tips back (lengths checked).
- **Firmware:** two programs.
  - **Sparkle:** the current player, pods and click, plus a UART command/state protocol.
  - **CoreS3:** the touch UI (piece list, tempo, guide mode, loop, click, battery), plus the same protocol.
  - The dial still works stand-alone on the Sparkle.

## Order delta vs main (DigiKey)
| Change | Part | US$ |
|---|---|---|
| + | 1 × M5Stack CoreS3 SE K128-SE | 38.90 |
| + | 1 × Adafruit #5978 USB-C plug breakout (CoreS3 power) | ≈2.95 |
| + | 1 × Grove cable for the UART (M5 or Adafruit), length to fit | not priced |
| − | 1528-4741-ND OLED | −22.50 |
| − | 1528-5625-ND hub | −2.50 |
| − | 1 of 2 × 1528-4401-ND 200 mm cables (one stays for the dial) | −1.25 |
| **Net** | | **≈ +US$15.60** + Grove cable |

## Open (to settle in the budget before modelling)
- Where the CoreS3 pocket and the dial go on the slope. The CoreS3 body (15.5 deep) must clear the power-switch body, which sits high at the back right, and the dial/knob.
- How the CoreS3 is held in the pocket: it has M3 screw holes on its back.

## Modelled (2026-10-21): `enclosure/cad/truewedge_hybrid.py`, all checks pass
- **Size:** 112.1 × 85.5 × 39.0 (front) / 69.9 (back) mm; +9.3 deep and +7.5 tall vs main.
- **CoreS3 SE:** portrait, flush at the back-left of the slope. Held by 2 printed 45° rails plus 4 M3 machine screws into its own rear inserts (size to confirm), 2 driver windows in the back wall.
- **Dial:** to its right, now with 4 screws.
- **Cables:** 3 × 200 mm across the seam, length-checked closed and tipped back.
- **Power button:** the CoreS3's power button ends up inside; it starts on USB 5 V (confirmed 2026-11-09).
- Budget: `tasks/hybrid_budget.md`.

## Roles, link, UI, power (decided 2026-10-23)
- **Sparkle = real-time engine (worker).**
  - Owns the clock, pods, click, dial and the 1.5" OLED.
  - Runs the rig on its own if the CoreS3 is unplugged or off.
- **CoreS3 SE = onboard controller / editor.**
  - Holds the piece library on its microSD.
  - Lets you browse and edit by touch, and sends the active piece to the Sparkle.
  - No laptop or phone needed.
- **Link:**
  - UART, 115200 baud, 3 wires (GND/TX/RX); Sparkle TX/RX pads ↔ CoreS3 PORT.A.
  - One JSON object per line:
    - CoreS3 → Sparkle: `load` (piece text), `tempo`, `mode`, `loop`, `click`, `play`.
    - Sparkle → CoreS3: `state` at 10–20 Hz (position, bar, playing, speed, battery).
  - Readable in any serial monitor; no WiFi needed.
- **UI split:**
  - **Dial + OLED:** in-play controls with a mallet in hand (tempo, play/pause, loop, guide mode).
  - **Touch:** between patterns (piece list, 16-cell grid editor, tempo ladder, settings).
- **Optimization:**
  - WiFi off on both boards except for a deliberate upload.
  - CoreS3 backlight dims/sleeps when idle and redraws only on state change; the Sparkle loop is unchanged.
- **Power share:**
  - Both boards on the PowerBoost 5 V (1 A continuous).
  - Estimated 0.5–0.8 A with the CoreS3 lit, so about 4–5 h (not measured); backlight sleep recovers most of it. Measure on the bench.
- **Bench tool:** `adafruit/llm-recipes@circuitpython-runner` (installed): USB runner for the CoreS3, Web Workflow runner for the Sparkle.
