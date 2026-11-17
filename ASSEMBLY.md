# Assembly: multi-screen hood rig, step by step (2026-11-09)

**What you're building:** the main tray (printed) on the steel base, closed by the **multi-screen hood**
(`prints/balafon_hybrid_hood_PETG.stl`, branch `hybrid-cores3`).

**On the hood's 28° slope:**
- **CoreS3 SE touch screen** (left): the library and editor
- **1.5" OLED** (front-right): a glance screen while you play
- **Dial** (back-right): controls with a mallet in hand

**Who does what:**
- **Sparkle** = the real-time engine: pods, click, dial, OLED. It runs alone if the CoreS3 is off.
- **CoreS3** = the touch UI. It talks to the Sparkle over a 3-wire UART.

**Bench order:** inventory → dry-fit → bench harnesses → glue the base → tray → hood → join → first power → pods →
roll-out (firmware, phase 10).
Nothing gets epoxied until the dry fit passes. The cell stays out until phase 8.

**How to make each joint:** `guide/Balafon Rig Bench Booklet.pdf` (2026-11-12, 32 pages, landscape). It teaches the ten
joint types (pad, splice, in-line part, solder cup, lug, bundle, screw terminal, sleeving, inspection) and then walks
sections 3 to 9 below wire by wire, with strip lengths, sleeve sizes and a meter check after every stage. Rebuild it with
`python tools/booklet/build.py`. This file stays the short reference; the booklet is the bench copy.

**Sources:**
- design: `tasks/design_list_hybrid.md`, `tasks/hybrid_lid_budget.md`, `enclosure/cad/truewedge_hybrid_lid.py`
- software plan: `tasks/timing_protocol_plan.md`, `tools/ui_mock.py`
- pinouts: Adafruit Mini Sparkle Motion and M5Stack CoreS3 SE pages (read 2026-11-09)
- connectors (read 2026-11-11): E-Switch PVB3 datasheet; Switchcraft TB_M rev S, TA_FX rev H, 35RM3 rev A
- inventory: the two DigiKey packing lists in `UVIC2026/Balafon/`
- illustrated version: the "Balafon Rig Build Guide" artifact. Its wire numbers (W1–W17, C1–C5) are used below.

---

## 1. Inventory (tick off on the bench)

### DigiKey order 1 (SO 101809230, shipped 2026-10-05)
| Qty | Part | Used for |
|---|---|---|
| 1 | Mini Sparkle Motion #6314 (terminal block) | engine; already flashed |
| 14 | NeoPixel pod #5975 | 12 on blades + 2 spare |
| 12 | JST-SH 3-pin plug-plug 100 mm #6404 | 11 pod-to-pod links + 1 spare |
| 1 | I2C rotary encoder #5880 | dial |

### DigiKey order 2 (SO 102406070, shipped 2026-10-30; CoreS3, #5978 and Grove added 10-24 / 10-28)
| Qty | Part | Used for |
|---|---|---|
| 1 | PowerBoost 1000C | charger + 5 V |
| 1 | OLED 1.5" #4741 | glance screen |
| 1 | 18650 holder BH-18650-W | cell |
| 2 | STEMMA QT 100 mm #4210 | Sparkle → hub (1 spare) |
| 2 | JST-SH 3-pin 200 mm #6406 | half of one = the pod end of the lead; the rest spare |
| 2 | 1000 µF 10 V (EEU-FR1A102) | pod 1 (1 spare). Should be 10 × 16 mm; an 8 × 15 mm can is the "L" variant |
| 2 | 1N4148 | LBO → D14 (1 spare) |
| 1 | Switchcraft 35RM3LS jack | earbud click |
| 2 | 1 kΩ | earbud (1 spare) |
| 2 | 10 µF 25 V | earbud (1 spare) |
| 2 | USB-C vertical breakout #5993 | charge port (1 spare) |
| 1 | TVS SA5.0A | charge input |
| 2 | MF-R110 polyfuse | **both used:** Sparkle branch + CoreS3 branch |
| 1 | TB3M mini-XLR socket | pod lead, box end |
| 1 | TA3FLX mini-XLR plug | pod lead |
| 1 | PVB3 power switch (PVB3F230SS3R1) | latching, pressed in = ON. 7 tabs: C / NO / NC in the middle row (moulded on the body) + 4 RGB ring tabs, left unwired |
| 1 | STEMMA QT 5-port hub #5625 | Sparkle → OLED + dial |
| 2 | STEMMA QT 200 mm #4401 | hub → OLED, hub → dial (across the seam) |
| 1 | **M5Stack CoreS3 SE K128-SE** | touch screen |
| 1 | **#5978 USB-C plug breakout** | 5 V into the CoreS3 |
| 1 | **Seeed Grove → 4-pin female jumper, 5-pack (110990028)** | UART: Sparkle ↔ CoreS3 PORT.A (1 used, 4 spare) |

### Not from DigiKey (confirm each is on the bench)
| Qty | Part | Note |
|---|---|---|
| ✔ | tray (printed) + steel base plate 112 × 76.2 × 4.76 | "base is here" |
| ✔ | multi-screen hood (printed) | |
| ✔ 2 | protected button-top 18650 | **check length ≤ 70 mm** (the holder model has 69.5) |
| 2 | disc magnet 10 × 5 mm, N42+ | hood pockets (Ø10.4) |
| ~0.6 m | 3-conductor 22–24 AWG round cable, OD 3–4.8 mm | pod lead (the TA3FLX clamp range) |
| 1 | knob, 6 mm D-shaft (printed) | dial |
| 4 | rubber feet about 2.5 mm | under the plate |
| — | 5-minute epoxy, 24–26 AWG silicone wire, heat shrink, zip ties, CA | |

**Screws (hardware store):**

| Qty | Screw | Where |
|---|---|---|
| **12** | 2.2 × 6.5 pan-head thread-forming | PowerBoost 4, Sparkle 1, hub 3, **dial 4** (BUILD.md's 11 is one short for this hood) |
| 4 + 4 nuts | **M2 × 12** pan-head machine screw + M2 hex nut | USB-C board, driven **from inside**; nut in the outside recess (§5.1). Replaces the 4 × 2.2 × 16 (2026-11-12) |
| 4 | **M1.6 × 5** pan-head thread-forming | OLED (its bosses are only 3 mm wide: anything bigger splits them) |
| 2 | **M2.5 × 20** button head (ISO 7380, 1.5 mm hex) | CoreS3 front corners, into its own inserts (decided 2026-11-12: M5 ships its key "for M2.5"; step 2.6 confirms) |

Why four kinds and not one: each bites into something different. The board posts have pilot holes for 2.2 mm
thread-forming screws; the glance-screen bosses only take 1.6; the charging-port holes are clearance, so they need a
bolt and nut; the touch screen takes M5's metal thread.

**Tools:**
- soldering iron
- multimeter
- PH0 × 40 driver
- short PH1 driver (or 1.5 mm hex for socket-head M2): the charging-port screws, from inside the empty tray
- **PH0 × 75 driver** (Wiha 261P): for the dial screws, through the back wall
- 1.5 mm hex key (the M2.5 button heads). The 2.0 mm key in the CoreS3 box fits its stock screws.
- 9/16" socket on an extension (mini-XLR nut)
- 1/2" spanner (jack nut)
- socket for the PVB3 nut (size it on the part)
- luggage scale

---

## 2. Dry fit (no glue, no solder)

1. **Base.** The tray sits flat on the steel plate, edges flush, with no rock.
2. **Hood on tray.** The hood drops inside the tray rim with an even gap. Check both moves:
   - **Lift-off:** straight up.
   - **Tip-back:** lift the front about 25 mm, then tip onto the back wall.

   Neither should catch.
3. **End-wall connectors.** Push each one through its hole:
   - PVB3 (keyed D-hole; the nut runs on by hand)
   - TB3M (D-hole, flat down)
   - jack (Ø10)
   - #5993: from **inside**, its USB-C shell straight out into the sleeve (it can't drop in from above; see §5.1)
4. **Tray boards** on their bosses:
   - PowerBoost
   - Sparkle: terminal end under the 2 lips
   - hub: 3 posts
   - holder: between its rails, **with a cell in it**, to check the length
5. **Hood parts.**
   - The OLED glass seats in its window (front-right).
   - The encoder sits on its 4 bosses (back-right).
   - The magnets drop into their pockets.
   - **The CoreS3 drops into its pocket**, screen flush with the slope:
     - **USB-C and Grove ports face the right end.** Grove is the higher of the two (up-slope).
     - The screen is upside-down by design; firmware rotation 2 fixes that.
     - Its power button ends up inside the box.
6. **CoreS3 screw check.** Take the stock screw out of one **front-corner** hole and hand-thread an M2.5 × 20 in its
   place. It should bite cleanly. (If it doesn't, the insert is M3: get 2 × M3 × 20 button heads instead.) The two
   front stock screws become spares; the two back ones stay in.
7. **CoreS3 boots on 5 V alone: ✅ confirmed 2026-11-09.** It starts as soon as USB power arrives, so the rig's switch
   turns it on and off, and the power button can stay inside.
   - It boots each time power arrives, so a CoreS3 that software has switched fully off comes back with a switch
     off/on. That also restarts the Sparkle, which saves its piece and speed.
   - **Firmware:** use a backlight dim/sleep for short pauses. A full software power-off is fine as a deep battery
     saver: the Sparkle plays on alone, and a switch cycle wakes the CoreS3.
8. **microSD.** The CoreS3 holds the piece library on microSD (M5 says 16 GB at most). Per M5's size drawing the slot is
   on the screen's bottom edge, beside reset (unconfirmed for the SE). Mounted upside-down, that edge faces the back wall. Check whether you can reach it with the hood tipped
   back.
   - If you can't, put a formatted card in now, before mounting.
9. **Measure the [u] items:**
   - PVB3 nut size (pick the socket)
   - the TA3FLX plug clearing the right end
   - the encoder bushing in its hole

**Gate:** if anything doesn't fit, stop and note it. CAD fixes come before glue.

---

## 3. Bench harnesses (solder before anything is mounted)

Use short leads (as long as the dry fit showed), heat shrink every joint, and continuity-check each harness.

### 3.1 Power
The PowerBoost has two ground pads, **GND** (5th) and **G** (7th). To keep each hole to two wires: the holder's black and
the ground bundle (§5.2) go in **GND**; the two outgoing blacks go in **G**.

1. **Holder → PowerBoost (W1, W2):** red → **BAT**, black → **GND**. No cell in yet.
2. **Sparkle branch (W3, W4):** PowerBoost **5Vo → MF-R110 #1 → red lead "SPARKLE 5V"**. PowerBoost **G** → black lead
   "SPARKLE GND".
3. **CoreS3 branch (W5, W6):** PowerBoost **5Vo → MF-R110 #2 → #5978 VBUS**. PowerBoost **G** → #5978 GND.
   - Use about 200 mm of 26 AWG: it crosses the hood seam.
   - Its own fuse means a CoreS3 fault can't drop the pods.
4. **Low battery (W7):** PowerBoost **LBO → 1N4148 → Sparkle D14 pad**, with the **band toward LBO**.
   LBO idles at battery voltage, and the diode keeps that off the 3.3 V pin.

### 3.2 Sparkle outputs
5. **Earbud (W8)**, inline and heat-shrunk: **D27 pad → 1 kΩ → 10 µF (+ toward D27)** → a lead for the jack's tip **and**
   ring. The 10 µF's longer leg is +; its stripe marks −.
6. **Pod leads (W12–W14)** from the terminal block (order **5V, D32, D33, GND**), for the TB3M:
   - **5V** terminal → TB3M **pin 2**
   - **D32** terminal → TB3M **pin 3** (data)
   - **GND** terminal → TB3M **pin 1**
   - TB3M seen from the solder side with its flat down: **3 top-left, 1 top-right, 2 at the bottom** by the flat
     (Switchcraft TB_M rev S). The numbers are moulded beside the cups.
   - The 5V and GND terminals each take 2 wires (power in + XLR out). Twist or tin each pair before clamping.
   - **Leave D33 empty.** It's the spare level-shifted output for a second pod chain later (phase 10.4).

### 3.3 UART link: Sparkle ↔ CoreS3 PORT.A
7. Take one **Seeed Grove → female-jumper** cable (W9–W11).
   - The Grove plug goes into the CoreS3's PORT.A.
   - **Cut the jumper housings off** the other end and solder the wires straight to the Sparkle pads. That keeps it low,
     and a header + jumper stack was never fit-checked under the hood.

   | Wire | CoreS3 PORT.A | Solder to Sparkle |
   |---|---|---|
   | black | GND | a **G** pad |
   | yellow | G2 | **25 (TX)** |
   | white | G1 | **26 (RX)** |
   | red | 5 V | **nothing:** cut it short and heat-shrink the end (the CoreS3 gets its power via USB-C) |

   - Colours are from M5's CoreS3 SE page. Seeed's own convention may differ, so **confirm each wire by continuity to the
     plug's pin position**.
   - Firmware convention this sets: the CoreS3 opens `busio.UART(tx=G1, rx=G2, baudrate=115200)`, and the Sparkle opens
     `busio.UART(board.TX, board.RX, baudrate=115200, receiver_buffer_size=4096)`.
   - The CoreS3 firmware should also try the swapped pins if no hello reply comes back, so a crossed pair can't block
     bring-up.

### 3.4 Check
8. Meter **5V-to-GND on every harness: no short.** Then meter each lead end to end.

---

## 4. Base (the first irreversible step)

1. **Epoxy the tray onto the painted plate**, edges flush. Clamp lightly and cure **at least 1 h**.
2. **Feet:** stick 4 feet under the plate, near the corners.
3. **Magnets into the hood** (back-left and front-right pockets), pushed to the **top** of each pocket. Polarity doesn't
   matter: they grab the steel. Cure magnet-side up.

---

## 5. Tray

### 5.1 End wall, in this order
1. **PVB3:** fit it from outside with the nut inside, and **tighten it now**. The socket passes where the hub goes.
2. **TB3M:** flange outside; flat washer, then nut, inside (9/16" socket; the nut is 14.2 mm across flats). The D flat goes
   down, so the latch faces up and pin 2 sits at the bottom.
3. **Jack:** it's a rear-mount part. Take the washer and nut off; the body and its O-ring stay **inside**, the threaded nose
   goes out through the wall, and the washer + nut go back on **outside**. Finger-tight + 1/8 turn. A dab of CA on the
   nut only (no Loctite on PETG).
4. **#5993, screws from inside (changed 2026-11-12).** The printed design can't be assembled as drawn: the board was meant
   to sit between the 4 wall-side spacers and 4 small posts behind it, but its USB-C shell sticks 9 mm into the sleeve,
   so the board can't drop into that gap from above.
   - If the 4 small posts behind the board are still there, trim them off flush so the board can come in sideways.
   - From inside, push the shell straight out into the sleeve until the board sits flat on the spacers.
   - 4 × **M2 × 12** pan-head screws go in from inside: through the board, the spacer and the wall. The bore through
     the spacer and wall is ~2.7 mm clearance, so nothing bites: a **nut** goes on each from outside, seated in the
     Ø4.6 recess (snug, which stops it turning). If a nut won't seat, use M2 × 14 with the nut on the outside face.
   - The screw heads now take the push when a charger plugs in; the spacers take the pull when it comes out.
   - Do it now, while the tray is empty: the driver has to come in along the box from the left, and the boards block
     that later.

### 5.2 Solder the connector ends
5. **USB-C (W15):** VBUS → PowerBoost **USB** pad. Solder the **TVS across VBUS/GND, band to VBUS** (SA5.0A is
   unidirectional; its band is the cathode). The port's GND wire goes to the ground bundle (step 9).
6. **Switch (W16):** the middle row of tabs is **C, NO, NC**. **C → PowerBoost EN**; the **NC** wire goes to the ground
   bundle. C–NC is closed with the button out, so out pulls EN low (off) and pressed in releases it (on). Leave NO and
   the 4 RGB ring tabs unwired (the ring has no built-in resistor).
7. **Jack:** earbud lead → **both short lugs** (tip and ring; which is which doesn't matter here). The long lug with a
   hole is the sleeve; its wire goes to the ground bundle. Check the sleeve by continuity to the threaded nose.
8. **TB3M:** pins 1 / 2 / 3 = GND / 5V / D32 (positions in §3.2 step 6).
9. **Ground bundle (W17):** twist the three black wires (USB-C GND, switch NC, jack sleeve) with one short black tail,
   solder, heat-shrink. The tail goes into the PowerBoost **GND** pad beside the holder's black. Same net as wiring each
   "to GND"; it just keeps the pad to two wires.

### 5.3 Mount, in this order
9. **Holder:** epoxy it between its rails (front bay).
10. **PowerBoost:** 4 × 2.2 × 6.5.
11. **Sparkle:** terminal end under the 2 lips, then 1 × 2.2 × 6.5. Clamp the terminal wires.
12. **Hub:** on its 3 posts, 3 × 2.2 × 6.5.
13. **Sparkle STEMMA QT → hub socket 3 (middle)**, using a 100 mm cable (C1).
14. **Dress the wires** flat, away from the hood landing and the cell. Tie them at the tie-off point.
    - Park the Grove and #5978 leads coiled at the back-left: that's where the CoreS3 lands.

---

## 6. Hood

Work face-down on a soft cloth.

1. **CoreS3 first** (the biggest part; the driver needs room).
   - Seat it in the pocket, ports to the right end.
   - Drive the 2 front-corner screws (M2.5 × 20) through the rail U-slots into its inserts. Snug, not tight: they
     go into the CoreS3's own inserts.
   - The 2 stock case screws stay in the back holes.
2. **OLED:** front-right, landscape, glass to the window, 4 × 1.6 × 5.
   - Plug a 200 mm cable into its **up-slope** socket.
3. **Dial:** back-right, 4 × 2.2 × 6.5.
   - Drive them with the **PH0 × 75 through the 4 openings in the hood's back wall** (2 slots + 2 notches).
   - Plug the other 200 mm cable into its **down-slope** socket. The up-slope one stays empty.
   - Fit the knob.

---

## 7. Join and close

1. Stand the hood behind the tray, tipped back on its back wall, and plug in:
   - **dial cable → hub socket 2**
   - **OLED cable → hub socket 5**
   - **Grove plug → CoreS3 PORT.A**
   - **#5978 → CoreS3 USB-C**
   - Hub sockets 1 and 4 stay **spare** (phase 10.4).
2. **Tip the hood closed slowly.** No cable should pinch at the seam or the end wall. The magnets pull it onto the steel.
   - Every cable was length-checked for both closed and tipped back (each run needs 82–142 mm of the 200).
3. **To open:** lift at the **front-left corner** (no magnet there), then tip back.

---

## 8. First power (cell in)

1. **Hood open, switch OUT. Insert the cell (+ as marked).** Nothing should light.
2. **Switch IN.** Check:
   - **5.0–5.2 V** at the Sparkle 5V/GND terminals
   - the Sparkle LED lights
   - **the CoreS3 boots**
   - the OLED wakes, if the firmware is already on
3. **D14 to GND** reads high. It should read **< 0.8 V** when LBO pulls low (near-empty cell; optional).
4. **Charger on the USB-C:** the PowerBoost charge LED lights.
5. Switch off and close.

---

## 9. Pod lead and pods

1. **Lead (500 mm).**
   - **Box end:** TA3FLX, pins **1 GND, 2 5V, 3 data** (numbers moulded on the face). If it's shielded mic cable, the
     shield goes to pin 1. Cable OD 3.3–4.8 mm.
   - Slide the black handle, then the cable clamp, onto the cable **before** soldering. (Order inferred from the
     sibling TA_FSHF exploded view; Switchcraft publishes no TA3FLX assembly sheet. Dry-assemble once to confirm.)
   - **Pod end:** half a #6406, spliced on.
   - Pod-side colours: **red = 5V, black = GND, white = data**. The cable product pages say "red = ground", but that
     refers to the Debug Probe. **Continuity-check before heat-shrink.**
2. **1000 µF across 5V/GND at the pod end** (+ to 5V), heat-shrunk into the lead.
3. **Chain.**
   - **Pod 1 = blade 12 (the highest, smallest blade, right end).** The lead plugs into pod 1's socket marked **In**.
   - Each 100 mm link runs **Out** → **In**, high → low.
   - Bench-test 3 pods first (phase 10.1), then all 12.
4. **On the instrument (removable only):**
   - **No adhesive on the wood, nothing screwed.**
   - Tie each pod at its blade's **cord crossing (node)** with an O-ring or thread.
   - Loop a strain-relief curl at each pod and tuck the run into the lashing.
   - Once the layout works, a dab of silicone over each JST plug.
5. **Route:** from the box's right end, under the instrument's right corner, up to the back-right corner. The plug latches
   into the TB3M.

---

## 10. Roll-out (firmware, in the agreed order, `tasks/timing_protocol_plan.md`)

The rule from 2026-10-27: **nothing counts as fixed until its bench measurement.**
Order: **A → D → B → D → C → D.**

1. **Today: the rig plays on the Sparkle alone.**
   - Pause NordVPN, then run `python tools/deploy.py` and watch the serial output.
   - It installs `adafruit_ssd1327`, `adafruit_display_text`, seesaw and neopixel, then uploads.
   - Then verify:
     - **pod colour order** (GRB?)
     - **chain direction:** `chain: high-first` in `board/balafon.txt`
     - **dial direction:** `DIAL_DIRECTION`
     - **OLED rotation:** `board/ui.py`
     - **earbud volume:** `EARBUD_DUTY`
   - The CoreS3 only powers up at this stage.
2. **A: Sparkle timing**, written test-first on the laptop:
   - the pods and click run on every pass
   - everything else (dial read, OLED redraw, settings save, UART parse, `gc`) runs only when there's slack before the
     next stroke
   - I2C at 400 kHz (100 kHz fallback)
   - logging of the worst pass gap and skipped strokes

   **D (bench):** measure the loop rate, the worst gap and the OLED redraw time.
3. **B: the link protocol** (compact text lines), Sparkle side first, tested against a fake UART:
   - `T 105` (tempo)
   - `L name n` + raw piece lines, each acked and checksummed
   - `S pos,bar,play,spd,bat` (state)
   - the Sparkle owns all state
   - pieces load only at a bar start or while paused
   - hello → snapshot → heartbeat

   **D (bench):** a real 300 ms stall test and a mid-bar load over the actual Grove wires.
4. **C: minimal CoreS3 program.**
   - handshake, Play screen (state display), tempo / play / piece requests
   - rotation 2, backlight dim and sleep

   **D (bench):** current draw with both boards lit. The estimate is 0.5–0.8 A, about 4–5 h per cell; the spare cell
   covers a long session.
5. **Then the brainstormed features, easiest first** (UI mockups in `tasks/ui_mockups/`):
   1. on-device library and editor (microSD)
   2. scrolling notation in pod colours
   3. practice log
   4. spoken count-in on the CoreS3 speaker
   5. USB-MIDI out
   6. *experiment:* strike timing from the CoreS3's two mics + FFT
   7. ensemble sync between rigs over ESP-NOW
   8. phone or web page

   **Hardware left free for them (don't use these up):**
   - **D33:** a second pod chain or instrument
   - **hub sockets 1 and 4:** an I2C piezo board for strike detection, or a second dial
   - the **4 spare Grove jumpers**
   - the **CoreS3's own USB-C**: while it's unplugged from the #5978, it's the laptop/MIDI port

**Tests to finish:**
- the box isn't warm after 30 min of charging while playing
- lid pull about 17 N (luggage scale)
- the lightest blade tunes within a few cents with and without its pod

Controls (dial): README "Controls". **Press the switch in = ON.**
