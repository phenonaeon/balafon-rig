# Instrument mounting: attaching NeoPixel pods to balafon blades

Scope: whether ~1-3 g LED pods (Adafruit #5975) glued or tied to 12 wooden balafon blades will detune or mute them, where to put them, which removable attachment to use on (often oiled or bare) wood, how to wire them robustly, and prior art. No screws or drilling into the instrument.

Research limits: 18 tool calls. Two primary PDFs could not be read: the JST SH datasheet was encrypted and the Synesthetic NIME paper came back as an image-only PDF. Their gaps are listed below. The added-mass numbers are my own textbook (Rayleigh) estimate. No source measured tape or pod mass on a balafon key.

## Q1. Bar physics: nodes, and how much does added mass shift pitch or sustain?

### Takeaway
On a uniform free-free bar the fundamental's nodes are 22.4% of the length in from each end. On real undercut (arched) keys they sit further toward the ends, at about 12-20%, and vary from key to key. A few grams near a node does almost nothing. The same mass at the centre or the ends (antinodes) can shift pitch by tens of cents on a light key and adds damping. Balafon keys are already hung by cord or leather at their nodes, so the cord crossing points mark the nodes on this instrument.

### Cited Findings
- On a uniform bar the node fraction is given as 0.7758 of the length from one end, which puts the nodes 22.4% in from each end. One MMD page rounds this to "about 25% inward from each end" — [MMD archive](https://www.mmdigest.com/Archives/Digests/201201/2012.01.19.06.html); [MMD: Construction and Tuning of Vibrating Bars](https://www.mmdigest.com/gallery/technical/xylobars)
- Bars must be supported at the nodes. One source says it is "vital" to drill the cord hole at the node, otherwise the tone is damped and fades quickly. Drilling at the node has very little effect on the fundamental — [MMD vibrating bars](https://www.mmdigest.com/gallery/technical/xylobars)
- Removing material at the ends raises pitch, removing it at the centre lowers the fundamental, and removing it near the nodes mostly affects the overtone. To raise a uniform bar by 1 semitone you remove about 3% of its length. The first overtone of a uniform bar is about 18 semitones up, and about 24 semitones on deeply undercut marimba bars — [MMD vibrating bars](https://www.mmdigest.com/gallery/technical/xylobars)
- Measured fundamental nodes on undercut marimba bars range from x/L = 0.122 (C2) to 0.204 (F4), all closer to the ends than the uniform-bar 0.224. The author warns against relying on simple formulas. The higher modes have antinodes at about 0.35-0.37 (2nd mode) and at the centre plus about 0.26-0.28 (3rd mode), so a spot that is quiet for the fundamental is not quiet for every mode — [La Favre: bar nodes](https://www.lafavre.us/bar_nodes.htm)
- A mass added at the centre of a mode's antinode shifts that mode the most. In a handbell study, 2.96 g at an antinode lowered that mode by about 1 Hz — [arXiv 1004.0491, handbell modes](https://arxiv.org/pdf/1004.0491)
- Bars can be tuned by attaching designed tuning masses instead of cutting wood (University of Lisbon FE study), so attached mass does measurably shift bar frequencies — [RUN/UNL record](https://run.unl.pt/entities/publication/1e4adbba-3dbd-49ea-8652-43bf54a97cb0)
- Practitioners report that screwing metal grub screws into the bar ends lowers the note — [PhysicsForums](https://www.physicsforums.com/threads/marimba-bar-tuning-and-temperature.982452/post-6280013)
- The Adafruit #5975 pod weighs 0.7 g and measures 12.3 x 11.3 x 6.2 mm. It has two M2 holes that Adafruit says can also be used to sew it on or attach it to a model — [Adafruit #5975](https://www.adafruit.com/product/5975)

### Balafon key suspension
- Fixed-key balafons hang their keys from leather straps just above a wooden frame, with gourds hung below. Free-key types rest the keys on a padded surface. Keys are tuned by shaving the underside — [Wikipedia: Gyil/balafon](https://www.Wikipedia.org/wiki/Gyil)
- On the gyil, two ropes run end post to end post and loop around each key in turn. A thick rawhide rope under the keys cushions them off the frame — [Grinnell musical instruments](https://omeka-s.grinnell.edu/s/MusicalInstruments/item/2665); [Africa Museum: gyil](https://music.africamuseum.be/instruments/english/ghana/lobi/gyil.html)
- Keys are held with antelope sinew, leather or nylon rope — [Ghana Goods: Dagaare instruments](https://ghanagoods.co.uk/dagaare-musical-instruments/)
- Mali 12-note balafons are sold with keys suspended by natural cord lashing — [Lark in the Morning](https://larkinthemorning.com/products/balafon-12-note-from-mali)

### Inferences (my calculation, not sourced measurements)
- Rayleigh perturbation for a point mass m on a key of mass M gives Δf/f ≈ -½ · (m/M) · φ(x)². φ is the normalised first-mode shape of a free-free beam: φ² ≈ 4 at the ends, ≈ 1.5 at the centre, and 0 at the node. To convert, 1% ≈ 17 cents.
  - **Example:** key M = 100 g, added m = 2 g (pod 0.7 g + diffuser + adhesive + share of cable)
    - At an end: about -4%, roughly -70 cents. This is unacceptable.
    - At the centre: about -1.5%, roughly -25 cents. This is clearly audible, and the centre is also the strike zone.
    - About 3% of the length off the node (roughly 9 mm on a 300 mm key): φ² ≈ 0.07, giving about -0.07%, roughly 1 cent. This is inaudible.
  - The highest (shortest, lightest) keys are the most sensitive. Halve M and every number doubles.
  - Undercut keys concentrate mass differently, so treat these as order-of-magnitude figures only.
- Damping (lost sustain) follows the same pattern. Soft or viscoelastic material such as putty, gel tape or foam tape dissipates energy where the wood moves. At the node it is effectively inert, just like the existing cord. At the centre or ends it acts like a small mute.
- Practical node finding: on this instrument the cords already cross at the nodes. If unsure, strike the key while lightly touching it at different points. The node is where touching barely shortens the ring. Sprinkling salt (a Chladni test) also works.

### Gaps
- No source measured how a small sticker, tape or LED changes pitch or decay on a real marimba or balafon key.
- Typical balafon key masses were not found. Weigh the lightest key to put real numbers into the formula above.
- Bork et al. (1999) primary data was not retrieved.

## Q2. Best place for a pod

### Takeaway
In order of preference:
1. **Off the keys entirely:** on the frame or rail beside each key's end, or on the cord or rawhide rail. This has zero acoustic effect.
2. **On the key's top face directly over the node or cord crossing,** on the far (audience) side, outside the strike zone.
3. **Never at the centre or the extreme ends.**

### Cited Findings
- Nodes are where supports go and where attachments damp least. Off-node attachment damps the tone — [MMD vibrating bars](https://www.mmdigest.com/gallery/technical/xylobars)
- On marimba keys, mallet position changes timbre, and players mostly strike near the centre — [La Favre: mallet position](https://www.lafavre.us/FFT-mallet-position.htm)

### Inferences
- A pod on the node sits right where the existing cord or leather loop passes. That spot is acoustically ideal, but the cord may physically be in the way, and the overtone modes have antinodes nearby (0.26-0.37 L).
- The safest placement that is still clearly per-key is a pod tied to the frame rail or cord just outboard of each key's end, aimed up across the key or diffused so the key's end glows.
- With frame mounting, the 200 mm daisy-chain cables never cross from key to key. That removes cable-induced coupling or damping between keys, and the cable can no longer be yanked by a vibrating key.
- If pods must sit on keys, keep each pod and its diffuser under about 2 g in total. Put it within about 5-10 mm of the node and outside the mallet path. Lead each cable off the key at the node, with a slack loop down to the frame, so the cable does not hang on the vibrating span.

### Gaps
- I found no statement from a marimba or balafon maker about stickers or LEDs on keys.

## Q3. Removable attachment that survives vibration and comes off wood cleanly

### Takeaway
3M explicitly says Command strips are not recommended on bare or unfinished wood. Museum putty and wax can stain unsealed wood. On an oiled or bare balafon, the cleanest option is to put no adhesive on the wood at all: tie each pod on with a thin elastic band, silicone O-ring, waxed thread or hook-and-loop tie around the key at the node, or tie it to the frame. If adhesive is unavoidable, use it only on sealed or varnished keys and test it on the underside of one key first.

### Cited Findings
- Command strips are not recommended on bare wood or porous, unpainted surfaces. They suit painted, stained or varnished wood that is smooth, clean and dry. Clean the surface with isopropyl alcohol first — [3M Command strips product sheet](https://multimedia.3m.com/mws/media/1160625O/command-strips-product-information-sheet-march-2011.pdf); [3M UK Command FAQ](https://command.3m.co.uk/3M/en_GB/command-gb/contact-us/faqs/)
- 3M also says rough-sawn wood is not recommended — [3M outdoor hook sheet](https://multimedia.3m.com/mws/media/1145993O/17083bz-awef-command-outdoor-lrg-metallic-bronze-dsgner-hook.pdf)
- Command adhesive can go brittle with age and become hard to remove. Warming it for 30-60 s with a hair dryer helps release it — [Bob Vila](https://www.bobvila.com/articles/how-to-remove-command-strips/); [Bunnings workshop](https://www.workshop.bunnings.com.au/t5/Whole-of-House/How-to-remove-3M-Command-strips/m-p/305605)
- Museum putty and wax can seep into unsealed wood over time and leave a greasy or discoloured stain. A sealed finish prevents this. One retailer says museum wax is for sealed wood and not for porous surfaces. These are blog and retailer sources, not conservation tests — [wonderfulmuseums: putty on wood](https://www.wonderfulmuseums.com/museum/is-museum-putty-safe-for-wood/); [Conservation Supplies NZ: Quakehold wax](https://www.conservationsupplies.co.nz/products/quakehold-museum-wax)

### Inferences
- **VHB:** strong enough to survive impact, but it is a permanent structural tape. Removing it from bare or oiled wood risks lifting fibres, so do not use it on the instrument.
- **Hot glue:** a mechanical bond into the grain. It also leaves residue in oiled wood, so avoid it on keys. It is fine on the pods' own printed parts.
- **Blue-tack type putty:** soft and viscoelastic, so it creeps and works loose under repeated impact. It also damps the key if placed off the node, and it carries the staining risk above.
- **Removable double-sided gel tape (nano tape):** not sourced. Expect similar residue and staining behaviour to putty on oiled wood. Test it on the underside first.
- **Temperature:** all pressure-sensitive adhesives soften when warm and harden when cold. Outdoor sun on dark wood will degrade putty and gel holds first. This is a general inference; no source was found.
- **Tie-on method:** a 1-2 mm silicone O-ring or thin elastic loop through the pod's M2 holes and around the key at the node. It needs no chemicals on the wood, can be moved in seconds, and its contact area is at the node like the existing cord. It is probably the best on-key option.
- **Frame mounting:** a cable tie or hook-and-loop strap around the frame rail adds no acoustic load at all.

### Gaps
- No datasheet or test covered adhesive retention on oiled tropical hardwood under impact vibration.
- No conservation-grade study covered putty on unsealed wood. The putty sources are blog or retailer quality.

## Q4. Wiring durability (JST SH, 26-28 AWG) and alternatives

### Takeaway
JST SH is a fine-pitch (1.0 mm) connector meant for 28-32 AWG wire. Some SH housings lack positive retention and are known to back out under vibration. Treat each SH joint as the weak point:
- Anchor the cable to the pod or frame within about 10-20 mm of every plug.
- Keep slack loops.
- Route the cable along the frame, not across keys.
- Optionally lock each plug with a dab of removable silicone or Kapton tape.

For a touring rig, solder silicone-jacketed wire directly to the pod pads, or mount all pods on one frame rail, to remove 24 connector joints.

### Cited Findings
- The SH series has 1.0 mm pitch, is rated 1.0 A and 50 V, has 20-40 mΩ contact resistance, and takes AWG 32-28 wire — [Cable-Tester JST SH summary](https://www.cable-tester.com/category/wire-to-board-connectors/page/3/)
- JST SH cable assemblies use 28 AWG UL1571 wire — [Farnell/JST SH assembly datasheet](https://www.farnell.com/datasheets/4788969.pdf)
- A field report on BeagleBone Blue says the black JST-SH connectors have no retention bed, so "by vibrations, this connector comes out", which the reporter called dangerous on a flight controller — [BeagleBoard issue #33](https://git.beagleboard.org/beagleboard/beaglebone-blue/-/issues/33)
- JST's larger connector families add metallic or IDC strain relief specifically to protect contacts from vibration and impact. The SH documents I could retrieve do not mention any — [JST SPA series](https://ac-solutions.be/de/produkte/spa-001t-p0-5/2kd9K); [JST DB IDC series](https://mc-technologies.com/wp-content/uploads/2023/08/DB.pdf)
- The #5975 pod's M2 holes can be used to sew or attach it — [Adafruit #5975](https://www.adafruit.com/product/5975)

### Inferences
- Each pod has 2 SH joints, so 12 pods means 24 mated joints plus the feed. Any one joint failing blacks out every pod downstream.
- **Strain relief per pod:** tie each cable to the pod through an M2 hole with waxed thread or a mini cable tie. This makes the tie, not the latch, take any pull. A small dab of neutral-cure silicone or a wrap of Kapton tape across the plug and housing resists vibration back-out and can still be peeled off.
- 200 mm daisy-chain leads between keys spaced about 40-60 mm apart leave a lot of slack. Coil it, or tie the excess to the frame so it cannot slap the keys or buzz against the gourds. The gourds' membrane buzz is intentional, so do not add new rattles.
- **Rail alternative:** put all 12 pods on one wood or printed strip that sits on or ties to the frame rail. Wire it with continuous silicone wire (soldered, no intermediate SH joints) and connect it to the 500 mm feed with a single locking connector. This gives the most robust result with zero load on the keys.
- **Power:** 12 NeoPixels at full white is about 12 × 60 mA ≈ 0.72 A, within the 1 A SH rating. The ~60 mA per pixel figure is the common Adafruit guideline and was not re-verified in this session. Thin 28 AWG over about 2.7 m of total chain will still show voltage drop at the far end, so run at low brightness, which you will want anyway (see Q6).

### Gaps
- The official JST SH datasheet (insertion cycles, retention force) was encrypted and not extracted. From memory it is usually about 50 cycles, but that figure is unverified.

## Q5. Prior art: how have others lit mallet instruments?

### Takeaway
I found no documented retrofit of LEDs glued onto acoustic marimba or balafon keys. Prior art either builds the light into an electronic instrument (Buchla Marimba Lumina, kids' toy xylophones) or places the lights off the instrument as separate sculptures or LEDs (NIME projects). That supports mounting off the keys.

### Cited Findings
- The Buchla Marimba Lumina, an electronic MIDI controller, has LEDs built into every bar, strip and pad to show key status or guide a player through a sequence — [Reverb listing](https://reverb.com/item/52699022-buchla-marimba-lumina-1999-black); [absolutedeviation.com](https://absolutedeviation.com/marimbalumina.html)
- **Synesthetic (ANU):** a Pure Data patch listens to an acoustic marimba, detects pitch and onset, and drives a coloured LED. The light is driven by audio, so nothing is attached to the keys. The mounting details were not readable — [ANU Synesthetic PDF](https://openresearch-repository.anu.edu.au/bitstream/1885/201503/1/Synesthetic.pdf)
- **Må ne Havn (NIME 2012):** a vibraphone with separate LED light sculptures driven by its audio and controller data — [NIME 2012](https://nime.org/proc_music/nime2012_music_trailkellodowichuk/)
- Yang & Essl (NIME 2013) argue that visuals can steer the attention of performer and audience in augmented keyboard performance — [NIME 2013](https://nime.org/proc/yang2013)
- Children's light-up xylophones (LeapFrog Tappin' Colors, VTech, Lexibook, Fisher-Price) have lights molded into the keys and use a follow-the-lights song mode. These are electronic toys, not acoustic bars — [LeapFrog](https://store.leapfrog.com/en-ca/store/p/tappin-colors-xylophone/_/A-prod80-615600); [Lexibook](https://colorlandtoys.com/products/lexibook-electronic-xylophone-paw-patrol)
- Adafruit's wireless LED maracas print the shell in transparent filament for diffusion — [Adafruit Learn](https://learn.adafruit.com/wireless-led-maracas/overview)

### Gaps
- I found no Hackaday or Instructables build of an LED-per-key acoustic xylophone in the searches run.
- I did not verify the Printables 133349 diffuser.

## Q6. Brightness and glare

### Takeaway
One WS2812B-class LED gives a few hundred mcd per channel. Under a diffuser it will be plainly visible indoors and in shade. Direct sun will wash out a single diffused pixel unless it is shaded or aimed at the player. Glare is the bigger risk indoors, so cap brightness in firmware.

### Cited Findings
- WS2812B luminous intensity varies by datasheet revision:
  - **Older datasheet:** R 390-420, G 660-720, B 180-200 mcd, with a 120° viewing angle — [Cambridge-hosted WS2812B datasheet](https://www.cl.cam.ac.uk/teaching/1516/ECAD+Arch/files/pcb/WS2812B.pdf)
  - **V2.0:** R 550-700, G 1100-1400, B 200-400 mcd at 16 mA — [Luxalight WS2812B datasheet](https://www.luxalight.eu/sites/default/files/downloads/2020-03/Datasheet_WS2812B.pdf)
  - **Distributor typicals:** R 310, G 780, B 215 mcd — [Maplin](https://pro.maplin.co.uk/products/ws2812b-rgb-programmable-5050-smd-led-plcc-4)

### Inferences
- A diffuser trades peak intensity for a larger, softer glowing area, which is better for looking down at keys from 0.5-1 m.
- A frame-mounted pod aimed to graze the key's end or edge gives an indirect, low-glare cue.
- Blue reads dimmest, so use green, white or yellow for "play this key" cues in bright rooms.

### Gaps
- I found no measured visibility data for a diffused single NeoPixel in daylight. Test this on site.
