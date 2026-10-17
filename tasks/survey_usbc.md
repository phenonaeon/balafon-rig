# Survey: USB-C charge port that survives heavy wear (2026-10-16)

Scope: a charge-only USB-C port in the printed PETG box (118 x 55 x 46 mm, 2.2 mm walls, shop-printed from STL).
- VBUS feeds the Adafruit PowerBoost 1000C "USB" pad (5 V only, 1 A charge). No data. No PD: the sink just presents 5.1 kΩ Rd on CC1 **and** CC2, so every Type-C source, C-to-C PD chargers included, gives plain 5 V.
- Goal: thousands of plug cycles plus "oops" events (sideways yank, box dragged by the cable, dropped with the cable in).
- Same method as `survey_jack.md`: the wall must take the load, not the solder; cycle ratings from datasheets; retention in PETG; then strain/oops handling.
- Sources were read live on 2026-10-16 and are listed at the bottom. **[unverified]** marks values not on a drawing or datasheet that must be measured on arrival.

---

## 1. How USB-C receptacles fail, and what the spec promises

**Cycle life.**
- The Type-C durability test is EIA-364-09 at 500 ± 50 cycles/h. Vendor specs run it to **10,000 cycles** (the common USB-IF-class figure), and some to 20,000. Pass criteria: no damage, contact resistance ≤ 50 mΩ, unmating force still 6-20 N [GCT USB4125 and USB4750 specs; Molex and GCT-style datasheets on chipdip].
- GCT rates its USB4125/USB4750/USB4745 at **20,000 cycles**, with the test plug *replaced after 10K cycles*. So the **plug wears too**: the cable is the other consumable.
- At 4 charges/day, 10,000 cycles is about 6.8 years. Contact wear is not the weak point if the mount survives.

**Mate/unmate forces (the breakaway).**
- Insertion is 5-20 N. Withdrawal is **8-20 N new and 6-20 N after 20,000 cycles** [GCT USB4125, USB4750 spec tables].
- So a straight pull along the cable releases the plug at 2 kgf or less. This is the built-in breakaway, and it only works for **axial** pulls.

**Sideways loads: the plug is stronger than a PCB receptacle.**
- The USB-IF wrenching ECN says a plug must take a **0-0.75 N·m** moment with no damage to plug or receptacle (about 50 N at 15 mm from the receptacle edge). At 50-75 N the plug may break, but the receptacle must not. The current compliance document makes the plug fail or let go only at **2.0 N·m up/down and 3.5 N·m left/right** [USB-IF wrenching ECN; Type-C Compliance Document rev 2.1b].
- Receptacles are tested much lighter. The 4-axis continuity test uses **8 N at 15 mm (0.12 N·m)** for a vertical receptacle and **20 N (0.30 N·m)** for a right-angle one, on a PCB clamped within 5 mm of the tails [Molex receptacle spec as quoted; GCT USB2.0 receptacle spec].
- Consequence: **a sideways yank does not snap the plug.** It levers the receptacle. Whatever holds the receptacle has to take about 0.3-0.75 N·m, and up to 2-3.5 N·m in a real accident.

**What fails first.**
- In a board-only mount, the lever load goes through the shell tabs and SMD signal pads.
  - Practitioners: tabs and pads tear off the board, sometimes with the traces. Repair means reflowing and gluing the pads back [Whadda forum; KeebTalk].
  - Connector patents note that shell legs that fit tightly with little solder are the weak point, and that a connector is "useless" once its holding legs are damaged [US20100178803A1; US9577360B2].
  - KiCad forum advice: avoid SMT-only jacks wherever the outside of the box can put shear or torque on the plug. Use through-hole parts, or let the **case hole support the socket** with the PCB loose behind it [KiCad forum].
- The tongue (mid-plate) can also crack. Modern parts use a stainless mid-plate (GCT USB4750: stainless shell and mid-plate), so with a supported shell the tongue is rarely the first failure.
- Lever arithmetic, same as the jack survey:
  - A 20 N sideways tug on a plug body about 15-25 mm long gives **0.3-0.5 N·m**.
  - Board-only: a typical receptacle shell has 4 legs about 8.5 mm apart, so the legs see roughly 35-60 N pull/push pairs. That is SMD-pad-peeling territory.
  - Shell gripped by the wall over about 6 mm: the contact force is about 0.5 N·m / 6 mm = 85 N spread over about 9 x 1 mm of PETG, about 9 MPa. Printed PETG yields at about 47-50 MPa (Prusament TDS, cited in the jack survey), so that is about 5x margin.

**Best practice (manufacturers).**
- **The panel takes the plug loads.**
  - Rugged parts put the load path into a die-cast shell screwed through the panel. Amphenol MUSBR: die-cast zinc shell, 2 threaded M2.5 holes, gasket sealed against the inside of the panel [Amphenol P-MUSBR-M1C1 drawing].
  - Others use a "recommended panel spec": a close opening around the receptacle shell plus a compressed gasket. GCT USB4750: panel opening 9.14 x 3.36 mm, gasket step 11.00 x 5.50 mm, 30-40 % gasket compression [GCT USB4750 drawing].
- **USB-IF allows receptacle shells shorter than 6.20 mm** specifically "in combination with other device hardware" such as the enclosure wall [USB-IF receptacle shell length ECN]. Housings are expected to support the receptacle.

---

## 2. Options compared (DigiKey, live 2026-10-16)

### a. Panel-mount, metal flange/nut/screws

| Part | DigiKey PN / price / stock | Cycles | Mount & size | Termination | CC 5.1k | Verdict |
|---|---|---|---|---|---|---|
| **Amphenol MUSBRM1C1M0** (rugged, IP67, 5 A) | MUSBRM1C1M0-ND, **$23.33**, 4,694 | not on its page. Sibling MUSBRM1CBQ0 says 10,000 | Die-cast zinc; flange 23.5 x 8.8 mm; **2 x M2.5 threaded holes 5 mm deep, 18.50 c-c**, screws go from outside through the panel. Panel cutout **10.55 x 5.55 mm, R1.25 corners**, plus 2 x Ø2.80 holes. Gasket seals to the inside face. | Right-angle PCB tails, **30 holes Ø0.53 mm** (fine pitch) | No, add on a PCB | Mechanically the best. **Needs a custom PCB**, overkill for 5 V/1 A. Upgrade path only. |
| Cliff CP30711MB / MB3 (DualSlim USB-C F-M feedthrough, metal frame) | 4654-CP30711MB-ND, $25.50, **45** | 10,000 | Die-cast frame 19 x 35.5 mm; screws 29.00 c-c (M3, #4-40, Ø3.2 or countersunk); cutout 17.15 x 22.86; **38.8 mm deep** | Rear USB-C plug, mates any C receptacle | Passes through; needs an inside Rd board | Too big for a 46 mm wall and a crowded box. |
| Neutrik NAUSBC-5G-FL10 (D-size, 10 cm fly lead) | not checked at DigiKey | 10,000 | D-size flange, 2 screws, front or rear mount | Fly lead ending in a C plug | Passes through | Same problem: D-size flange plus inside plug and cable. |
| Adafruit #4261 C-C bulkhead, rear nut | 1528-4261-ND, $7.50, 4,789 | not stated | Round threaded bulkhead | Rear receptacle, so it needs a C-C cable inside | Passes through | Two more cycling interfaces inside the box; no gain. |
| Adafruit #6153 "USB-C screw panel mount to 6-pin JST PH" | at Adafruit $2.95 in stock; DigiKey listing **not confirmed** | **not stated** | Hole 11-13.5 mm, panel ≤ 7 mm, OD about 14 mm, **plastic nut**; thread not stated | 6-wire JST PH pigtail (VBUS, GND, D±, CC1 green, CC2 yellow) | **Conflicting.** Adafruit page: "internally connected to 5.1K to ground". Retailer copies: "exposed but not connected". **Measure CC to GND before adding resistors.** | Good load path (wall takes everything, no solder) but a plastic thread and nut. The jack survey rejected exactly this. Fallback only. |
| Adafruit #6071 (4-pin JST PH) | Adafruit $2.50 | not stated | as #6153 | 4 wires, **CC not connected** | **No.** C-to-C chargers will not turn on VBUS | **Reject.** |
| Amphenol LTW USC-00PMFY-SC7001 (IP67, front nut) | not stocked, about $51.71 @ 60 MOQ | not listed | Bulkhead front nut | PCB | No | Reject (cost, MOQ, PCB). |
| Bulgin PX0472 / PXP4043/C (Buccaneer, sealed, rear nut, 150 mm lead to 24-pin header) | not found at DigiKey; RS shows backorder to Aug 2026 | not found | Front of panel, nut at rear | Lead to header | Passes through | Not orderable from the allowed vendors. |
| Amphenol Socapex USB3CFTV72ZN / Bernier CMA 7N-USBC PCB | $453.38, 0 stock / $228.93, 0 stock | 500 / 10,000 | Jam nut / front nut | Solder / PCB | No | Reject. |

No orderable part combines USB-C, a metal nut, and solder cups or wire leads at a sane price. Metal-bodied USB-C panel parts all need either a PCB (MUSBR, LTW, Bernier) or an internal plug (feedthroughs).

### b. Through-hole-anchored receptacle on a small breakout, captured by the box

| Part | DigiKey PN / price / stock | Connector | Board & holes | CC 5.1k |
|---|---|---|---|---|
| **Adafruit #5993 USB-C Vertical Breakout** | **1528-5993-ND, $2.95, 591** | Vertical receptacle: 16 SMD signal pads, **4 through-hole shell legs** (0.6 mm drill), 2 x Ø0.9 locating pegs [Eagle file]. Cycle rating not published **[unverified]** | **30.5 x 15.2 mm, 11.1 mm tall**; **4 x Ø2.5 mm plated holes on a 25.40 x 10.16 mm rectangle**, connector centred. Adafruit: "four mounting holes in case you want to attach this to an enclosure". | **Yes, R1 on CC1 and R2 on CC2, separate** (checked in the board netlist). Header pin 1 = GND, pin 2 = VBUS. |
| Adafruit #4090 USB-C Breakout (horizontal), the current candidate | 1528-2873-ND, $2.95, 4,145 | CUSB31-CFM2AX-01-X: SMD signals, 4 x 0.6 mm through-hole shell legs, 2 x 0.65 mm pegs [Eagle file]; cycles not published | 20.4 x 14.2 x 5.0 mm; **2 x Ø2.5 mm holes, 15.24 mm apart**, near the connector end | Yes, both CC to GND via 5.1k (the README says "on the CC1 pins") |
| GCT USB4750-GF-C (-KIT adds USBTJ-04 gasket) | 2073-USB4750-GF-CCT-ND, $1.61 (kit $1.81), **99** | **Vertical, all 6 contacts + shell through-hole, power only, 20,000 cycles, IP67** with gasket, 3 A, stainless shell and mid-plate | needs your own small PCB | No; CC1 = A5 and CC2 = B5 are separate pins, add 2 x 5.1k |

### c. Power-only receptacles (6-pin)
- **GCT USB4125-GF-A**: 6-pin power only, 20,000 cycles, 3 A/48 V, $0.61. SMD contacts with **through-hole shell stakes** only. Needs a PCB.
- **Molex 2171750001**: 6-pin power only, SMD with through-hole board guide, 3 A, 16-week lead time.
- **Same Sky UJC power-only family**: up to 10,000 cycles, 3-5 A, all SMT or mid-mount ($0.76-1.18). Needs a PCB.
- **GCT USB4750** (above) is the only truly all-through-hole power-only part found. It would be the choice for a custom 30 x 15 mm board later.
- Power-only parts are attractive: 6 big pins, separate CC1/CC2, 20k cycles. But every one of them needs a PCB, and none adds strength if the box already carries the shell.

---

## 3. Pick: Adafruit #5993 vertical breakout, wall-carried

**Why.** It is the only off-the-shelf part where the **box takes every load path**:
- **Sideways yank or drop.** The receptacle nose sits in a close-fitting printed slot and sleeve. The moment goes into PETG, not into solder (about 9 MPa vs about 48 MPa yield; see §1).
- **Push-in.** The board lies **flat against 4 wall bosses**, so insertion force goes straight into the wall.
- **Pull-out.** The plug lets go at 6-20 N, well below what 4 screws hold.
- **CC.** Both CC pull-downs are already fitted and separate.
- **Cost and repair.** $2.95, swapped with 4 screws and 2 wires.
- **Footprint.** 30.5 x 15.2 mm against the wall. Depth into the box is only about 9-12 mm.
- Its weakness is an unpublished cycle rating. Accept it because spares are cheap (**order 2**), and Type-C class parts are tested to 10k.
- **Upgrade path:** keep the 25.40 x 10.16 boss pattern. A later custom 30 x 15 mm board carrying the **GCT USB4750-GF-C-KIT** (20,000 cycles, IP67, all through-hole) plus two 0805 5.1k resistors drops into the same mount.

**Why not #4090 (horizontal).**
- Its board is perpendicular to the wall, with only 2 holes on one end.
- Push-in force then becomes a moment on the board and bosses, and the board must sit on a printed shelf.
- It is workable with the same wall sleeve, but the 5993 gets a shorter, more direct load path for the same price.

### Retention in printed PETG (5993)

1. **Wall slot (receptacle nose).**
   - The Type-C receptacle shell is about **8.94 x 3.26 mm** (stadium shape). GCT's panel spec for its vertical part is 9.14 x 3.36 (shell +0.20/+0.10).
   - **Model a 9.25 x 3.45 mm stadium** (end radius 1.72), long axis horizontal. Then file or ream it to a light slip fit on the real part **[measure shell on arrival]**.
   - Printed holes in vertical walls come out undersize at the top by about one layer (see the jack survey). A 9.25 mm flat bridge is easy for PETG, so use no teardrop: a flat-top slot is fine.
2. **Inner sleeve.**
   - Grow a rectangular sleeve inward around the slot: same 9.25 x 3.45 inside, **1.6 mm walls** (4 perimeters), so the shell is gripped over **≥ 6 mm total** (2.2 wall + about 4 mm sleeve).
   - Stop the sleeve about 1 mm short of the connector's plastic base and the board's 0603 resistors. **[Measure the shell length and the base outline on arrival.]**
   - Print the wall and sleeve region solid.
3. **Mouth position.**
   - Set the boss height so the receptacle mouth sits **0 to 0.3 mm below** the recess floor (see §4).
   - Boss height from the inner wall face = connector height above the board, minus local wall thickness, plus that 0-0.3 mm.
   - Adafruit gives 11.1 mm overall with a 1.6 mm board, so the connector is about **9.5 mm above the board [unverified, measure]**. With a 2.2 mm floor, the bosses are about **7.3-7.6 mm** tall.
4. **Bosses and fasteners.**
   - Four bosses, Ø5.5 mm, on **25.40 x 10.16 mm** centres, fused to the wall.
   - **Preferred:** M2.5 brass heat-set inserts. Hole about 3.6-3.7 mm (test-print; CNC Kitchen says printed holes run small), blind 1 mm deeper than the insert, no chamfer. Then M2.5 x 5-6 mm pan-head screws through the board's plated holes.
   - **Alternative, matching the box's no-insert rule:** Ø2.3 mm heat-staked pegs like the other boards. That is fine mechanically (pull-out ≤ 20 N), but the board is then not swappable without cutting the stakes.
   - Use the board's own plated holes: they are on the GND net, so they do not short anything.
5. **Anti-rotation.**
   - It is automatic: 4 screws plus the stadium slot. No flats or keys needed.
6. **No glue on the receptacle.**
   - Epoxy wicking into the receptacle ruins it. If you want belt-and-braces, put a small bead of epoxy only where the board edge meets a boss, never at the connector.
7. **Wiring.**
   - 2 short flexible wires (22-24 AWG silicone) from header pin 2 (VBUS) and pin 1 (GND) to the PowerBoost USB pad and GND.
   - Tie them down with a printed hook so the solder joints carry no wire weight.
   - Leave D±, SBU and the CC header pins unconnected; the CC resistors are on the board.

### CC handling
- **5993 (and 4090):** nothing to add. R1 5.1k CC1→GND and R2 5.1k CC2→GND are already fitted, separately. A source sees Rd on whichever CC the cable uses, so flipped, C-to-C and PD chargers all supply 5 V.
- **Never tie CC1 and CC2 to one resistor.** That is the Raspberry Pi 4 bug: it fails with e-marked C-to-C cables [Benson Leung; esp32.com thread].
- **If a bare part is used (USB4750/USB4125/MUSBR):** one 5.1 kΩ ±1 % (0805 or 1/4 W) from A5 (CC1) to GND, and a second from B5 (CC2) to GND.
- **If #6153 is used:** measure green-to-black and yellow-to-black first. Add a 5.1k on each **only if open**. Adding them in parallel with internal ones gives about 2.55 kΩ, which is outside the Rd window.

---

## 4. "Oops" handling

**Recess or bezel.**
- Type-C plug envelopes run about **12.34 x 6.50 mm** at the overmold-to-shell transition (Glenair's "recommended Type C plug design").
- Real overmolds vary, and the DigiKey forum shows designers fighting sub-mm clearance in deep recesses. A deep tight pocket therefore rejects fat cables and stops plugs seating fully.
- **Do:** a shallow **1.0 mm deep, 13.5 x 7.5 mm** pocket with a 0.5 mm chamfer, receptacle mouth at the pocket floor.
- That gives lead-in, hides the shell edge from side hits, and shortens the protruding lever by 1 mm. Plugs still seat fully because the overmold front clears the pocket.
- **Do not** sink the port deeper than the overmold clearance: an unseated plug arcs and wears.

**Make the likely yank axial.**
- An axial pull releases at 6-20 N with nothing broken. That is the designed breakaway.
- A sideways pull cannot break the plug (it is rated past 0.75 N·m), so it levers the port. The sleeve exists to survive that.
- Put the port on an **end face** where the cable naturally leaves straight out, not on a long side where the cable drapes sideways.
- **Use a straight cable, not a right-angle plug.**
  - A right-angle plug was right for the earbud, which is tugged along the box.
  - Here a right-angle plug converts a pull along the cable into a lever on the port and defeats the breakaway.
- **Box dragged by the cable:** PETG box plus 18650 is a few hundred grams, so sliding friction is a few newtons. That is below the 6 N minimum withdrawal force, so the box simply follows. This is harmless because the force is axial.
- **Dropped with the cable in:** the plug body takes the impact as a lever on the port. The sleeve (≥ 6 mm grip) plus the 1 mm pocket is the defence. Do not add a cable clip that pins the cable to the box: it turns a release into a tear.

**Magnetic USB-C adapter (user-side option).**
- **Pros:**
  - The tip lives in the port permanently, so receptacle cycles become about 0.
  - A breakaway in every direction, at a few newtons.
  - Typical adapters claim 3 A and higher; 1 A is trivial.
- **Cons and risks:**
  - Exposed pogo pins attract metal debris and can short. Vendors themselves warn against metal-dust environments.
  - Possible arcing or pin mis-contact during the snap-off, which a blog claims can spike the device.
  - **Not USB-IF compliant.**
  - Some phones flag the tip as debris and disable the port (Fairphone report).
  - The tip is a lever in the port too, but a short one.
  - CC pass-through varies by brand. With our fixed 5.1k Rd a 5 V-only adapter is fine, but a cheap one that drops CC makes C-to-C chargers give **0 V**.
  - [PCWorld; Newegg listing; kocpc; Fairphone forum]
- **Verdict:** optional, user's choice. If used, pick one whose tip sits flush in the 1 mm pocket, and keep it away from metal filings and sweat.

**Dust.**
- A generic silicone USB-C dust plug (or the Amphenol MUSBR-style tethered cap if upgrading) is enough.
- IP rating is not needed for a charge port that stays dry. If sweat is a concern, the GCT USB4750-KIT upgrade gives IP67 with its gasket.

---

## 5. Electrical sanity: VBUS → PowerBoost 1000C USB pad

- **Charger input limit.**
  - The PowerBoost charger is the MCP73871. Its operating input is about 4.35-6 V with an absolute maximum around 7 V **[from memory, unverified: the Microchip datasheet DS20002090 was blocked to the fetcher. Check it.]**
  - A correctly working Type-C source only ever supplies **5 V** to a sink that presents Rd and does no PD. The 5.1k-only design is what guarantees "never more than 5 V".
- **Hot-plug spike.**
  - Long cables (R + L) into ceramic input capacitance ring on plug-in. Input capacitance damps the spike but does not remove it [TI SLUAAL8].
  - Type-C sources keep VBUS off until they see Rd, so a C-to-C attach is soft. **Legacy A-to-C cables have VBUS live** and can ring.
  - TI's PD designs use an RC snubber and note the Type-C limit of 1-10 µF on VBUS [TI TPS65988/TPS25814 datasheets].
- **Recommended (cheap, simple):**
  - **One TVS across VBUS-GND at the breakout: Littelfuse SA5.0A** (DO-15 through-hole, 5.0 V standoff, 6.4 V min breakdown, 9.2 V clamp, 500 W). DigiKey **SA5.0ALFCT-ND, $0.64, 40,714 in stock**.
  - It catches ESD and ringing spikes. It does **not** protect against a sustained over-voltage source, but none exists in a Rd-only 5 V design.
  - Cathode (band) to VBUS.
- **No polyfuse.**
  - Type-C sources current-limit themselves, and Rd advertises default/1.5 A.
  - A PTC adds 0.1-0.3 V drop. Adafruit already warns that 1 A charging is sensitive to supply droop and wire drop. Use short, thick wires instead.
- **No reverse-current diode.**
  - It would cost about 0.3-0.5 V of charge headroom.
  - The PowerBoost USB pad is the same node as its micro-USB jack. **Never plug both at once**: two supplies would back-feed each other. Write that on the box or in the manual, or cover the micro-USB.
- **ESD.** The receptacle shell is on GND through the 5993's shell legs. Nothing more is needed.

---

## Recommendation

- **Part:** Adafruit #5993 USB-C Vertical Breakout. DigiKey **1528-5993-ND, $2.95, 591 in stock** (buy 2). Board **30.5 x 15.2 x 11.1 mm**, 4 x Ø2.5 mm holes on **25.40 x 10.16 mm**, connector centred, about 9.5 mm tall **[measure]**. Through-hole shell legs; cycle rating unpublished.
- **Wall cutout:** a 9.25 x 3.45 mm stadium (long axis horizontal), filed to a slip fit on the shell. Behind it, an inner sleeve with 1.6 mm walls, so the shell is gripped for about 6 mm. On the outside, a 13.5 x 7.5 x 1.0 mm chamfered pocket with the receptacle mouth at its floor.
- **CC:** already done on the board (separate 5.1k on CC1 and CC2), so any C-to-C or PD charger supplies 5 V only. Add nothing, and never tie the two CC pins to one resistor.
- **Retention:** the board sits flat on 4 Ø5.5 mm bosses (about 7.5 mm tall **[set from the measured height]**) using M2.5 heat-set inserts and M2.5 x 5-6 mm screws, or Ø2.3 mm heat-staked pegs. The wall slot and sleeve take the sideways loads, the bosses take push-in, and the solder joints carry nothing. No glue near the receptacle.
- **Electrical:** 2 short silicone wires (pin 2 to the PowerBoost USB pad, pin 1 to GND), plus an SA5.0A TVS (SA5.0ALFCT-ND, $0.64) across them. No fuse, no diode.
- **Oops strategy:**
  - The port goes on an end face and takes a straight cable, so yanks are axial and the plug releases at 6-20 N.
  - The sleeve survives sideways levering, which the plug itself is rated to transmit.
  - The shallow pocket shields the port when the box is dropped with the cable in.
  - A magnetic tip is optional, on the user's side, with debris and compliance caveats.
- **Upgrade path:** a custom 30 x 15 mm board with the same hole pattern, carrying a GCT USB4750-GF-C-KIT (20,000 cycles, IP67, all through-hole, $1.81) plus 2 x 5.1k.

---

## Sources
- GCT USB4125 spec (20,000 cycles, plug replaced at 10K, mating 5-20 N, unmating 8-20 N / 6-20 N, 4-axis continuity): https://gct.co/files/specs/usb4125-spec.pdf ; DigiKey: https://www.digikey.com/en/products/detail/gct/USB4125-GF-A/13547384
- GCT USB4750 spec and drawing (vertical through-hole, power only 6-pin, IP67, 20,000 cycles, panel opening 9.14 x 3.36, gasket step 11.00 x 5.50, 30-40 % compression, pinout A5 CC1 / B5 CC2): https://gct.co/files/specs/usb4750-spec.pdf , https://gct.co/files/drawings/usb4750.pdf ; DigiKey: https://www.digikey.com/en/products/detail/gct/USB4750-GF-C/26225363
- GCT USB4745-03-A (IP68, 20,000 cycles): https://www.digikey.com/en/products/detail/gct/USB4745-03-A/25600319
- USB-IF wrenching ECN (0-0.75 N·m, 50 N at 15 mm; 50-75 N plug may fail, receptacle must not): https://xdevs.com/doc/Standards/USB%203.1/usb_31_030215/USB%20Type-C/USB%20Type-C%20ECNs/USB%20Type-C%20ECN%20wrenching%20test.pdf
- USB Type-C Compliance Document rev 2.1b (plug wrenching 2.0 / 3.5 N·m): https://www.usb.org/sites/default/files/USB%20Type-C_Compliance%20Document_Rev_2_1b_June_2021.pdf
- USB-IF receptacle shell length ECN (shorter shells with "other device hardware"): https://docs.ampnuts.ru/eevblog.docs/Standards/USB%203.1/usb_31_030215/USB%20Type-C/USB%20Type-C%20ECNs/USB%20Type-C%20ECN%20for%20receptacle%20shell%20length.pdf
- Receptacle 4-axis loads (vertical 8 N / 0.12 N·m, right angle 20 N / 0.30 N·m): https://www.content.molex.com/dxdam/c9/c924179b-a897-4f79-a5ae-cfdc94fc73cb/987651-4081.pdf ; GCT USB2.0 receptacle 4-axis test (8 N, clamp within 5 mm): https://www.tme.eu/Document/2f432acbbf20dd6b6bfb7a92372ffff6/usb4731-spec.pdf
- EIA-364-09 10,000-cycle durability criteria (vendor specs): https://static.chipdip.ru/lib/456/DOC036456668.pdf , https://static.chipdip.ru/lib/402/DOC033402990.pdf
- Board-mount failures and case support: https://forum.kicad.info/t/questions-regarding-working-with-usb-ports-connectors/50768 , https://forum.whadda.com/t/usb-socket-ripped-off/12173 , https://www.keebtalk.com/t/can-i-fix-this-by-myself/3416 , https://patents.google.com/patent/US20100178803A1/en , https://patents.google.com/patent/US9577360
- Amphenol MUSBRM1C1M0 (DigiKey; drawing P-MUSBR-M1C1-XX: die-cast zinc, M2.5 holes, cutout 10.55 x 5.55, gasket to the inner panel face): https://www.digikey.com/en/products/detail/amphenol-icc-commercial-products/MUSBRM1C1M0/7805255 , https://media.onlinecomponents.com/productfiles/mf-acp/acp-musbrm1c1m02.pdf ; sibling 10,000 cycles: https://www.digikey.com/en/products/detail/amphenol-icc-commercial-products/MUSBRM1CBQ0/25817149
- Cliff CP30711Mx DualSlim (10,000 cycles, dimensions): https://www.digikey.com/en/products/detail/cliff-electronic-components-ltd/CP30711MB/13921982 , https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/3958/CP30711Mx.pdf
- Neutrik NAUSBC-5G (10,000 cycles, D-size, fly lead): https://www.neutrik.com/zh/product/nausbc-5g
- Amphenol LTW USC-00PMFY-SC7001: https://www.digikey.com/en/products/detail/amphenol-ltw/USC-00PMFY-SC7001/21310276
- Socapex USB3CFTV72ZN: https://www.digikey.com/en/products/detail/amphenol-socapex/USB3CFTV72ZN/18635393 ; Bernier CMA 7N-USBC PCB: https://www.digikey.com/en/products/detail/bernier-connect/CMA-7N-USBC-PCB/18683917
- Bulgin PX0472 / PXP4043/C: https://www.tme.eu/Document/4f740ff2f31f5c81d82d65c9826204bc/PX0472CC.pdf , https://www.bulgin.com/au/products/pxp4043-c-series-rear-panel-mount-c-type-micro-usb.html , https://ie.rs-online.com/web/p/usb-cables/1840706
- Adafruit #4261: https://www.digikey.com/en/products/detail/adafruit-industries-llc/4261/10287031
- Adafruit #6153 (5.1k claim, hole 11-13.5 mm, plastic nut) vs a retailer copy ("not connected"): https://www.adafruit.com/product/6153 , https://littlebirdelectronics.com.au/products/usb-type-c-screw-panel-mount-to-6-pin-jst-ph-cable-ada6153 ; #6071 (CC not connected): https://www.adafruit.com/product/6071
- Adafruit #5993 (DigiKey 1528-5993-ND; 30.5 x 15.2 x 11.1 mm; 4 mounting holes): https://www.digikey.com/en/products/detail/adafruit-industries-llc/5993/24713461 , https://www.adafruit.com/product/5993 ; PCB files (holes, CC1/CC2 nets, footprint): https://github.com/adafruit/Adafruit-USB-Type-C-Vertical-Breakout-PCB
- Adafruit #4090 (DigiKey 1528-2873-ND): https://www.digikey.com/en/products/detail/adafruit-industries-llc/4090/9951930 ; PCB files: https://github.com/adafruit/Adafruit-USB-C-Downstream-Breakout
- Same Sky power-only UJC (≤ 10,000 cycles, SMT): https://www.digikey.com/en/product-highlight/c/cui-devices/power-only-usb-type-c-receptacle ; Molex 2171750001: https://www.digikey.com/en/products/detail/molex/2171750001/13913766
- Separate Rd per CC (Raspberry Pi 4 error): https://people.kernel.org/bleung/how-to-design-a-proper-usb-c-power-sink-hint-not-the-way-raspberry-pi-4 ; C-to-C failures: https://esp32.com/viewtopic.php?p=129526
- Plug envelope (12.34 x 6.50 recommended design): https://draft.glenair.com/superseal/series-801-804-805/usb-3-2/pdf/804-388.pdf ; recess clearance anecdote: https://forum.digikey.com/t/overmold-size-of-the-usb-c-male-end/70874
- Magnetic adapters: https://www.pcworld.com/article/2307079/dont-buy-these-dangerous-usb-c-accessories.html , https://www.newegg.com/p/0Y3-01SX-000J2 , https://en.kocpc.com.tw/?p=2572 , https://forum.fairphone.com/t/fp6-permanent-magnetic-usb-c-tip-port-permanently-disabled/131475
- Hot-plug ringing and snubber, VBUS 1-10 µF: https://ti.com/lit/pdf/sluaal8 , https://ti.com/document-viewer/lit/html/SLVSDB5B/GUID-72ECA782-C0EE-4A8D-B521-53AAAB8F2987 , https://ti.com/document-viewer/lit/html/SLVSEZ5A/GUID-13E3A17F-E095-415E-8874-51AEABF856F9 ; TVS sizing: https://ti.com/lit/SLLY019
- Littelfuse SA5.0A (DigiKey): https://www.digikey.com/en/products/detail/littelfuse-inc/SA5-0A/407681
- PowerBoost 1000C (MCP73871, 1 A charge, supply droop warning): https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost?view=all
- Heat-set inserts in prints: https://cnckitchen.com/blog/tips-and-tricks-for-heat-set-inserts , https://www.albanycountyfasteners.com/media/64/3d/5a/1764619189/heat-set-insert-specs.pdf , https://www.digikey.com/es/maker/tutorials/2025/intro-to-freecad-part-4-how-to-use-heat-set-inserts
