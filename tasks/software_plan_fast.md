# Software plan: most function from the hardware as built (2026-11-17)

**Scope.** The multi-screen hood rig on branch `hybrid-cores3` (`ASSEMBLY.md`), exactly as wired. No new parts, no
new wires. Every part that is wired in gets a software job. This replaces the roll-out order in `ASSEMBLY.md` §10
(A → D → B → D → C → D, then features with listening 6th and phone 8th); the protocol and timing decisions in
`tasks/timing_protocol_plan.md` still hold.

**Changes vs the slated order.**
- The dial-only stage shrinks to one smoke test.
- The link, the CoreS3 and the phone/PC page come first; listening comes straight after.
- The Sparkle timing rework (A) runs only if a bench measurement shows dropped strokes.
- Rule kept: nothing counts as fixed until its bench measurement.

## 1. Roles

| Board | Role | Owns |
|---|---|---|
| **Sparkle** (ESP32, no PSRAM) | real-time engine | clock, pods, click, dial, OLED, low-battery input; runs alone if the CoreS3 is off |
| **CoreS3 SE** (ESP32-S3) | brain | touch UI, library (microSD), phone/PC page, listening, speaker |

One command layer on the CoreS3. Touch, the web page and the forwarded dial are three clients of it. Only that
layer talks to the Sparkle.

## 2. Every part and its job

| Part | Job |
|---|---|
| 12 pods | stroke guide (existing modes); **Wait mode** hold; hit/miss flash; calibration walk (lights the blade to tap); score bar after a pass; menus (piece N = blade N) |
| Sparkle D32 chain + TB3M lead | pod data, as now |
| Dial #5880 | playing: turn = tempo, press = play/pause, long press = loop. In a CoreS3 list or editor: turn = scroll, press = select (events forwarded over the UART) |
| OLED #4741 | glance while playing: bar/beat, tempo, mode, hit streak, low battery, link status. No menus |
| Earbud jack (D27) | click, as now (it sits on the engine clock, so it stays on the Sparkle) |
| LBO → D14 | low battery: shown on OLED, CoreS3 and web page; turns WiFi off and dims the CoreS3 |
| Sparkle I2S mic | *experiment:* strike **onset time** stamped on the engine clock (a level threshold only, no FFT). Dropped if it costs loop time |
| Sparkle WiFi | firmware deploy by Web Workflow (`tools/deploy.py`), then off. Later: ESP-NOW sync between rigs |
| UART (Grove, PORT.A) | the link: text lines, Sparkle owns play state |
| CoreS3 touch screen | library, practice setup, 16-cell grid editor, scrolling notation, QR code for the phone |
| CoreS3 2 mics | **which blade** was struck (per-blade templates) |
| CoreS3 speaker | spoken count-in; "hear it" (the pattern played as tones); calibration prompts |
| CoreS3 microSD | pieces, blade templates, practice log, settings |
| CoreS3 WiFi | the phone/PC page (§4) |
| CoreS3 USB-C | powered by the #5978 in normal use. Unplugged on the bench: flashing, and USB-MIDI out later |
| PowerBoost, cell, PVB3, fuses, TVS | no software beyond LBO. The switch powers both boards together (confirmed 2026-11-09) |

**Wired-in but with no software job, by design:** the PVB3's RGB ring tabs (unwired), D33 (left empty), hub sockets 1
and 4. Spares (2 pods, 4 Grove jumpers, 1 each of the small parts) stay spares.

## 3. Phases

Each phase ends with a bench check (**D**) before the next starts.

**P0. Smoke test (Sparkle alone, one sitting).** `python tools/deploy.py`. Fix only: pod colour order, chain
direction, `DIAL_DIRECTION`, OLED rotation. Earbud level and tempo guesses wait.

**P1. Link + minimal CoreS3.**
- Protocol, first cut: `hello`, `S` state, `T` tempo, `P` play/pause, `L` load piece (acked, checksummed lines).
  Sparkle side first, against a fake UART, tests on the laptop.
- CoreS3: handshake (tries swapped pins), Play screen, tempo/play/piece by touch, library from microSD.
- **D:** loop rate and worst pass gap with the link busy. Only if strokes drop: do timing rework A.

**P2. Phone/PC link (§4).**
- **D:** current with both boards lit and WiFi on. The supply is 1 A; the estimate without WiFi is 0.5–0.8 A.

**P3. Listening.**
- **Gate spike (1 h):** read the CoreS3 mics from CircuitPython 10.3.1 (I2S input + mic codec setup). Not verified.
  If it fails: try the current development build, then the Sparkle mic alone, then stop and report.
- Calibrate: the pods light each blade in turn, you tap it, the template goes to microSD. This settles the octave
  assumption in `board/balafon.txt` and replaces M5 (measuring blade pitches).
- Protocol adds `H blade` (hit) and `W` (wait on/off). In Wait mode the Sparkle holds the clock at each stroke until
  the matching `H` arrives.
- Scoring: right blade, and early/late against the clock. The CoreS3's detection delay is a constant offset, measured
  once; the Sparkle-mic onset stamp replaces it if that experiment works.
- Accuracy drives the tempo ladder (it steps up on clean passes, not on pass count).
- **D:** detection rate per blade with the click on and off, two-mallet hits, and octave pairs.

**P4. Sound out.** Spoken count-in; "hear it" (tones for the pattern, the CoreS3 runs its own copy of the player
locked to `S`). **Gate:** the speaker amp from CircuitPython is not verified either.

**P5. Editor and library.** Grid editor (touch + dial), scrolling notation in pod colours, practice log,
**record-by-playing** (detected strikes saved as a piece), MIDI import done in the browser page and saved as a
piece file.

**P6. Extras.** USB-MIDI out (CoreS3 unplugged from the #5978), ESP-NOW sync between rigs.

## 4. Phone/PC link

- **Transport:** WiFi on the CoreS3, one web page. iPhone, Android and PC, no app. (Web Bluetooth does not exist on
  iOS Safari, so Bluetooth is not the main route.)
- **Network:** joins the home network as `balafon.local`; where there is no router it starts its own access point.
- **Pairing:** the CoreS3 shows a QR code for the address (and one to join the access point in that mode).
- **Page:** everything the touch UI does, plus upload / edit / download of pieces, the practice log, MIDI import,
  and setting the clock for the log.
- **Radio policy:** off by default; on from a touch button or a dial gesture; off again when idle or on low battery.
- **PC over USB:** bench only, since the CoreS3's USB-C is the internal power plug.

## 5. Risks

| Risk | Handling |
|---|---|
| CoreS3 mics / speaker not usable from CircuitPython | the P3 and P4 gate spikes; P1, P2 and P5 (minus record-by-playing) do not depend on them |
| Blade confusion (buzzing resonators, octave pairs, two mallets) | per-blade templates; P3 bench numbers decide whether Wait mode ships |
| 1 A supply with screen, WiFi and bright pods | P2 measurement; radio off by default; existing 400 mA pod cap |
| Sparkle loop starved by UART parsing or the mic | P1 measurement; slack-gated optional work (timing plan A); the onset experiment is first to go |
| Access-point mode cuts the phone's internet | home network is the default; the access point is the fallback |

## 6. Dropped

- The multi-gesture dial grammar (double press, 2 s hold): those functions move to touch and the web page.
- OLED menus.
- Uploading pieces through the Sparkle's Web Workflow file browser (kept for firmware deploy only).
