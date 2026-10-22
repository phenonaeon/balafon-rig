# Balafon LED Learning Rig: Plan

**Goal:** One LED per balafon blade. The LED lights to show where the next mallet stroke lands. Runs on an **Adafruit Mini Sparkle Motion** (ESP32). Decided 2026-09-22; the original brief said a Pi 3. It should be easy to build and able to play existing balafon pieces.

## ▶ RESUME HERE (state as of 2026-10-21)

**Done:** plan; round-1 parts arrived 2026-10-13 (Sparkle #6314, pods #5975, encoder #5880); **board flashed** (CircuitPython 10.3.1, COM8, CH343 on the Windows built-in driver), **on WiFi** at 10.0.0.158, v1 code deployed. Repo: https://github.com/phenonaeon/balafon-rig (private, `main`).
2026-10-15: design review applied: **firmware v1.1** and **box draft 5**. 2026-10-18: **true wedge** box + `BUILD.md`.
**2026-10-21: prototype print of `truewedge_plate.stl` arrived; round-2 DigiKey order placed** (the `main` list in `digikey_order.csv` / BUILD.md §1, i.e. the OLED #4741 + hub design, not the `hybrid-cores3` fork).

**v1 scope (fixed):** the pods play a fixed sequence; no note detection. Controls: README "Controls".

**Hardware design (current):** **true wedge** magnetic clamshell, 112 × 76 mm, 31.5 → 59 mm tall, on the player's right with all plugs on its right end. Model: `enclosure/cad/truewedge.py` (report `truewedge_report.txt`). Build steps: `BUILD.md`. A hybrid fork (CoreS3 SE touch UI) lives on branch `hybrid-cores3`, not ordered.

**Next actions:**
1. **Test-fit the print now with what's on hand** (Sparkle, encoder #5880): Sparkle under its 2 lips + screw post; encoder bushing hole and its 3 posts; hood seats square on the tray. Measure with calipers: overall size, the 16 mm switch hole, TB3M D-hole, jack hole, USB-C sleeve, magnet pockets (10 × 5), screw pilot holes (0.82–0.86 × screw d). Note any warp or droop. Record results here.
2. **When DigiKey arrives:** fit PowerBoost, OLED, hub, holder, USB-C #5993, switch, TB3M, jack against the print; measure the switch nut, mini-XLR plug and encoder bushing (not on drawings; BUILD.md §2). Fix the CAD, then the final print.
3. **Still to buy:** not Abra (too pricey): 2 cells from Battery Canada, magnets and lead cable sourced by the user, specs in BUILD.md §1; steel bar cut to 112 mm, screws (BUILD.md §1 "Local"), epoxy, feet.
4. **Deploy v1.1:** pause NordVPN, `python tools/deploy.py`, watch serial.
5. **Wire 3 pods** (README "M1" step 5; capacitor at the first pod); tie at the blade's node with an O-ring or thread, no adhesive on the wood.
6. Bench tests (BUILD.md §6): tuner on the lightest blade with/without a pod; temperature while charging + playing; lid pull; WiFi on/off current.

**Verify on hardware (unknowns):** pod colour order (GRB?); `DIAL_DIRECTION`; `microcontroller.nvm`; loop rate (~55 Hz expected); OLED address (0x3D vs 0x3C); PWM glitch when the click changes pitch; D14 low level through the diode; Kpanlogo tempo (100 bpm is a guess).

**Open by ear:** plain sheet letters = blades 2–6 and underlined A = blade 1? If not, change only `board/balafon.txt`.

**Then:** M2 durability/muting test of 1 glued pod (removable glue only, NEVER screws) → M3 all 12 → M4 dial → M5 measure the blade pitches → M7 song loading → M8 MIDI importer.

**Working rules (from the user):** always search the live web for the current state of the art and check live vendor pages before recommending parts; clean up photos (crop, blur, upscale) before transcribing them; never attach anything permanently to the instrument.

---

## 1. Prior art (maker music community)

_Searched live on 2026-09-22._

| Project | What it does | What we borrow |
|---|---|---|
| **[onlaj/Piano-LED-Visualizer](https://github.com/onlaj/Piano-LED-Visualizer)** | Pi + WS2812B strip over piano keys, driven by MIDI, with a web UI and learning modes. **Still active: last updated 2026-08-30** | Overall architecture; its web UI is a reference for our phone UI |
| **[geoffmyers/midi-wled](https://github.com/geoffmyers/midi-wled)** | Pi + rpi-ws281x on GPIO18. Three small scripts (live / play-song / learn-song) sharing one note→LED map. Learn mode "pauses after every note until you play it." GPL-3 | **The closest template for us.** It's small, and the shared-map design is exactly our blade map. Uses a 12V WS2815 strip; we'll use 5V |
| **[Cornell ECE5725 Pi Drum Tutor](https://courses.ece.cornell.edu/ece5990/ECE5725_Fall2023_Projects/4%20Friday%20December%208/8%20Drum%20Tutor/Wednesday_xf233_dy245/index.html)** (2023) | Pi + LED per pad that flashes on the hit, plus a tutorial mode and a game mode | Proof that a percussion tutor works on a Pi. Borrow its game/tutorial structure |
| **[StephenC19/led_drumkit](https://github.com/StephenC19/led_drumkit)**, **[Pimoroni Drum HAT](https://shop.pimoroni.com/en-us/products/drum-hat)** | LEDs react to drum pads / touch pads | Pad-hit detection ideas for a later "did you hit it" feature |
| **Synthesia-style apps, commercial light-up keyboards** | Notes approach before they're due; key lights and waits for you | Lead-in fade before each hit; wait mode |
| **[mgnsk/balafon](https://github.com/mgnsk/balafon)** | A text MIDI sequencer language, not balafon-specific despite the name | Inspiration for a compact text notation that compiles to MIDI |

**Balafon notation (live search):**
- Traditional teaching is oral. Bobo and Bamana players use no names for the blades, and teachers describe *how many blades the hand skips* ([Yip, Music & Practice vol. 2](https://www.musicandpractice.org/volume-2/challenges-potential-to-western-classical-marimba-performer/)). Our rig's job is to make that visible.
- **Paul Nas grid notation:** pitch symbols in time boxes, like TUBS (Philip Harlan, 1962), the standard box notation for West African drum music. **Our native tab format should be a TUBS-style grid**, since that's what existing balafon transcriptions already look like.
- No light-up balafon trainer turned up in searches. As far as we can find, this rig is new.

**Audio → notes, state of the art (Sept 2026):**
- [Spotify basic-pitch](https://github.com/spotify/basic-pitch) is still the lightweight open baseline and runs on a CPU.
- [MuScriptor](https://arxiv.org/abs/2607.08168) (July 2026, ISMIR 2026) is an open-weight multi-instrument model trained on real recordings, and it can be told which instruments are present. It's the newest candidate for the audio importer. **We haven't checked yet** how it handles balafon: the buzz membranes and non-Western tuning are the risks.
- Either one runs on a laptop, not the Pi. Import happens offline, and the Pi only plays back.

**Takeaway:** the hardware and player are already solved (midi-wled is basically our player). The new work is **(a) mapping blades to your instrument's tuning and (b) a TUBS-style balafon tab format**. **Decision: write our own small player modeled on midi-wled's three-script design** rather than forking onlaj's much larger codebase.

---

## 2. Hardware (simple build)

_Searched live on 2026-09-22. Requirements (from you): **12 separate light units, not a strip**; they must survive heavy vibration; they must not mute the blades; one **speed dial**; **no Wait mode in v1**._

**Core (DECIDED 2026-09-22): [Adafruit Mini Sparkle Motion](https://www.adafruit.com/product/6160)**, an ESP32 built to drive LEDs. **Buy #6314 (terminal block pre-soldered) if it's in stock** (5 left at $19.95), otherwise #6160 ($18.95, 88 in stock), which has bare pads.
- ESP32 dual-core 240 MHz, 4 MB flash, WiFi + BT. **CircuitPython 10.3.1** stable ([board page](https://circuitpython.org/board/adafruit_mini_sparkle_motion/)).
- **Two NeoPixel outputs, level-shifted to 5V: `board.D32`, `board.D33`** ([pinouts](https://learn.adafruit.com/adafruit-sparkle-motion-mini/pinouts)). We use D32.
- USB-C in, 5V up to 4A, **4A resettable fuse**. It powers the board and the pods, so no separate supply.
- STEMMA QT I2C port (SCL GPIO22, SDA GPIO19, 3.3V) for the dial.
- Built-in I2S mic, SPH0654 (DATA 9, WS 10, BCLK 23), spare for later strike detection (2b).
- Gotcha: the ADC2 analog inputs don't work once WiFi is on. We don't need analog inputs.

**Speed dial (no soldering):** [Adafruit I2C STEMMA QT Rotary Encoder #5880](https://www.adafruit.com/product/5880), $7.95, in stock, encoder + push switch already soldered. Plug it into the STEMMA QT port. Needs a knob (~$0.75) and a STEMMA QT cable, neither included. Turn = speed in 5% clicks (40-120%). Push = play/pause. Long-press = loop the current cycle. Its on-board NeoPixel can show the tempo.

The software gets **one display interface with two backends**, so the pods (v1) and a future projector (v2, which needs a Pi for HDMI) run the same player logic.

**Board comparison (checked live 2026-09-22)**

| Board | Price / stock | Why it's interesting | Downside |
|---|---|---|---|
| **Adafruit Mini Sparkle Motion (ESP32) ✅ CHOSEN** | #6160 $18.95, 88 in stock; #6314 w/ terminal block $19.95, 5 in stock | Built-in level shifters, fused 5V 4A USB-C, on instantly and safe to unplug (no SD card), 30×20 mm / 5 g, WiFi, built-in mic, STEMMA QT. In Make: [Best Boards for LEDs in 2026](https://makezine.com/article/technology/microcontrollers/best-boards-for-leds-in-2026/) | Not Linux (CircuitPython instead); no HDMI (can't drive a projector) |
| Raspberry Pi Zero 2 W (with headers) | $19.80-20.75, mostly out of stock ([Adafruit](https://www.adafruit.com/product/6008), [SparkFun](https://www.sparkfun.com/raspberry-pi-zero-2-w-with-headers.html), [PiShop](https://www.pishop.us/product/raspberry-pi-zero-2w-with-headers/)) | Full Linux, HDMI; **the board for projector v2** | Needs a level shifter; ~30 s boot; needs a proper shutdown before unplugging |
| Raspberry Pi Pico 2 W | ~$7 | PIO drives NeoPixels perfectly; WiFi ([dev.to 2026](https://dev.to/noperai42eng/esp32-vs-raspberry-pi-pico-2026-which-should-you-buy-1lf2)) | No level shifter or fused power on board |
| Pixelblaze V3 / Pimoroni Plasma RP2040 | n/a | Strong LED boards (Make 2026) | Pixelblaze is for pattern art; Plasma has no WiFi |

### Option A: "living stickers" (12 lightweight pods), **v1, recommended**
The 2026 version of the colour-coded note sticker. Each pod **glows dimly in its note colour all the time, like a sticker**, then flares bright in the hand colour (L/R) when that blade is due.
- **Pod hardware**, checked live on [adafruit.com/category/275](https://www.adafruit.com/category/275) on 2026-09-22. (The #1612 Mini Button PCB I suggested earlier is **out of stock**.)
  - **A1, no soldering (recommended for frame mount):** [NeoPixel Breakout w/ JST SH](https://www.adafruit.com/product/5975), #5975, **$1.50 each, in stock.** 12.3×11.3×6.2 mm, **0.7 g**, classic 5050 RGB, JST SH 3-pin in and out, runs on 3.3V or 5V. (**NO screws into the instrument, ever.** Ignore the M2 holes, or at most thread a tie through them.) Chain the pods with JST SH plug-plug cables: [#6405 50 mm](https://www.adafruit.com/product/6405) $1.50, [#6404 100 mm](https://www.adafruit.com/product/6404) $1.50, [#6406 200 mm](https://www.adafruit.com/product/6406) $1.75. Connect to the Sparkle by cutting one extra #6406 in half and clamping the stripped ends into the terminal block (see Electrics). **Glued to the frame, reversibly** (see the attachment bullet below). JST SH plugs are held in only by friction, so put a dab of silicone over each plug once the layout works. Pods ≈ $18 + cables ≈ $18.
  - **A2, lightest (for mounting on the blade node):** [NeoPixel RGBW Mini Button PCB 10-pack](https://www.adafruit.com/product/4776), #4776, **$4.95 per 10, 97 in stock.** 9.1×9.1×3.1 mm, **0.3 g**, SK6812 **RGBW**, so use `neopixel.NeoPixel(..., pixel_order=neopixel.GRBW)` in CircuitPython or the colours come out wrong. It has solder pads rather than connectors: solder thin silicone wires, then seal it in a **clear UV-resin dome** so it becomes a solid jewel. Buy 2 packs (12 pods + spares) = $9.90.
- **Where:** stuck to the **frame rail at the end of each blade**, or on the blade **at the cord/node point** (which barely moves, so it barely mutes). Frame mount = no muting at all. Node mount = the light sits right on the blade.
- **Attachment: glue only, and it must come off cleanly. Nothing that damages the instrument.**
  - Candidates to test in M2: low-temperature hot glue (peels off wood; rubbery, so it absorbs vibration), silicone gel pads, a removable instrument-mount adhesive of the kind used for [GoPro instrument mounts](https://www.amazon.com/GoPro-AMRAD-001-Removable-Instrument-Mount/dp/B00JJ2BP40).
  - Avoid **E6000, epoxy and cyanoacrylate** directly on the wood: hard to remove, and they can lift the finish or stain raw wood. VHB tape holds very well, but removing it may pull fibres from unfinished wood. If you use it, put it on a small patch of painter's tape first.
  - Test on a hidden spot of the frame first.
  - Loop each wire into a strain-relief curl, and tie or tape the wire run to the frame. The traditional lashing is a natural place to tuck the wires into.
- **Wiring:** a daisy chain of 3 thin silicone wires (5V, GND, data), pod to pod. The chain order sets the blade order in software, so it can snake however the frame needs.
- **Electrics: one Sparkle Motion drives all 12.** Each pod has its own driver chip. The pods share 1 data wire (**D32**, level-shifted to 5V on the board) plus 5V/GND, daisy-chained.
  - **Power budget** (checked live 2026-09-22): per the [Adafruit NeoPixel guide](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels), up to 60 mA per pixel at full white, ~20 mA typical. 12 × 60 = **720 mA worst case**; real use is **≈100-250 mA**. Powered from **one 5V USB-C supply (≥2A)**. The board's 4A fuse protects everything. Still cap total brightness in software (~400 mA) to keep the pods cool.
  - **Hookup:** Sparkle terminals **5V, GND, D32** → the first pod's JST SH input, using a #6406 plug-plug cable cut in half, stripped and clamped in. **On the pods, red = VIN (5V), black = GND, white = data** ([NeoPixel Breakout pinouts](https://learn.adafruit.com/adafruit-neopixel-breakout/pinouts)). Note: the cable product pages (#6404/#6406/#5765) list "red = Ground", but that labelling is for Adafruit's Pico Debug Probe port. On the pod, the red wire lands on VIN. Still do a continuity check on the cut cable before powering up. Connect ground first, then 5V, then data (Adafruit best practice). (With #6160 and no terminal block, solder these 3 wires to the pads instead.)
  - **Level shifter: on the board** (both outputs are level-shifted to 5V). **Series resistor: built in.** Adafruit's schematic ([Adafruit-Mini-Sparkle-Motion-PCB](https://github.com/adafruit/Adafruit-Mini-Sparkle-Motion-PCB)) shows a 74LVC2G34 buffer powered from 5V, then a 100 Ω resistor (R13/R14) on each output, so nothing extra is needed. **Output pads / terminal order (JP1): 5V, D32, D33, GND.** (D32 → buffer 2A → R14 → pad 2; D33 → pad 3.) Add one 500–1000 µF (≥6.3 V) capacitor across 5V/GND at the first pod, as the same guide recommends. (Checked against the schematic 2026-10-06.)
  - For reference: Adafruit's product photo drives a pod from a QT Py + [NeoPixel Driver BFF #5645](https://www.adafruit.com/product/5645). The Sparkle Motion replaces both.
- **Cost (A1 pods + cables + board + dial):** ≈ $18 pods + $20 cables + $20 Sparkle + $9 dial/knob/QT cable ≈ **$67**, plus a USB-C supply and the adhesive.

### Option B: overhead "reading lamp" projector, **v2, if pods annoy you**
A gooseneck arm over the balafon holding a pico projector. **Needs a Pi Zero 2 W (the Sparkle has no HDMI).** The Pi sends it (via mini-HDMI) a black image with a coloured spot drawn on each blade. **Nothing touches the instrument.**
- **Prior art:** [P.I.A.N.O.](https://www.researchgate.net/publication/269873077_PIANO_Faster_Piano_Learning_with_Interactive_Projection) (projected piano roll: faster learning, lower mental effort than sheet music); [Piano Overlay](https://www.youtube.com/watch?v=IVpxYdoyAG8) (DIY Synthesia-style projection onto real keys); Pi projection-mapping tools such as [ofxPiMapper](https://www.hackster.io/news/what-you-need-to-know-about-projection-mapping-on-a-raspberry-pi-367f149593e1).
- **Projector choice:** prefer a **laser-scanning (MEMS) pico** (e.g. Ultimems HD301 / Nebra Anybeam, HDMI, 5V, [volzo notes](https://volzo.de/posts/raspberry-pi-projectors/)). It needs no focusing, so it stays sharp on blades at different heights on a curved frame. Alternatives are LED-DLP picos (30–200 lm), which need focusing. TI's DLP2000 EVM plugs straight into the Pi's GPIO header, but it's dim.
- **Gains:** zero muting, and it can show *more* than a dot: a ring that shrinks toward the moment of the hit (a lead-in), hand colours, a cycle position marker.
- **Costs:** $100–300; needs a dim room (only small spots are lit, so it's fairly forgiving); hands and mallets **cast shadows**, so aim from the far side, angled; setup means clicking 12 spot positions once in the web UI to line them up, then redoing it if the balafon moves.

Decision: build A first. Keep the display code abstract so B is just a second backend (~100 lines + a setup page).

---

## 2b. Strike detection: **deferred (not in v1)**
_Searched live on 2026-09-22. Wait mode is out of v1, so none of this is built yet. Kept for later._

**Phase 1: one microphone + pitch detection (software only, no wiring on the instrument)**
- **The Sparkle's built-in I2S mic** is the first thing to try: stream the audio to the phone or laptop, or do simple onset + FFT on the ESP32. On a Pi it would be a USB/I2S mic + [aubio](https://aubio.org/): onset detection finds *when* a blade is hit, pitch detection finds *which* one. The pitch is snapped to the nearest blade in `my_balafon.yaml`.
- Pentatonic helps: neighbouring blades are a whole tone or minor third apart, far easier to tell apart than piano semitones.
- Risks: the buzz membranes smear the pitch; octave confusion (the 12 blades cover ~2.4 octaves, so pitch names repeat); two mallets landing together; room noise. Snapping to only the 12 known pitches helps a lot.
- Cost: about $10 for the mic. Try this first. If it's reliable enough, we're done.

**Phase 2: a piezo on each blade (reliable, handles two hits at once, gives hit strength)**
- A piezo disc under each blade, near the cord/support node so it barely changes the tone, stuck on with double-sided tape and a foam pad.
- **The Pi has no analog inputs**, so a **Raspberry Pi Pico** (~$5) plus one **CD74HC4067 16-channel mux** reads the 12 piezos and sends **USB MIDI note-on** messages to the Pi (the Zero 2 W needs a USB OTG adapter for this). The Pi reads blade hits exactly like a MIDI keyboard, so midi-wled's learn-mode logic carries straight over.
- Prior art: [EavesDrum](https://github.com/tobigun/EavesDrum/) (Pico2, 32 piezo inputs via two 4067 muxes, ~3 ms scan, USB MIDI, GPL-3; a ~€21 assembled PCB or hand-solderable) is a ready-made module for exactly this. [Xyluino](https://www.instructables.com/Xyluino-an-Arduino-Driven-MIDI-Marimba-Xylophone-G/) did one piezo per bar with muxes on a marimba.
- **Crosstalk:** blades share a frame, so one hit shakes the neighbouring sensors. EavesDrum does *not* cancel crosstalk. We handle it in software: a per-blade threshold, plus "loudest sensor wins within ~10 ms" (while still allowing a genuine two-mallet hit on non-adjacent blades), plus foam isolation.

**Optional hybrid:** piezos for *when* and *where*, the mic only to double-check. Probably overkill.

## 3. Software architecture

```
 piece file ──► importer ──► internal "stroke list" ──► player ──► Display ─┬─► PodDisplay (12 NeoPixels)
 (MIDI / tab / audio)          [time, blade, hand,       (tempo,              └─► ProjectorDisplay (v2)
                                 accent]                  loop)
                                                             ▲
                                speed dial (encoder) ────────┤
                                phone web UI (pick piece) ───┘
```

- **Split:** **on the board = CircuitPython 10.x** (`neopixel`, `adafruit_seesaw` for the dial, `adafruit_httpserver` for the phone UI over WiFi). **On the laptop = Python 3 importers** (`mido` for MIDI, audio models) that write stroke files. Stroke files are uploaded through the phone UI or by copying them to the board's USB drive.
- **Decided 2026-09-23: ONE format everywhere.** The board reads the text grid (`pieces/*.txt`, see section 4) directly with a ~60-line parser. No JSON conversion step. The YAML "stroke list" below is only the *in-memory* shape the parser produces.
- **Internal format:** a simple JSON/YAML "stroke list". Everything gets converted into this.
  ```yaml
  title: Kaira
  blades: 12
  bpm: 90
  cycle: 12          # pulses per cycle (many pieces are in 12)
  strokes:
    - {t: 0,   blade: 7,  hand: R}
    - {t: 0,   blade: 3,  hand: L}   # two mallets at once is fine
    - {t: 1,   blade: 8,  hand: R}
  ```
  `t` is measured in pulses (subdivisions), not seconds, so tempo changes are free.
- **Player modes:**
  - **Play:** each pod fades up during a lead-in (~1 pulse), then flares bright on the hit. **The speed dial sets the tempo live.**
  - **Loop:** repeats a cycle or section. Balafon music is cyclic, so this is the main practice mode.
  - **Split hands:** shows only the left or only the right hand's part.
  - *Deferred:* Wait mode (needs strike detection, section 2b).
- Optional later: a click track (the Sparkle has no audio out; a small I2S amp could be added).

---

## 4. Getting existing pieces into the rig (the hard part)

Balafons aren't standardized. The number of blades (often 17–22) and the tuning (Mandé heptatonic-ish, Senufo pentatonic, etc.) vary by instrument. So **every importer maps to blade numbers through a per-instrument tuning file**, not straight to pitches.

**Tuning file** (`my_balafon.yaml`): blade number → measured frequency. Build it once by recording each blade and pitch-detecting it. Easy to script.

Importers, in order of priority:

1. **TUBS-style grid (native, hand-entered). Build this first.** Confirmed by your real sheet (Drum Victoria "Kpanlogo, Pentatonic Balafon 4/4", 2026-09-23). The sheet uses:
   - **R/L rows**: one per mallet. **16 cells per bar** (4 beats × 4 sixteenths), with each beat's first cell shaded.
   - **Letter note names**, not blade numbers: C D F G A, i.e. the pentatonic set {C, D, F, G, A}. **An underlined letter = the lower octave** (e.g. an underlined A).
   - Our text format mirrors the sheet cell for cell, so a sheet can be typed in a couple of minutes. Example: `balafon-rig/board/pieces/kpanlogo.txt`. Octaves are marked the ABC-notation way: `A,` = down one octave (underlined), `A'` = up one octave.
   - **Letters → blades** goes through the tuning file: `my_balafon.yaml` lists each blade's note + octave (e.g. blade 1 = C, blade 2 = D ... blade 6 = C', ...). 12 blades of a 5-note scale ≈ 2.4 octaves, so which octave counts as "middle" must be set once per instrument.
   - Pattern observed: **L plays steady quarter-note beats (a bass pulse), R plays the syncopated melody.** Two-colour hands will make this very clear on the pods.
2. **MIDI import.** Some transcriptions exist as MIDI/MuseScore. Map each MIDI pitch to the nearest blade using the tuning file (nearest match in cents). Guess the hand from pitch (low = left) and let the user override it.
3. **MusicXML / MuseScore:** convert to MIDI with MuseScore's CLI, then use importer 2.
4. **Audio → strokes (stretch goal, runs on a laptop).** Try both **MuScriptor** (2026, open-weight, multi-instrument) and **basic-pitch**, then feed the result to importer 2. Snapping to the nearest blade in the tuning file should clean up out-of-tune detections. Expect manual cleanup, because the buzz membranes add noise. Good for rough drafts. Before building this, test both models on 2–3 balafon recordings.
5. **Record-by-playing (stretch goal, needs piezos):** play a piece and it becomes a stroke file.

### 4b. v1 song-loading workflow (decided 2026-09-23, checked live)

**v1 does not listen to your playing: it plays a fixed light sequence, and the dial only sets the speed.**

The flow, sheet → lights:
1. **Sheet → text file.** Either type it (≈2 min per sheet; the file layout mirrors the paper grid box for box), or send Claude a photo and Claude transcribes it (with photo cleanup; see lessons.md). Later, the MIDI/audio importers write the same text format.
2. **Check it on the laptop:** `python check_piece.py pieces/foo.txt` parses the file with the same parser the board uses. It reports errors (a row that isn't 16 boxes, an unknown note, a note with no matching blade) and prints a blade-number preview. It catches typos before they reach the instrument.
3. **Upload over WiFi with CircuitPython's built-in *Web Workflow*.** No app to build. Open `http://circuitpython.local/fs/` on the phone or laptop, then drag the file into `/pieces/`. Setup is 3 lines in `settings.toml`: `CIRCUITPY_WIFI_SSID`, `CIRCUITPY_WIFI_PASSWORD`, `CIRCUITPY_WEB_API_PASSWORD`. Sources: [Adafruit ESP32 web workflow guide](https://learn.adafruit.com/circuitpython-with-esp32-quick-start/setting-up-web-workflow), [CircuitPython workflows docs](https://docs.circuitpython.org/en/latest/docs/workflows.html).
   - Why not a USB drive: the Sparkle's original ESP32 **has no native USB, so no CIRCUITPY drive appears** (per the same guide). USB-C is for power and serial only. Thonny over USB serial is the wired fallback.
   - By default the filesystem is **writable from the browser and read-only to our code**. That's exactly right: the player only ever *reads* pieces.
   - Saving a file makes CircuitPython auto-reload, so the player restarts and sees the new piece. That's fine.
   - ESP32 is **2.4 GHz WiFi only**.
4. **Pick the piece on the instrument, using just the dial:**
   - **Turn** = speed (5% steps, 40–120%)
   - **Short press** = play / pause
   - **Hold + turn** = choose the piece / section. The pods show the choice: piece N lights blade N in white. When you let go, it starts.
   - **Long press** (no turn) = loop the current section on/off
   - The current piece and speed are remembered across power cycles (in NVM (non-volatile memory), not the filesystem).

**No custom phone UI in v1.** The Web Workflow file browser *is* the upload interface. A custom phone page (the old M7) is pushed to later: it would clash with Web Workflow on the web port, and v1 doesn't need it.

---

## 5. Milestones

- [x] **M0: Questions answered** (see below). Parts ordered from Adafruit on 2026-09-23.
- [ ] **M1: Blink test.** Flash CircuitPython 10.x onto the Sparkle, wire 3 pods to D32, `code.py` lights pod N on demand
- [ ] **M2: Pod durability test.** Build 1 resin-domed pod, stick it on a blade node and on the frame rail, play hard for 30 min. Check the adhesive, the wire joints and the tone (record with and without the pod, then compare)
- [ ] **M3: All 12 pods mounted.** `test_blades.py` walks up the blades; idle "sticker" colours set per note
- [ ] **M4: Speed dial.** #5880 on STEMMA QT: turn = tempo %, push = play/pause, long-press = loop
- [ ] **M5: Tuning file.** Record each blade, pitch-detect it, save `my_balafon.yaml`
- [~] **M6: Parser + player.** Software done 2026-09-23 in `balafon-rig/` (30 tests: parser, player, and code.py run against fake hardware). Real-hardware check pending (parts in transit). Shared `piece.py` parser (runs on the laptop and the board) + `check_piece.py`; Play/Loop; lead-in fade; two-colour hands; Kpanlogo plays
- [ ] **M7: Song loading.** `settings.toml` Web Workflow up; drag a piece into `/pieces/` from the phone; hold+turn selection on the pods; NVM remembers the piece and speed
- [ ] **M8: MIDI importer (laptop)** with nearest-blade mapping + hand guessing, outputs the text grid format
- [ ] **Later:** custom phone UI · projector backend (option B) · strike detection + Wait mode (2b) · audio importer (MuScriptor / basic-pitch)

---

## Open questions (M0)

1. ~~Your balafon~~ **Answered:** 12 blades, pentatonic. (Still useful to know: which tradition, and are the pitches known, or do we measure them in M3?)
2. **Mounting:** 12 pods (v1), projector later. Still open: pod on the **blade node** or on the **frame rail**? M2 tests both.
3. ~~Source material~~ **Answered 2026-09-23:** Drum Victoria-style R/L grid sheets with letter notes (first piece: Kpanlogo patterns 1 and 1B). Build the grid importer first.
4. ~~Hands~~ **Answered:** yes, the sheets give R/L for every stroke.
7. **Blade map: ANSWERED 2026-09-23: the lowest blade is A** → **A C D F G A C D F G A C** (blades 1–12). Now `balafon-rig/board/balafon.txt` (same note format as the pieces). Working assumption: plain sheet letters = blades 2–6, underlined A = blade 1. Still to verify by ear. Earlier research, for the record:
   - **Most likely default: C D F G A C D F G A C D.** Stated exactly on [Rainstick Trading's 12-key balafon](https://www.rainsticktrading.com/product/africa/african-balafon-12-keys/), and it matches the note set on your Kpanlogo sheet {C D F G A}.
   - **But there is no universal standard.** [Lark in the Morning's 12-note Mali balafon](https://larkinthemorning.com/products/balafon-12-note-from-mali) is *diatonic* (C major starting on G). The [Heartwood 12-key gyil](https://www.djembedirect.com/classic-heartwood-gyil-with-mallets-12-key-c-pentatonic-ghana-marimba-xylophone-balafon-from-ghana/) is "C pentatonic ±1/4 step" and can drift toward C# as the wood dries. Drum Victoria doesn't publish its 12-key tuning.
   - So **M5 (record each blade and pitch-detect it) is the ground truth**; the default is only a starting point.
8. ~~?? cells~~ **Resolved 2026-09-23:** re-read the cleaned-up photo; Pattern 1B bar 1 R beat 2 corrected to `. . G .`.
5. ~~Fork or fresh~~ **Decided:** write our own small player, modeled on midi-wled.
6. ~~Board~~ **Decided 2026-09-22:** Adafruit Mini Sparkle Motion.

---

## Review
**2026-09-23: software written before the parts arrived** (`balafon-rig/`):
- `board/piece.py` parser (shared by the board and the laptop), `board/player.py` (pod colours from the play position), `board/code.py` (pods, dial, NVM).
- `tools/check_piece.py` (typo check + blade-number preview), `tools/simulate.py` (terminal preview).
- Tests: 22 unit tests + 8 scenarios that run the real code.py with a fake clock, pods, dial and NVM: play timing, speed turn + clamp, pause, long-press loop, hold+turn piece select, NVM restore and write throttling, bad piece skipped. All pass.
- **Not yet verified on hardware:** the NeoPixel colour order on #5975 pods, dial direction (`DIAL_DIRECTION`), `microcontroller.nvm` on this ESP32 build, real frame rate.
