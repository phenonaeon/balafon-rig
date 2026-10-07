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

Serial output (Thonny, or any serial monitor at 115200) shows `loaded ...`, `speed ...`,
and any typo in a piece (the bad piece is skipped, the rest still play).

## Adding a piece
Type it into `board/pieces/name.txt` (copy kpanlogo.txt as a template), run `check_piece.py`,
then drag it into `/pieces/` at `http://circuitpython.local/fs/`. The board restarts and it's in
the list. **Hold the dial and turn** to pick it (piece N lights blade N); release to start.
