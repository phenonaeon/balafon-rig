# Acid test verdict: wedge box (2026-10-17)

Sources:
- `acid_physical.md` (abuse/usability, 18 renders in `acid_renders/`)
- `acid_dimensions.md` (re-derived from primary drawings and measured on the built mesh)
- `acid_checks.md` (35 planted defects: 26 caught, 9 missed; 7 of the 26 caught only by accident)

**Verdict: fix, then ship. No new layout is needed.** The layout, stack-up and I/O end face hold up. The automated checks are weaker than they look, so fix the checks *first*, then the design. Otherwise the design fixes can't be trusted.

## A. Design defects (several found independently by two reviewers = confirmed)
| # | Issue | Found by | Fix direction |
|---|---|---|---|
| A1 | Hatch slides 1 mm rearward and lifts free without the latch flexing. The cell (unclipped) can escape in a drop | physical | Stop ribs under the hatch; latch lip included in the hatch-path check |
| A2 | USB-C board has nothing solid behind it; insertion load goes across layers into two snap plates (about 54 MPa at 20 N) | physical + dims | Rigid printed back stop behind the board |
| A3 | PowerBoost snap hooks bend 5–9.6 % and will crack on install | physical + dims + checks | Longer/thinner beams with a filleted root, or screws for that board |
| A4 | Mini-XLR nut inside can't be tightened: a 9/16" spanner head is about 31 wide, 20.8 is free (the check's tool zone was sized to the box, not the tool) | physical + dims | Re-place the TB3M or use a part whose nut is outside/reachable; the tool zone comes from the real tool |
| A5 | Box too light: about 214 g; 0.97 N lifts the I/O end, 1.26 N slides it; the latched pod lead drags it | physical | Ballast 250–300 g (steel plate in the floor) + a tie-off point |
| A6 | Sparkle's STEMMA QT socket faces the front wall 3.9 mm away, so the I2C cable can't plug in. PowerBoost JST faces the wall 1.76 mm away (unused if the cell leads are soldered to BAT) | checks | Re-orient the Sparkle or give the socket ≥ 15 mm plug room; model every board connector's plug zone |
| A7 | OLED glass 0.15 mm from a panel post | dims | Post moved/slimmed for ≥ 1 mm |
| A8 | Printed holes have no print allowance: TB3M D-hole 0.085/side, USB slot 0.15/side, toggle 0.06/side; encoder shaft may be M7 | dims | Per-feature clearance (≥ 0.25/side, roof sag on horizontal holes), or drill/ream instructions; measure the encoder bushing |
| A9 | Toggle anti-rotation 90° off the keyway, and the supplied star washer has no tang | dims | Key per the datasheet (throw plane); no star washer on PETG |
| A10 | TB3M flat on top puts the plug's release button toward the table | dims | Rotate 180° |
| A11 | Snap-hook play 0.10 mm (under a layer), lip overlap 0.5 ± 0.3; holder rails 0.3 vs MPD ±0.5 | dims | Sized to tolerances |
| A12 | M3 insert bosses Ø6 around a Ø4 hole (1.0 wall) | all three | Ø7–8 bosses, extra depth for displaced plastic, insert + screw specified |
| A13 | Encoder held only by 4 heat stakes against knob presses | physical | Bushing nut or support ribs under the PCB |
| A14 | Thermal: vents carry about 5 % of 1.5 W; exhaust runs over the cell; cell 39–42 °C on a 35 °C stage vs 45 °C charge limit | physical | Move the exhaust away from the cell, bigger vents, the TS thermistor mod |
| A15 | Toggle lever is the first point of impact in a top-down drop; when dragged off a stool it lands on its plugs | physical | Lower or shield the lever (now just for drops, not knees) |
| A16 | Pod lead exits pointing away from the instrument and needs a 90 mm loop | physical | Check against the user's routing (right → under the right corner → back-right); it may be intended |
| Minor | Jack ribs touch nothing; teardrop breaks the O-ring seal; latch lip tip 0.4 thick; elephant's foot; USB mouth 0.1 behind the recess; cell needs a ribbon pull tab; wiring tie points; stale budget numbers | — | see source files |

## B. Check-harness defects (fix before trusting any re-run)
1. **Holes:** never checked for the TB3M, jack, toggle or OLED window. Parts are modelled short of the wall. Model every connector through its hole and check the clearance per side.
2. **Sampling:** part-vs-printed-part sampling is random (`sample(6000)`, no seed). A 0.5 mm intrusion passes about 80 % of the time. Use dense deterministic sampling or exact booleans.
3. **Clearance:** no minimum clearance between printed parts or between parts and printed parts (zero-contact fits pass).
4. **Wall thickness:** no wall or feature thickness check (a 1.0 mm UI panel passed; the latch tip is 0.4 mm).
5. **Overhang scan:**
   - blind to 45° V ridges
   - zones matched by bounding box (a 2.1 mm cantilever passed as a 0.9 lip)
   - the bridge limit can't fail
   - doesn't check that bridges are supported at both ends
6. **One-body:** fooled by a 0.2 mm neck.
7. **Outside zones:** printed parts are clipped to the envelope, so outside zones can't be blocked, and protruding features are silently deleted.
8. **Missing checks:**
   - board retention
   - snap-hook strain
   - tool zones from real tool sizes
   - plug zones for every board connector
   - wires, cables and small components
9. **Hard-coded skips:** exempt pairs, the latch lip left out of the hatch path, the hatch left out of the UI path.

## Lesson
Checks were written to pass the design (tool zone "fits"), not derived from the outside world (the real spanner). Every check zone must come from a part or tool spec, not from the room available.
