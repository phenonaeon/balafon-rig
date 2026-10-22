# Design list: HYBRID fork (branch `hybrid-cores3`, 2026-10-21)
Base: `tasks/design_list.md` (main). Everything there still applies **except** the changes below.

## Changes vs main
- **Screen and touch UI: M5Stack CoreS3 SE (K128-SE, DigiKey US$38.90)**, docked in a pocket on the slope with its screen flush to the hood surface. It replaces the 1.5" OLED #4741 and its window.
  - 54.0 × 54.0 × 15.5 mm, 37.8 g; 2" 320×240 IPS with FT6336U capacitive touch at 0x38 (supported by `adafruit_focaltouch`); 1 W speaker; no battery (it is powered from the box).
  - Sources: M5 SE docs, circuitpython.org/board/m5stack_cores3 (CircuitPython 10.3.1 with `busio.UART`, `espnow`, `displayio`).
- **Link: UART.** Sparkle TX/RX pads (GPIO25/26) ↔ CoreS3 Grove **port C (G17/G18, UART)** over a Grove cable. Both sides are 3.3 V logic. The CoreS3 sends commands (piece, tempo, mode, click); the Sparkle sends state (position, battery).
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
