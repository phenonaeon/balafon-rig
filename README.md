# Balafon light rig

12 LED pods (one per blade) show where the next mallet stroke lands. Right hand = white,
left hand = blue. Idle pods glow dimly in their note's colour, like the stickers.
v1 plays a fixed sequence; the dial sets the speed. See `PLAN.md` for the full plan and `LESSONS.md` for lessons learned.

```
board/       exactly what goes onto the Sparkle Motion's filesystem
  code.py      main loop: pods, dial, saved state
  piece.py     parser for pieces + blade map (also used by the laptop tools)
  player.py    position -> pod colours (also used by the laptop tools)
  balafon.txt  which note each blade is (lowest blade first)
  pieces/      one .txt per piece, typed to mirror the paper grid
tools/       laptop-only
  check_piece.py   catch typos before uploading; shows the blade numbers
  simulate.py      watch a piece play in the terminal
tests/       python -m unittest discover tests
```

## Laptop, before the parts arrive
```
python tools/check_piece.py board/pieces/kpanlogo.txt
python tools/simulate.py board/pieces/kpanlogo.txt --speed 60
python -m unittest discover tests
```

## M1: first power-up (when the parts arrive)
1. **Install CircuitPython 10.x** on the Mini Sparkle Motion from its page at
   https://circuitpython.org/board/adafruit_mini_sparkle_motion/ (the ESP32 has no USB drive:
   it's installed and first configured over USB serial).
2. **Create `settings.toml`** on the board from `board/settings.toml.example` (over serial with
   Thonny, per Adafruit's "CircuitPython on ESP32 Quick Start"). After a reset the board joins
   WiFi, and `http://circuitpython.local/` opens the Web Workflow.
3. **Libraries:** `pip install circup`, then
   `circup --host circuitpython.local --password <web password> install neopixel adafruit_seesaw`
4. **Copy files:** at `http://circuitpython.local/fs/`, upload `code.py`, `piece.py`, `player.py`,
   `balafon.txt` and the `pieces/` folder.
5. **Wire 3 pods first, board unplugged.** On the pods: **red = 5V (VIN), black = GND, white = data**
   (Adafruit NeoPixel Breakout pinouts). Continuity-check the cut cable first. Connect GND, then 5V,
   then data: Sparkle 5V → red, GND → black, D32 → white. The terminals run 5V, D32, D33, GND, and the
   board already has a 100 Ω resistor on each data output (from Adafruit's schematic).
   Put a 500–1000 µF (≥6.3 V) capacitor across 5V/GND at the first pod.
   The rig runs without the dial; it just plays at the saved speed.
6. **Dial:** plug the #5880 encoder into the STEMMA QT port. If clockwise makes it slower,
   set `DIAL_DIRECTION = 1` in `code.py`.

## M2: round-2 parts (all optional; the rig plays without each one)
- **Libraries:** `python tools/deploy.py` installs them (pause NordVPN first) and uploads `ui.py`.
- **OLED #938:** STEMMA QT, daisy-chained from the encoder's second port. The code tries 0x3D, then 0x3C.
- **Pod chain starts at the highest blade:** the pod lead reaches pod 1 under blade 12 (the smallest, right end) first,
  so the chain runs high → low. Set `chain:` in `board/balafon.txt` (`high-first`, as shipped; `low-first` if pod 1 is under
  blade 1). Only the order the colours are sent in changes: pieces, blade numbers and the dial displays still count from the lowest blade.
- **Low battery:** PowerBoost **LBO → 1N4148 → D14** pad, with the diode's cathode (band) toward LBO.
  LBO idles at battery voltage (up to 4.2 V); the diode keeps that off the 3.3 V pin.
  Check with a meter that D14 reads below 0.8 V when LBO pulls low.
- **Earbud jack (Switchcraft 35RM3LS, back wall):** D27 pad → 1 kΩ → 10 µF (+ toward D27) → jack tip and ring lugs;
  sleeve lug → GND. Bend the sleeve lug into the slot between the two ribs (stops the jack turning). Flange + O-ring inside,
  steel washer + nut outside, finger-tight + 1/8 turn, a dab of CA on the nut only (no Loctite on PETG). Re-check after a week.
  Use a right-angle earbud plug and tuck the cord in the hook on the back wall. Volume: `EARBUD_DUTY` in `code.py` (0.15).
- **WiFi** switches itself off 10 min after power-on to save battery. To upload, power-cycle first.

## Controls
| Dial | Does |
|---|---|
| turn | speed, 5 % steps, 40–120 % |
| hold + turn | choose the piece (piece N lights blade N); starts on release |
| press | play / pause (acts 0.3 s after release, to tell it from a double press) |
| double press | next guide mode: full → beats only → alternate bars dark → fading (100/60/30/0 % over 4 loops) → off |
| hold 0.8–2 s | loop: off → this section → this section + speed ladder (+5 % every 4 loops, up to 100 %) |
| hold > 2 s | click: earbud ↔ off (2.7 kHz beat, 4 kHz on beat 1; 1 pod = earbud, none = off) |

Practise with the guide fading out: lights first, then beats only, then fading, then off. That's how the
learning research says to avoid depending on the lights (`reports/Balafon LED rig design review.md`).

Serial output (Thonny, or any serial monitor at 115200) shows `loaded ...`, `speed ...`,
and any typo in a piece (the bad piece is skipped, the rest still play).

## Adding a piece
Type it into `board/pieces/name.txt` (copy kpanlogo.txt as a template), run `check_piece.py`,
then drag it into `/pieces/` at `http://circuitpython.local/fs/`. The board restarts and it's in
the list. **Hold the dial and turn** to pick it (piece N lights blade N); release to start.
