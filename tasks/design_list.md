# Design list: control box (single source of truth, 2026-10-18)
Each item has a one-line rationale. **Decided** items don't change without the user. **Open** items list their options.

## Electronics
- **Mini Sparkle Motion (ESP32):** drives the 12 pods; already flashed, on WiFi. *Decided.*
- **12 NeoPixel pods:** one light per blade; tied at the blade's cord crossing (node) so they don't detune it. *Decided.*
- **Pod lead: mini-XLR (Switchcraft TB3M + TA3FLX):** latches, 5,000 cycles, can't short while plugging in. *Decided.*
- **STEMMA QT hub #5625 (on 3 posts in the tray):** the Sparkle has one I2C socket and the OLED/encoder spare sockets face the cell; the hub feeds both. 200 mm cables cross the seam and stay plugged when the hood tips back (lengths checked). *Decided 2026-10-18.*
- **Rotary encoder #5880:** one dial for speed, piece and modes; already bought. *Decided.*
- **1.5" OLED #4741 (128×128 grayscale, SSD1327):** bigger than the 1.3", still plugs in with no soldering and has an official CircuitPython library. *Decided 2026-10-18* (the 2.42" #2719 was rejected: SPI kit, resistor rework, unconfirmed driver).
- **Earbud jack Switchcraft 35RM3LS:** the click must be in the ear to beat the balafon; a metal panel jack survives plugging. *Decided.*
- **18650 Samsung 35E protected in an MPD holder:** built in, swappable, about 9 h. *Decided.*
- **PowerBoost 1000C:** charges and runs at once; its USB-C alternative stalls on load steps. *Decided.*
- **USB-C charge port #5993:** micro-USB cords are disappearing; plain 5 V works with any charger. *Decided.*
- **Polyfuse MF-R110:** feeds 5 V to the Sparkle without the 24 mm plug board. *Decided.*
- **1N4148, LBO → D14:** low-battery warning without battery voltage on a 3.3 V pin. *Decided.*
- **1 kΩ + 10 µF:** earbud level and DC block. *Decided.*
- **TVS SA5.0A:** protects the charge input. *Decided.*
- **1000 µF at pod 1:** Adafruit's NeoPixel chain protection. *Decided.*
- ~~Thermistor mod~~: **dropped** (user: other precautions plus a top-grade protected cell).
- **Power switch: E-Switch PVB3F230SS3R1** (16 mm latching anti-vandal, SPDT, keyed D-cutout, 500k cycles, IP67; RGB ring left unwired; about 30 mm deep, Ø18 head): pressed in = ON (C → EN, NC → GND), can't rotate, durable. *Decided 2026-10-18.*

## Box
- **True wedge:** one continuous slope, with the dial and screen facing the player. *Decided by the user.*
- **Magnetic clamshell:** opening it is the cell swap; no plastic latches, no hinge. *Decided by the user.*
- **2 × 10×5 magnets in the hood (back-left + front-right diagonal, ~17 N):** hold-down only; the third (back-middle) was dropped because it blocked the OLED cable path. *2026-10-18.*
- **Steel floor plate:** the floor is a steel plate; it is both the magnet keeper and the ballast. *Decided 2026-10-18.*
- **2 printed parts (tray + wedge lid with dial and screen):** fewest parts that work. *Decided.*
- **All I/O on the right end wall:** cables leave away from the instrument. *Decided by the user.*
- **Board mounting:** thread-forming screws straight into plain printed bosses (no heat-set inserts, no snap hooks): removable, no extra hardware, nothing flexes. *Decided 2026-10-18.*
- **Cell at the low front, charger behind it with vents:** cool air reaches the cell first; charger heat leaves out the back. *Decided.*
- **Cable tie-off point:** a cable tug doesn't drag the box. *Decided.*
- **PETG:** PLA softens near the charger's heat. *Decided.*
