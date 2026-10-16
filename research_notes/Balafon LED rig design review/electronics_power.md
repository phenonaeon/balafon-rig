# Electronics and Battery Design Review (Balafon LED rig)

Researched 2026-10-15 with live sources. The design reviewed is: Mini Sparkle Motion (ESP32, CircuitPython 10.x) -> 12x NeoPixel pods #5975 on D32; I2C encoder #5880 and OLED #938 on STEMMA QT; one protected Samsung 35E 18650 -> PowerBoost 1000C -> USB-C plug breakout #5978 -> the Sparkle's USB-C input; EN-to-GND slide switch; LBO -> 1N4148 -> GPIO.

**Headline findings (synthesis):**
1. **No safety-critical errors found.** The architecture is sound. PowerBoost 1000C is still sold. It has a 1 A charge rate, which is within the 35E's cycle-life rate, and draws about 20 uA with EN low.
2. **Biggest catch, an I2C address collision.** If the user adds Adafruit's MAX17048 fuel gauge (#5580), its default address of 0x36 is the same as the seesaw encoder's (#5880, default 0x36). The encoder's A0 jumper moves it to 0x37.
3. **The 3.2 V LBO is only a warning.** The PowerBoost keeps boosting below it, so the cell is cut off only by the protected cell's own PCB. The firmware should cut the LED load when LBO trips.
4. **The ~9 h estimate is plausible only at about 240 mA on the 5 V side.** With ESP32 WiFi always on at 50 to 130 mA, plus LEDs at the full 400 mA limit, runtime is about 4 h.
5. **PLA is a poor choice for a box holding a charging Li-ion cell.** Its Tg is about 60 C. PETG (about 80 C) or ASA is better.

---

## 1. Is the PowerBoost 1000C still current/recommended in 2026, and are there better single-cell charger+boost boards?

### Takeaway
The PowerBoost 1000C (#2465) is still active and in stock at Adafruit. It remains the most robust Adafruit option for a 1 A, 5 V load with load sharing. Its weak points are a micro-USB charge port (not USB-C) and no fuel gauge. Adafruit's newer USB-C option, the bq25185 + 5 V boost board (#6106), is cheaper. However, it is rated for only 1 A and carries a stall warning for fast-switching loads over 200 mA. That makes it a worse fit for ESP32 WiFi bursts plus NeoPixels. The best "upgrade" is to keep the PowerBoost and add a MAX17048 STEMMA QT fuel gauge, rather than swap boards.

### Cited Findings
- PowerBoost 1000C (product 2465): active, in stock (32 units), US$19.95. The PCB was revised 2023-11-27 (silkscreen only). The page gives no discontinuation notice. — [Adafruit product 2465](https://www.adafruit.com/product/2465)
- Specs: 5.2 V output; 1000 mA+ from a 3.7 V cell; the 2 A switch has about 2.5 A peak limiting; 90%+ efficiency; 1000 mA max charge rate; 5 mA quiescent when enabled with the power LED on, 20 uA when disabled. — [Adafruit product 2465](https://www.adafruit.com/product/2465)
- The charger input is a micro-USB jack (not USB-C). The output uses a loose USB-A jack. — [PowerBoost 1000C Learn guide](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost?view=all)
- Adafruit's warning: "You do have to always have a LiPo plugged into manage the load spikes, it's not optional!" Also, "MCP73871 maxes out at 1.8A", so drawing 1 A out while charging leaves limited headroom. — [Adafruit product 2465](https://www.adafruit.com/product/2465)
- Adafruit bq25185 USB/DC/Solar Charger with 5 V Boost (#6106): USB-C input with 5.1k CC resistors; 5 to 18 V DC/solar pads; 1 A default charge (500 mA via a cut jumper); power path; TPS61023 boost; 1 A max 5 V out; enable pad; JST PH battery connector; US$8.95; in stock. Adafruit warns the boost "may stall on high-current loads above 200mA that switch on instantly". — [Adafruit product 6106](https://www.adafruit.com/product/6106)
- PowerBoost 500C: microUSB input, 500 mA charge. If more than about 300 mA is drawn continuously from 5 V while charging, the battery slowly drains. — [OSHWA certification US000536](https://certification.oshwa.org/us000536.html)
- MAX17048 fuel gauge breakout (#5580): 1S Li-ion/LiPo; I2C over STEMMA QT/Qwiic; two JST PH battery ports; 3.3 or 5 V supply; INT pin can pull low on a voltage or % threshold; US$5.95; in stock. — [Adafruit product 5580](https://www.adafruit.com/product/5580); [Adafruit MAX17048 Learn guide, pinouts](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts)
- MAX17048 draws 23 uA active and 3 uA in hibernate. — [Analog Devices MAX17048](https://www.analog.com/en/MAX17048)
- IP5306-class "power bank" ICs combine boost, charging and an SoC indicator. I2C is often not exposed on cheap modules. MCP73871 is a linear charger with no boost (it needs a separate boost). A SparkFun forum user found that an MCP73871 board + MAX17043 + 5 V step-up overheated because the battery JST polarity was reversed. — [techiesms IP5306 listing](https://techiesms.com/product/ip5306-fully-integrated-power-bank-charger-ic/); [SparkFun community thread](https://community.sparkfun.com/t/sparkfun-fuel-gauge-with-mcp73871/64998)

### Inferences
- Keeping the PowerBoost 1000C is defensible. It is proven, it is still stocked, its 2.5 A switch limit gives headroom for NeoPixel and WiFi current spikes, and it has true load sharing. The #6106's 200 mA instant-load stall warning is a real concern for this load profile: ESP32 WiFi TX bursts plus LEDs switching on.
- A micro-USB charge port in 2026 is a usability wart, not a safety issue. If USB-C charging matters, #6106 is the only Adafruit USB-C option found. It would need bench testing with the actual load (LED animation start, WiFi connect) before committing.
- Cheap IP5306 power-bank modules are a known hobby option but are not recommended here. Their I2C/gauge is usually unavailable. Some auto-shutoff behaviour at light load is commonly reported, but this was not verified in this research.
- Polarity warning (from the SparkFun thread): JST PH battery leads from different vendors use different polarity. Always check before connecting an 18650 holder lead to the PowerBoost's JST.

### Gaps
- I did not check SparkFun, Pimoroni, DFRobot, Seeed or Waveshare UPS modules (BQ25895 / IP5310 based) individually against live 2026 listings. I have no verified comparison table for them.
- I did not verify current DigiKey.ca or Abra stock of #2465, #6106 and #5580 in this pass. The Adafruit stock figures above are for adafruit.com.

---

## 2. With EN pulled low, what does the PowerBoost 1000C draw from the cell? Is there a risk of over-discharge in storage? Does the 35E's protection PCB cover it?

### Takeaway
With EN low, Adafruit specifies about 20 uA total, with the power and low-battery LEDs off. The TPS61090 boost itself draws only 0.1 uA typical / 1 uA max in shutdown, and it has true load disconnect. At 20 uA, a full 3500 mAh cell would take years to drain, so storage drain from the PowerBoost is negligible next to cell self-discharge. The real over-discharge risk is different: running the rig until the boost keeps pulling the cell below 3.2 V. The PowerBoost has no low-voltage cutoff, so only the cell's protection PCB stops it.

### Cited Findings
- Adafruit specifies "20uA when disabled (power and low batt LED are off)". — [Adafruit product 2465](https://www.adafruit.com/product/2465); [PowerBoost 1000C Learn guide](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost?view=all)
- EN is pulled high to VS by default; "To turn off the booster, connect this pin to ground"; "When the chip is disabled the output is completely disconnected from the input." — [PowerBoost 1000C pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)
- TPS61090 shutdown current (EN = 0 V): 0.1 uA typ, 1 uA max. A special circuit disconnects the PMOS backgate diode in shutdown, so the battery cannot leak through the body diode. Quiescent current when running is 10 uA typ into VBAT and 10 uA into VOUT. — [TI TPS61090 datasheet, SLVS484C](https://www.ti.com/document-viewer/TPS61091/datasheet/specifications); [TI TPS61090 product page](https://www.ti.com/product/tps61090)
- The 3.2 V LBO is a warning indicator (red LED lights). The Learn guide describes no load cutoff at that threshold. — [PowerBoost 1000C pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)
- Samsung INR18650-35E: discharge cut-off voltage 2.65 V; continuous discharge max 8 A. — [Samsung INR18650-35E spec (mirror)](https://git.wmi.amu.edu.pl/s442333/EmpatycznyRobot_v2/raw/branch/master/datasheets/SAMSUNG-INR18650-35E.pdf); [18650BatteryStore 35E listing](https://www.18650batterystore.com/products/samsung-35e-18650-3500mah-8a-battery)
- Storage guidance: Battery University BU-702 (as quoted) recommends storing lithium cells at about 40% SoC. Institutional EHS guidance is not to over-discharge below about 3 V per cell, and to top up stored cells periodically. — [quote of BU-702 on forestriverforums](https://www.forestriverforums.com/threads/lithium-battery-advice.212661/); [UW EH&S Li-ion safety](https://ehs-web01.s.uw.edu/node/1976); [Rutgers lithium battery guidance](https://construction.rutgers.edu/rehs/lithium-battery-guidance)

### Inferences
- Arithmetic: 3500 mAh / 0.020 mA = 175,000 h, about 20 years, so the off-state drain is irrelevant. Adding a MAX17048 permanently on the cell (23 uA active, 3 uA hibernate) is also negligible: about 17 years at 23 uA.
- The MCP73871 charger's own battery-side leakage with no USB input was not confirmed from the primary datasheet (see Gaps). Adafruit's 20 uA board-level figure is the number to quote.
- Over-discharge in use: the TPS61090 is specified to run down to a 1.8 V input (TI product page), so after LBO trips at 3.2 V the board keeps draining the cell. The 35E's protection PCB (typically about 2.5 V) is then the only cutoff. That is acceptable as a last line of defence, but Battery University and EHS guidance favour stopping around 3.0 to 3.2 V. **Recommendation:** in firmware, when LBO goes low (or the MAX17048 reads under about 3.3 V / 5%), blank the LEDs, show "CHARGE ME" on the OLED, and turn off WiFi. Optionally, put a GPIO on EN (with the slide switch in series or parallel) so the ESP32 can shut the whole rig off. Note that an ESP32 cannot power itself back up after doing that.
- The protected 35E is the right choice. A raw 35E has no protection, so the protected button-top version matters here.

### Gaps
- I could not extract the MCP73871 datasheet (DS22090) electrical table for the battery discharge current with VIN absent. The PDF was not text-readable in this environment. A third-party parametric listing shows a conflicting 0.03 uA / 0.75 uA figure, which is unverified.
- I did not obtain the specific protection-PCB thresholds for the Abra-sold "protected 35E" (these vary by wrapper vendor).

---

## 3. Is the LBO-through-1N4148 approach correct for a 3.3 V ESP32 input? Is a divider/ADC or a MAX17048 fuel gauge better?

### Takeaway
The diode approach is electrically valid and safe. LBO is pulled up to BAT (up to 4.2 V). With the cathode toward LBO, the diode blocks that 4.2 V from reaching the 3.3 V GPIO, and the ESP32's internal pull-up supplies the "high". When LBO pulls to 0 V, the GPIO sees only the diode drop. However, it gives a single 3.2 V threshold bit, and the margin to ESP32 VIL is small. A MAX17048 on STEMMA QT is the better, current-practice solution: it gives voltage and % SoC with no ADC calibration, plugs into the existing Qwiic chain, and costs about US$6. But it **collides with the encoder at I2C address 0x36**, so the encoder must be moved to 0x37 with its A0 jumper.

### Cited Findings
- LBO is pulled up to BAT; under 3.2 V it drops to 0 V; a red LED is attached. The Learn guide gives no pull-up value. — [PowerBoost 1000C pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)
- One user measured on a new board: VBAT 4.1 V, LBO 3.86 V, 5 V out 5.18 V. Others in the thread advise checking with a multimeter that a Pi GPIO never sees more than 3.3 V, and suggest a divider or comparator. — [element14 thread "PowerBoost Low Battery Output to Safely Shutdown Raspberry Pi"](https://community.element14.com/products/raspberry-pi/f/forum/32524/powerboost-low-battery-output-to-safely-shutdown-raspberry-pi/135583)
- MAX17048 breakout default I2C address 0x36. — [Adafruit MAX17048 Learn guide](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts); the CircuitPython driver also defaults to 0x36 — [adafruit_max1704x docs](https://docs.circuitpython.org/projects/max1704x/en/latest/api.html)
- Seesaw rotary encoder #5880 default address 0x36. The A0/A1/A2 jumpers add 1/2/4, giving 0x36 to 0x3D. Adafruit's I2C address list shows it occupying 0x36 to 0x3D. — [Adafruit I2C QT Rotary Encoder pinouts](https://learn.adafruit.com/adafruit-i2c-qt-rotary-encoder/pinouts); [Adafruit I2C address list](https://learn.adafruit.com/i2c-addresses/the-list)
- MAX17048 INT pin is pulled to VIN through 10k and can be set to go low below a voltage or % threshold. — [Adafruit MAX17048 Learn guide](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts)

### Inferences
- Diode analysis:
  - LBO high (about 3.3 to 4.2 V): the 1N4148 is reverse-biased, and the GPIO is pulled to 3.3 V by the internal pull-up (about 45 kohm). This reads as "OK".
  - LBO low: about 3.3 V / 45 kohm = about 70 uA flows through the diode. At such low current a 1N4148's Vf is roughly 0.45 to 0.55 V, which is below the ESP32 VIL of 0.25 x VDD = about 0.82 V. It works, with roughly 0.3 V margin.
  - An extra benefit: when the ESP32 is unpowered (EN switch off), the diode prevents LBO's battery pull-up from back-powering the GPIO.
  - A Schottky (e.g. BAT54/1N5817) would add margin. A 100k/220k divider is a common alternative.
  - **Not error-level.** It is fine as is, but verify with a meter on first power-up.
- Better: add the MAX17048 (#5580) on the STEMMA QT chain, with its battery JST PH on the cell. Then close the encoder's A0 jumper (address 0x37) and update the firmware to `seesaw.Seesaw(i2c, addr=0x37)`.
  - The OLED #938 is 0x3D or 0x3C, so check for overlap if the encoder is moved to 0x3C or 0x3D. 0x37 is safe.
  - LBO via diode can stay as a hardware backstop, or be dropped.
- An ESP32 ADC plus divider is the weakest option. ESP32 ADC non-linearity is well known, and a divider adds continuous drain unless it is switched (not sourced here).

### Gaps
- I did not confirm from the Maxim/ADI datasheet whether the MAX17048 address is factory-fixed. The 0x36 default is confirmed by Adafruit. A fixed address is widely understood but unverified here; either way, moving the encoder resolves it.
- The ESP32 VIL/VIH figures above come from general ESP32 datasheet knowledge. They were not fetched live in this pass.
- I did not fetch a 1N4148 Vf-versus-current curve. The 0.45 to 0.55 V at 70 uA figure is an engineering estimate.

---

## 4. Can the PowerBoost 1000C safely charge a 3500 mAh cell at 1 A and load-share inside a closed box (heat, PLA vs PETG)?

### Takeaway
Yes on charge rate: 1 A is about 0.29C for a 3500 mAh 35E, which is at Samsung's cycle-life charge rate of 1.02 A and below the standard 1.7 A. The concern is heat. The MCP73871 is a linear charger, so with load sharing it dissipates (VUSB - VBAT) x Icharge plus the pass-through loss, inside a sealed box. PLA's glass transition (about 60 C) is too close to the temperatures a sealed box can reach while charging (especially in sun or a car), so **PETG (Tg about 80 C) or ASA should be used for the box**. Charging is best done with the lid vented or the box not sealed, and never unattended.

### Cited Findings
- Samsung 35E: standard charge 1700 mA; max charge 2000 mA (not for cycle life); 1020 mA "for cycle life". — [Samsung INR18650-35E spec (mirror)](https://git.wmi.amu.edu.pl/s442333/EmpatycznyRobot_v2/raw/branch/master/datasheets/SAMSUNG-INR18650-35E.pdf); [18650BatteryStore 35E](https://www.18650batterystore.com/products/samsung-35e-18650-3500mah-8a-battery)
- PowerBoost 1000C charges "at 1000mA max rate" with "1000mA charge-rate 'iOS' data resistors". It is fine for "UPS" use (load sharing). The MCP73871 tops out at 1.8 A total. Adafruit recommends a high-quality 2 A USB adapter with thick wires. The Learn guide does not discuss heat. — [PowerBoost 1000C Learn guide](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost?view=all); [Adafruit product 2465](https://www.adafruit.com/product/2465)
- PLA Tg is about 61 C; PLA prints soften and warp in a hot car. The practical limit is softening and creep, not melting. — [JLC3DP PLA temperature resistance](https://jlc3dp.com/blog/pla-temperature-resistance)
- PETG Tg is about 75 to 85 C (most commonly about 80 C); high-flow variants can be about 71 C. HDT, not Tg, governs behaviour under load. ABS/ASA is better for car cabins. — [Wevolver PETG temperature](https://www.wevolver.com/article/petg-temperature-resistance-heat-limits-and-practical-insights-for-engineers); [Snapmaker PETG Tg](https://www.snapmaker.com/blog/petg-glass-transition-temperature/)

### Inferences
- Rough dissipation while charging and running:
  - Charger: (5.0 - 3.7 V) x 1.0 A = about 1.3 W in the MCP73871 at mid-charge.
  - Boost: about 10% loss on about 1.25 W out = about 0.15 W.
  - Total: about 1.5 W in a sealed box of about 118 x 52 x 46 mm.
  - This is not dangerous for the cell, but internal air can plausibly rise 10 to 20 C above ambient (unmeasured estimate).
  - The MCP73871 has on-chip thermal regulation (it reduces charge current when hot; per Microchip datasheet knowledge, not fetched here). That limits runaway but lengthens charge time.
- **Recommendation:**
  - Print the box in PETG (or ASA).
  - Leave a small vent gap or vent slots near the PowerBoost.
  - Measure the box interior temperature with a thermometer during one full charge-while-running cycle.
  - If the user wants cooler charging, the PowerBoost can be charged with the rig switched off (EN low still lets the charger run, so load sharing is not needed). This was not explicitly confirmed by Adafruit.
- The Adafruit default of 1 A is fine. Halving it is not necessary for the 35E.

### Gaps
- I found no Adafruit-published temperature-rise figure for the PowerBoost 1000C under charge plus load.
- I could not extract the MCP73871 thermal regulation set-point (TREG) or the safety timer values from the datasheet (PDF not text-readable here).
- I did not confirm from Adafruit that charging works with EN low. The schematic topology (EN is on the boost only, the charger is fed from USB) implies it does.

---

## 5. Lithium 18650 inside a 3D-printed enclosure: best-practice safety

### Takeaway
The design already follows most best practice: a protected name-brand cell, a branded holder, a PTC in the 5 V path, and a charger with a proper CC/CV IC. The gaps are no fuse directly at the cell, no vent path in a "sealed" box, PLA as a possible material, and charging practice.

### Cited Findings
- Recommended limits: don't charge above about 4.2 V or discharge below about 3 V per cell. Store away from heat. — [UW EH&S Li-ion safety](https://ehs-web01.s.uw.edu/node/1976)
- Storage at about 40% SoC (BU-702 as quoted); other institutions say 50 to 70%. Recharge stored cells periodically. — [forestriverforums quoting BU-702](https://www.forestriverforums.com/threads/lithium-battery-advice.212661/); [Rutgers guidance](https://construction.rutgers.edu/rehs/lithium-battery-guidance)
- Mini Sparkle Motion USB-C input is "5V 4A" with a "4 Amp resetting fuse to protect from over-current drive". The 3.3 V regulator gives 500 mA peak. — [Adafruit Sparkle Motion Mini pinouts](https://learn.adafruit.com/adafruit-sparkle-motion-mini/pinouts); [Adafruit product 6160](https://www.adafruit.com/product/6160)
- Adafruit says the PowerBoost needs a battery attached at all times. — [Adafruit product 2465](https://www.adafruit.com/product/2465)
- PowerBoost BAT wires: "keep the wires going to this pin nice and short - 3" or less is best!" — [PowerBoost 1000C pinouts](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)

### Inferences
- The 4 A PTC on the Sparkle protects the 5 V side downstream of the boost. It does **not** protect the cell-to-PowerBoost wiring. The protected 35E's PCB is the cell-side short-circuit protection. A 2 to 3 A fuse or PTC in series with the cell positive (e.g. an inline polyfuse at the holder) is cheap belt-and-braces, but optional with a protected cell.
- "Sealed" box: for a single 18650 there should be at least a weak point or vent slot, so that a venting cell does not pressurise the box. A press-fit magnetic lid partly gives this already.
- Holder: an MPD BH-18650-W style holder is fine. Check that the protected button-top cell (about 69 to 70 mm long, longer than a bare 65 mm cell) fits the holder's spring travel. Protected cells are often too long for some holders (not verified for MPD in this pass).
- Do not charge unattended or overnight inside the closed box until it has been tested. Use a quality 2 A USB adapter, as Adafruit advises.

### Gaps
- I did not fetch the MPD BH-18650-W datasheet, so the maximum cell length and current rating were not verified.
- I did not fetch the Battery University page directly. BU-702 content above is via a secondary quote.
- I found no Adafruit-specific guidance on putting Li-ion cells in 3D-printed enclosures.

---

## 6. NeoPixel/ESP32 wiring: 5.2 V supply, level-shifted data, 1000 uF, 100 ohm, voltage drop over about 700 mm of JST SH wire, double-end injection?

### Takeaway
It is fine as designed.
- 5.2 V supply: fine for NeoPixels.
- Data: level-shifted to 5 V on D32/D33 per Adafruit.
- 1000 uF at the first pod: matches the Uberguide.
- Voltage drop: at the 400 mA firmware cap over about 0.7 m of 28 AWG, the drop is roughly 0.1 to 0.4 V, including JST SH contact resistance. That is acceptable, so power injection at both ends is not needed.
- The real limit is the JST SH connector's **1 A rating**. Never raise MA_LIMIT anywhere near 1 A.

### Cited Findings
- Sparkle Motion Mini: two NeoPixel outputs (GPIO32 = D32, GPIO33 = D33) "level shifted to 5V"; a 5V pin "meant to power your 5V pixels". The Adafruit pages read do not name the level-shifter IC or any series resistor value, so the "100 ohm series resistors" claim is **not confirmed** by the pages fetched. — [Adafruit Sparkle Motion Mini pinouts](https://learn.adafruit.com/adafruit-sparkle-motion-mini/pinouts); [Adafruit product 6160](https://www.adafruit.com/product/6160)
- NeoPixel Uberguide: 500 to 1000 uF, 6.3 V or higher capacitor across + and -; 300 to 500 ohm in the data line at the pixel end (adding one where one exists is harmless); data runs of a meter or two are usually fine; common ground; connect ground first. — [Adafruit NeoPixel Uberguide best practices](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices)
- NeoPixel pod #5975: a single 5050 RGB NeoPixel, two 3-pin JST SH (1 mm) in/out connectors, runs on 3.3 or 5 V, US$1.50. No cables are included, and the page states no current. — [Adafruit product 5975](https://www.adafruit.com/product/5975)
- JST SH: rated 1 A, 50 V, 20 mohm max initial contact resistance, for 32 to 28 AWG wire, -25 to +85 C. — [Mouser JST SH](https://www.mouser.com/new/jst-connectors/jst-sh-connectors); [RS JST SH lead, 0.08 mm2 (28 AWG), 1 A](https://uk.rs-online.com/web/p/crimped-wire/1667292)

### Inferences
- Voltage drop, worst case at 400 mA:
  - Wire: 28 AWG is about 0.21 ohm/m (standard AWG table), so 0.7 m out and back = 1.4 m = about 0.30 ohm, giving about 0.12 V if all 400 mA travelled the full length.
  - Contacts: 12 pods with in/out connectors means about 13 cable segments, or about 26 mated contacts per conductor. At up to 20 mohm each, that is about 0.5 ohm per conductor, about 1 ohm round trip.
  - Because current tapers along the chain, the effective drop is about half of that worst case: roughly 0.2 to 0.4 V total.
  - Starting from 5.2 V (5.0 V under load), the last pod sees at least about 4.6 V, which is well inside NeoPixel operating range. With 32 AWG cables (about 0.53 ohm/m) the drop roughly doubles, which is still OK at 400 mA.
  - **Injection at both ends is not needed** at this current limit.
- Data level: with a 5 V-shifted data line and pixels at about 4.6 to 5.2 V, VIH (0.7 x VDD = about 3.6 V) is comfortably met.
- Series resistor: if the Sparkle has an on-board series resistor (claimed 100 ohm; unverified), the Uberguide's 300 to 500 ohm "at the pixel end" advice mainly matters for long cables from the controller to the first pixel. If the controller-to-first-pod lead is short, nothing more is needed. If it is more than about 30 cm, add 300 to 470 ohm at the first pod's DIN.
- 1000 uF / 10 V at the first pod is correct per the Uberguide (6.3 V minimum).

### Gaps
- I could not confirm the 100 ohm series resistor or the level-shifter part number on the Mini Sparkle Motion. The schematic was not fetched.
- I did not confirm the gauge of Adafruit's JST SH 3-pin cables (28 or 32 AWG).
- The NeoPixel idle current per pixel (commonly about 0.5 to 1 mA even when dark) was not sourced in this pass. For 12 pods that is about 6 to 12 mA, which is minor.

---

## 7. Will ESP32 WiFi + OLED + encoder + 12 dim pods really draw about 240 mA? Can WiFi be turned off?

### Takeaway
About 240 mA at 5 V is plausible for dim LEDs plus always-on WiFi. The ESP32 under CircuitPython with WiFi and a web server is about 50 mA idle and spikes to about 130 mA when transmitting. The 9 h figure follows from 240 mA. At the 400 mA LED cap plus WiFi it is roughly 4 h. Turning WiFi off between uploads is the single biggest saving (tens of mA). In CircuitPython, `wifi.radio.enabled = False` is the documented switch, but disabling it breaks Web Workflow until it is re-enabled or the board resets.

### Cited Findings
- A bare ESP32 running CircuitPython with WiFi on and a web server drew about 50 mA. A CircuitPython maintainer reproduced about 130 mA when transmitting 1000 packets. — [GitHub bdring/FluidNC issue 1262](https://github.com/bdring/FluidNC/issues/1262)
- Adafruit's rough guideline for ESP32 boards is 100 mA+ in normal WiFi operation and about 2 mA in light sleep with external hardware off. — [Adafruit ESP32-S3 TFT Feather, Low Power Usage](https://learn.adafruit.com/adafruit-esp32-s3-tft-feather/low-power-usage)
- The Sparkle Motion Mini's 3.3 V regulator gives 500 mA peak, enough for ESP32 + OLED + encoder. — [Adafruit Sparkle Motion Mini pinouts](https://learn.adafruit.com/adafruit-sparkle-motion-mini/pinouts)
- PowerBoost quiescent draw when enabled is 5 mA with the power LED on. — [Adafruit product 2465](https://www.adafruit.com/product/2465)

### Inferences
- Budget at 5 V:
  - ESP32 WiFi idle: 50 to 100 mA, with TX peaks of 130 to 250 mA.
  - OLED: about 10 to 20 mA (unsourced).
  - Encoder seesaw plus its onboard NeoPixel: about 5 to 10 mA (unsourced).
  - 12 NeoPixel idle: about 6 to 12 mA.
  - LEDs at "dim": up to the 400 mA cap.
  - Total: about 240 mA is consistent with LEDs averaging about 100 to 150 mA.
- Runtime math:
  - Battery-side current = 5.2 V x I5V / (0.9 x 3.6 V).
  - At 240 mA that is about 0.385 A, so 3.5 Ah / 0.385 = **about 9.1 h** (to empty; about 8 h if the user stops at LBO / 3.2 V).
  - At 400 mA LED cap + 120 mA ESP32 = 520 mA, about 0.83 A from the cell, so **about 4 h**.
  - The user's 9 h is right for the stated average, but the time can halve with bright patterns.
- WiFi off: CircuitPython exposes `wifi.radio.enabled` (a settable boolean). Setting it False when not uploading should save roughly 40 to 100 mA, which could add 20 to 50% runtime. Web Workflow needs WiFi, so a "WiFi on" toggle on the encoder (e.g. long-press) is a sensible UX. This is my inference; I did not find a CircuitPython doc page measuring it.

### Gaps
- I found no measured CircuitPython 10.x current figures for the classic ESP32 (non-S2/S3) with WiFi on vs `wifi.radio.enabled = False`. I recommend measuring with a USB-C power meter between the #5978 plug and the Sparkle.
- I did not fetch the Espressif ESP32 datasheet power table (RX about 95 to 100 mA, TX up to about 240 mA typical are commonly quoted, but unverified here).
- I did not fetch the OLED #938 and encoder #5880 current figures from their product pages.
