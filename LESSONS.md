# Lessons learned (balafon rig sessions)

## Patterns & Rules

### Always search for current state of the art (2026-09-22)
- **Mistake:** Wrote the balafon rig plan's prior-art section from memory and left "verify" TODOs instead of searching.
- **Rule:** For any plan, research or prior-art question, run live web searches for the current state of the art *before* writing. Never rely on training memory alone. Cite sources with links and dates.

### Clean up photos before reading them (2026-09-23)
- **Mistake:** Read a phone photo of a notation grid directly. Moiré from photographing a screen made me misplace a note by one box, and I blamed the photo instead of looking harder.
- **Rule:** For photos of screens or sheets, first process the image (crop the region, Gaussian blur ~1px to remove moiré, autocontrast, upscale 3×, with PIL), then read it. Check alignment against the grid's structure (the shaded beat boxes, 16 boxes per row). Don't send the user back to re-check what better processing can resolve.

### The instrument is sacred: no screws, nothing permanent (2026-09-22)
- **Mistake:** Suggested screwing LED pods to the balafon frame.
- **Rule:** Never suggest screwing, drilling or permanently attaching anything to the user's instrument. Only removable glue, ties, or no contact at all. Removability comes before holding strength.

### Check the live product page, not search snippets (2026-09-22)
- **Mistake:** Recommended Adafruit #1612 (NeoPixel Mini Button PCB) based on a search snippet. The live category page showed it **out of stock**.
- **Rule:** Before recommending any part, fetch the vendor's live product or category page and record stock, price, size and part number with the date. Search results are leads, not facts.

### Look up specs, don't hedge (2026-10-06)
- **Mistake:** Said "depending on which chip your board has" about the USB-serial chip. That's a published spec: Adafruit's Sparkle Motion Mini pinout page names the CH343.
- **Rule:** When a fact is a published spec of hardware we've chosen, look it up on the vendor's page and state it. Hedge only when the source really is ambiguous, and say which sources disagree.

### Fit checks must include the enclosure itself (2026-10-13)
- **Mistake:** The box fit check compared parts with each other but not with the shell's own features. A screw boss went straight through the 18650, and the check said "no clashes". It also swallowed boolean errors as "no overlap".
- **Rule:** Check every part against every other part **and** against the shell (walls, bosses, tabs, posts), using containment of sampled surface points against watertight solids. Never `except: pass` in a check: a check that can't run must fail loudly. After adding a check, prove it with a negative test: reintroduce the known bug and confirm it's caught.

### Product photos can be the back of the board (2026-10-14)
- **Mistake:** Placed the PowerBoost's micro-USB from a photo of the board's *back* (mirrored), and guessed the Sparkle's USB-C end. Both boards were 180° off, so the charge port faced the battery.
- **Rule:** Get connector positions from the vendor CAD (find the tall component blocks at the board edges), never from photos. Cross-check with the vendor's pinout text ("on the right edge…").

### Every half must be one piece (2026-10-14)
- **Mistake:** The lid's alignment lip sat 0.2 mm inside the wall and touched nothing: a floating ring that the fit check (collisions only) couldn't see.
- **Rule:** Printed parts get a one-body assertion and an overhang scan in their print orientation, alongside the fit check. Negative-test new checks.

### Check signal levels between boards (2026-10-14)
- **Mistake:** Proposed wiring the PowerBoost's LBO pin straight to the ESP32. LBO idles at battery voltage (up to 4.2 V).
- **Rule:** For every board-to-board wire, look up both ends' voltage levels in the vendor docs before proposing it.

### Mise en place before cooking (2026-10-15)
- **Mistake:** Applied the design-review fixes by editing, running, finding a clash, patching, and repeating (encoder pegs below the split, terminal block on a pin, hook on an overhanging part, buzzer that needed a part I hadn't sourced). The user had to stop me.
- **Rule:** For any multi-part change, first gather every fact the change depends on (dimensions, keep-outs, pin assignments, part numbers, library APIs). Then write the spec with acceptance checks, get the user's decisions, and only then implement in one pass. A clash found while building means the gathering step missed something; go back and fix the spec, don't patch in place.

### Budget by hand before brute force (2026-10-16)
- **Mistake:** Sent a geometry survey to sample every wall spot with exact boolean checks (about an hour per run). A 2-minute dimension budget (part depth vs gaps to the neighbours) showed no spot could fit at all.
- **Rule:** Before any exhaustive geometric search, do the 1-D budget along each axis from the known extents. Use exact checks only to confirm the few candidates that pass the budget.

### Checks must come from the outside world, not from the design (2026-10-17)
- **Mistake:** The wedge box passed all its own checks. An acid test then found:
  - a wrench zone sized to the space available, not to a real spanner
  - parts modelled short of their holes, so hole sizes were never tested
  - random sampling that missed 0.5 mm intrusions
  - outside zones that printed parts could never block
- **Rule:** Every check zone comes from a spec: a datasheet, a real tool or a real plug. Model each part through every hole it uses. Use deterministic or exact geometry tests. Plant a known defect for every check family (mutation test) before trusting a green build.

### Carry every user decision into the requirements, verbatim (2026-10-17)
- **Mistake:** The clean-sheet requirements doc listed closure as "magnets or anything better" and never recorded "one clam, no battery door". The concept then added a plastic latch hatch and a stepped deck, and I built and presented a "wedge + box" the user hadn't agreed to.
- **Rule:** A requirements doc starts with a "User decisions (do not change)" section quoting each explicit decision and its date. Concepts and builds are checked against that list before they're presented. "Open" means only what the user left open.

### Survey all-in-one boards before picking a core part (2026-10-21)
- **Mistake:** Chose the controller by searching "ESP32 boards for NeoPixels" only. I never looked at integrated boards (e.g. LILYGO T-Display-C5: ESP32 + colour screen + Li-ion charger + USB-C + Qwiic, ~US$12) that could have replaced several separate parts. The user found it, after the design was done.
- **Rule:** For any core part, search the categories *around* it too: boards that integrate the neighbouring functions (display, charger, power, I/O). List them in the comparison with why they win or lose (e.g. 3.3 V-only outputs, no 5 V boost, firmware support) before choosing.

### When the user names a store, try its obvious domain first (2026-10-21)
- **Mistake:** The user said "Battery Canada". I ran two web searches, then told them I "couldn't find a store called Battery Canada" and pointed them at a different store. batterycanada.com exists, and the user was already on it.
- **Rule:** For a named vendor, fetch `<name>.com` / `<name>.ca` before searching. Never say it doesn't exist; ask for the link.

### Build docs come from the current design and the actual inventory (2026-11-09)
- **Mistake:** Asked for an assembly guide, I trusted a stale memory ("ordered from the main list") and wrote two hood variants, treating the multi-screen hood as optional. It was the current design: the CoreS3, #5978 and Grove cable had been added to the order, the hood was printed, and the software rollout had been planned.
- **Rule:** Before writing any build/assembly doc, establish (1) the latest design from the active branch's newest commits and the latest session transcripts, and (2) the real inventory from the packing lists/invoices. Build exactly that. No "pick your variant" branches for decisions the user already made.

### Follow a confirmed fact through to its consequences (2026-11-09)
- **Mistake:** Right after confirming the CoreS3 boots when power is applied, I wrote that only its inside button could wake it from a software power-off. The confirmed fact itself means a power cycle (rig switch off/on) wakes it too.
- **Rule:** When an unknown gets confirmed, re-derive every rule that depended on it before writing new constraints. Don't carry over the worst-case assumption the unknown used to force.

### A build guide says how, not only what (2026-11-12)
- **Mistake:** The assembly guide listed which wire goes where ("solder", "heat shrink every joint") and stopped. It never said how to make a pad joint, a splice, a solder cup or a lug, never mentioned sleeve sizes or that the sleeve goes on first, and gave no strip lengths. The user called it highly incomplete.
- **Rule:** Write a build guide from the position of the person at the bench. For every action, give the hand movements in order: tool, length, which side, how long, what it looks like when right, how to test it, what to do if wrong. List every joint in the build, give each joint type its own how-to, and check each step physically (will this sleeve pass over that part? is there room to park it?). Follow a workmanship standard (NASA-STD-8739, IPC) for the numbers and cite it.
