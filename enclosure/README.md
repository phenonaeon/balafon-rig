# Enclosure (checked 2026-10-06)

## ▶ Print set for the print shop (STL only)
| File (in this folder, git-ignored) | What | Size (mm) |
|---|---|---|
| `Mini_SM_Bottom.stl` | Adafruit's original base, converted here from `Mini SM Bottom.3mf` (in `Mini_CAD_Files.zip`). Closed mesh. | 38.8 × 37.0 × 13.0 |
| `Mini_SM_Top-cut.stl` | travis's lid with the terminal cut-out (from Printables, CC 4.0). Closed mesh. | 25.6 × 37.0 × 5.4 |

Print notes from travis: no supports, 0.2 mm layers, raft, 15% infill. The lid cut-out is sized for a
terminal block of 10.9 × 7.5 mm (his note: if yours differs, resize the cut-out box in his 3MF).
Fallback set: Adafruit's July 2026 `Mini_SparkleMotion_Terminal_Bottom.stl` + `..._Top.stl` (meant for resin printing).

## Board: Adafruit's own snap-on case, terminal-block version (use this one)
- Product [#6299](https://www.adafruit.com/product/6299): $3.50 for a printed one, **out of stock**, but the STLs are free on the product page:
  - https://cdn-shop.adafruit.com/product-files/6299/Mini+SparkleMotion+Terminal+Bottom.stl (38.8 × 37.0 × 13.0 mm)
  - https://cdn-shop.adafruit.com/product-files/6299/Mini+SparkleMotion+Terminal+Top.stl (25.6 × 37.0 × 5.4 mm)
- Made for the **Mini** Sparkle Motion only. Openings for USB-C, STEMMA QT (dial cable) and the LED wires; press tabs for the reset and GPIO buttons; two M2.5 mounting ears. **Updated July 17, 2026 with an opening in the lid for the terminal screws.**
- Snap fit, no screws or glue. Adafruit sells it as SLA (resin), so FDM tolerances may need a test print.
- Older files: the [Cases for Sparkle Motion guide](https://learn.adafruit.com/cases-for-sparkle-motion/3d-printing) has `Mini_CAD_Files.zip` (Feb 2025: STEP, Fusion .f3z, 3MF). That predates the terminal-screw lid, but it's useful for editing.
- **Community remix, proven on a filament printer (checked on Printables 2026-10-06):** "Adafruit Mini Sparkle Motion Snap-on Enclosure remix with wire terminal cut-outs" by travis (@travis3d), https://www.printables.com/model/1253156-adafruit-mini-sparkle-motion-snap-on-enclosure-rem (also on Thingiverse as thing:6999578). Adafruit's design with a cut-out in the top. The photo shows it printed on a filament printer around the terminal-block board with wires attached. Print notes: "No supports needed, I printed at 0.2, with rafts, 15% infill." 2 files (3MF + STL, 680 KB), updated April 3, 2025, Creative Commons 4.0 licence, 4 likes / 29 downloads. One comment: "Fits the Adafruit-provided screw terminals well!" It's the only Mini Sparkle Motion result on Printables.

## Dial
- Printables "USB Media Dial" by Adafruit (https://www.printables.com/model/887330-usb-media-dial) is built around the same #5880 STEMMA QT encoder, with a knurled knob that diffuses the encoder's own LED (per its listing). Its body also houses a microcontroller we don't need, so it would need adapting or a simpler box. Not yet inspected: Printables is behind a Cloudflare bot check that the automated browser can't pass. Open it yourself to look.

## Mounting reminder
The M2.5 ears are for screws. **Nothing gets screwed to the balafon.** Put the case beside the instrument, or strap it to a stand with a velcro strap / cable tie.

Downloaded copies live here locally (git-ignored: third-party files).
