# Enclosure best practice and prior-art LED music-learning rigs (review of balafon box draft 4)

Researched 2026-10-15. Tool budget was limited (~20 calls); K&J's pull-force chart pages returned HTTP 403, so magnet-to-magnet numbers below are computed (method stated) and anchored to published steel-pull ratings.

## 1. Magnet closure: 4 pairs of 10 x 5 mm N35, sunk 1 mm each (2 mm gap), CA-glued

### Takeaway
Four 10x5 N35 pairs at a 2 mm gap give roughly 40 N (about 4 kgf) of theoretical hold, which is 15-30x the weight of a 150-250 g lid: more than enough, arguably firm to open. The weak point is not strength but retention: with the pocket open at the mating face, each magnet is pulled out of its pocket by ~11 N whenever the box is closed and on every opening, and CA glue on nickel plating is the least-recommended adhesive. Trap the magnets mechanically instead (insert from the back behind a thin printed skin), or at minimum use roughened magnets plus epoxy.

### Cited Findings
- 10 mm dia x 5 mm N35 disc is rated about 2 kg (one listing) to 2.5 kg (another listing) pull against mild steel in flush contact — [first4magnets 19362](https://www.first4magnets.com/us/product/10mm-dia-x-5mm-thick-n35-neodymium-magnet-2kg-pull-19362); [first4magnets p3589](https://www.first4magnets.com/circular-disc-rod/10mm-dia-x-5mm-thick-n35-neodymium-magnet-2-5kg-pull-p3589)
- supermagnete's 10 x 5 mm disc (N42 grade) lists adhesive force about 2.6 kg, but displacement (sliding/shear) force only about 520 g, i.e. roughly 1/5 of the pull. It recommends UHU MAX REPAIR for gluing magnets — [supermagnete S-10-05-N](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-diameter-10mm-height-5mm-neodymium-n45-nickel-plated_S-10-05-N)
- The nearest K&J part, D63 (9.52 x 4.76 mm, N42), lists 5.81 lb (2.64 kg) Case 1 and 9.1 lb Case 2. Case 3 (magnet-to-magnet) is published only as a chart, which could not be retrieved (403) — [K&J D63](https://www.kjmagnetics.com/proddetail.asp?prod=D63)
- Computed magnet-to-magnet attraction for two coaxial 10 x 5 mm discs, Br = 1.19 T (N35), using the ideal surface-charge model numerically integrated over face pairs. Sanity check: the near-contact value (~2.4 kgf) matches the 2-2.6 kg steel ratings above.

  | Face-to-face gap | One pair | Four pairs |
  |---|---|---|
  | ~0 mm (0.2 mm) | 23.8 N (2.4 kgf) | 95 N (9.7 kgf) |
  | 0.5 mm | 20.1 N | 80 N |
  | 1 mm | 15.9 N (1.6 kgf) | 64 N (6.5 kgf) |
  | **2 mm (current design)** | **10.8 N (1.1 kgf)** | **43 N (4.4 kgf)** |
  | 3 mm | 7.6 N (0.78 kgf) | 31 N (3.1 kgf) |
  | 4 mm | 5.6 N | 22 N (2.3 kgf) |

  These are ideal values; real pairs typically come in somewhat lower because of manufacturing tolerance, plating and misalignment. A lid of 150-250 g weighs 1.5-2.5 N.
- On CA glue for magnets: one maker's thin-gap CA joint failed within a day, and most cyanoacrylates do not fill gaps well — [Ganoksin forum](https://orchid.ganoksin.com/t/which-epoxy-for-gluing-in-magnets/66101). Adams Magnetic says CA is weakened by temperature swings and recommended only below 80 °C — [Adams Magnetic whitepaper](https://www.adamsmagnetic.com/wp-content/uploads/AM_whitepaper_gluing_RE_magnets-1.pdf). Apex says CA becomes brittle and is poor under repeated impact or load — [Apex Magnets](https://dev.apexmagnets.com/news-how-tos/what-adhesives-work-best-with-neodymium-magnets/)
- Two-part epoxy is called one of the most reliable adhesives for neodymium magnets. Lightly sanding the nickel plating before gluing is advised — [Apex Magnets](https://dev.apexmagnets.com/news-how-tos/what-adhesives-work-best-with-neodymium-magnets/); [K&J "Sticky Business"](https://www.kjmagnetics.com/blog/sticky-business-how-to-glue-neodymium-magnets). Avoid hot glue, because heat can demagnetize — [K&J](https://www.kjmagnetics.com/blog/sticky-business-how-to-glue-neodymium-magnets)
- Community practice: for a glued pocket, make the hole about 0.3 mm larger than the magnet diameter. For a magnet embedded at a print pause, cap it with a ~0.4 mm sealing layer — [Bambu forum](https://forum.bambulab.com/t/perfect-flush-magnet-fit/205491). A slightly oversize glued cavity is preferred over a forced press fit, which can crack the print — [MakerWorld tshu858](https://makerworld.com/en/@tshu858/posts). Pause-and-insert is supported by Cura, PrusaSlicer and Bambu Studio — [PrintPal](https://printpal.io/resources/how-to-easily-add-magnets-to-your-3d-prints). Press-fit magnets can be grabbed by the nozzle, and large magnets have jumped to the print head and caused a clog, so one user switched to a slide-in tunnel closed with a glued plug — [Creality forum](https://forum.creality.com/t/inserting-a-void-inside-an-object/47704); [Lemmy](https://lemmy.spv.sh/post/5931/10788). A manufacturer argues that glue and print pauses do not scale, and favours geometry that traps the magnet — [JawsTec](https://www.jawstec.com/?p=75032)

### Inferences
- **Strength is ample.** 43 N against a 2 N lid is a safety factor of about 20. The real questions are how easy the box is to open and whether the magnets stay put. Lifting the lid square needs ~4.4 kgf. The thumb notch helps because peeling one corner first breaks one pair at a time (~11 N). If it feels too stiff, a 3 mm gap (31 N) or 2 diagonal pairs (~22 N) would still give a safety factor of 10 or more.
- **Retention is the main weakness.** The 10.3 mm pocket opens onto the mating face and the magnet is sunk 1 mm, so the attraction (~11 N per magnet when closed, rising toward ~16-24 N if a lid edge snaps shut) pulls each magnet *out* of its pocket, held only by brittle CA on smooth nickel. The 0.15 mm radial clearance (10.3 vs 10.0) is also larger than thin CA fills well. **Better practice for a print shop that only takes STL:** flip the pocket so the magnet goes in from the inside (non-mating) face and stops against a 0.4-0.6 mm printed skin on the mating face. Closing then pushes the magnet into the skin, so glue only has to resist gravity and shock. Two skins at about 0.5 mm give a ~1 mm gap (~64 N for 4 pairs). If that is too strong, recess the skin or drop to 2-3 pairs. A small drop of glue or a printed retaining tab behind the magnet keeps it in. This avoids a print pause, which a print shop may refuse or charge extra for.
- If the current open-face pockets stay: sand the magnet faces, use thick or gel CA or (better) a 5-minute epoxy, and consider a 0.1-0.2 mm interference "crush rib" pocket so the fit is mechanical.
- **Polarity tips (common practice; no source fetched):** mark one face of every magnet before gluing, for example by stacking them all on one reference magnet and marking the top face. Glue all tray magnets with the same face up, then let each lid magnet snap onto its tray partner (with a paper spacer) before gluing, which guarantees attraction. Alternating polarity in diagonal corners (N-S-N-S) makes the lid only fit one way round; that keys orientation for free alongside the alignment lip.
- Shear: the alignment lip should carry all sideways loads, because magnet sliding resistance is only ~20% of pull (supermagnete ratio).

### Gaps
- No measured K&J Case 3 data for a 10 x 5 mm pair (chart blocked). The table is a calculation. A $1 test with a luggage scale and printed spacers of 1/2/3 mm would confirm it.
- No quantitative peel-test data was found for CA vs epoxy on nickel-plated NdFeB in PLA or PETG.

## 2. Heat-staking printed pegs (2.1 mm peg in 2.5 mm board holes)

### Takeaway
Heat staking printed pins is a documented, valid technique: printed pins can match conventional pins in strength, but layer orientation matters a lot. The 2.1 mm peg in a 2.5 mm hole leaves 0.4 mm diametral clearance, which is loose by molding guidelines (0.05-0.15 mm), so the board can rattle unless the formed head clamps it. Staking is effectively permanent: removing a board means cutting the heads off. For the ESP32 and PowerBoost, which may need swapping, a reversible retention method is better practice.

### Cited Findings
- Richard Sewell's method: a pin protruding through the joint is melted so it mushrooms and locks the parts. He uses the barrel of the soldering iron (not the tip) to spread heat and force, plus Kapton tape so the iron does not foul with melted plastic. Tests and models are on GitHub — [Hackaday heat-staking tag](https://hackaday.com/tag/heat-staking/); [3Printr](https://www.3printr.com/alternative-method-connecting-3d-printed-components-with-heat-staking-3868899/)
- Peer-reviewed study: under specific process parameters, FDM-printed pins reach strength comparable to conventionally made pins. Anisotropy from layer-by-layer construction significantly influences joint strength — [Springer, Int J Adv Manuf Tech 2023](https://link.springer.com/article/10.1007/s00170-023-11850-y)
- Design rules from molding: hole clearance about 0.05-0.15 mm over the post, post tolerance about ±0.05 mm — [Fictiv](https://www.fictiv.com/?p=21725). Branson suggests 10-15% clearance for cored bosses, exposed height up to 1.5x diameter, and a radius or undercut at the boss base rather than a square corner — [Branson/Emerson PulseStaker tip design guide](https://s1-auth.emerson.com/documents/automation/guide-pulsestaker-tip-design-branson-en-9473722.pdf)
- Industrial heat staking is commonly used to secure PCBs in housings, usually with dedicated presses — [Thermal Press, PCBA heat staking](https://thermalpress.com/applications/heat-staking/pcba/)
- Bambu sells a heat-stake tool tip set for soldering irons (aimed at inserts) — [Bambu Lab store](https://eu.store.bambulab.com/en-lv/products/heat-stake-nut-tool-tip-set-1pcs)

### Inferences
- **Clearance:** 2.1 mm in 2.5 mm holes is generous, but printed pegs usually print oversize and the print shop's tolerance is unknown, so some extra clearance is reasonable. Raising the peg to about 2.3 mm would come closer to the guideline and reduce rattle. Exposed height for forming should be about 1.5 x 2.3 mm, roughly 3-3.5 mm above the board top.
- **Orientation risk:** pegs standing vertically on a horizontal floor are printed across layer lines, so their weakest plane is at the base, exactly where a dropped box or knob torque loads them. Ask for 100% infill or solid pegs (perimeters fill a 2.3 mm peg anyway), add a fillet at the base, and put the board on a standoff shoulder about 1 mm wider than the hole so the board is clamped between shoulder and head. The encoder takes knob torque and push force; give it 3-4 points of support or a printed collar around its body, not just pegs.
- **Technique:** use a flat or chisel tip or the barrel, Kapton tape on the tip, lowest practical temperature (around 200-230 °C for PLA, a bit higher for PETG; inferred from print temperatures), and press for 1-2 s. Keep the iron away from SMD parts near the holes. PETG strings and sticks more than PLA, so Kapton matters more. Practice on a test coupon first.
- **Repairability:** staked boards are removable only by cutting or filing off the heads. They can be re-staked only if leftover peg length allows. Reversible alternatives that need no inserts:
  1. **Printed snap-fit hooks or clips** at board edges (cantilever latch). PETG is far better than PLA for snaps because PLA is brittle.
  2. **M2.5 self-tapping (thread-forming plastite) screws** straight into printed bosses. These are screws in the box, not the instrument, so the no-screws-on-instrument rule is unaffected. They are cheap and reworkable a few times.
  3. **A printed slide-in rail or card guide** with a printed wedge or retaining lid. The lid holding the board down is often the simplest: posts on the lid press the board onto its pegs when closed. Given the magnetic lid, this needs care.
  4. A hybrid: stake the encoder and OLED, which rarely change, and snap-clip the ESP32 and PowerBoost, which might.

### Gaps
- No source gave tested pull-out strength for a 2-2.5 mm staked FDM pin through FR4, or PLA vs PETG staking temperatures. Sewell's GitHub repository URL was not located in search.

## 3. Material: PLA vs PETG vs ASA for an enclosure with a charging 18650 and boost converter

### Takeaway
Ask for **PETG**, ideally a UL94 V-0 PETG such as Prusament PETG V0 if the shop stocks it, or ASA if they print it routinely. Avoid PLA: its ~50-60 °C heat deflection can be reached in a car or in sun, and it creeps under the constant ~11 N magnet loads and the staking clamp loads.

### Cited Findings
- PLA heat deflection temperature is roughly 50-60 °C. It is brittle and fractures on impact, so it is unsuitable for hot environments or for stress at elevated temperature — [3Dnatives materials guide 2026](https://www.3dnatives.com/en/plastics-used-3d-printing110420174/amp/); [Sovol](https://www.sovol3d.com/blogs/news/pla-vs-petg-vs-asa-for-outdoor-3d-printing-which-is-best)
- PETG is tougher than PLA, has good chemical resistance, and is easier to print than ABS/ASA, but it can creep under sustained load in heat — [Sovol](https://www.sovol3d.com/blogs/news/pla-vs-petg-vs-asa-for-outdoor-3d-printing-which-is-best). Prusa says PETG suits most exterior use below 80 °C — [Prusa KB PETG](https://help.prusa3d.com/article/petg_2059)
- ASA heat deflection temperature is about 80-100 °C. It is comparable to ABS and UV-stable, but needs an enclosed printer and ventilation because of styrene emissions — [Sovol](https://www.sovol3d.com/blogs/news/pla-vs-petg-vs-asa-for-outdoor-3d-printing-which-is-best); [Spectrum Filaments](https://shop.spectrumfilaments.com/PLA-PET-G-ASA-whats-the-difference-and-which-one-to-choose-blog-eng-1758989373.html)
- Prusament PETG V0 is UL-certified UL94 V-0, but only when printed on Original Prusa MK3S+/MK4/XL with approved PrusaSlicer profiles. HDT is about 68 °C per retailer listings. It is hygroscopic: dry 6 h at 55 °C — [Prusa PETG V0](https://www.prusa3d.com/product/prusament-petg-v0/); [Printed Solid](https://www.printedsolid.com/products/prusament-petg-v0-natural-1kg-nfc); [Filament2Print](https://filament2print.com/en/pet-petg-cpe/3429-prusament-petg-v0.html)
- NdFeB magnets: K&J lists N42 with a maximum operating temperature of 80 °C (standard grades) — [K&J D63](https://www.kjmagnetics.com/proddetail.asp?prod=D63)

### Inferences
- In use, the PowerBoost and charging cell warm the box only modestly, so PLA would survive in normal room use. The risks are a hot car or sunny stage, where PLA softens around 55 °C and the pegs and magnet pockets creep, and brittleness on a drop. PETG raises the margin to roughly 68-80 °C and is tough. ASA is best for heat and UV but is not needed indoors.
- No ordinary filament is a fire barrier. A V-0 grade only self-extinguishes. Safety against the 18650 depends more on a protected cell (already chosen), the PowerBoost's charge control, not charging unattended in the closed box, and a small vent near the cell.
- **What to ask the print shop for:** PETG (V-0 if available, otherwise any standard PETG; ASA as an alternative) in an opaque colour; 0.2 mm layers; at least 4 walls/perimeters (2.2 mm walls are then nearly solid with a 0.4-0.45 mm extrusion); 25-40% infill; pegs and magnet columns solid; tray and lid each printed on their large flat face (mating face up for the tray, so the lip and pockets are clean); no supports inside magnet pockets (design them as bridge-friendly or teardrop shapes); and ask them to state their XY hole tolerance, or include a test coupon with 10.1/10.2/10.3/10.4 mm pockets and 2.1/2.2/2.3 mm pegs.

### Gaps
- The Prusa material table's HDT column could not be extracted, and no official Prusament datasheet PDF was fetched; the PETG V0 HDT comes from retailers. No source quantified PETG creep rates at 40-60 °C.

## 4. Prior art: LED-guided instrument practice (features users value, complaints)

### Takeaway
Across piano LED systems (Synthesia, Piano LED Visualizer, LightSync, eMusicTeacher), the core valued features are **wait mode** (the song pauses until the right note is played), **hand or part separation**, **standard-file import (MIDI, MusicXML)**, tempo control and a web or phone interface for managing songs. The balafon rig has tempo, loop and WiFi upload, but no wait mode (it has no note sensing), no hand-only practice, and no standard import. Fret Zealot's complaints were hardware fit (buzz against LEDs), LED colour consistency and unstructured lesson content.

### Cited Findings
- Synthesia: melody practice waits for the correct note; you can pick one hand to practise while Synthesia plays the other; sheet music is optional; progress tracking; finger-number hints; lighted-keyboard support lights upcoming notes; plays any MIDI file; MusicXML supported since v10.8; Free Play recording — [Synthesia](https://synthesiagame.com/)
- onlaj Piano-LED-Visualizer (Raspberry Pi): lights keys to play; works with Synthesia; MIDI file playback; record and playback with download; colour, brightness, sequences and animations; a web interface for LEDs, ports and MIDI file management (upload, download, rename, delete, play); optional hat with buttons and screen for standalone control; cover sensor; LED power estimate — [GitHub onlaj/Piano-LED-Visualizer](https://github.com/onlaj/Piano-LED-Visualizer)
- A fork's README describes practice modes, including "Melody", which pauses until correct notes are played, and learning MIDI files without Synthesia (three practice modes; only Melody was confirmed) — [GitHub cmxl/piano-led-visualizer](https://github.com/cmxl/piano-led-visualizer)
- A UIUC ECE 445 piano-visualizer project lists wait mode, song speed control and one-hand practice as design goals — [UIUC ECE 445](https://courses.grainger.illinois.edu/ece445/project.asp?id=12327)
- The commercial Piano LED / eMusicTeacher app waits for the correct keys before advancing — [App Store](https://apps.apple.com/app/id6462791338)
- LightSync MIDI uses an ESP32 with a WS2812B strip to light keys and works with Synthesia — [ElectronicWings](https://electronicwings.com/users/YogarathinamTL/projects/4351/lightsync-midi---interactive-led-learning-tool-for-electonic-keyboards-and-piano)
- Closest mallet-instrument prior art: "Xylophone Hero", an Arduino plus WS2811 strip that guides simple songs on a xylophone, built for the maker's son — [Hackster](https://hackster.io/kschieck/xylophone-hero-cfd393). An MIT fab-class idea page proposes an electronic xylophone that lights the next notes — [MIT fab](https://fab.cba.mit.edu/classes/863.11/people/janice.wang/MAS863.11Site/ProjectDesign.html)
- Fret Zealot complaints: some strings buzzed against the LEDs, though the unit stayed attached — [TechCrunch](https://techcrunch.com/2018/03/02/fret-zealot-adds-lights-and-learning-to-your-guitar/); early LED colour inconsistency, later addressed — [engineering.com](https://mobile.engineering.com/amp/16969.html); course content lacked organisation — [GuitarChalk](https://www.guitarchalk.com/fret-zealot-review/); expensive — [Desertcart listing](https://www.desertcart.co.za/products/64515814). Praised for spot training and learning particular songs, and almost unnoticeable when playing — [GuitarChalk](https://www.guitarchalk.com/fret-zealot-review/); [Digital Trends](https://digitaltrends.com/music/fret-zealout-review)

### Inferences
- **High-value additions, roughly in order of cost:**
  1. **Per-hand (R/L) display toggle.** The grid already separates R and L, so a "right only / left only / both" mode costs only firmware. This is Synthesia's hand separation.
  2. **Look-ahead lights.** Show the next note dimmed or in a different colour before it is due, the "upcoming notes" behaviour of lighted keyboards.
  3. **Count-in and audible or visual metronome.** For example, flash all bars on beat 1 during a one-bar count-in.
  4. **Tempo ramp.** Start at, say, 60% and add 5% per clean loop, plus **section loop**: loop bars A-B, not just the whole piece.
  5. **Step mode.** The dial advances one cell per click. This is a poor-man's wait mode without sensing.
  6. **True wait mode** needs hit detection, for example a piezo or contact microphone on the frame (removable; no screws), with onset detection; per-bar pitch ID is harder. This is a significant extension.
- **Web or phone UI:** a WiFi upload already exists. Serving a small page from the ESP32 to pick pieces, set tempo and edit grids mirrors onlaj's web interface. CircuitPython's web workflow or an `adafruit_httpserver` page is feasible.
- **Hardware lesson from Fret Zealot:** LED strips must not touch the vibrating bars or buzz against them. Mount them on the frame with removable ties or adhesive, consistent with the no-screws rule.

### Gaps
- No user-review corpus for piano LED strips was gathered, for example "LED lags behind" or "strip too bright" complaints. The Piano-LED-Visualizer GitHub issues would be the place to mine. No finished LED balafon, marimba or kalimba trainer with song playback was found.

## 5. Notation and import: custom text grid vs MIDI, MusicXML or ABC; balafon tools

### Takeaway
A custom 16-cell R/L text grid is reasonable and matches how West African percussion is commonly taught (box or grid notation), and nothing balafon-specific exists to import from. Adding a one-way **MIDI import (converted on a PC, not on the ESP32)** would unlock the large existing library and DAW editing at low cost. MusicXML and ABC add little for this instrument.

### Cited Findings
- No balafon-specific notation app was found. The nearest is DjembeTime (iOS): a djembe and dundun notation editor with playback, tempo control and audio export, rated 3.6/5 from few ratings, $1.99 — [App Store DjembeTime](https://apps.apple.com/app/id905726794)
- "balafon" on GitHub (mgnsk/balafon) is a multitrack MIDI sequencer language, not related to the instrument, despite the name — [GitHub mgnsk/gong](https://github.com/mgnsk/gong); [pkg.go.dev mgnsk/balafon](https://beta.pkg.go.dev/github.com/mgnsk/balafon)
- A free balafon SoundFont exists, which could be used for audio preview in MIDI or notation software — reported in the same search via [rekkerd.org](https://rekkerd.org/?p=43380)
- Mainstream LED trainers standardise on MIDI (Piano LED Visualizer, LightSync) and MusicXML (Synthesia 10.8+) — [Synthesia](https://synthesiagame.com/); [onlaj](https://github.com/onlaj/Piano-LED-Visualizer)

### Inferences
- Keep the text grid as the on-device format: it is human-editable, diff-able, and cheap for CircuitPython to parse. Add a small PC-side script, `midi2grid.py` using `mido`, that quantises MIDI to 16ths, maps note numbers to bar indices for the user's tuning, and splits R/L by channel or track, or by a pitch split point. That gives MIDI support without parsing MIDI on the microcontroller. An optional `grid2midi` plus the balafon SoundFont gives an audio preview.
- Grid format additions worth considering: header fields (title, BPM, time signature or cells per bar, tuning map); 12-cell bars for the 12/8 feel common in West African music, since a fixed 16-cell bar cannot represent triplet or 12/8 timing; section markers (A, B, repeat counts) for looping; and per-note accents or dynamics, for example lowercase for soft.

### Gaps
- No academic or community standard for balafon notation was located. Searches for Mande balafon transcription systems (e.g. ethnomusicology box notation) returned nothing useful within the budget.
