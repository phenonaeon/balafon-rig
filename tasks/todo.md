# Plan: apply the design review (box draft 5 + firmware v1.1)

Source: `reports/Balafon LED rig design review.md`. Status: **done 2026-10-15** (defaults applied for section 0; see Review).
The half-done draft-5 edits in `enclosure/cad/box_sketch.py` get reverted to draft 4 (commit ece1f21) and redone from this spec.

## 0. Decisions needed from the user
- [ ] **Controls.** Proposed:

  | Gesture | Action |
  |---|---|
  | turn | speed |
  | hold + turn | piece |
  | short press | play / pause |
  | double press | next guide mode |
  | long press (0.8–2 s) | loop: off → section → section + tempo ladder |
  | very long press (> 2 s) | click on / off |

- [ ] **Guide modes:** full → beats only → alternate bars dark → fading (100/60/30/0 % over 4 loops, repeat) → off.
- [ ] **Click:** a piezo beeps on every beat, with a higher accented beep on beat 1. On by default?
- [ ] **Tempo ladder:** +5 % every 4 loops until 100 %.
- [ ] **WiFi:** switches off 10 min after power-on to save about 40–100 mA; power-cycle to upload again.
- [ ] **Buy:** a piezo (TDK PS1240 = Adafruit #160, about US$1.50, DigiKey). Clear DigiKey's Cloudflare check in Brave once so I can get its part number.
- [ ] **Epoxy:** for the magnets. 5-minute epoxy is fine. Do you have some?

## 1. Mise en place: gather facts (no design edits)
Box (one script, `enclosure/cad/survey.py`, prints a table):
- [ ] Thickness of each board (PCB) from the CAD: Sparkle 1.99, PowerBoost 1.57, OLED 1.57 (done), encoder (to measure).
- [ ] Each board's edge keep-outs. For each board edge, which 5 mm segments have no part within 1 mm of the edge from the top face up to 2.5 mm above it. These are the snap-hook spots.
- [ ] Clearance above and below each mounting hole (pin and stake height limits). This catches things like the terminal block sitting on its hole.
- [ ] Clearance budget for each lid board: lowest point of any peg must stay above the split (32 mm).
- [ ] Free floor zones: where the piezo saddle fits, given the cones, holder, lead hole and zip anchor.
- [ ] Clearance above the magnet columns' slot directions (the slot mouth must open into empty space, not into the lip, boards or holder).

Firmware:
- [ ] #938 OLED I2C address (0x3C vs 0x3D) and which CircuitPython 10 libraries it needs (`adafruit_displayio_ssd1306`, `adafruit_display_text`).
- [ ] D33 driving a piezo: `pwmio.PWMOut` through the 74LVC2G34 buffer and the 100 Ω resistor. Confirm the buffer passes 2–4 kHz and that 5 V p-p suits the PS1240.
- [ ] D14 as a digital input with pull-up while WiFi is on (ADC2 only matters for analog).
- [ ] `wifi.radio.enabled = False` in CircuitPython 10 with Web Workflow.
- [ ] Current tests, to see what they cover (30 tests).

## 2. Spec (from tasks/survey_box.md, survey_firmware.md, survey_parts.md)
Decisions: the user hasn't answered section 0 yet, so the proposed defaults apply (click ON at power-up). All of them are constants that are easy to change.

### Box draft 5 (`enclosure/cad/box_sketch.py`, starting from draft 4)
| Item | Spec | Survey basis |
|---|---|---|
| Board thickness | Sparkle 1.99, PowerBoost 1.57, encoder 1.57, OLED 1.57 (per-board constants) | survey 1 |
| Pegs | radius 1.15 in 2.5 mm holes, 1.05 in 2.3 mm holes | review |
| Sparkle | 3 locating pins (draft 4 holes and post radii), each stopping 0.5 below the board top. Snap hooks: 2 on the front edge (y 28.06) at x ≈ 19 and ≈ 39 (beam 1.4, lip 0.7). 2 on the back edge (y 47.80) at x ≈ 18 and ≈ 39, **thin**: beam 1.0, lip 0.5, gap 0.2, so 0.79 mm flex room ≥ 0.7 needed | survey 2, 3 |
| PowerBoost | 4 locating pins (stop 0.5 below the top). Hooks (beam 1.4, lip 0.7): left edge x 77.16 at y ≈ 37.5; front edge y 26.34 at x ≈ 92 and x ≈ 109.7 | survey 3 |
| Encoder | ENC_X 80 → 77 (3 mm toward the lead end) to clear the right lid magnet slots. 4 pegs, stake **1.2** (tip ≥ 0.5 above the split) | survey 4, 6 |
| OLED | 4 pegs, post r 2.2 (≤ 2.35), stake 2.5 | survey 2, 4 |
| Magnets | Abra 10×5 N35. Slots load from inside behind SKIN 1.5 (3 mm gap per pair). Slot channel 10.3 wide × 5.2 high, along the corner diagonal toward the box centre (inside each corner's free fan). Tray column bottom at SPLIT − 1.5 − 5.2 − 1.5 = 23.8 (1.5 mm floor under the slot). Epoxy | survey 6 |
| Piezo | TDK PS1240P02BT (Ø12.2 × 6.5 + pins), on its side against the left end wall, centre y 15.4, z 8.2, in a printed saddle (half-round seat ≥ 1.2 mm clear of everything). 5 × Ø1.6 sound holes in the wall. Holder stays at x 19 | survey 5, parts |
| Vents | 4 slots 2.5 × 6 in the lid at y 42.3..48.3, x from 81 to ≤ 100 (clear of the back-right magnet column at x ≥ 102.5) | survey 6 |
| Unchanged | outside 118 × 52 × 46, split 32, holder, switch block (glued; no ledge), lip + stepped bridge ring, thumb notch | draft 4 |

Acceptance checks (all in the build output):
- [ ] Fit check passes: no part touches another part or the shell, and lid and tray don't overlap when closed.
- [ ] Tray and lid are each one body.
- [ ] A new check that every magnet slot channel is clear of all printed features except its own column, run on both halves.
- [ ] Overhang scan (`survey.py` or a check in box_sketch) flags only:
  - bridges ≤ 12 mm (port, lead, slider, sound holes, zip slot, magnet slot ceilings ≤ 10.3)
  - hook lip undersides ≤ 0.7
  - the stepped lid ring at 0.35 mm per step
- [ ] Negative test: a planted clash is reported.

### Firmware v1.1
| Item | Spec |
|---|---|
| Controls | turn = speed; hold + turn = piece; single press = play/pause (decided 300 ms after release, to tell it from a double); double press (second press within 300 ms) = next guide mode; 0.8–2 s press = loop cycle; > 2 s = click on/off. Without a dial everything still plays |
| Guide modes | `full`, `beats` (only strokes on a beat cell), `alternate` (odd bars dark), `fading` (loop pass 0/1/2/3 → 100/60/30/0 %, repeating), `off` (sticker glow only). Implemented in `Player.frame()` as a pure function of pos, pass count and mode |
| Loop cycle | off → section → section + ladder. Ladder: +5 % speed every 4 completed passes, capped at 100 %. Player counts passes when pos wraps |
| Click | `advance()` returns the beat events it crossed (beat index, is_downbeat). `code.py` drives one `pwmio.PWMOut(board.D33, frequency=2700, duty_cycle=0, variable_frequency=True)`: 2.7 kHz for a beat, 4 kHz for the downbeat, duty 32768 for about 1 loop pass (≥ 15 ms), then 0. Silent when paused or click is off. Optional (try/except) |
| Low battery | `digitalio` input on board.D14 with Pull.UP (LBO through a 1N4148, cathode at LBO). Low for 2 s → LEDs sticker-glow only, WiFi off, OLED "LOW BATTERY". Optional |
| WiFi | `wifi.radio.enabled = False` 10 min after boot (constant). Comment: reload or power-cycle to upload; expected saving 20–40 mA, to be measured |
| OLED | new `board/ui.py`: `displayio.release_displays()`; `i2cdisplaybus.I2CDisplayBus` at 0x3D, falling back to 0x3C; `adafruit_displayio_ssd1306.SSD1306(..., 128, 64, auto_refresh=False)`; 4 `terminalio` labels (piece, bpm × speed, guide mode, loop / click / battery); `refresh()` only when text changes; brightness 0.05 after 60 s idle, wakes on dial input. Optional |
| NVM | add the guide mode and the click flag to the saved state; same magic and 3 s throttle |
| deploy.py | LIBS += adafruit_displayio_ssd1306, adafruit_display_text; upload ui.py |
| simulate.py | `--mode`, `--click` (prints beat events) |

Acceptance checks:
- [ ] Unit tests (unittest) for the guide modes, beat events, pass counting, ladder, and gesture decoding (if the gesture logic is pure).
- [ ] The smoke test runs code.py with fakes for D33/D14/pwmio/digitalio/wifi/display, and passes with and without the OLED.
- [ ] All 30 existing tests still pass.
- [ ] simulate.py runs every mode.
- [ ] Deploy to the board at 10.0.0.158 only if it is reachable (check NordVPN first). Otherwise say so.

### Parts
- DigiKey: add 445-2525-1-ND × 2 (TDK PS1240P02BT, US$0.73).
- Epoxy: a hardware-store 5-minute epoxy (Abra's 8332-25ML is CA$28.08).

## 3. Cook (one pass, in order)
1. [ ] Revert box_sketch.py to draft 4. Run survey.py and fill the gathered facts into the spec.
2. [ ] Implement box draft 5. Run all checks. Fix any failure in the spec, then rerun (not patch-in-place).
3. [ ] Update the viewer and enclosure/README.md.
4. [ ] Firmware, written test-first. Run tests and the simulator, then deploy.
5. [ ] Update the documentation:
   - PROCUREMENT.md (piezo, epoxy)
   - README wiring (piezo to D33/GND, LBO to D14)
   - PLAN.md (resume here)
6. [ ] Commit, push, and report.

## Review
- **Gathered first** (three parallel surveys: box CAD, firmware APIs, parts). They overturned four assumptions before any edit:
  - right lid magnet slots blocked by the encoder posts
  - Sparkle back-edge hooks have no room to flex
  - only one floor spot for the piezo
  - encoder board only 1.7 mm above the split
- **Box draft 5:** all checks built in and passing (31 OK lines in `fit_report.txt`). Negative tests caught a planted clash and an oversize hook lip. Deviations from the spec:
  - right lid slots run along the wall (90°/270°), not the diagonal (the survey basis said so)
  - piezo centre z 8.35, not 8.2 (datasheet diameter 12.2, not 11.9)
  - the overhang scan ignores zero-area slivers
- **Firmware v1.1:** written test-first; 68 tests pass (30 old + 38 new). Two old smoke tests were updated for the new press timing and the 3-step loop. **Not deployed:** NordVPN was up.
- Docs updated: README (M2 wiring, Controls), PROCUREMENT (piezo 445-2525-1-ND, epoxy), enclosure/README, PLAN.


# Next: earbud click (decided 2026-10-16)
Why: a piezo in the box is likely masked by the balafon. Drummers use an in-ear click. The user is OK with one earbud on a cord.
Parts (in the order now): jack CP1-3525NG-ND, 1 kΩ, 10 µF.
Circuit: D27 pad (3.3 V GPIO, PWM) → 1 kΩ → 10 µF (+ toward D27) → jack tip and ring tied together (mono into either ear); sleeve → GND. The piezo stays on D33.
To gather before building (mise en place):
- [ ] Jack dimensions and pinout from the SJ1-3525NG datasheet; a free wall spot and printed pocket in the box (survey).
- [ ] Earbud level: 3.3 V through 1 kΩ into 16–32 Ω, so loudness is set by PWM duty in firmware (constant). Check the safe maximum.
- [ ] Firmware: hold > 2 s cycles click output: piezo → earbud → off (no jack-detect pin needed); two PWMOut channels.

## Earbud jack spec (2026-10-16, user: use the better jack, widen the box)
Part: Switchcraft 35RM3LS (SC2589-ND). Datasheet facts in tasks/survey_jack.md:
- hole Ø9.91 (model Ø10.1)
- flange Ø12.7 × 1.8 inside
- body Ø8.4, about 27 mm deep behind the panel incl. lugs (lugs within Ø12.7)
- 3/8"-32 thread 7.1 mm, max panel about 3.5 mm
- hex nut about 12.7 A/F + washer outside
- no anti-rotation flat

Dimension budget (done by hand, replaces the brute-force survey): at W = 52 the 27 mm body reaches the holder (y ≤ 23.7) on the back wall, and the charge end has no window. **Box W 52 → 55**: the back row moves back 3 mm, which gives the jack tip about 2.1 mm to the holder.

Box draft 6:
- [ ] W = 55. Everything tied to W follows (back row, OLED/encoder centring, vents). Front-referenced features (holder, piezo, switch, lead hole) stay.
- [ ] Jack on the tray back wall, axis along y, hole centre x 66 (window 58..74), z 19. The whole jack (flange, body, lug envelope Ø12.7 × 27, plus 2 mm wire room) is modelled as a part in the fit check.
- [ ] Inside pad Ø18, wall 3.0 thick at the jack. Ø10.1 teardrop hole, point up (printability).
- [ ] Anti-rotation: two ribs on the pad at 6 o'clock, outside the flange (radius 6.8..9), 1.2 mm gap, 3 mm proud. The sleeve lug gets bent into the gap.
- [ ] Outside: a Ø20 × 8 mm socket zone and a Ø14 × 25 plug zone, kept clear of every box feature (checked).
- [ ] Cord hook: an open J-profile on the outside of the back wall, extruded straight up from the bed (z 0..10, no overhang), about 40 mm from the jack toward the lead end (x ≈ 26). Opening 4 mm for the earbud cord.
- [ ] All existing checks pass, plus the new outside-zone check. Negative test.

Firmware:
- [ ] Earbud output on D27 (`pwmio.PWMOut`, variable frequency).
- [ ] Hold > 2 s cycles the click output: piezo → earbud → off.
- [ ] Earbud duty EARBUD_DUTY = 0.15 (volume; 50 % is the 1 kΩ ceiling, about 86–104 dB per beep per the survey). Piezo stays at 50 %.
- [ ] NVM byte stays backward-compatible:
  - 0 / 0xFF = piezo
  - 1 = off (the old "muted")
  - 2 = earbud
- [ ] OLED shows the output.
- [ ] Optional like the rest.
- [ ] Tests first.

Wiring (README): D27 pad → 1 kΩ → 10 µF (+ toward D27) → jack tip and ring lugs; sleeve lug → GND. Right-angle earbud plug recommended.

### Earbud jack review (2026-10-16)
- A hand dimension budget showed the 27 mm jack fits nowhere in the 52 mm box. The brute-force survey was stopped after the user called it out. The box is now 55 mm wide.
- Box draft 6: all 33 checks pass on the first build, no deviations. The negative tests (jack into the holder, hook into the plug zone) fail loudly.
- Firmware: 75 tests pass. The OLED line is shortened to fit 21 characters. Outputs that failed to start are skipped when cycling.
- Lesson: budget dimensions by hand before running exact geometry searches.

# Clean-sheet build: wedge console (decided 2026-10-16)
User decisions:
- **Form:** wedge (tasks/concept_wedge.md). Box sits on the player's **right**.
- **All I/O on the right end face** (away from the instrument): USB-C charge (#5993), earbud jack (35RM3LS), power toggle (E-Switch 100SP1K1B25M1QEH, locking lever, nut), pod lead mini-XLR TB3M (D-hole).
- **Pod lead route:** right, under the instrument's right corner, up to the back-right corner. Pod 1 = the highest, smallest blade, so the chain runs high → low.
- **Parts changes accepted:**
  - 5 V via the MF-R110 polyfuse to the Sparkle 5V terminal (no #5978)
  - detachable mini-XLR pod lead
  - locking toggle
  - **no piezo**
  - thermal separation (cross wall, low inlet / high outlet)

Box (new script `enclosure/cad/wedge.py`; reuse the check machinery from box_sketch.py; keep box_sketch.py as draft 6 history):
- [ ] Layout per concept_wedge.md, re-budgeted by hand for the new I/O set on one end face. All four connectors' inside envelopes and outside zones fit on the right end face (or the end region of the slope/back if the face is too small); the box may grow — state by how much.
- [ ] Wear-part retention per the surveys:
  - jack: pad, teardrop, ribs
  - USB-C: board flat on posts, shell through a close slot with a ~6 mm sleeve, 1 mm chamfered recess
  - TB3M: D-hole, wall ≤ 6.35, nut outside
  - toggle: keyed hole + guard
- [ ] Cell hatch tool-free (tongues + sprung latch); nothing electrical on it. UI panel (encoder + OLED heat-staked) opens for service (hooks + 2 M3 into inserts). Sparkle and PowerBoost on pins + snap hooks.
- [ ] Thermal: PowerBoost bay separated from the cell bay by a full wall; vents low in / high out, exhaust not over the cell.
- [ ] Checks:
  - fit (parts, shell, all printed parts assembled)
  - one body per printed part
  - overhang scan per print orientation
  - outside zones for every connector
  - lift/swap path for the cell
  - negative tests
- [ ] Viewer update.

Firmware:
- [ ] Pod chain order setting (`chain: high-first` in balafon.txt, or a constant) so pod 1 = highest blade.
- [ ] Remove the piezo: click = earbud / off; D33 unused.
- [ ] Tests first; all pass.

### Wedge review (2026-10-17)
- Budget first. It found the toggle's lever needs a decision: the user said no guard and to place it where it fits, so it went on the sloped panel.
- Built in one pass: all checks pass (19 OK lines); 9 negative tests caught. Final size 112.5 × 82.55 (+5.2 / +2.2 vs the budget: toggle slot and tool-free USB-C snap plates).
- Magnets dropped (hatch latch + panel screws). Viewer v9.

# Redo: true wedge, magnetic clamshell (2026-10-17)
User: "i hate plastic on plastic latches… I asked for magnetic clamshell… That is not a wedge… more elegant… incorporate Acid Test… stand back: is it simple, does it meet the criteria?"
Root cause: the requirements doc dropped earlier user decisions (now fixed: "User decisions (do not change)" at the top of box_requirements.md; lesson added).
1. [ ] Check harness rebuilt (`enclosure/cad/checks.py` + tests): acid B1–B9, every planted-defect class caught. (running)
2. [ ] True-wedge magnetic-clamshell concept on paper (`tasks/concept_truewedge.md`): acid A1–A16, decisions scorecard, "stand back" section. (running)
3. [ ] Review the concept against the decisions myself; then the user OKs it.
4. [ ] Build with the new harness, one pass.
5. [ ] Independent acid test + my stand-back review with renders (simple? meets every criterion?).

---

## 2026-11-12: bench booklet (done) and hood dry-fit review (open)

### Bench booklet
- [x] Inventory every joint from ASSEMBLY.md and the W1-W17 / C1-C5 wire list (37 soldered joints in the box, 3 screw clamps, 6 on the pod lead)
- [x] Technique pages T1-T10 with drawings (tools/booklet/figs.py), numbers from NASA workmanship sections 407 / 615 / 616
- [x] Build steps 2-8 rewritten as tick-off actions with strip lengths, sleeve sizes and meter checks (tools/booklet/content.py)
- [x] Landscape Letter PDF, 32 pages, build fails on any overflowing page (tools/booklet/build.py -> guide/)
- [x] Audit pass: sleeve-over-part order (W8 resistor sleeve must come from the brain side), stagger order matches the drawing, checks use pads not connector shells, no invented board orientations

**Review.** Not verified on real parts: wire lengths (estimates, string test printed on the cut list), Grove colour order, pad order on the #5993 and #5978 boards (the booklet tells the reader to trust the print on the board).

### Hood dry-fit review (interrupted, findings so far)
- [x] CoreS3 mount: **left as is by the user's decision 2026-11-13 ("don't change, I can improv")**. For the record: the 45-degree rails touch only the back cover's edge; at the screw holes the rail is 4.6 mm behind the back (by design, `seat_w`). Flat seats cannot print unsupported from the wall. Options: bridged corner tabs, or flat ledges with slicer supports.
- [ ] CoreS3 screws: M5's stacking guide uses M3 screws for Core2/CoreS3, so the 2026-11-12 "M2.5 x 20" decision in ASSEMBLY.md is doubtful. Measure a stock screw.
- [ ] CoreS3 model vs M5 drawing: 54 x 54, R5, 44 mm hole pitch, 15.5 body + 1.0 cover = 16.5: all match the hood.
- [x] OLED #4741 (bench symptom 2026-11-13: "not centred in the cutout, set back from the cutout"). Cause: the window was centred on the glass, but the lit area is 2.92 mm off the glass centre along its length (RiTdisplay P22102: 1.9 from the free end, 7.74 from the flex end). Fixed in `truewedge_hybrid_lid.py`: window = lit area + 1.2 (29.26 square), 45-degree bezel chamfer, board 0.87 closer to the plate (as far as the M1.6 x 5 screw tips allow; `OLED_SCREW_L = 4.0` gives 1.0 more). OLED v +0.45 and dial v +0.10 to keep 1.0 to the front wall. All 11 checks pass (198 exemptions). **Issued 2026-11-13: `prints/balafon_hybrid_hood_PETG.stl` (watertight, 112.1 x 101.0 x 64.9, 61.5 cm3).**
