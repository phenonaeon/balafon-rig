"""Text of the bench booklet. pages() returns a list of dicts for build.py. Sources of the wiring: ASSEMBLY.md
(2026-11-12) and the wire list W1-W17 / C1-C5 of the earlier build guide. Technique rules: NASA workmanship
pictorial reference (NASA-STD-8739.3 / .4) and vendor data sheets, read 2026-11-12 (listed on the last page)."""
import figs as F

RED, BLK, YEL, WHT, BLU, ORG, GRY, PUR = F.RED, F.BLK, F.YEL, F.WHT, F.BLU, F.ORG, F.GRY, F.PUR


def steps(items, start=1):
    cls = "steps" if start == 1 else "steps cont"
    st = "" if start == 1 else ' style="--from:%d"' % (start - 1)
    return '<ol class="%s"%s>%s</ol>' % (cls, st, "".join("<li>%s</li>" % s for s in items))


def card(title, body, soft=False):
    return '<div class="card%s">%s%s</div>' % (" soft" if soft else "", "<h2>%s</h2>" % title if title else "", body)


def call(kind, label, text):
    return '<div class="call %s"><b>%s</b>%s</div>' % (kind, label, text)


def fig(svg):
    return '<div class="figbox">%s</div>' % svg


def cols(cls, *c):
    return '<div class="cols %s">%s</div>' % (cls, "".join('<div class="col">%s</div>' % x for x in c))


def table(head, rows, tick=False):
    h = "".join("<th>%s</th>" % x for x in ([""] if tick else []) + list(head))
    b = "".join("<tr>%s%s</tr>" % ('<td class="tick"></td>' if tick else "", "".join("<td>%s</td>" % c for c in r)) for r in rows)
    return "<table><tr>%s</tr>%s</table>" % (h, b)


def sw(col):
    return '<span class="sw" style="background:%s"></span>' % col


def ref(t):
    return '<span class="ref">%s</span>' % t


def why(t):
    return ' <span class="why">%s</span>' % t


P = []


def page(tag, title, sub, body, kicker="", tagcls="", foot=""):
    P.append(dict(tag=tag, title=title, sub=sub, body=body, kicker=kicker, tagcls=tagcls, foot=foot))


def pages():
    P.clear()
    cover()
    system_map()
    bench()
    kit()
    every_joint()
    t1()
    t2()
    t3()
    t4()
    t5()
    t6()
    t7()
    t8()
    t9()
    t10()
    cut_list()
    s2a()
    s2b()
    s2c()
    s2d()
    s3()
    s4a()
    s4b1()
    s4b2()
    s4b3()
    s4c()
    s5()
    s6()
    s7()
    s8a()
    s8b()
    joint_finder()
    return P


# ====================================================================================================== front matter
def cover():
    toc = [("How it all connects", 2), ("Set up the bench", 3), ("Tools and supplies", 4), ("Every joint, the same eight moves", 5),
           ("T1 Cut, strip, twist, tin", 6), ("T2 Sleeving (heat shrink)", 7), ("T3 Wire into a board pad", 8), ("T4 Wire to wire", 9),
           ("T5 A part in line", 10), ("T6 Solder cups", 11), ("T7 Lugs and tabs", 12), ("T8 Many into one", 13), ("T9 Screw terminals", 14),
           ("T10 Inspect, test, fix", 15), ("Cut list: every wire", 16), ("Step 2 Bench harnesses", 17), ("Step 3 Base and magnets", 21),
           ("Step 4 Tray: sockets, wires, boards", 22), ("Step 5 Hood", 27), ("Step 6 Join and close", 28), ("Step 7 First power", 29),
           ("Step 8 Pod lead and pods", 30), ("Joint finder and sources", 32)]
    body = ('<div class="kicker">Balafon light rig · multi-screen hood · branch hybrid-cores3</div>'
            '<h1>Bench booklet</h1><div class="sub">Every wire, every joint, every sleeve: how to make each one, in the order you make them.</div>'
            '<p style="margin-top:16px;max-width:7.6in;font-size:11pt">This booklet replaces the wiring pages of the build guide. Part one teaches the ten joint types this rig uses, '
            'one page each, with the hand movements in order. Part two walks the build wire by wire and points back to the technique page for each joint. '
            'Tick the box beside each line as you do it. Stop at every yellow CHECK box and do not go on until it passes.</p>'
            '<div class="toc">%s</div>'
            '<p class="small" style="margin-top:18px">Built 2026-11-12 from ASSEMBLY.md. The part pictures (what each board and bag looks like) are still in the Balafon Rig Build Guide, pages 2 to 8.</p>'
            % "".join("<div><span>%s</span><span>%d</span></div>" % t for t in toc))
    P.append(dict(cover=True, body=body))


def system_map():
    body = fig(F.fig_system())
    body += cols("c3",
                 card("Read it like this", "<p>Each line is one wire or cable, and its number (W1 to W17, C1 to C5) is the same number used in the cut list on page 16 and in every step. "
                      "Red and black always travel as a pair.</p>", True),
                 card("Three kinds of connection", "<p><b>Soldered</b>: everything marked W. <b>Clamped under a screw</b>: the three wire pairs at the brain's green terminal block. "
                      "<b>Plugged</b>: everything marked C, plus the talk wire's Grove plug.</p>", True),
                 card("What crosses into the hood", "<p>Four things: W5 + W6 (ending in the USB-C plug board), the talk wire W9 to W11, and plug-in cables C2 and C3. "
                      "All four stay plugged in when the hood tips back, so they are cut long: 200 mm.</p>", True))
    page("MAP", "How it all connects", "One picture of every wire you are about to make.", body, "Overview", "k")


def bench():
    left = fig(F.fig_bench())
    left += card("Before the iron goes on", steps([
        "Clear the bench of everything that is not this step. Parts for later steps stay in their labelled bags.",
        "Put the silicone mat (or a wooden board) down. Never solder on bare plastic, paper or the printed case.",
        "Iron stand on your writing-hand side, cable trailing away from you so you cannot snag it.",
        "Open a window or run a small fan <b>behind</b> you so the flux smoke drifts away from your face. Do not blow across the joint: it chills it.",
        "Safety glasses on. Solder spits, and cut wire ends fly.",
        "Damp the sponge or have brass wool ready. A dry sponge does nothing; a soaked one shocks the tip.",
        "<b>No battery cell in the holder, and no USB cable plugged in</b>, for every soldering step in this booklet. The cell only goes in at step 7.",
    ]))
    right = card("Iron settings", table(("Solder", "Tip temperature", "Tip"), [
        ("Leaded 63/37 or 60/40, rosin core, 0.6 to 0.8 mm", "<b>330 °C</b> (625 °F)", "chisel 1.6 to 2.4 mm"),
        ("Lead-free SAC305, 0.6 to 0.8 mm", "<b>360 °C</b> (680 °F)", "chisel 1.6 to 2.4 mm"),
        ("Lugs, tabs and solder cups (more metal)", "add 20 °C", "the 2.4 mm chisel"),
    ]) + '<p class="small" style="margin-top:4px">A chisel tip carries heat through its flat face. A fine conical point looks precise but cannot heat a lug or a cup. '
        "If a joint takes longer than 4 seconds, the tip is too small or dirty: do not just turn the heat up.</p>")
    right += card("Look after the tip (every joint)", steps([
        "Wipe the tip on the brass wool: one stab, one twist.",
        "Touch solder to the tip: it should melt at once and coat the face silver. That thin coat is what carries heat into the joint.",
        "Make the joint.",
        "Before the iron goes back in the stand, feed a little solder onto the tip. A tip parked bare goes black and stops wetting.",
    ]))
    right += call("warn", "Hands and heat", "Leaded solder: wash your hands before eating, and no food on the bench. The iron's metal barrel is as hot as the tip. "
                  "Heat-shrink air is 300 °C or more: keep it off the printed case (PETG softens at 80 °C), off the cell, and off your fingers.")
    right += call("tip", "Static", "Before you pick up a board, touch the steel base plate or another earthed metal thing. Hold boards by their edges. "
                  "The touch screen and the brain are the parts that mind.")
    page("0", "Set up the bench", "Ten minutes of setting up saves every joint that follows.", cols("c11", left, right), "Before you start")


def kit():
    tools = table(("Tool", "What to look for", "Used for"), [
        ("Soldering iron", "temperature-controlled, 40 W or more, chisel tips 1.6 and 2.4 mm", "everything"),
        ("Solder", "0.6 to 0.8 mm, rosin (flux) core. Not plumbing solder", "everything"),
        ("Flux pen", "no-clean or rosin (RMA)", "re-flowing a joint, tinning old wire, cups"),
        ("Brass wool + stand", "", "cleaning the tip"),
        ("Wire strippers", "notched, marked for 20 to 30 AWG", "stripping without nicking strands"),
        ("Flush cutters", "small, flat on one side", "wire, part legs, sleeving"),
        ("Fine pliers + tweezers", "smooth jaws", "forming legs, closing hooks, holding thin wires"),
        ("Helping hands or putty", "clips padded with a bit of sleeve", "holding the work so both hands are free"),
        ("Heat gun", "or a hot-air station at 300 °C. A lighter works but scorches: use its blue base, keep it moving", "shrinking sleeves"),
        ("Multimeter", "with a continuity beeper and a diode test", "every CHECK box"),
        ("Clip-on heat sink", "or a small crocodile clip", "the glass diode (T5)"),
        ("Solder wick", "2 mm braid", "taking solder off (T10)"),
        ("Masking tape + pen", "", "wire flags: every loose end gets a name"),
        ("Ferrule crimper + 0.5 mm² ferrules", "optional but recommended", "the brain's screw terminals (T9)"),
    ])
    left = card("Tools", tools)
    right = card("Wire", table(("Wire", "Where", "Why"), [
        ("26 AWG stranded, silicone insulation: red, black, + 3 other colours", "all 17 soldered wires inside the box", "silicone does not melt back from the iron and stays floppy. Two 26 AWG wires will share one pad hole"),
        ("3-core round cable, 22 to 24 AWG, 3.3 to 4.8 mm thick", "the 50 cm pod lead", "the lights plug's clamp grips this size"),
        ("The cables' own thin wires (28 AWG)", "Grove talk wire, pod cable half", "already fitted with plugs: you only solder their cut ends"),
    ]))
    right += card("Sleeving (heat shrink), 2:1 polyolefin", fig(F.fig_shrink_sizes())
                  + '<p class="small" style="margin-top:3px">Sizes are the tube before shrinking. It shrinks to half. A mixed kit of black 2:1 tube covers all of these. '
                  "One length of <b>glue-lined</b> 9.5 mm (3:1) is worth having for the pod lead, which lives outside the box.</p>")
    right += call("tip", "The fit test", "A sleeve is the right size when it <b>slides over the finished joint without forcing</b> and, shrunk, <b>grips the wire's insulation</b> so it cannot slide. "
                  "If it passes the joint but stays loose on the wire, go one size down or use a longer piece.")
    page("0", "Tools and supplies", "Everything on the bench before the first joint.", cols("c11", left, right), "Before you start")


def every_joint():
    left = card("The same eight moves, every time", steps([
        "<b>Read</b> the step. Find both ends of the wire on the map. Say out loud what joins to what.",
        "<b>Cut</b> the wire to the length in the cut list and <b>flag</b> it with its W number on tape.",
        "<b>Sleeve on first.</b> Cut the sleeve, slide it on, park it 40 mm from the end. This is the step everyone forgets, and the only fix is to undo the joint." + why("T2"),
        "<b>Strip and tin</b> both things that will be joined." + why("T1"),
        "<b>Hold it mechanically.</b> Hook it, wrap it, bend it over, or clamp it, so the joint stays put with your hands off. Solder is the electrical connection, not the glue.",
        "<b>Heat the joint, feed the joint.</b> Tinned tip on both parts at once, count one, feed solder into the junction (not onto the tip) until it flows, solder away, then iron away. "
        "Two to three seconds on a pad, up to five on a lug.",
        "<b>Freeze.</b> Do not move or blow for 3 to 5 seconds. A joint that moves while setting goes dull and cracks later.",
        "<b>Inspect, tug, then sleeve.</b> Look (page 15), pull gently, and only then slide the sleeve over and shrink it.",
    ]))
    left += call("chk", "Rule", "A sleeve never goes over a joint you have not looked at and tugged.")
    right = card("What good looks like", fig(F.fig_defects()))
    right += card("Rules that hold for every joint in this rig", "<ul>"
                  "<li><b>Insulation gap:</b> leave about one wire-width of bare conductor between the solder and the insulation. Never bury insulation in solder; never leave more than two wire-widths bare.</li>"
                  "<li><b>No stray strands.</b> One whisker can reach the next pad. If a strand escapes, cut the end off and strip again.</li>"
                  "<li><b>Sleeve overlap:</b> the sleeve covers the whole joint and at least 5 mm of insulation on each side.</li>"
                  "<li><b>No tension:</b> every wire has a little slack and leaves its joint in line, not bent sharply at the solder.</li>"
                  "<li><b>Red is plus, black is ground,</b> everywhere. Other colours as written in the cut list.</li>"
                  "<li><b>One joint, one heat.</b> If it did not flow in 5 seconds, stop, let it cool, add flux, clean the tip, try again.</li>"
                  "</ul>")
    right += call("note", "Where the numbers come from", "Insulation gap, 5 mm sleeve overlap and the splice types follow NASA's workmanship pictures (NASA-STD-8739.3 and .4). "
                  "They are stricter than a hobby box needs, which is the point: a wire that falls off inside a closed box is a long evening.")
    page("1", "Every joint, the same eight moves", "Learn this page and the ten technique pages are variations on it.", cols("c11", left, right), "Method")


# ====================================================================================================== techniques
def t1():
    left = fig(F.fig_strip())
    left += call("tip", "Strip lengths used in this booklet", "Board pad <b>3 mm</b> · solder cup <b>3 mm</b> (cup depth) · lug or tab <b>6 mm</b> · screw terminal <b>5 to 6 mm</b> · "
                 "lap splice <b>8 mm</b> · wrapped splice <b>12 mm</b>.")
    right = card("Minute by minute", steps([
        "Measure the wire against a ruler and cut it square with the flush cutters, flat side toward the piece you keep.",
        "Write the wire's number on a flag of masking tape and fold it round the middle of the wire.",
        "Find the stripper notch for the wire's gauge. Test on a scrap first: it must cut the insulation and leave every strand.",
        "Close the stripper at the strip length, hold the wire firmly 10 mm behind it, and pull the slug of insulation <b>straight off</b>. Do not rock or twist the tool: that nicks strands.",
        "Count nothing, but look: if you can see cut strands in the slug, cut the end off and strip again one notch larger.",
        "Twist the strands between finger and thumb in the direction they already spiral, until they are one tight bundle.",
        "Touch the flux pen to the bare end (new silicone wire tins without, old or dull wire needs it).",
        "Hold the wire in the helping hand, bare end pointing slightly <b>down</b>. Put the tinned iron tip under the bare end, touch solder to the top. It melts and pulls into the strands in about a second.",
        "Run the iron out to the tip of the wire and away. Stop the solder 1 mm short of the insulation.",
        "Look: a thin bright coat with the strand pattern still showing. A fat blob means too much: reheat and flick the excess onto the brass wool.",
    ]))
    right += call("warn", "Do not tin", "the ends that go under the brain's green screw terminals (T9), and do not tin so heavily that the end no longer fits its pad hole or cup.")
    right += call("tip", "Thin cable wires (28 AWG)", "The Grove and pod-cable cores are hair-thin. Use the smallest notch, or score the insulation with the cutters' tip and pull with your nails. "
                  "Fold the stripped end back on itself before tinning to double its strength.")
    page("T1", "Cut, strip, twist, tin", "Every joint starts here. Two minutes a wire, done properly, makes the soldering easy.", cols("c11", left, right), "Technique", "t")


def t2():
    left = fig(F.fig_shrink())
    left += call("warn", "The classic mistake", "Forgetting the sleeve until both ends are soldered. Before <b>every</b> joint, ask: is the sleeve on? Is it far enough back that the iron's heat will not shrink it early?")
    right = card("Sleeve one joint", steps([
        "Pick the size from page 4 and test it: it must slide over the bulkiest thing it has to pass (often the joint itself).",
        "Cut it to length: <b>joint length + 10 mm</b>, so it laps 5 mm onto the insulation at each end. For a single wire-to-wire splice that is about 25 mm.",
        "Slide it onto the wire <b>before</b> soldering and park it 40 mm or more from the joint. On a short wire, park it on the other wire or hold it back with a clip.",
        "Solder, cool, inspect, tug (T10).",
        "Slide the sleeve over, centred. No bare metal may show at either end.",
        "Heat from the <b>middle outward</b>, turning the wire so all sides shrink. Stop when it has gripped everywhere and its surface goes smooth. Scorching or splitting means too hot or too close.",
        "Let it cool for ten seconds, then try to slide it. It must not move.",
    ]))
    right += card("Other sleeving jobs in this rig", "<ul>"
                  "<li><b>A whole part in line</b> (fuse, diode, resistor, capacitor): one wide sleeve over the part and both of its joints, lapping 5 mm onto each wire (T5).</li>"
                  "<li><b>Bare part legs</b> that pass near other metal: a 1.5 mm sleeve over each leg, left unshrunk or shrunk, before the leg is soldered.</li>"
                  "<li><b>Capping a cut wire</b> (the talk wire's unused red): slide a 1.5 mm sleeve 10 mm past the cut end, shrink it, and pinch the hot overhang flat with pliers so it seals.</li>"
                  "<li><b>Cups, lugs and tabs:</b> each gets its own sleeve pushed right down to the connector body, so neighbours cannot touch (T6, T7).</li>"
                  "<li><b>Outer jacket:</b> where a multi-core cable is opened for splices, one large sleeve goes over everything and 10 mm onto the cable's own jacket. It goes on the cable first of all (page 30).</li>"
                  "<li><b>Pairing wires:</b> W5 + W6 run 200 mm together: twist them gently (one turn per 20 mm) and add a 10 mm band of sleeve every 60 mm. The same for W12 to W14.</li>"
                  "</ul>")
    page("T2", "Sleeving (heat shrink)", "Every soldered joint in this rig ends up under a sleeve. The sleeve goes on the wire before the joint is made.", cols("c11", left, right), "Technique", "t")


def t3():
    left = fig(F.fig_pad()) + fig(F.fig_two_in_pad())
    left += call("warn", "Pads lift", "A pad is a thin foil glued to the board. More than 5 seconds of heat, or levering with the tip, peels it off. If a joint will not take, stop and let the board cool.")
    left += call("tip", "Strain relief", "After soldering, the wire should leave the board straight up for 5 mm before it turns. A dab of hot glue or a small zip tie through a spare mounting hole "
                  "keeps a tug on the wire from reaching the joint.")
    right = card("One wire, one pad", steps([
        "Strip 3 mm and tin (T1). The tinned end must drop through the hole freely. If it does not, re-tin thinner; do not force it or enlarge the hole.",
        "Decide the side. Wires enter from the board's <b>top</b> (the side with the parts) and are soldered on the <b>bottom</b>, unless the step says otherwise.",
        "Push the wire in until the insulation is 1 mm above the pad. Bend the bare tail over about 30° underneath so the wire holds itself.",
        "Turn the board over and hold it in the helping hand or on putty, pads up, wire hanging below.",
        "Clean, tinned tip flat against <b>both</b> the gold ring and the wire tail. Count one.",
        "Feed solder into the far side of the joint. It should run round the ring and up the wire. Take the solder away, then the iron. Two to three seconds in all.",
        "Hold still for three seconds.",
        "Look at both faces of the board: a small shiny cone on the solder side, and a bright ring showing round the wire on the entry side (the solder has come through the hole).",
        "Trim the tail with flush cutters just above the cone. Cover your hand over it: the offcut flies. Keep the trimmed tail under 1.5 mm: these boards sit only 5 mm above the tray floor.",
        "Tug the wire gently. Then go to the next pad.",
    ]))
    right += card("Two wires in one pad", "<p>Three pads on the power board take two wires each: <b>5V</b> (W3 + W5), <b>G</b> (W4 + W6) and <b>GND</b> (W2 + the ground tail). "
                  "Try <b>A</b> first with a dry fit of the two tinned ends. If they do not both pass the hole freely, use <b>B</b>: one 30 mm tail in the pad, and a sleeved three-wire splice (T8) 15 mm off the board.</p>")
    page("T3", "Wire into a board pad", "The power board, the brain's small pads, the charging port and the USB-C plug board all use this joint.", cols("c11", left, right), "Technique", "t")


def t4():
    left = fig(F.fig_lineman()) + fig(F.fig_lap())
    right = card("Wrapped splice (lineman's): two wires of similar size", steps([
        "Slide a 2.4 mm sleeve, 30 mm long, onto one wire and park it well back.",
        "Strip 12 mm from each wire. Twist the strands. Do <b>not</b> tin yet: tinned wire will not wrap.",
        "Cross the two bare ends at their middles, like an X.",
        "Wrap one end round the other wire three tight turns, turns touching. Then wrap the other end the opposite way. Press the cut ends down flat with pliers so nothing sticks out to pierce the sleeve.",
        "The splice should now hold a gentle pull with no solder at all.",
        "Touch the flux pen to it. Iron underneath, solder on top. Wait until the solder soaks through to the iron side, run along the splice once, and away.",
        "Cool. It should look like a slim, silver, ridged spindle, not a ball.",
        "Tug, sleeve, shrink (T2).",
    ]))
    right += card("Lap splice: thin cable wires", steps([
        "Sleeve on first (1.5 mm, 20 mm long).",
        "Strip 8 mm from each, twist, and tin both.",
        "Hold them side by side, overlapping 6 to 8 mm, in the helping hands or under a tweezers' grip.",
        "Touch the iron to both for one second: the two tinned coats fuse. Add a touch of solder only if the joint looks dry.",
        "Cool without moving, tug, sleeve, shrink.",
    ]))
    left += fig(F.fig_stagger())
    right += call("tip", "Thick to thin", "Joining a 24 AWG core to a 28 AWG cable wire (the pod lead): wrap the thin wire round the tinned thick one, four turns, then solder.")
    page("T4", "Wire to wire", "Used for the pod lead and anywhere a wire has to be extended. A splice is held by its wrap first and soldered second.", cols("c11", left, right), "Technique", "t")


def t5():
    left = fig(F.fig_inline())
    left += card("Which sleeve over which part", table(("Part", "Polarity", "Sleeve over the whole part"), [
        ("Fuse MF-R110 (yellow disc)", "either way", "9.5 mm, 30 mm long (flattens over the disc)"),
        ("Glass diode 1N4148", "<b>band toward LBO</b>", "3.2 mm, 25 mm long"),
        ("Resistor 1 kΩ", "either way", "4.8 mm, 30 mm long"),
        ("Capacitor 10 µF", "<b>+ (long leg) toward the brain</b>", "6.4 mm, 35 mm long"),
    ]))
    right = card("Splice a part's leg to a wire", steps([
        "Check which way round the part goes (table). If it has a direction, mark the wire that goes to the band or the + leg with tape now.",
        "Grip one leg with fine pliers <b>between the body and where you will bend</b>, 2 mm or more from the body, and bend against the pliers. Never bend a leg right at the body: glass diodes crack and the seal of a capacitor breaks.",
        "Trim each leg to about 10 mm and bend a small open hook at its end.",
        "Slide the wide sleeve (table) onto one of the two wires and park it well back. Both wires and the part must pass through it later.",
        "Strip the wire 6 mm, twist and tin (T1). Bend its end into a matching hook.",
        "Link the two hooks and squeeze both shut with pliers. The joint must hang together on its own.",
        "For the glass diode: clip the heat sink onto the leg between the joint and the glass.",
        "Solder: iron under the linked hooks, solder on top, two seconds, away. Cool.",
        "Do the other leg the same way.",
        "Tug both wires, look at both joints, then slide the wide sleeve over the part and both joints. It must lap 5 mm onto each wire's insulation. Shrink from the middle outward.",
    ]))
    right += call("tip", "Two parts in a row", "The click lead has a resistor and then a capacitor. Join the resistor's free leg straight to the capacitor's + leg (hook to hook), "
                  "then put each part under its own sleeve, overlapping at the joint between them.")
    right += call("chk", "Check each one with the meter before sleeving", "Fuse: beeps (under 1 Ω). Resistor: reads 0.95 to 1.05 kΩ. Diode test: about 0.6 V one way, OL the other. "
                  "Capacitor: no steady beep.")
    page("T5", "A part in line", "Two fuses, the low-battery diode, and the click lead's resistor and capacitor sit in the middle of a wire, under one sleeve each.", cols("c11", left, right), "Technique", "t")


def t6():
    left = fig(F.fig_cup()) + fig(F.fig_cup_done())
    right = card("Solder a wire into a cup", steps([
        "Hold the connector firmly in a vice or helping hand with the cups' open sides facing <b>up</b> and toward you. Plug its mate in if you have it: that keeps the pins straight and soaks up heat.",
        "Cut a 2.4 mm sleeve 10 mm long for each wire, slide them on, and park them 50 mm back. Cups are close together and get hot.",
        "Strip each wire to the depth of the cup, about 3 mm. Twist and tin thinly (T1). Check it still drops to the bottom of the cup.",
        "Touch the flux pen into the cup.",
        "Lay the iron's flat face against the <b>back</b> of the cup. Feed solder into the cup until it is about half full. Iron away.",
        "Bring the wire to the cup's mouth. Iron back onto the cup's back. The moment the pool goes liquid, push the wire straight down to the bottom.",
        "Iron away. Hold the wire dead still for five seconds. It will try to spring: brace your hand on the bench.",
        "Look: solder fills the cup and follows its rim, the wire's outline is visible going in, and there is a gap of about one wire-width before the insulation. No solder on the outside of the cup, none bridging to the next.",
        "Do the hardest-to-reach cup first and the nearest last.",
        "When all are done and cool: tug each wire, then push each sleeve down over its cup until it touches the connector body, and shrink.",
    ]))
    right += call("warn", "Before the first cup", "On the lights <b>plug</b> (page 30), the black handle and the cable clamp must already be on the cable. On the lights <b>socket</b>, the socket must already be nutted into the wall.")
    right += call("tip", "If a cup overfills", "Heat it and tap the connector on the bench, cup mouth down, or draw the extra off with wick. A bulging cup will not take its sleeve and can touch its neighbour.")
    page("T6", "Solder cups", "The lights socket and the lights plug (mini-XLR) have three small cups each. Fill the cup, then put the wire in.", cols("c11", left, right), "Technique", "t")


def t7():
    left = fig(F.fig_lug()) + fig(F.fig_tab_flat()) + fig(F.fig_jack())
    left += call("warn", "Plastic bodies melt", "The power button and the earbud socket have plastic bodies holding their tabs. Keep each heat under 5 seconds and let the part cool for 20 seconds between tabs. "
                  "If a tab starts to lean, stop: the plastic has softened.")
    left += call("tip", "Unused tabs", "The button's NO tab and its four ring-light tabs stay empty. They carry nothing, so they need no sleeve, but make sure the sleeves on C and NC cover those tabs completely.")
    right = card("A lug or tab with an eye", steps([
        "The part is already mounted in the wall, or held in a vice. Never hold a part in your fingers while heating its lug.",
        "Slide a 3.2 mm sleeve, 12 mm long, onto the wire and park it 50 mm back.",
        "Strip 6 mm, twist, tin lightly (T1).",
        "Pass the bare end through the eye from behind and bend it round the edge of the lug into a hook. Squeeze the hook flat with pliers. The wire now stays on its own, with the insulation one wire-width from the lug.",
        "Iron on the <b>lug</b> (it is the bigger piece of metal), touching the wire as well. Count two. Feed solder where wire meets lug until it flows over both and closes the eye.",
        "Solder away, iron away, hold five seconds. Lugs stay hot longer than pads.",
        "Look: wire outline visible under a smooth coat, eye closed, no ball hanging underneath.",
        "Tug. Slide the sleeve over the lug until it meets the part's body. Shrink.",
    ]))
    right += card("The earbud socket's two short lugs", "<p>Tip and ring get the same signal. Strip the click lead 12 mm, tin it, pass it through the first short lug's eye, across to the second, and hook it there. "
                  "Solder both lugs. Cut off any excess. One 4.8 mm sleeve over the pair, or one 3.2 mm on each.</p>")
    page("T7", "Lugs and tabs", "The power button (C and NC tabs) and the earbud socket (three lugs). Hook first, solder second.", cols("c11", left, right), "Technique", "t")


def t8():
    left = fig(F.fig_bundle()) + fig(F.fig_across())
    left += call("chk", "Check", "Diode test across VBUS and GND: about 0.6 V with red on GND, OL with red on VBUS. A beep either way means a short: stop.")
    right = card("Three wires into one tail (the ground bundle)", steps([
        "Bring the three black wires together where they will meet, with every wire slack. Mark that point, and cut all three to end there.",
        "Cut the tail (page 16 gives its length). Slide a 4.8 mm sleeve, 30 mm long, onto the <b>tail</b> and park it well back. It has to pass the finished joint, so test: it should slip over four bare wires held together.",
        "Strip 12 mm from all four wires. Twist each one's strands.",
        "Hold the three side by side, insulation ends level, and twist their bare ends together into one rope.",
        "Lay the tail's bare end against the rope from the opposite side and wrap it round, three or four turns (the wrapped splice of T4).",
        "Press any sharp ends flat. The bundle should hold together on its own.",
        "Flux. Iron underneath with the 2.4 mm tip, solder on top. This is the most metal in the box: allow four to five seconds, and wait until solder shows on the underside.",
        "Cool for ten seconds. Tug <b>each wire in turn</b>: a wire in the middle of a bundle can stay dry.",
        "Slide the sleeve over. One end must grip the three wires' insulation, the other the tail's. Shrink from the middle.",
    ]))
    right += card("A part across two pads (the surge diode)", steps([
        "Solder the two wires into their pads first (T3) and let them cool.",
        "Bend the diode's legs so they meet the two pads. The pads are neighbours, so fold one leg back alongside the body like a hairpin. Bend 2 mm or more from the body.",
        "Slide a 1.5 mm sleeve over each leg, leaving 3 mm bare at the end.",
        "Check the band: it goes to <b>VBUS</b>.",
        "Lay each leg's bare end flat on its pad's ring, beside the wire. Re-melt the pad with a touch of fresh solder so the leg sinks into the joint. One leg, cool, then the other.",
        "The diode's body should end up lying against the board, not waving on long legs.",
    ]))
    page("T8", "Many into one, and a part across two pads", "The ground bundle joins three wires to one tail. The surge diode bridges two pads that already hold wires.", cols("c11", left, right), "Technique", "t")


def t9():
    left = fig(F.fig_term())
    left += card("Which wire in which terminal", table(("Terminal (printed beside it)", "Wires", "Colour"), [
        ("<b>5V</b>", "W3 (from fuse 1) + W12 (to the lights socket)", sw(RED) + "red + red"),
        ("<b>32</b>", "W13 (data to the lights socket)", sw(BLU) + "blue"),
        ("<b>33</b>", "nothing: kept free for a second set of lights", ""),
        ("<b>G</b>", "W4 (from the power board) + W14 (to the lights socket)", sw(BLK) + "black + black"),
    ]))
    left += call("warn", "Do not tin these ends", "Solder is soft. Under a screw it slowly squeezes out of the way and the clamp goes loose weeks later. Bare twisted copper, or a crimped ferrule, stays tight.")
    right = card("Clamp a wire under a screw", steps([
        "Back the terminal's screw out until its metal jaw is fully open. Look into the wire entry to be sure.",
        "Strip 5 to 6 mm. Twist the strands tightly. No solder.",
        "<b>Two wires in one terminal:</b> strip both, hold them side by side with insulation ends level, and twist the two bare ends together into one. Better: crimp both into one 0.5 mm² ferrule and trim it to 6 mm.",
        "Push the bare end in until the insulation just meets the plastic. No copper should show outside.",
        "Tighten the screw with a small flat driver until it is firm. Small terminals strip if forced: firm finger pressure, not wrist.",
        "Tug each wire, one at a time. If a wire pulls out, back the screw off fully and start again: it had gone in beside the jaw, not into it.",
        "Look end-on for stray strands between terminals.",
        "After the tray has been handled and the boards screwed down, give each screw one more nip.",
    ]))
    right += call("tip", "Order", "Do <b>G</b> first, then <b>32</b>, then <b>5V</b>. With ground in place first, a slip of the driver against the 5V wire does nothing.")
    right += call("chk", "Check", "Meter from each terminal's screw head to the far end of each of its wires: beep. Then between neighbouring screw heads: no beep.")
    page("T9", "Screw terminals", "The brain's green terminal block is the only place wires are clamped rather than soldered.", cols("c11", left, right), "Technique", "t")


def t10():
    left = card("Inspect: eyes first", "<ul>"
                "<li><b>Shiny and smooth</b> (leaded) or satin and smooth (lead-free). Grainy, cracked or lumpy means it moved or never got hot.</li>"
                "<li><b>Wetted:</b> the solder's edge feathers out thin onto pad and wire. A rounded edge that sits <i>on</i> the surface like a water bead has not bonded.</li>"
                "<li><b>The wire's outline shows</b> through the solder.</li>"
                "<li><b>Insulation gap</b> about one wire-width, insulation not scorched or buried.</li>"
                "<li><b>Nothing extra:</b> no whisker, spike, ball or splash near the joint. Look across the board at a low angle for bridges between pads.</li></ul>")
    left += card("Test: hands, then meter", steps([
        "<b>Tug.</b> Pull each wire along its length with about the force you would use to pull a tissue from a box. It must not move.",
        "<b>Wiggle.</b> Bend the wire gently either side of the joint and watch the solder edge. Any movement between wire and solder is a failed joint.",
        "<b>Continuity.</b> Meter on beep. One probe at each end of the finished wire, on the metal it finally connects to (a pad, a pin, a screw head), not on your own solder. It must beep, and stay beeping while you wiggle.",
        "<b>Isolation.</b> One probe on the joint, the other on each neighbour in turn. No beep.",
        "<b>Then</b> sleeve it.",
    ]))
    right = card("Fix: the four repairs", table(("Fault", "What to do"), [
        ("Dull, grainy or cracked (cold)", "Touch the flux pen to it. Clean, tinned tip on the joint for 2 to 3 seconds until the whole thing goes liquid and bright. Away. Hold still."),
        ("Not enough solder", "Reheat and feed a little more into the junction."),
        ("Too much, or a bridge to the next pad", "Lay solder wick on the solder, press the iron on the wick. The braid drinks the solder. Lift wick and iron <b>together</b> (or the wick solders itself down). Cut off the used end of the wick."),
        ("Wrong wire, wrong pad, or forgot the sleeve", "Heat the joint and pull the wire out while it is liquid. Clear the hole with wick. Cut off the old tinned end, strip fresh, and start the joint again. Do not reuse a wire end that has been soldered twice: the strands go brittle."),
    ]))
    right += card("Clean up", "<p>No-clean flux can stay. Rosin flux is sticky and holds dust: wipe it off with a cotton bud and isopropyl alcohol once the board is cool. "
                  "Shake or brush every board over the bin before it goes in the box: one offcut of wire under a board is a short waiting to happen.</p>")
    right += call("chk", "The three checks that end every step", "<b>1.</b> Every wire made in the step beeps end to end. <b>2.</b> 5V to ground does not beep anywhere. "
                  "<b>3.</b> Every joint is under a sleeve and no bare metal shows.")
    right += call("note", "Meter note", "On the finished harness the meter may beep briefly between 5V and ground and then stop: that is a capacitor charging, and it is fine. A steady beep is a short.")
    page("T10", "Inspect, test, fix", "Every joint gets looked at, pulled and metered before its sleeve hides it.", cols("c11", left, right), "Technique", "t")


# ====================================================================================================== cut list
def cut_list():
    rows = [
        ("W1", sw(RED) + "red", "holder lead", "Battery holder +", "Power board <b>Bat</b>", "≈ 80", "T3", "none"),
        ("W2", sw(BLK) + "black", "holder lead", "Battery holder –", "Power board <b>GND</b>", "≈ 80", "T3 (2 in pad)", "none"),
        ("W3", sw(RED) + "red", "26", "Power board <b>5V</b> → fuse 1", "Brain terminal <b>5V</b>", "40 + 50", "T3, T5, T9", "9.5 × 30"),
        ("W4", sw(BLK) + "black", "26", "Power board <b>G</b>", "Brain terminal <b>G</b>", "≈ 90", "T3, T9", "none"),
        ("W5", sw(RED) + "red", "26", "Power board <b>5V</b> → fuse 2", "USB-C plug board <b>VBUS</b>", "40 + 200", "T3, T5", "9.5 × 30"),
        ("W6", sw(BLK) + "black", "26", "Power board <b>G</b>", "USB-C plug board <b>GND</b>", "≈ 240", "T3", "bands"),
        ("W7", sw(GRY) + "grey", "26", "Power board <b>LBO</b> → diode", "Brain pad <b>14</b>", "30 + 40", "T3, T5", "3.2 × 25"),
        ("W8", sw(ORG) + "orange", "26", "Brain pad <b>27</b> → resistor → capacitor", "Earbud socket, 2 short lugs", "60 + 80", "T3, T5, T7", "4.8 × 30, 6.4 × 35, 4.8 × 15"),
        ("W9", sw(YEL) + "yellow", "Grove", "Talk port plug", "Brain pad <b>25</b>", "full 200", "T3", "none"),
        ("W10", sw(WHT) + "white", "Grove", "Talk port plug", "Brain pad <b>26</b>", "full 200", "T3", "none"),
        ("W11", sw(BLK) + "black", "Grove", "Talk port plug", "Brain pad <b>G</b>", "full 200", "T3", "1.5 × 15 (caps the red)"),
        ("W12", sw(RED) + "red", "26", "Brain terminal <b>5V</b>", "Lights socket pin <b>2</b>", "≈ 80", "T9, T6", "2.4 × 10"),
        ("W13", sw(BLU) + "blue", "26", "Brain terminal <b>32</b>", "Lights socket pin <b>3</b>", "≈ 80", "T9, T6", "2.4 × 10"),
        ("W14", sw(BLK) + "black", "26", "Brain terminal <b>G</b>", "Lights socket pin <b>1</b>", "≈ 80", "T9, T6", "2.4 × 10"),
        ("W15", sw(RED) + "red", "26", "Charging port <b>VBUS</b>", "Power board <b>USB</b>", "≈ 120", "T3, T8", "1.5 × 8 × 2 (diode legs)"),
        ("W16", sw(GRY) + "grey", "26", "Power button <b>C</b>", "Power board <b>EN</b>", "≈ 130", "T7, T3", "3.2 × 12"),
        ("W17", sw(BLK) + "black ×4", "26", "Port <b>GND</b> · button <b>NC</b> · earbud sleeve lug", "one tail → Power board <b>GND</b>", "3 × ≈ 70, tail ≈ 100", "T3, T7, T8", "3.2 × 12 × 2, 4.8 × 30"),
    ]
    body = table(("Wire", "Colour", "AWG", "From", "To", "Cut (mm)", "Joints", "Sleeves (mm)"), rows, tick=True)
    body += cols("c3",
                 call("chk", "Lengths are starting lengths", "They are estimated from the model and include slack. Before cutting, lay a piece of string along the wire's real path in the dry-fitted tray, "
                      "add 25 mm, and use that if it is longer. W5, W6 and the talk wire cross the hood seam: never shorter than 200 mm."),
                 call("tip", "Colours", "Red and black are fixed. Grey, orange and blue are suggestions: if you use others, write them over this table now, so the booklet matches your bench."),
                 call("note", "Cables (no soldering)", "<b>C1</b> 100 mm plug-in cable, brain to splitter socket 3 · <b>C2</b> 200 mm, dial to socket 2 · <b>C3</b> 200 mm, glance screen to socket 5 · "
                      "<b>C4</b> the USB-C plug board on W5 + W6 · <b>C5</b> the pod lead (page 30)."))
    page("W", "Cut list: every wire", "Cut and flag all 17 before the iron is hot. Tick each line when the wire is finished and tested.", body, "Build", "k")


# ====================================================================================================== step 2
def s2a():
    left = card("W7 · the low-battery wire (diode in line)", steps([
        "Cut two pieces of grey wire: <b>30 mm</b> (power-board side) and <b>40 mm</b> (brain side). Flag the 30 mm piece “LBO”.",
        "Take one glass diode (marked 4148). Find the black band at one end.",
        "Slide a 3.2 × 25 mm sleeve onto the 40 mm wire. Park it.",
        "Splice the 30 mm “LBO” wire to the leg at the <b>band end</b>, hook to hook, with the heat sink clipped between joint and glass." + ref("T5"),
        "Splice the 40 mm wire to the other leg the same way.",
        "Meter on diode test: red probe on the 40 mm wire's end, black on the “LBO” end: about 0.6 V. Swap the probes: OL. If it is the other way round, the diode is in backwards: redo it.",
        "Slide the sleeve over the diode and both joints. Shrink.",
        "Strip 3 mm and tin both free ends, ready for their pads.",
    ]))
    left += call("note", "Why the band faces the power board", "LBO idles at battery voltage (up to 4.2 V). The brain's pin must never see more than 3.3 V. "
                 "The diode only lets the brain's pin be pulled <i>down</i> when the battery is low, and blocks the battery voltage the rest of the time.")
    right = card("W8 · the click lead (resistor, then capacitor)", steps([
        "Cut two pieces of orange wire: <b>60 mm</b> (brain side) and <b>80 mm</b> (earbud side). Flag the 60 mm piece “27”.",
        "Take one resistor (bands brown, black, red, gold) and one <b>small</b> capacitor (10 µF printed on the can). Find the capacitor's long leg (+). The pale stripe marks the other leg (–).",
        "Form the legs of both parts (bend 2 mm or more from the body). Hook one resistor leg to the capacitor's <b>long + leg</b>, squeeze, solder." + ref("T5"),
        "Slide the 4.8 × 30 mm sleeve onto the 60 mm “27” wire and the 6.4 × 35 mm sleeve onto the 80 mm wire. Park each at the far end of its wire. (The narrow sleeve cannot pass the capacitor, so it comes from the resistor's side.)",
        "Splice the 60 mm “27” wire to the resistor's free leg.",
        "Splice the 80 mm wire to the capacitor's short (–) leg.",
        "Meter on ohms across the resistor's two joints: 0.95 to 1.05 kΩ.",
        "Slide the 4.8 mm sleeve along the “27” wire until it covers the resistor and its two joints. Shrink.",
        "Slide the 6.4 mm sleeve over the capacitor, overlapping the first sleeve by 5 mm and lapping 5 mm onto the 80 mm wire. Shrink.",
        "Strip 3 mm and tin the “27” end. Leave the 80 mm end un-stripped for now: it goes to the earbud socket in step 4.",
    ]))
    right += call("warn", "Capacitor direction", "Order from the brain: pad 27 → resistor → capacitor <b>+</b> … capacitor <b>–</b> → earbud socket. A capacitor fitted backwards slowly fails.")
    body = cols("c2", left, right)
    page("2A", "Bench harnesses: the two in-line leads", "No boards yet. Make the two leads that have parts in the middle, and test each before its sleeve goes on.", body, "Step 2 · solder on the bench")


def s2b():
    left = card("W3 and W5 · a fuse in each red wire", steps([
        "Cut red wire: two <b>40 mm</b> pieces (power-board side), one <b>50 mm</b> (to the brain), one <b>200 mm</b> (to the USB-C plug board).",
        "Take the two fuses (yellow discs marked R110). They have no direction.",
        "Form each fuse's legs: bend gently 2 mm below the disc so both point the same way, trim to 10 mm, hook the ends.",
        "<b>Fuse 1 (W3):</b> slide a 9.5 × 30 mm sleeve onto the 50 mm wire. Splice a 40 mm wire to one leg and the 50 mm wire to the other." + ref("T5"),
        "Flag the 50 mm end “BRAIN 5V”.",
        "<b>Fuse 2 (W5):</b> slide a 9.5 × 30 mm sleeve onto the 200 mm wire. Splice the other 40 mm wire to one leg and the 200 mm wire to the other.",
        "Flag the 200 mm end “PLUG VBUS”.",
        "Meter each lead end to end: beep, under 1 Ω.",
        "Slide each sleeve over its fuse and both joints. Shrink: it flattens around the disc. Check no leg shows at either end.",
        "Strip 3 mm and tin the two 40 mm ends (they share the power board's 5V pad) and the “PLUG VBUS” end. Strip the “BRAIN 5V” end 6 mm, twist, and leave it <b>bare</b> for its screw terminal.",
    ]))
    left += call("note", "Why two fuses", "Fuse 1 feeds the brain and the lights. Fuse 2 feeds the touch screen. A fault on one side cannot take the other down.")
    right = card("W5 + W6 · onto the USB-C plug board (C4)", fig(F.padrow(["VBUS", "CC1", "D+", "D-", "GND"], {"VBUS": (RED, "W5 red|from fuse 2"), "GND": (BLK, "W6 black|from power board G")},
                 "USB-C plug board (#5978): the small board with a plug sticking out", 430, "Pad names as printed on your board win over this drawing.")) + steps([
        "Cut black wire <b>240 mm</b> for W6. Flag it “PLUG GND”. Strip 3 mm and tin both ends.",
        "Lay W6 beside the 200 mm red of W5 so their free ends are level. Twist the pair gently, one turn every 20 mm.",
        "Slide three 10 mm bands of 4.8 mm sleeve onto the pair and shrink them 60 mm apart." + ref("T2"),
        "Hold the plug board in the helping hand by its edges, plug pointing away from you.",
        "Red into <b>VBUS</b>, black into <b>GND</b>, from the side away from the plug's tongue. Solder." + ref("T3"),
        "Trim the tails flush. Nothing may stick out on the plug side: it sits against the touch screen.",
        "Look across the five pads at a low angle: CC1, D+ and D- must be clean, with no solder reaching them.",
        "A drop of hot glue over the two wires where they leave the board: this plug gets pulled every time the touch screen comes out.",
    ]))
    right += call("chk", "Check", "Beep from the board's GND pad to the black wire's far end, and from its VBUS pad to the 40 mm red end beyond fuse 2. No beep between red and black.")
    page("2B", "Bench harnesses: fuses and the touch screen's power plug", "Two fused red leads, then the 200 mm pair that crosses into the hood.", cols("c2", left, right), "Step 2 · solder on the bench")


def s2c():
    left = card("W9 to W11 · prepare the talk wire", steps([
        "Take <b>one</b> Grove jumper cable (big 4-pin plug one end, four black pin sockets the other). The other four stay in the bag.",
        "Meter first: push a fine wire or a pin into each black pin socket in turn and find which hole of the <b>Grove plug</b> it beeps to. Hold the plug with its latch bump up, wires toward you. "
        "Write the four colours here in plug order: 1 ____ 2 ____ 3 ____ 4 ____",
        "Expected (M5's page): yellow and white are the two signals, red is 5 V, black is ground. Makers differ: your meter wins.",
        "Cut the four black pin sockets off, as close to them as you can, so the cable keeps its full 200 mm.",
        "<b>Red:</b> cut it 30 mm shorter than the others. Slide a 1.5 × 15 mm sleeve over its end, 10 mm past the tip. Shrink, and pinch the hot overhang flat with pliers. Fold it back along the cable.",
        "Strip 3 mm from yellow, white and black. These are hair-thin: smallest stripper notch. Twist and tin." + ref("T1"),
        "Slide one 10 mm band of 4.8 mm sleeve over all four wires and shrink it 25 mm from the cut ends. It holds the capped red and keeps the three working wires together.",
    ]))
    left += call("warn", "The red wire is never connected", "The touch screen gets its power through its USB-C plug. If the Grove red also reached 5 V, two supplies would be joined. Cap it, fold it, leave it.")
    right = card("The brain · five small pads", fig(F.padrow(["G", "3V", "14", "27", "25", "26"],
                 {"G": (BLK, "black|talk wire W11"), "14": (GRY, "grey|W7 diode lead"), "27": (ORG, "orange|W8 click lead"), "25": (YEL, "yellow|talk W9"), "26": (WHT, "white|talk W10")},
                 "The brain's six small pads (names are printed beside them: check each)", 440, "3V stays empty. The green terminal block gets no solder at all (step 4C).")) + steps([
        "Hold the brain in the helping hand by its edges, parts side up, USB-C on your left.",
        "Find the six pads and read their printed names. They may be printed on the underside, where left and right are mirrored: turn the board over and check each one before you solder it.",
        "All five wires enter from the <b>top</b> and are soldered <b>underneath</b>." + ref("T3"),
        "Order, lowest wire first so each new one does not shade the last: <b>G</b> (black talk wire), <b>14</b> (grey, the brain-side end of W7), <b>27</b> (orange, the “27” end of W8), <b>25</b> (yellow), <b>26</b> (white).",
        "After each one: three seconds still, look, trim, tug.",
        "Trim every tail to under 1.5 mm. The brain sits 4.6 mm above the tray floor.",
        "Look across the row at a low angle: no solder between neighbours. Pads 27, 25 and 26 are next to each other and are the likely place for a bridge.",
        "Add a small dab of hot glue where the three talk wires leave the board: thin wires break at the joint if they flex.",
    ]))
    right += call("chk", "Check", "Beep from each pad's top side to its wire's far end: 14 to the “LBO” end reads about 0.6 V on diode test (through the diode), 27 to the far orange end does not beep (capacitor), "
                  "25 and 26 beep to the Grove plug holes you wrote down. Then neighbour to neighbour along the row: no beep.")
    page("2C", "Bench harnesses: the talk wire and the brain's pads", "Three thin wires from the touch screen, plus the two in-line leads from page 17, land on the brain.", cols("c2", left, right), "Step 2 · solder on the bench")


def s2d():
    left = card("The power board · five pads now, two later", fig(F.padrow(["USB", "Bat", "Vs", "EN", "GND", "LBO", "G", "5V"],
                {"Bat": (RED, "W1 red|holder +"), "GND": (BLK, "W2 black|holder –|(+ tail, 4B)"), "LBO": (GRY, "W7 grey|“LBO” end"), "G": (BLK, "W4 + W6|2 black"), "5V": (RED, "W3 + W5|2 red (fuses)")},
                "Power board (PowerBoost 1000C): the row of 8 pads", 470, "USB and EN are soldered in step 4B. Vs stays empty.")))
    left += steps([
        "Check the battery holder is <b>empty</b>.",
        "Trim the holder's red and black leads to about 80 mm (or your string measurement). Strip 3 mm, twist, tin. These are W1 and W2.",
        "Cut black wire ≈ 90 mm for <b>W4</b>. Flag it “BRAIN G”. Strip one end 3 mm and tin; strip the other 6 mm, twist, leave bare for its screw terminal.",
        "Hold the power board by its edges, parts side up, pad row toward you. Read the eight printed names.",
        "<b>Bat</b> ← holder red (W1). Solder underneath." + ref("T3"),
        "<b>LBO</b> ← the grey “LBO” end of W7.",
        "<b>G</b> ← two blacks together: W4 and W6 (“PLUG GND”). Dry-fit the pair in the hole first. If tight, use a pigtail." + ref("T3 · two in one pad"),
        "<b>5V</b> ← two reds together: the two 40 mm fuse leads (W3, W5).",
        "<b>GND</b> ← holder black (W2). <b>Leave room:</b> the ground tail joins this pad in step 4B. Solder W2 now with the least solder that makes a good joint.",
        "Trim all tails under 1.5 mm. Look along the row at a low angle for bridges. <b>Bat</b> next to <b>USB</b>, and <b>G</b> next to <b>5V</b>, are the ones that matter.",
    ])
    right = card("What is on the bench now", "<p>One harness: the power board in the middle, with the battery holder, the brain (through W7), the two fused reds, the plug board on its 200 mm pair, "
                 "and the talk wire hanging off the brain. The click lead's 80 mm tail, “BRAIN 5V” and “BRAIN G” are loose ends.</p>", True)
    right += call("chk", "Check before going on (no cell fitted)", "<b>1.</b> Power board <b>5V</b> pad to <b>G</b> pad: no steady beep. "
                  "<b>2.</b> <b>Bat</b> to <b>GND</b>: no beep. <b>3.</b> <b>5V</b> pad to the “BRAIN 5V” end: beep (through fuse 1). "
                  "<b>4.</b> <b>5V</b> pad to the plug board's VBUS pad: beep (through fuse 2). <b>5.</b> <b>G</b> pad to the plug board's GND pad: beep. "
                  "<b>6.</b> <b>Bat</b> to <b>5V</b>: no beep.")
    right += card("Order that keeps it manageable", "<p>You made the in-line leads first, then soldered them to the brain, then did the power board last. "
                  "That way the boards were not tethered to each other while you worked on small pads.</p>"
                  "<p>From here on, carry the harness by the boards, never by a wire. Lay it in a tray lid or a shoebox until step 4.</p>", True)
    right += call("warn", "Still no cell", "The holder is now wired to the charger board. A cell pushed in at this point powers bare, loose wire ends lying on the bench.")
    right += call("tip", "Clean now", "This is the last time both boards are easy to reach. Wipe off rosin flux with isopropyl alcohol and a cotton bud, and shake both boards over the bin.")
    page("2D", "Bench harnesses: the power board", "Everything made so far meets here. The power board is soldered last.", cols("c11", left, right), "Step 2 · solder on the bench")


# ====================================================================================================== steps 3-4
def s3():
    left = card("Glue the tray to the steel", steps([
        "Only after the dry fit passed (build guide page 9).",
        "Wipe the painted plate and the tray's underside with isopropyl alcohol. Let them dry.",
        "Scuff the tray's underside lightly with 240-grit paper, then wipe again. Epoxy grips a keyed surface.",
        "Mix 5-minute epoxy on scrap card for a full 30 seconds: equal parts, until the streaks are gone.",
        "Spread a thin, even film on the tray's underside. Keep 3 mm back from the edges so it does not squeeze out.",
        "Lower the tray onto the plate, slide it until all four edges are flush, and press.",
        "Clamp lightly or put a book on it. Wipe any squeeze-out now with alcohol.",
        "Leave it <b>1 hour</b> before loading it, whatever the tube says.",
    ]))
    mid = card("Feet", steps([
        "When the epoxy has set, turn the base over.",
        "Wipe the four corners with alcohol.",
        "Stick one foot 8 to 10 mm in from each corner. Press each for ten seconds.",
    ]))
    mid += card("Magnets into the hood", steps([
        "Turn the hood upside-down. Find the two round pockets: back-left and front-right (as the hood sits in use).",
        "Push each magnet in dry first. It should go all the way to the top of its pocket.",
        "Take them out. One small drop of epoxy in each pocket.",
        "Push each magnet in until it stops. Either face up: they grip steel, not each other.",
        "Wipe away any epoxy on the hood's bottom edge. That edge has to sit flat on the steel.",
        "Let it set with the pockets facing up.",
    ]))
    right = call("warn", "Cannot be undone", "This is the first irreversible step. If anything in the dry fit was doubtful, sort it out before mixing glue.")
    right += call("note", "Hood revised 2026-11-13", "The first printed hood showed the glance screen off-centre and too deep behind its window. The corrected hood "
                  "(<b>prints/balafon_hybrid_hood_PETG.stl</b>) centres the window on the lit area and seats the screen closer. "
                  "<b>Glue the magnets into the hood you will keep.</b> The touch screen's mount is unchanged. Everything in the tray is unaffected.")
    right += call("tip", "While the glue sets", "Fit the end-wall sockets into a scrap of card with holes, or just study page 22. Nothing can go in the tray for an hour.")
    page("3", "The base: first glue", "Tray onto the steel plate, feet, and the hood's two magnets.", cols("c3", left, mid, right), "Step 3")


def s4a():
    left = card("1 · Power button", steps([
        "Unscrew its nut. From <b>outside</b>, push the button through the big keyed hole (high, toward the back). The flats line up one way only.",
        "From inside, run the nut on by hand.",
        "Tighten the nut with the socket, holding the bezel outside with your thumb. Firm, not hard: the wall is plastic.",
        "Do this one first. The socket wrench needs the space where the splitter will sit.",
    ]))
    left += card("2 · Lights socket", steps([
        "Take off its nut and flat washer.",
        "From <b>outside</b>, push it through the D-shaped hole with the <b>flat side down</b>. The latch then faces up.",
        "Inside: washer, then nut. 9/16 inch socket on an extension. Firm.",
        "Look inside: the three cups face into the box, and pin 2 is the one nearest the flat.",
    ]))
    mid = card("3 · Earbud socket", steps([
        "Unscrew its nut and take off the washer. Leave the black O-ring on the body.",
        "From <b>inside</b>, push the threaded nose out through the round hole. The body and O-ring stay inside.",
        "Turn the body so its three lugs point up, where the iron can reach them.",
        "Outside: washer, then nut. Finger-tight plus an eighth of a turn with the 1/2 inch spanner.",
        "One small dab of CA glue on the nut's thread only. No thread-lock: it attacks PETG.",
    ]))
    mid += call("note", "Reading the wall", "Seen from outside the right end: the power button is high at the back, the charging port low at the back, the lights socket is the upper of the front pair, the earbud socket the lower.")
    right = card("4 · Charging port (screws from inside)", steps([
        "This is the long black board with an upright USB-C <b>socket</b>. Not the small one with a plug.",
        "If four small printed posts stand behind where the board goes, trim them off flush with the cutters. They block the board.",
        "Solder its two wires and the surge diode <b>first</b>, on the bench: page 23, panel 5. It is far easier than soldering in the tray.",
        "From inside, push the socket's metal shell straight out into the wall's sleeve until the board sits flat on its four spacers.",
        "Four <b>M2 × 12</b> pan-head screws go in from inside: through the board, the spacer and the wall.",
        "Outside, drop an M2 nut into each round recess and hold it with a fingertip while you turn the screw.",
        "Snug each one in turn, then a final quarter turn each, crossing corner to corner. Stop when the board stops moving: over-tightening bends it.",
        "Push a USB-C cable in and pull it out. The board must not move either way.",
    ]))
    right += call("chk", "Check", "All four sockets are tight and square. Nothing rattles. The button clicks in and out.")
    page("4A", "Tray: fit the end-wall sockets", "In this order. The power button's nut needs space that later parts fill.", cols("c3", left, mid, right), "Step 4 · fill the tray")


def s4b1():
    left = card("5 · Charging port: two wires and the surge diode", fig(F.fig_usbport()) + steps([
        "Do this on the bench, before the board is screwed into the wall (page 22, panel 4).",
        "Cut red wire ≈ 120 mm for <b>W15</b>, flag it “USB”. Cut black ≈ 70 mm, flag it “BUNDLE”. Strip 3 mm and tin one end of each.",
        "Hold the board by its edges. Find <b>VBUS</b> and <b>GND</b> by their printed names.",
        "Both wires enter from the board's <b>back</b> (the side away from the socket) and are soldered on the socket side." + ref("T3"),
        "Red into VBUS, black into GND. Trim tails flush: this face sits 7 mm from the wall.",
        "Take the surge diode (the larger one, plastic body, 7 mm long). Find its band.",
        "Form its legs as a hairpin to reach the two neighbouring pads, a 1.5 × 8 mm sleeve on each leg, <b>band to VBUS</b>." + ref("T8"),
        "Tack each leg onto its pad on the <b>back</b> of the board, beside the wire, body lying flat against the board between the wires.",
        "Check nothing stands more than 3 mm off the back of the board.",
    ]))
    left += call("chk", "Check", "Diode test: red probe on GND, black on VBUS: about 0.6 V. Swapped: OL. Then fit the board in the wall (page 22).")
    right = card("6 · Power button: C and NC", fig(F.fig_switch()) + steps([
        "Cut grey wire ≈ 130 mm for <b>W16</b>, flag it “EN”. Cut black ≈ 70 mm, flag it “BUNDLE”.",
        "Slide a 3.2 × 12 mm sleeve onto each. Park them 50 mm back.",
        "Strip 6 mm from one end of each, twist, tin lightly.",
        "Read the letters moulded on the button's body. The middle row is <b>C, NO, NC</b>.",
        "Grey onto <b>C</b>: through the eye, hook, squeeze, solder." + ref("T7"),
        "Wait 20 seconds for the button to cool.",
        "Black onto <b>NC</b>, the same way.",
        "Tug both. Push each sleeve down over its tab to the button's body. Shrink, shielding the tray wall from the hot air with a piece of card.",
        "Leave <b>NO</b> and the four outer tabs empty.",
    ]))
    right += call("chk", "Check", "Button <b>out</b>: grey to black beeps. Button <b>pressed in</b>: no beep. If it is the other way round, the black is on NO: move it.")
    right += call("note", "How it switches", "The power board is on unless its EN pad is held to ground. Button out joins C to NC, which grounds EN: off. Pressed in lets go: on.")
    page("4B", "Tray: wire the charging port and the power button", "The sockets' own wires. Each ends in a loose “BUNDLE” black for the ground bundle on page 25.", cols("c2", left, right), "Step 4 · fill the tray")


def s4b2():
    left = card("7 · Earbud socket: the click lead and its ground", steps([
        "Bring the harness from step 2 to the tray and lay the power board and brain near their posts, not screwed down yet.",
        "Cut black wire ≈ 70 mm, flag it “BUNDLE”. Slide a 3.2 × 12 mm sleeve on, park it. Strip 6 mm, twist, tin.",
        "Find the earbud socket's <b>long lug with a hole</b>. Meter it against the threaded nose outside: it must beep. That is the sleeve lug.",
        "Black onto the long lug: hook, squeeze, solder." + ref("T7"),
        "Take the click lead's 80 mm orange tail. Lay it along its route from the brain to the socket, add slack, and trim.",
        "Slide a 4.8 × 15 mm sleeve onto it, park it. Strip <b>12 mm</b>, twist, tin.",
        "Thread the bare end through the first short lug's eye, across, and hook it into the second short lug. Squeeze both.",
        "Solder both short lugs. Twenty seconds' rest between the three lugs: the body is plastic.",
        "Tug both wires. Sleeve the long lug. Slide the 4.8 mm sleeve over the pair of short lugs. Shrink, with card shielding the wall.",
    ]))
    left += call("chk", "Check", "Plug earbuds or any 3.5 mm cable into the socket. Beep from the orange wire's joint to the plug's <b>tip</b> and to its <b>first ring</b>. "
                 "Beep from the black “BUNDLE” wire to the plug's <b>sleeve</b> (the part nearest the cable). No beep between orange and black.")
    right = card("8 · Lights socket: three cups", fig(F.fig_tb3m()) + steps([
        "Cut ≈ 80 mm each of red (<b>W12</b>), blue (<b>W13</b>) and black (<b>W14</b>). Flag them 2, 3 and 1.",
        "Slide a 2.4 × 10 mm sleeve onto each, parked 50 mm back.",
        "At the socket end, strip 3 mm and tin thinly. At the other end, strip 6 mm, twist, and leave bare for the screw terminals.",
        "Read the numbers moulded beside the cups. With the flat down and seen from inside: <b>3</b> top-left, <b>1</b> top-right, <b>2</b> at the bottom.",
        "Plug the lights plug (or its bare insert) into the socket from outside, to hold the pins steady.",
        "Bottom cup first: <b>pin 2 ← red</b>. Fill the cup, re-melt, wire in, hold five seconds." + ref("T6"),
        "<b>Pin 3 ← blue</b> (top-left).",
        "<b>Pin 1 ← black</b> (top-right).",
        "Tug each. Push the three sleeves down to the socket's body. Shrink, shielding the wall.",
        "Twist the three wires gently together and add one 10 mm band of 4.8 mm sleeve 30 mm from the socket.",
    ]))
    right += call("chk", "Check", "From outside, probe the socket's holes: each wire's bare end beeps to its own pin and to no other. Pin 2 (red) to pin 1 (black): no beep.")
    page("4B", "Tray: wire the earbud socket and the lights socket", "Lugs on the left, cups on the right. Work with card between the iron and the tray wall.", cols("c2", left, right), "Step 4 · fill the tray")


def s4b3():
    left = card("9 · The ground bundle (W17)", steps([
        "You now have three black wires flagged “BUNDLE”: from the charging port's GND, the button's NC, and the earbud socket's long lug.",
        "Lay the power board on its four posts (no screws yet) so you can see where its pad row sits.",
        "Bring the three blacks together at a point about 30 mm from the power board's GND pad, each with a little slack. Trim all three to end there.",
        "Cut a black tail ≈ 100 mm. Slide a 4.8 × 30 mm sleeve onto it. Park it at the far end.",
        "Strip 12 mm from all four. Twist the three together, wrap the tail round, solder until it flows right through, cool." + ref("T8"),
        "Tug each of the four wires in turn.",
        "Slide the sleeve over the joint and shrink it.",
        "Trim the tail so it reaches the power board's <b>GND</b> pad with slack. Strip 3 mm and tin.",
    ]))
    left += call("note", "Why a bundle", "All three could go to the power board's ground separately, but a board pad takes two wires at most. The bundle turns three into one.")
    mid = card("10 · Three last pads on the power board", steps([
        "Lift the power board off its posts and hold it in the helping hand, pad row up. The wires already on it stay attached: support them so they do not hang on their joints.",
        "<b>USB</b> ← red W15 (“USB”) from the charging port." + ref("T3"),
        "<b>EN</b> ← grey W16 (“EN”) from the button.",
        "<b>GND</b> ← the bundle's tail, beside the holder's black. Heat the existing joint, pull W2 slightly aside with tweezers, feed the tail in, add a little solder, hold still. "
        "If the hole will not take both, wrap the tail's bare end round W2's joint on the underside and solder it there.",
        "Trim tails under 1.5 mm.",
        "Low-angle look along all eight pads: Vs is empty, seven are soldered, no bridges.",
    ]))
    mid += call("warn", "Hot air and the tray", "From here on the wiring is inside the printed tray. PETG softens at 80 °C. Lift each joint clear of the tray before shrinking its sleeve, or shield the tray with card.")
    right = call("chk", "The big check (no cell, nothing plugged in)", "<b>1.</b> Lights socket pin 2 to pin 1: no steady beep. <b>2.</b> Power board 5V to G: no steady beep. "
                 "<b>3.</b> Charging port's GND pad (back of its board) to the power board's GND pad: beep. <b>4.</b> Earbud plug's sleeve to the GND pad: beep. "
                 "<b>5.</b> Button out: EN pad to GND pad beeps. Button in: no beep. <b>6.</b> Charging port VBUS pad to power board USB pad: beep. "
                 "<b>7.</b> USB pad to GND pad: no beep either way round (the surge diode shows about 0.6 V one way on diode test, and that is correct).")
    right += card("If a check fails", "<p>Do not go on. A beep where there should be none is nearly always a solder bridge between neighbouring pads or a stray strand: "
                  "look at the row with a magnifier at a low angle. No beep where there should be one is a cold joint or a wire in the wrong pad: "
                  "follow the wire by its flag and re-make the joint (page 15).</p>", True)
    page("4B", "Tray: the ground bundle and the last three pads", "The sockets join the harness. After this page every soldered joint inside the box is finished.", cols("c3", left, mid, right), "Step 4 · fill the tray")


def s4c():
    left = card("11 · Boards down", steps([
        "<b>Battery holder:</b> scuff its underside, wipe with alcohol. A thin film of epoxy, then set it between its two rails in the front bay. No cell. Weight it for ten minutes.",
        "<b>Power board:</b> onto its four posts, its unused micro-USB socket toward the left wall. Four short screws (2.2 × 6.5). Start each by hand a full turn before using the driver, so it cuts its own thread straight.",
        "Tighten until the head touches the board, then stop. These screws cut into plastic: one turn too many strips the post.",
        "<b>The brain:</b> slide its green terminal-block end under the two printed lips, lower the other end onto its post, one short screw.",
        "<b>Splitter:</b> onto its three posts, sockets up, three short screws.",
    ]))
    left += card("12 · The brain's screw terminals", steps([
        "<b>G</b> ← two blacks: W4 (“BRAIN G”) + W14 (from lights pin 1). Twist the two bare ends together, or ferrule them." + ref("T9"),
        "<b>32</b> ← blue W13 (from lights pin 3).",
        "<b>5V</b> ← two reds: W3 (“BRAIN 5V”) + W12 (from lights pin 2).",
        "<b>33</b> stays empty.",
        "Tug each of the five wires. Look end-on for stray strands.",
    ]))
    mid = card("13 · The one plug-in cable", steps([
        "Take a <b>100 mm</b> four-wire plug-in cable (C1).",
        "One end into the brain's small four-pin socket. The plug only fits one way up: do not force it. It clicks home.",
        "The other end into the splitter's <b>middle</b> socket (socket 3).",
        "Sockets 1 and 4 stay free. Sockets 2 and 5 are for the hood (page 28).",
    ]))
    mid += card("14 · Dress the wires", steps([
        "Lay every wire flat along the tray floor or the walls. Nothing crosses the top of the battery holder: the cell lifts out there.",
        "Nothing lies on the tray's rim: the hood lands on it.",
        "Gather wires that run together and tie them with small zip ties, snug but not biting into the insulation. Snip the tails flush, with the cutter's flat side against the tie's head, so no sharp stub is left.",
        "Tie the bundle to the tie-off slots in the end wall with a hook-and-loop strap.",
        "Each wire should have a small relaxed curve where it leaves a joint. A wire pulled tight will fail at the solder.",
        "Coil the talk wire and the USB-C plug lead loosely at the back-left. They wait there for the hood.",
        "Take every tape flag off, except the two on the coiled leads.",
    ]))
    right = call("chk", "Check", "<b>1.</b> Brain 5V terminal screw to power board 5V pad: beep. <b>2.</b> Brain G terminal to power board G pad: beep. "
                 "<b>3.</b> Brain 5V terminal to G terminal: no steady beep. <b>4.</b> Brain 32 terminal to lights socket pin 3: beep. "
                 "<b>5.</b> Turn the tray over and shake it gently over the bench. Nothing should fall out or rattle.")
    right += card("The finished tray", "<p>Battery holder at the front. Power board back-left, the brain to its right, the splitter raised behind them. "
                  "Four sockets in the right end wall. Two leads coiled back-left. No bare metal visible anywhere except the pads' own solder cones and the screw heads.</p>", True)
    right += call("tip", "Photograph it", "Take a clear photo from above before the hood goes on. When something needs tracing later, the photo saves opening the box.")
    page("4C", "Tray: boards down, terminals, tidy", "Screws, the three clamped pairs, one plug-in cable, and wire dressing.", cols("c3", left, mid, right), "Step 4 · fill the tray")


# ====================================================================================================== steps 5-8
def s5():
    left = call("note", "Touch screen mount", "The printed rails touch only the edges of the touch screen's back cover and stand about 4.6 mm behind it at the screw holes. "
                "That is as designed, and it is being fitted by hand on the bench: pack or adapt as needed so the screen ends up flush and cannot be pushed inward.")
    left += card("1 · Touch screen", steps([
        "Hood face-down on a soft cloth. You are looking at its inside, so left and right are swapped: the touch screen's pocket is on your right.",
        "If the microSD slot will be out of reach (dry-fit check 7), put a formatted card in now. 16 GB at most.",
        "Lower the touch screen into its pocket from the outside face, screen flush with the slope, its two ports facing the middle of the hood. The talk port (red, four pins) is the one nearer the back wall.",
        "Fix it with its two front-corner screws into its own threaded inserts. Snug only: they are small metal threads in a plastic case.",
        "The two stock screws in its back corners stay in.",
    ]))
    mid = card("2 · Glance screen", steps([
        "Peel the protective film off the glass.",
        "Hold the board by its edges, glass toward the hood's window, long side left to right.",
        "Set it on its four small posts. The glass faces the window; it does not have to enter it.",
        "Four tiny screws (1.6 × 5). These posts are 3 mm wide: stop the instant the head touches the board.",
        "Plug a <b>200 mm</b> plug-in cable (C3) into its <b>up-slope</b> socket, the one nearer the back wall. Flag the free end “5”.",
    ]))
    mid += card("3 · Dial", steps([
        "Board on its four posts, shaft out through the hole in the slope.",
        "Four short screws (2.2 × 6.5), driven with the long PH0 × 75 driver through the four openings in the hood's back wall.",
        "Plug the other 200 mm cable (C2) into its <b>down-slope</b> socket. Flag the free end “2”.",
        "Turn the hood right way up. Push the knob onto the shaft, flat to flat.",
    ]))
    right = card("Handling plug-in (JST-SH) plugs", "<ul><li>They are tiny and keyed. Look for the two small ridges on one face and match them to the socket.</li>"
                 "<li>Push with a fingernail on the plug's body until it sits flush. No tools.</li>"
                 "<li>To unplug, pull the <b>plug body</b> with tweezers or nails, straight out. Never pull the wires: they come out of the plug.</li></ul>", True)
    right += call("chk", "Check", "Each board sits flat with no rock. The dial turns and clicks when pressed. Both cables are in the sockets named above: the other socket on each board stays empty.")
    page("5", "Load the hood", "Three parts, ten screws, two cables. No soldering.", cols("c3", left, mid, right), "Step 5")


def s6():
    left = card("Four plugs", steps([
        "Stand the hood behind the tray, tipped back on its back wall, close enough for the cables to reach without stretching.",
        "Cable flagged “2” (from the dial) → splitter socket <b>2</b>.",
        "Cable flagged “5” (from the glance screen) → splitter socket <b>5</b>.",
        "The talk wire's Grove plug → the touch screen's talk port (red). It is keyed and clicks.",
        "The USB-C plug board → the touch screen's USB-C port. Support the touch screen from the front with a finger while you push.",
        "Take the flags off.",
    ]))
    mid = card("Close it", steps([
        "Check the four cables fall into the open space behind the battery holder, not across the cell or the rim.",
        "Lower the hood slowly, front edge last, watching the seam all the way round and the end wall.",
        "If you feel any springiness before the magnets grab, a cable is trapped. Lift and look.",
        "The magnets pull it down onto the steel with a click.",
        "Open it again: lift at the <b>front-left</b> corner (no magnet there), then tip back.",
        "Open and close it twice more. Every cable should fold away on its own and none should be tight when the hood is fully back.",
    ]))
    right = call("chk", "Check", "With the hood tipped fully back, each of the four cables still has a visible curve of slack. Closed, the hood sits flat all round with an even gap.")
    right += call("tip", "If a cable keeps getting trapped", "Give it a home: a small zip-tie loop on the tray floor that the cable passes through, or a 10 mm sleeve band tying two cables together so they fold as one.")
    page("6", "Join the halves and close", "Four plugs, then lower the hood.", cols("c3", left, mid, right), "Step 6")


def s7():
    left = card("Before the cell goes in", steps([
        "Hood tipped back. Button <b>out</b>. Nothing plugged into the charging port.",
        "Meter on beep. Power board <b>5V</b> pad to <b>G</b> pad: no steady beep.",
        "<b>Bat</b> pad to <b>GND</b> pad: no beep.",
        "Look at the cell: the raised button is <b>+</b>. Look in the holder: + and – are moulded inside it. The + end is the flat contact, away from the spring.",
        "Meter the cell on DC volts: 3.0 to 4.2 V. Below 3.0 V, charge it elsewhere first.",
    ]))
    left += call("warn", "Lithium cell", "Never let the two ends of the cell touch the same piece of metal. Keep tools off the bench while the cell is loose. If the cell or any wire gets hot, take the cell out at once.")
    mid = card("Power up, one stage at a time", steps([
        "Push the cell in, + as marked. <b>Expect: nothing lights.</b> If something does, button is in or EN is not grounded: take the cell out.",
        "Wait ten seconds with a fingertip on the power board. It must stay cold.",
        "Meter on DC volts. Bat pad to GND pad: the cell's voltage.",
        "Press the button <b>in</b>. Expect: the power board's blue light, the brain's light, the touch screen boots.",
        "Brain <b>5V</b> terminal to <b>G</b> terminal: <b>5.0 to 5.2 V</b>.",
        "Lights socket, from outside: pin 2 (+) to pin 1 (–): 5.0 to 5.2 V.",
        "Brain pad <b>14</b> to a G pad, with the brain's software running: high (close to 3.3 V). It drops below 0.8 V only when the cell is nearly flat.",
        "Plug a USB-C charger into the charging port. Expect: the power board's charge light comes on.",
        "Button out. Everything goes dark. Unplug the charger. Close the hood.",
    ]))
    right = card("If something is wrong", table(("You see", "Look at"), [
        ("Nothing at all with the button in", "Cell direction · W1/W2 joints · EN: is it stuck to ground? (button wiring, page 23)"),
        ("Lights up with the button <b>out</b>", "W16 on the wrong tab, or the ground bundle's NC wire is open"),
        ("Power board blue, brain dark", "Fuse 1 lead (W3) · the brain's 5V and G terminals"),
        ("Brain on, touch screen dark", "Fuse 2 lead (W5/W6) · the USB-C plug fully home"),
        ("5 V reads under 4.8 V", "A short or heavy load: button out, cell out, re-do the page 25 checks"),
        ("Anything warm", "Cell out <b>now</b>. Re-do every “no beep” check"),
        ("Charge light stays off", "W15 (port VBUS → USB pad) · surge diode backwards (it shorts the charger)"),
    ]))
    right += call("chk", "Rule", "Change one thing, then test again. And always: button out, cell out, before the iron comes near.")
    page("7", "First power", "The cell goes in for the first time. Do each line in order and stop if one is wrong.", cols("c3", left, mid, right), "Step 7")


def s8a():
    left = card("A · The plug end (three cups)", steps([
        "Cut the 3-core cable to <b>520 mm</b>.",
        "Unscrew the lights plug (TA3FLX) into its pieces. Slide onto the cable, in this order: the black handle (narrow end first, pointing away from the plug), then the cable clamp. Dry-assemble once without solder to be sure of the order.",
        "Strip <b>12 mm</b> of the cable's outer jacket: score round it lightly with a knife, bend to open the score, pull the slug off. Do not cut into the cores.",
        "If there is a foil or braid shield, twist it into a fourth conductor and treat it as part of the ground core.",
        "Slide a 2.4 × 10 mm sleeve onto each core. Strip each 3 mm, twist, tin thinly.",
        "Read the numbers moulded on the insert's face. <b>Pin 1 ← black (ground). Pin 2 ← red (5 V). Pin 3 ← the third colour (data).</b>",
        "Solder the three cups, hardest to reach first." + ref("T6"),
        "Tug each. Sleeves down over the cups. Shrink.",
        "Slide the clamp up and close it on the <b>outer jacket</b>, not on the cores. Screw the handle on.",
    ]))
    left += call("chk", "Check", "Each pin beeps to its own core at the far end, and to no other.")
    right = card("B · The pod end (splice, capacitor, jacket)", fig(F.fig_stagger()) + steps([
        "Cut one 200 mm pod cable (three wires, small 3-pin plug each end) in half. Keep one half. On it: <b>red = 5 V, black = ground, white = data</b>. Confirm with the meter against a pod's printed pads.",
        "<b>First</b>, slide onto the 3-core cable: a 12.7 × 45 mm sleeve, then a 9.5 × 80 mm sleeve (glue-lined if you have it). Push both 150 mm back.",
        "Strip 60 mm of outer jacket. Trim the cores to staggered lengths past the jacket: data 20 mm, red 40 mm, black 60 mm. Trim the pod cable's three wires the opposite way, so each pair meets with the cable ends 60 mm apart.",
        "Slide a 2.4 × 25 mm sleeve onto each core.",
        "Take a <b>big</b> capacitor (1000 µF). Long leg = +. Slip a 1.5 mm sleeve over each leg, leaving 6 mm bare at the tip.",
        "Splice <b>data to white</b>: thin wire wrapped four turns round the tinned core, solder." + ref("T4"),
        "Splice <b>red to red</b>, and wrap the capacitor's <b>+ leg</b> into the same joint before soldering.",
        "Splice <b>black to black</b>, with the capacitor's <b>– leg</b> wrapped in. The capacitor's body lies along the cable, beyond the black splice, toward the pod.",
        "Meter: each plug pin to the pod plug's matching wire beeps; pin 2 to pin 1 gives a short beep that dies away (the capacitor charging).",
        "Sleeve the three splices. On red and black, fold the capacitor leg flat along the wire so the sleeve covers the splice and the leg's entry. Shrink.",
        "Slide the 9.5 mm sleeve over all three splices and 10 mm onto the cable jacket. Shrink from the jacket end. Then slide the 12.7 mm sleeve along over it and on over the capacitor, overlapping the first sleeve by 5 mm. Shrink.",
    ]))
    page("8A", "The pod lead", "Half a metre of 3-core cable: three cups at the box end, three staggered splices and the big capacitor at the pod end.", cols("c12", left, right), "Step 8 · outside the box")


def s8b():
    left = card("Bench test first", steps([
        "Button out. Latch the lead into the lights socket.",
        "Plug the lead's small plug into one pod's socket marked <b>In</b>.",
        "Link two more pods: <b>Out → In</b>, <b>Out → In</b>.",
        "Button in. With the software loaded, the three pods light. If they stay dark, check In/Out first, then the lead's pin 3.",
        "Button out before plugging or unplugging any pod.",
    ]))
    left += call("warn", "Hot-plugging", "Never plug or unplug pods with the power on. The big capacitor on the lead softens the surge, but the pods' data pins do not like it.")
    mid = card("On the balafon: nothing permanent", steps([
        "<b>No glue on the wood. Nothing screwed. Nothing that cannot be lifted off in a minute.</b>",
        "Pod 1 goes on the <b>smallest blade</b> (blade 12, right end). Pod 12 on the largest.",
        "Tie each pod where the cord crosses its blade (the node, where the blade does not move): a small O-ring or a loop of thread round the cord, not round the blade.",
        "Link each pod's <b>Out</b> to the next pod's <b>In</b> with a 100 mm link, working from small blades to large.",
        "Leave a small curl of slack at every pod. A tight link pulls on the blade and can buzz.",
        "Route the lead from the box's right end, under the instrument's right corner, up to pod 1. Tuck the run into the lashing.",
        "Tap each blade with and without its pod. The pitch and ring should not change. If a blade sounds dull, the pod is off the node: slide it.",
    ]))
    mid += call("tip", "When the layout is settled", "A dab of clear silicone over each pod plug (on the plug, never the wood) stops them working loose.")
    right = card("If pods misbehave", table(("You see", "Look at"), [
        ("All dark", "Lead in pod 1's <b>In</b>? · 5 V at the lights socket · data wire in terminal <b>32</b>, not 33"),
        ("First few light, the rest dark", "The link after the last lit pod: reseat it, or it is Out → Out"),
        ("Flicker or wrong colours far down the chain", "A loose link · the big capacitor's joints on the lead"),
        ("One pod wrong, the rest fine", "Swap it for a spare"),
        ("Colours swapped (red shows green)", "Software setting, not wiring: colour order in the settings file"),
    ]))
    right += card("Then: software", "<p>The software roll-out (load, test, tune) is in the build guide's last page and in ASSEMBLY.md section 10. Nothing on the bench changes for it.</p>", True)
    page("8B", "The pods", "Test three on the bench, then dress all twelve onto the instrument, removably.", cols("c3", left, mid, right), "Step 8 · outside the box")


def joint_finder():
    rows = [
        ("Battery holder leads → power board Bat, GND", "wire into pad", "T3", "2D"),
        ("Fuse legs → red wires (×2 fuses, 4 joints)", "part in line", "T5", "2B"),
        ("Fused reds → power board 5V (2 in one pad)", "wire into pad", "T3", "2D"),
        ("Blacks → power board G (2 in one pad)", "wire into pad", "T3", "2D"),
        ("Reds and blacks → USB-C plug board VBUS, GND", "wire into pad", "T3", "2B"),
        ("Diode legs → grey wires (2 joints)", "part in line", "T5", "2A"),
        ("Grey → power board LBO, brain pad 14", "wire into pad", "T3", "2C, 2D"),
        ("Resistor leg → capacitor leg", "leg to leg, hooked", "T5", "2A"),
        ("Orange wires → resistor, capacitor (2 joints)", "part in line", "T5", "2A"),
        ("Orange → brain pad 27", "wire into pad", "T3", "2C"),
        ("Talk wire yellow, white, black → brain 25, 26, G", "thin wire into pad", "T1, T3", "2C"),
        ("Talk wire red", "cut and capped", "T2", "2C"),
        ("Wires → charging port VBUS, GND", "wire into pad", "T3", "4B"),
        ("Surge diode across VBUS and GND", "part across two pads", "T8", "4B"),
        ("Wires → power button C, NC", "tab with eye", "T7", "4B"),
        ("Wires → earbud socket (3 lugs)", "lug; one wire bridging two", "T7", "4B"),
        ("Wires → lights socket pins 1, 2, 3", "solder cup", "T6", "4B"),
        ("Three blacks → one tail (ground bundle)", "many into one", "T8", "4B"),
        ("Wires → power board USB, EN, GND", "wire into pad", "T3", "4B"),
        ("Five wires → brain 5V, 32, G terminals", "screw clamp, no solder", "T9", "4C"),
        ("3-core cable → lights plug pins 1, 2, 3", "solder cup", "T6", "8A"),
        ("3-core cable → pod cable (3 splices) + big capacitor", "staggered wire to wire", "T4", "8A"),
    ]
    left = card("Every joint in the rig", table(("Joint", "Type", "How", "Step"), rows))
    right = card("Counts", "<p><b>37 soldered joints</b> inside the box, <b>3 screw clamps</b> holding 5 wires, and <b>6 soldered joints</b> on the pod lead. "
                 "About <b>30 sleeves</b>. A careful first-timer should allow three evenings: techniques and step 2, then steps 3 and 4, then the rest.</p>", True)
    right += card("Sources (read 2026-11-12)", "<ul class='small'>"
                  "<li>NASA Workmanship Standards pictorial reference, sections 407 (splices), 615 (solder cups), 616 (service lead splices): workmanship.nasa.gov. Sleeve overlap 5 mm min; insulation gap one to two wire diameters; conductors mechanically secure before soldering.</li>"
                  "<li>Altech ferrule data sheet and the Crimp Academy ferrule guide: tinned strands must not go under screw clamps (solder cold-flows).</li>"
                  "<li>Switchcraft TB_M rev S and TA_FX rev H (mini-XLR pin numbers), 35RM3 rev A (earbud socket lugs).</li>"
                  "<li>E-Switch PVB3 data sheet (C / NO / NC tabs).</li>"
                  "<li>Adafruit product pages #2465 (PowerBoost 1000C pads), #6314, #5993, #5978, #4741, #5880; RiTdisplay P22102 OLED panel sheet.</li>"
                  "<li>M5Stack CoreS3 SE page and size drawing; Bourns MF-R data sheet.</li>"
                  "<li>Wiring and order of work: this project's ASSEMBLY.md (2026-11-12).</li></ul>")
    right += call("note", "Still to confirm on the bench", "Wire lengths (string test) · the Grove cable's colour order (meter) · pad names on your own boards (read the print) · "
                  "how the touch screen is finally held in its pocket (fitted by hand).")
    page("REF", "Joint finder and sources", "Find any joint, see which technique makes it and which step it belongs to.", cols("c21", left, right), "Reference", "k")
