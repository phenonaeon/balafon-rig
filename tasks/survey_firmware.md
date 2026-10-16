# Firmware survey (plan section 1, "Firmware" bullets), 2026-10-15

These are facts only, with no design edits. Each source is cited inline. "Verified" means I read it in source code or official docs. "Inferred" means it is my own calculation or reasoning.

Board identity: the CircuitPython board ID is `adafruit_mini_sparkle_motion`. Adafruit sells it as product **6160** (the plan says #6314; check which one is right). It has an ESP32 at 240 MHz and 4 MB flash, and no PSRAM is listed. On CP 10.3.1 these modules are built in: `displayio`, `i2cdisplaybus`, `busdisplay`, `terminalio`, `fontio`, `pwmio`, `wifi`, `neopixel_write`, `keypad` and `synthio`. `audiopwmio` is not built in ([board page](https://circuitpython.org/board/adafruit_mini_sparkle_motion/), [mpconfigboard.mk](https://github.com/adafruit/circuitpython/blob/main/ports/espressif/boards/adafruit_mini_sparkle_motion/mpconfigboard.mk)).
Pin names ([pins.c](https://github.com/adafruit/circuitpython/blob/main/ports/espressif/boards/adafruit_mini_sparkle_motion/pins.c)): `D14`, `D27`, `TX`/`D25`, `RX`/`D26`, `A0`/`D13`, `D32`, `D33`, `SCL`=GPIO22, `SDA`=GPIO19. `board.I2C` and `board.STEMMA_I2C` are the same object. `LED`=D12 and `NEOPIXEL`=D18 are on the board itself.

## 1. #938 OLED (1.3" 128x64 SSD1306, STEMMA QT version)
- **Address.** Adafruit's guide uses `device_address=0x3d` for 128x64 boards "unless you've changed it by soldering some jumpers" ([guide, CircuitPython page](https://learn.adafruit.com/monochrome-oled-breakouts/circuitpython-usage)). The product page says the address is "between 0x3C-0x3D, selectable with jumpers" ([product 938](https://www.adafruit.com/product/938)). Neither page names the jumper. On similar Adafruit boards an A0/SA0 pad selects the address (open = 0x3D, bridged = 0x3C) ([1.12" OLED guide](https://learn.adafruit.com/adafruit-monochrome-1-12-in-128x128-oled.md?view=all)), but I could not confirm this for #938.
  - **Recommendation.** Scan the bus at boot and use whichever of 0x3C or 0x3D answers. The bus also has the seesaw at 0x36, so there is no clash.
- **Jumpers.** On the STEMMA QT version, J1 and J2 come closed, which means I2C mode ([wiring page](https://learn.adafruit.com/monochrome-oled-breakouts/wiring-128x64-oleds)). Reset is automatic, so no reset pin is needed ([product 938](https://www.adafruit.com/product/938)): pass `reset=None` or leave it out.
- **Current draw.** The OLED takes about 25–40 mA from 3.3 V, depending on how many pixels are lit ([product 938](https://www.adafruit.com/product/938)).
- **CP 9/10 import names** (verified in the [library examples](https://docs.circuitpython.org/projects/displayio_ssd1306/en/latest/examples.html)). `displayio.I2CDisplay` is the old name and has been replaced by `i2cdisplaybus.I2CDisplayBus`. The driver itself subclasses `busdisplay.BusDisplay` ([source](https://github.com/adafruit/Adafruit_CircuitPython_DisplayIO_SSD1306/blob/main/adafruit_displayio_ssd1306.py)).
  ```python
  import displayio, terminalio
  from i2cdisplaybus import I2CDisplayBus
  import adafruit_displayio_ssd1306
  from adafruit_display_text import label
  displayio.release_displays()            # a display survives soft reloads; free it first
  bus = I2CDisplayBus(i2c, device_address=0x3D)
  display = adafruit_displayio_ssd1306.SSD1306(bus, width=128, height=64, auto_refresh=False)
  ```
- **Libraries.** You need `adafruit_displayio_ssd1306` and `adafruit_display_text`. The text library declares `adafruit_bitmap_font` and `adafruit_ticks` as dependencies ([requirements.txt](https://github.com/adafruit/Adafruit_CircuitPython_Display_Text/blob/main/requirements.txt)). circup resolves dependencies, so this is enough:
  `LIBS = ["neopixel", "adafruit_seesaw", "adafruit_displayio_ssd1306", "adafruit_display_text"]`
  `terminalio.FONT` (6x14) is built in, so no font file is needed.
- **Dimming.** The driver passes `brightness_command=0x81`, which is the SSD1306 contrast command. Its init sequence sets contrast to `0xCF`. Setting `display.brightness = 0.0..1.0` therefore writes the contrast register ([source](https://github.com/adafruit/Adafruit_CircuitPython_DisplayIO_SSD1306/blob/main/adafruit_displayio_ssd1306.py), [busdisplay docs](https://docs.circuitpython.org/en/latest/shared-bindings/busdisplay/index.html)). The driver also has `display.sleep()` and `display.wake()` (commands 0xAE/0xAF) and an `is_awake` property.
  - Inferred: on OLEDs a change in contrast looks weaker than you'd expect. The best "dim after 60 s" is `brightness ≈ 0.05`, or `sleep()` for fully off.
- **RAM** (inferred). The framebuffer is 1 bpp × 128×64 = 1 KB. Four `label.Label` objects with terminalio cost a few KB, and the library `.mpy` files go to flash. That is small compared with the ESP32 heap (~100+ KB free on non-PSRAM ESP32 CP builds; I have not measured it on this board). Check with `gc.mem_free()` in the boot log.

## 2. Piezo on D33 (pwmio → 74LVC2G34 @5 V → 100 Ω → PS1240)
- **pwmio API.** Frequency is fixed after the PWM output is created unless you pass `variable_frequency=True`. Changing it "may glitch", and other PWM outputs can be limited ([pwmio docs](https://docs.circuitpython.org/en/latest/shared-bindings/pwmio/index.html)).
- **How the ESP32 port does it** (verified in [PWMOut.c](https://github.com/adafruit/circuitpython/blob/main/ports/espressif/common-hal/pwmio/PWMOut.c)):
  - It uses the LEDC low-speed mode.
  - A variable-frequency output reserves one whole LEDC timer for itself (the ESP32 has 4 low-speed timers). We only need one PWM output, so this is fine.
  - Resolution in bits is log2(80 MHz / f), capped at 13 bits.
  - **A caution.** `set_frequency` recomputes the bit count but does not reconfigure the timer's resolution. Duty-cycle scaling would be wrong if the bit count changed.
  - For 2 kHz (40000 counts → 15 bits → capped at 13) and 4 kHz (20000 counts → 14 bits → capped at 13), the bit count is 13 in both cases, so switching between 2 and 4 kHz is safe. Avoid frequencies above 9.7 kHz (80 MHz / 2^13), where the bit count drops below 13.
  - Inferred pattern: one `PWMOut(board.D33, frequency=4000, duty_cycle=0, variable_frequency=True)`. For each click, set `frequency` first and then `duty_cycle=32768`. To stop it, set `duty_cycle=0`. A duty cycle of 0 is guaranteed low, so the buffer output sits at 0 V and there is no DC across the piezo.
  - On nRF there was a bug where setting duty right after frequency was ignored ([#3387](https://github.com/adafruit/circuitpython/issues/3387)). Not seen on ESP32, but check it on the bench.
- **NeoPixel vs PWM.** The ESP32 NeoPixel output uses the **RMT** peripheral. It creates and deletes an RMT channel on every `show()` and does not disable interrupts ([neopixel_write](https://github.com/adafruit/circuitpython/blob/main/ports/espressif/common-hal/neopixel_write/__init__.c)). PWM uses **LEDC**, a different peripheral, so they don't conflict.
- **74LVC2G34 buffer** ([TI SCES359J](https://www.ti.com/document-viewer/SN74LVC2G34/datasheet/specifications)): tpd is a few ns (max 4.1 ns at 3.3 V). Output current is ±32 mA at VCC 4.5 V.
  - It already passes the 800 kHz NeoPixel signal on D32, so 2–4 kHz is trivial.
  - Note that VIH at VCC 4.5–5.5 V is 0.7×VCC (3.15–3.85 V), right at the 3.3 V output level. D32 works in practice, and D33 is the same circuit.
- **PS1240** (Adafruit #160, TDK PS1240P02BT):
  - Drive range is 3–30 Vp-p square wave. Loudest near 4 kHz, usable 2–10 kHz ([product 160](https://www.adafruit.com/product/160)).
  - TDK rates it at 70 dB(A) minimum at 10 cm, 4 kHz, 3 V0-p square wave ([element14](https://sg.element14.com/tdk/ps1240p02bt/piezoelectric-buzzer-4khz-70dba/dp/3267212)). A 5 V p-p square wave matches the rated drive, so 5 V p-p is fine.
  - Inferred: the piezo is a ~10–20 nF capacitor (I could not read the capacitance from the datasheet PDF). With 100 Ω, edge current peaks at about 5 V / ~110 Ω ≈ 45 mA for about 1–2 µs. Average current is about 2·C·V·f ≈ 0.4–0.8 mA. The 100 Ω resistor keeps the peak under the buffer's 50 mA absolute maximum.
  - Volume: 4 kHz is louder than 2 kHz, so use 4 kHz for the accent and about 2–2.7 kHz for ordinary beats. Differential drive would double the volume, but it isn't possible with one buffered pin plus GND.

## 3. D14 as the LBO input (Pull.UP, WiFi on)
- **ADC2.** D14, D27 and D13 are on ADC2. The guide says "you cannot read analog inputs on ADC2 once WiFi has started". This applies only to analog reads; `digitalio` is unaffected ([Sparkle Motion Mini guide](https://learn.adafruit.com/adafruit-sparkle-motion-mini.md?view=all)).
- **Strapping pins.** GPIO14 is **not** a strapping pin; on the ESP32 those are 0, 2, 5, 12 and 15. Note that GPIO12 is the board's red LED.
- **PWM at boot.** Community pin guides say GPIO14 outputs a PWM signal at boot (it is the JTAG TMS pin). An Espressif moderator calls this not normal ([esp32.com thread](https://esp32.com/viewtopic.php?p=97094)). Either way it lasts only until `code.py` makes the pin an input.
- **LBO.** On the PowerBoost, LBO is "pulled high to BAT" and drops to 0 V below 3.2 V ([PowerBoost 1000C pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)). BAT can reach 4.2 V, which is above the ESP32's 3.6 V limit, so the diode is needed. Inferred wiring: cathode to LBO, anode to D14, internal pull-up on.
  - LBO high: the diode is reverse-biased and D14 reads 3.3 V.
  - LBO low: D14 sits at Vf (0.3 V Schottky, 0.6 V silicon), below VIL (0.25×VDD ≈ 0.8 V), so it reads low.
  - Boot pulses could forward-bias the diode, but only while LBO is low, and only for microseconds to milliseconds. Low risk. Adding 1 kΩ in series removes it entirely if wanted.
- **Pull-up value.** The ESP32 internal pull-up is about 45 kΩ nominal per the Espressif datasheet. The search did not confirm this figure, so treat it as nominal. That is plenty against a diode to an open-drain-style LBO.
  - Inferred: the PowerBoost LBO pull-up is to BAT through an unspecified resistor, so the diode's reverse leakage (under 1 µA) is irrelevant.
- **Debounce.** The plan says "low for 2 s". That also rides through boost-converter sag during LED flashes.

## 4. `wifi.radio.enabled = False` with Web Workflow (CP 10)
- **Docs.** Setting it False closes any open sockets ([wifi docs](https://docs.circuitpython.org/en/latest/shared-bindings/wifi/index.html)). It has worked since [PR #4017](https://github.com/adafruit/circuitpython/pull/4017): the radio stops and `connect()` raises until it is re-enabled.
- **Web Workflow** (verified in [web_workflow.c](https://github.com/adafruit/circuitpython/blob/main/supervisor/shared/web_workflow/web_workflow.c)):
  - `supervisor_start_web_workflow()` runs on every VM start, which covers boot and every reload. If the radio is off, it calls `common_hal_wifi_init` and `set_enabled(true)`, then connects with the `settings.toml` credentials.
  - The background task only services sockets and never reconnects. A dead listener is only recreated at the next VM restart.
- **What this means:**
  1. Turning WiFi off from `code.py` works and kills Web Workflow.
  2. Setting `wifi.radio.enabled = True` again from user code powers the radio on, but Web Workflow does **not** come back. Call `supervisor.reload()` instead; Web Workflow then reconnects as at boot.
  3. Every reload, including the one after each deploy, turns WiFi back on and restarts the 10-minute timer. A power-cycle does the same. Both match the plan.
- **Power saving.** I found no measured CircuitPython ESP32 on/off pair.
  - Reported data points:
    - A CP ESP32 with WiFi on and a web server draws about 50 mA, rising to 130 mA during heavy traffic ([FluidNC #1262](https://github.com/bdring/FluidNC/issues/1262)).
    - MicroPython ESP32: about 100 mA idle at the REPL and 120 mA with WiFi associated, so associating adds about 20 mA ([forum](https://forum.micropython.org/viewtopic.php?p=26326)).
    - CP's default `PowerManagement.MIN` uses DTIM modem sleep, which is about 2x less than none ([CP wifi docs](https://docs.circuitpython.org/en/latest/shared-bindings/wifi/index.html), [MicroPython esp32 low-power](https://micropython-tve.readthedocs.io/en/tve/library/esp32-lowpower.html)).
  - **The plan's "40–100 mA" saving looks high.** Expect roughly 20–40 mA average while idle-associated, with brief 100+ mA spikes. Measure it on the PowerBoost with a USB meter before promising a number.

## 5. Loop timing (click 15 ms, 12 px, OLED)
- **The seesaw dominates.** Every seesaw read sleeps `delay=0.008` s by default. That covers `encoder_position()` and `digital_read_bulk()`, which `DigitalIO.value` uses ([seesaw.py](https://github.com/adafruit/Adafruit_CircuitPython_seesaw/blob/main/adafruit_seesaw/seesaw.py)).
  - The current loop reads both every pass, so it takes **at least 16 ms plus I2C time, about 17–18 ms (~55 Hz)**. Inferred; not yet measured. The smoke test's `FRAME_MS = 20` reflects this.
  - Click consequences:
    - A beat event is detected up to one loop late, so jitter is 0–18 ms. The LEDs share this jitter, so light and sound stay in sync.
    - "Off after 15 ms" happens on the next pass, so a click lasts about 17–36 ms. To get exactly one pass, turn it off on the next iteration. About 18 ms is a fine click length.
  - Options to speed up the loop:
    - Pass a shorter delay, e.g. `ss.digital_read_bulk(1 << 24, delay=0.002)`; this is untested.
    - Read the button and encoder on alternate passes.
    - Read only the encoder position each pass.
  - Measure loop time on the board (`ticks_ms` deltas printed once a second) before tuning.
- **NeoPixels.** 12 px × 24 bit × 1.25 µs ≈ 0.36 ms on the wire, plus RMT channel setup. The driver enforces a reset gap of 2 ticks (about 2 ms at 1024 Hz ticks) between writes, which is negligible at 55 Hz ([neopixel_write](https://github.com/adafruit/circuitpython/blob/main/ports/espressif/common-hal/neopixel_write/__init__.c)).
- **OLED transfer time** (inferred: bytes × 9 bits ÷ bus speed):
  - Full 1024-byte frame: about 92 ms at 100 kHz, about 23 ms at 400 kHz. `board.STEMMA_I2C()` defaults to 100 kHz (CP's `CIRCUITPY_BOARD_I2C_SPEED`; not confirmed for this board, so check `i2c.frequency` if available).
  - displayio sends only the dirty area, rounded to 8-row pages. One terminalio text line (14 px, 2–3 pages, 256–384 bytes) takes about 25–35 ms at 100 kHz and 6–9 ms at 400 kHz.
- **Raising the bus to 400 kHz.** Create `busio.I2C(board.SCL, board.SDA, frequency=400_000)` instead of `board.STEMMA_I2C()`; the seesaw and OLED share it. The seesaw's 400 kHz tolerance is not confirmed, so bench-test it. Fallback: stay at 100 kHz and accept a 25–35 ms hiccup per changed line, which happens only on dial events.
- **Refresh behaviour** ([busdisplay docs](https://docs.circuitpython.org/en/latest/shared-bindings/busdisplay/index.html)): with `auto_refresh=True`, displayio refreshes dirty areas from background tasks. These also run inside `time.sleep` and NeoPixel waits, so a transfer can land at any point in the loop. With `auto_refresh=False`, `display.refresh()` sends immediately and blocks for the transfer. Do not pass `target_frames_per_second`, or it waits for the frame rate.
- **Recommendation: `auto_refresh=False`.**
  - Update the labels only when their text changes, then call `refresh()` once. This keeps blocking deterministic and away from beat instants.
  - Best place for it: right after a `show()`, or skip the refresh in a pass where a click just started.

## 6. Current code and tests
- **`board/piece.py`.** Parses the `balafon.txt` blade map and the piece text files into `Piece` objects (sections, then strokes: t, blade, hand). Bad input raises `PieceError` with all errors at once.
- **`board/player.py`.** No hardware here, so tests and the simulator use the same code.
  - `Player(piece, blade_notes)`: `pos` is in cells, plus `loop_section` and `playing`.
  - `advance(dt, speed)` wraps within `loop_range()`.
  - `frame()` returns 12 RGB values: sticker glow, lead-in ramp, hand-colour flare, and `limit_current` (cap 400 mA).
  - Also has `bar_display()`.
  - `advance()` currently returns nothing, so beat events and a loop counter need adding. The wrap point inside `advance()` (`if self.pos >= hi`) is where to count loops.
- **`board/code.py`.**
  - Startup:
    - Loads the pieces.
    - Sets up NeoPixels on D32 (`auto_write=False`).
    - Restores NVM state (magic, piece, speed).
    - Sets up the dial as optional. The seesaw import and init sit in a try block, with the button on seesaw pin 24 and `DIAL_DIRECTION=-1`.
  - Main loop, driven by `supervisor.ticks_ms` with a custom wrap-safe `ticks_diff`:
    - Turn = speed (40–120 % in steps of 5).
    - Hold + turn = piece.
    - Release after 800 ms or more = loop toggle; shorter = play/pause.
    - NVM is saved 3 s after the dial goes still.
    - Shows the speed or piece bar display for 1.2 s.
  - There is no double-press or very-long-press handling yet. Press handling is decided on release.
- **Tests.** 30 tests, all passing: `python -m unittest discover tests` ran 30 tests in 0.10 s, OK. They use plain `unittest`, not pytest.
  - `tests/test_piece_player.py` (22 tests): note parsing, blade map, Kpanlogo structure, error reporting, and the player (hit colour, sticker idle, lead-in rise and wrap, flare fade, tempo/speed, wrap, pause, section loop, current cap).
  - `tests/test_board_smoke.py` (8 tests): runs the real `code.py` through `runpy` against fake modules. The fakes are `board` (only `D32` and `STEMMA_I2C`), `neopixel`, `microcontroller.nvm`, `supervisor.ticks_ms` (advances 20 ms per call and fires scripted events), and `adafruit_seesaw.*`. The tests cover playing at 100 %, speed changes and NVM save, clamping, short-press pause, long-press loop, hold+turn piece select, NVM restore, and bad-piece skip.
  - **Work implied by new hardware:**
    - The fake `board` needs `D33`, `D14`, `SCL` and `SDA`.
    - It also needs fakes for `pwmio`, `digitalio`, `wifi` and `displayio`/`i2cdisplaybus`/`adafruit_displayio_ssd1306`/`adafruit_display_text`/`terminalio`. Alternatively, keep the OLED import in a try block like the dial, so a missing fake means "no OLED".
    - `Rig.modules()` is where to add them.
- **`tools/simulate.py`.** Loads `board/balafon.txt` and one piece into the board's `Player`. Each frame (30 FPS, `time.monotonic`) it calls `advance(dt, speed)` and draws 12 ANSI 24-bit colour blocks plus the section name and beat number on one line. Flags: `--speed`, `--loop-section`, `--seconds`. Adding modes means adding a `--mode` flag (or cycling through modes) and printing the beat/click events.
- **`tools/deploy.py`.**
  - Reads `board/.host` and `board/.webpass` (written by `setup_board.py`).
  - Unless `--no-libs` is passed or specific files are named, it runs circup in-process: `python -c "from circup import main; main()" --host <host> install <LIBS>`, with the env variable `CIRCUP_WEBWORKFLOW_PASSWORD` set to the web password.
  - Then it PUTs every file under `board/` to `http://<host>/fs/<path>` with Basic auth (`:password`), creating folders first. `code.py` goes last because each upload triggers a reload. It skips `settings.toml.example`, `.host`, `.webpass` and `__pycache__`.
  - **To add libraries, extend `LIBS = ["neopixel", "adafruit_seesaw"]`** with `"adafruit_displayio_ssd1306", "adafruit_display_text"`. circup pulls in `adafruit_bitmap_font`, `adafruit_ticks` and `adafruit_bus_device` as dependencies.

## 7. Seesaw encoder button and double-press
- The library has no button-event API. `_ENCODER_STATUS` is defined but unused, so the button is polled with `digital_read` on pin 24, as `code.py` does now ([seesaw.py](https://github.com/adafruit/Adafruit_CircuitPython_seesaw/blob/main/adafruit_seesaw/seesaw.py)). GPIO interrupts exist (`set_GPIO_interrupts`, `get_GPIO_interrupt_flag`), but they need the INT pin, which STEMMA QT doesn't carry.
- **Debounce** (inferred). Mechanical contact bounce is about 1–5 ms, and a ~17 ms poll is slower than that, so the sampling itself debounces. No extra debounce logic is needed.
- **Double-press** (inferred). Human double presses have about 80–150 ms down/up phases, which is 4–8 samples each at 55 Hz, so they will be detected reliably.
  - The catch: deciding "single press = play/pause" now has to wait out the double-press window (about 300 ms), so play/pause gets 300 ms of latency.
  - Long and very-long presses are decided on release, or at the 2 s threshold while still held so the user gets feedback.
- **Fallback if the loop gets faster** (delay reduced): require 2 consecutive equal samples (≥ 4 ms apart) before accepting a change.

## Key facts and risks
- OLED: address is 0x3D by default for 128x64 per Adafruit's guide, with 0x3C possible via a jumper; scan both. Use `i2cdisplaybus.I2CDisplayBus` and `adafruit_displayio_ssd1306.SSD1306(..., auto_refresh=False)`, plus `adafruit_display_text`. Dim with `display.brightness` (contrast 0x81) or `sleep()`. RAM is small (~1 KB framebuffer).
- Piezo: one `PWMOut(D33, variable_frequency=True)`. Keep frequencies at or below about 9.7 kHz so the resolution stays 13-bit; 2 kHz and 4 kHz are both safe. Duty 32768 = on, 0 = off. 5 V p-p through 100 Ω suits the PS1240 (rated 3–30 Vp-p, loudest ~4 kHz). RMT (NeoPixel) and LEDC (PWM) don't conflict.
- D14: a fine digital input with WiFi on. Not a strapping pin. ADC2 only affects analog reads. The diode is required because LBO pulls up to BAT (up to 4.2 V).
- WiFi off: works, but Web Workflow only comes back via `supervisor.reload()` or a power cycle, not by setting `enabled = True`. **The savings are likely about 20–40 mA average, not 40–100 mA; measure them.**
- **Biggest risk: loop rate.** Seesaw reads sleep 8 ms each, so the loop runs at about 55 Hz. The "15 ms click" will really be about one loop (~18 ms), with up to ~18 ms jitter, the same as the LEDs. OLED line updates block for 25–35 ms at 100 kHz I2C. 400 kHz cuts this 4x, but the seesaw at 400 kHz is unverified.
- Not verified from a primary source: the #938 jumper name, the PS1240 capacitance, the 45 kΩ pull-up figure, the board I2C default speed, and the plan's "#6314" vs Adafruit's 6160.
