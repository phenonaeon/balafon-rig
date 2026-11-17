"""SVG figures for the bench booklet. Every function returns an <svg> string. Schematic line art, drawn to explain
a hand movement, not to scale."""

INK, MUTE, LINE = "#1F2430", "#5B6472", "#9AA3B2"
RED, BLK, YEL, WHT, BLU, GRN, ORG, PUR, GRY = "#D7263D", "#22252B", "#F2B705", "#FFFFFF", "#2F6FDE", "#2E9E5B", "#E8833A", "#7B4FD6", "#8C95A3"
CU, TIN, SOLDER, PCB, GOLD = "#C8763A", "#C9CED6", "#B9C0CA", "#1F4FB8", "#D8B45A"
SHRINK, PAPER, PANEL, OKG, BADR, IRON = "#3A3F4B", "#FFFFFF", "#F4F6F9", "#2E9E5B", "#D7263D", "#7A8494"


def svg(w, h, body, cls="fig"):
    return ('<svg class="%s" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">%s</svg>'
            % (cls, w, h, body))


def R(x, y, w, h, fill=PAPER, stroke=INK, sw=1.2, rx=0, extra=""):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" stroke="%s" stroke-width="%.1f" %s/>' % (x, y, w, h, rx, fill, stroke, sw, extra)


def C(x, y, r, fill=PAPER, stroke=INK, sw=1.2):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, r, fill, stroke, sw)


def E(x, y, rx, ry, fill=SOLDER, stroke=INK, sw=1.0):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, rx, ry, fill, stroke, sw)


def L(x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None, cap="round"):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="%s"%s/>' % (x1, y1, x2, y2, stroke, sw, cap, d)


def PL(pts, fill="none", stroke=INK, sw=1.2, close=False, join="round"):
    d = "M" + " L".join("%.1f %.1f" % p for p in pts) + (" Z" if close else "")
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="%s" stroke-linecap="round"/>' % (d, fill, stroke, sw, join)


def PATH(d, fill="none", stroke=INK, sw=1.2):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>' % (d, fill, stroke, sw)


def T(x, y, s, size=10, anchor="start", fill=INK, bold=False, italic=False):
    return '<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="%s" fill="%s"%s%s>%s</text>' % (
        x, y, size, anchor, fill, ' font-weight="700"' if bold else "", ' font-style="italic"' if italic else "", s)


def note(x, y, lines, size=9.5, anchor="start", fill=MUTE, lh=11.5, bold_first=False):
    return "".join(T(x, y + i * lh, s, size, anchor, INK if (bold_first and i == 0) else fill, bold_first and i == 0) for i, s in enumerate(lines))


def lead(x1, y1, x2, y2, text, anchor="start", sub=None, size=9.5):
    """Leader: dot at the thing (x1, y1), line to the label at (x2, y2)."""
    o = L(x1, y1, x2, y2, MUTE, 0.9) + C(x1, y1, 1.8, INK, INK, 0)
    dx = 4 if anchor == "start" else -4 if anchor == "end" else 0
    o += T(x2 + dx, y2 + 3.5, text, size, anchor, INK, True)
    if sub:
        o += T(x2 + dx, y2 + 14.5, sub, size - 0.8, anchor, MUTE)
    return o


def arrow(x1, y1, x2, y2, stroke=INK, sw=1.4):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = 6
    p1 = (x2 - h * math.cos(a - 0.45), y2 - h * math.sin(a - 0.45))
    p2 = (x2 - h * math.cos(a + 0.45), y2 - h * math.sin(a + 0.45))
    return L(x1, y1, x2, y2, stroke, sw) + PL([p1, (x2, y2), p2], stroke, stroke, 1, True)


def dim(x1, x2, y, text, up=True):
    t = y - 5 if up else y + 12
    return (L(x1, y, x2, y, MUTE, 0.9) + L(x1, y - 4, x1, y + 4, MUTE, 0.9) + L(x2, y - 4, x2, y + 4, MUTE, 0.9)
            + T((x1 + x2) / 2, t, text, 9, "middle", MUTE, True))


def stage(x, y, n, title):
    return C(x + 9, y - 4, 9, INK, INK, 0) + T(x + 9, y - 0.5, str(n), 10, "middle", "#FFFFFF", True) + T(x + 24, y, title, 10.5, "start", INK, True)


def ok(x, y, s):
    return C(x, y - 3.5, 6, OKG, OKG, 0) + PATH("M%.1f %.1f l2.4 2.6 l4.4 -5.2" % (x - 3.4, y - 3.6), "none", "#FFFFFF", 1.6) + T(x + 10, y, s, 9.5, "start", OKG, True)


def bad(x, y, s):
    return (C(x, y - 3.5, 6, BADR, BADR, 0) + L(x - 2.6, y - 6.1, x + 2.6, y - 0.9, "#FFFFFF", 1.6) + L(x + 2.6, y - 6.1, x - 2.6, y - 0.9, "#FFFFFF", 1.6)
            + T(x + 10, y, s, 9.5, "start", BADR, True))


# ------------------------------------------------------------------ wire building blocks (horizontal, centre line y)
def ins(x, y, w, col=RED, h=9):
    return R(x, y - h / 2, w, h, col, INK, 1.0, h / 2.4)


def bare(x, y, w, h=4.2, col=CU):
    o = R(x, y - h / 2, w, h, col, INK, 0.8, 1)
    if col == CU and w > 8:
        n = int(w / 5)
        for i in range(1, n + 1):
            xx = x + i * w / (n + 1)
            o += L(xx - 1.5, y + h / 2 - 0.6, xx + 1.5, y - h / 2 + 0.6, "#8A4B1E", 0.6)
    return o


def wire_r(x, y, w, strip, col=RED, tinned=False):
    """Wire running right: insulation from x, bare end of length `strip` at the right."""
    return ins(x, y, w - strip, col) + bare(x + w - strip, y, strip, col=TIN if tinned else CU)


def wire_l(x, y, w, strip, col=RED, tinned=False):
    """Wire running left: bare end at the left (x), insulation after it."""
    return bare(x, y, strip, col=TIN if tinned else CU) + ins(x + strip, y, w - strip, col)


def shrink(x, y, w, h=13, shrunk=False):
    if shrunk:
        return R(x, y - h / 2, w, h, SHRINK, INK, 1.0, 3, 'fill-opacity="0.92"')
    return R(x, y - h / 2, w, h, "#AEB6C4", INK, 1.0, 2, 'fill-opacity="0.45" stroke-dasharray="4 2"')


def iron(x, y, ang=35, length=64):
    """Iron tip touching at (x, y), body going up-right at `ang` degrees from horizontal."""
    import math
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = -uy, ux
    p = lambda t, s: (x + ux * t + nx * s, y + uy * t + ny * s)
    tip = PL([p(0, 0), p(14, -3.2), p(length, -3.2), p(length, 3.2), p(14, 3.2)], IRON, INK, 1, True)
    handle = PL([p(length, -6), p(length + 26, -6), p(length + 26, 6), p(length, 6)], "#2B3A55", INK, 1, True)
    return tip + handle


def solder_wire(x, y, ang=150, length=54, lab=True):
    import math
    a = math.radians(ang)
    if not lab:
        return L(x, y, x + math.cos(a) * length, y - math.sin(a) * length, "#9BA3AE", 2.6)
    return L(x, y, x + math.cos(a) * length, y - math.sin(a) * length, "#9BA3AE", 2.6) + T(x + math.cos(a) * length - 2, y - math.sin(a) * length - 5, "solder", 8.5, "middle", MUTE)


def heat(x, y):
    return "".join(PATH("M%.1f %.1f q3 -5 0 -10 q-3 -5 0 -10" % (x + i * 7, y), "none", ORG, 1.3) for i in range(3))


# ------------------------------------------------------------------ T1: strip, twist, tin
def fig_strip():
    o = ""
    y = 36
    o += stage(10, 16, 1, "Cut square")
    o += ins(20, y, 150, RED) + L(170, y - 12, 170, y + 12, INK, 1.4, "3 2") + T(176, y + 4, "flush cutters, flat side to the wire you keep", 9, "start", MUTE)
    y = 92
    o += stage(10, 72, 2, "Strip: score, then pull straight off")
    o += ins(20, y, 118, RED) + bare(138, y, 30)
    o += PL([(132, y - 16), (138, y - 5), (144, y - 16)], "#DDE2EA", INK, 1, True) + PL([(132, y + 16), (138, y + 5), (144, y + 16)], "#DDE2EA", INK, 1, True)
    o += T(178, y + 3.5, "stripper notch = wire gauge (26 AWG)", 9, "start", MUTE)
    o += dim(138, 168, y + 16, "strip length", up=False)
    y = 150
    o += stage(10, 130, 3, "Twist the strands the way they already lay")
    o += ins(20, y, 118, RED) + R(138, y - 2, 30, 4, CU, INK, 0.8, 1)
    for i in range(6):
        o += L(140 + i * 5, y + 1.6, 143 + i * 5, y - 1.6, "#8A4B1E", 0.7)
    o += PATH("M178 %.1f a8 8 0 1 1 0 -12" % (y + 6), "none", INK, 1.2) + arrow(178, y - 6, 181, y - 6.2)
    o += T(194, y + 4, "one finger-twist: tight, no stray strand", 9, "start", MUTE)
    y = 214
    o += stage(10, 190, 4, "Tin: flux, heat from below, solder from above")
    o += ins(20, y, 118, RED) + bare(138, y, 30, col=TIN)
    o += iron(153, y + 3, -32, 46) + solder_wire(153, y - 3, 60, 34)
    o += T(20, y + 22, "Leave 1 mm un-tinned beside the insulation:", 9, "start", MUTE) + T(20, y + 33, "solder must not wick under it.", 9, "start", MUTE)
    o += T(250, y + 2, "Done when the strands still show", 9, "start", MUTE) + T(250, y + 13, "through a thin, shiny coat.", 9, "start", MUTE)
    return svg(430, 256, o)


# ------------------------------------------------------------------ T2: heat shrink
def fig_shrink():
    o = ""
    y = 34
    o += stage(10, 14, 1, "Slide the sleeve on FIRST, park it 40 mm away")
    o += ins(20, y, 150, RED) + bare(170, y, 22, col=TIN) + bare(232, y, 22, col=TIN) + ins(254, y, 150, RED)
    o += shrink(52, y, 60) + dim(112, 170, y + 15, "40 mm or more: heat creeps", up=False)
    y = 92
    o += stage(10, 72, 2, "Make the joint, let it cool, inspect it")
    o += ins(20, y, 150, RED) + bare(170, y, 84, col=TIN) + E(212, y, 34, 4.6) + ins(254, y, 150, RED) + shrink(52, y, 60)
    y = 150
    o += stage(10, 130, 3, "Centre the sleeve: 5 mm or more over the insulation each side")
    o += ins(20, y, 150, RED) + bare(170, y, 84, col=TIN) + E(212, y, 34, 4.6) + ins(254, y, 150, RED) + shrink(150, y, 124)
    o += dim(150, 170, y - 12, "≥ 5") + dim(254, 274, y - 12, "≥ 5")
    y = 208
    o += stage(10, 188, 4, "Shrink from the middle outward, turning the wire")
    o += ins(20, y, 150, RED) + ins(254, y, 150, RED) + R(150, y - 5.5, 124, 11, SHRINK, INK, 1, 4) + R(176, y - 6.5, 72, 13, SHRINK, INK, 1, 4)
    o += heat(196, y + 30) + arrow(216, y + 24, 164, y + 24, ORG) + arrow(222, y + 24, 262, y + 24, ORG)
    o += T(290, y + 26, "hot air, 2–3 cm away, keep moving", 9, "start", MUTE)
    return svg(430, 246, o)


def fig_shrink_sizes():
    o = ""
    rows = [("1.5 mm (1/16\")", 5, "one 26 AWG lap splice · capping a cut wire end"),
            ("2.4 mm (3/32\")", 7, "wire-to-wire splice · wire-to-part-leg joint · each solder cup"),
            ("3.2 mm (1/8\")", 9, "switch tabs · earbud lugs · glass diode, whole · 3-wire bundle"),
            ("4.8 mm (3/16\")", 12, "resistor, whole · ground bundle if 3.2 won't pass"),
            ("6.4 mm (1/4\")", 15, "10 µF capacitor, whole · re-jacketing 3-core cable"),
            ("9.5 mm (3/8\")", 20, "fuse disc, whole · pod-lead splice + outer jacket"),
            ("12.7 mm (1/2\")", 26, "1000 µF capacitor laid along the cable")]
    for i, (a, d, b) in enumerate(rows):
        y = 16 + i * 30
        o += R(8, y - d / 2, 44, d, SHRINK, INK, 1, 2) + T(62, y + 3.5, a, 10, "start", INK, True) + T(150, y + 3.5, b, 9.5, "start", MUTE)
    return svg(470, 216, o)


# ------------------------------------------------------------------ T3: wire into a plated hole
def fig_pad():
    o = ""
    # stage 1: insert and bend
    def board(x, y, w=120):
        return (R(x, y, w, 12, PCB, INK, 1) + R(x + w / 2 - 12, y - 2, 24, 2, GOLD, INK, 0.6) + R(x + w / 2 - 12, y + 12, 24, 2, GOLD, INK, 0.6)
                + R(x + w / 2 - 4, y, 8, 12, "#0E2A66", INK, 0.6))
    x, y = 14, 70
    o += stage(10, 16, 1, "Feed in, bend 30°")
    o += board(x, y) + R(x + 55.5, y - 46, 9, 40, RED, INK, 1, 3) + R(x + 58, y - 8, 4, 22, TIN, INK, 0.7)
    o += PL([(x + 60, y + 14), (x + 70, y + 26)], "none", TIN, 4) + PL([(x + 60, y + 14), (x + 70, y + 26)], "none", INK, 0.6)
    o += lead(x + 60, y - 5, x + 96, y - 30, "1 mm gap", "start", "insulation off the pad")
    o += T(x, y + 44, "Bare end 3 mm. Bend it over on the", 8.3, "start", MUTE) + T(x, y + 55, "back so the wire holds itself.", 8.3, "start", MUTE)
    # stage 2: heat pad + wire
    x = 160
    o += stage(156, 16, 2, "Heat pad AND wire")
    o += board(x, y + 6) + R(x + 55.5, y + 20, 9, 40, RED, INK, 1, 3) + R(x + 58, y - 12, 4, 30, TIN, INK, 0.7)
    o += iron(x + 56, y + 3, 28, 44) + solder_wire(x + 64, y + 2, 150, 40)
    o += T(x, y + 76, "Tip flat on the gold ring and against", 8.3, "start", MUTE) + T(x, y + 87, "the wire. Count 1. Feed solder into", 8.3, "start", MUTE)
    o += T(x, y + 98, "the far side, not onto the tip. 2–3 s.", 8.3, "start", MUTE)
    # stage 3: result
    x = 306
    o += stage(302, 16, 3, "Small shiny cone")
    o += board(x, y + 6) + R(x + 55.5, y + 20, 9, 40, RED, INK, 1, 3)
    o += PL([(x + 48, y + 6), (x + 58, y - 8), (x + 62, y - 8), (x + 72, y + 6)], SOLDER, INK, 1, True) + R(x + 58, y - 12, 4, 6, TIN, INK, 0.7)
    o += PL([(x + 50, y + 18), (x + 56, y + 23), (x + 64, y + 23), (x + 70, y + 18)], SOLDER, INK, 0.8, True)
    o += L(x + 30, y - 10, x + 90, y - 10, INK, 1.2, "3 2") + T(x + 94, y - 7, "trim here", 8.3, "start", MUTE)
    o += T(x, y + 76, "Hold still 3 s while it sets. Trim the", 8.3, "start", MUTE) + T(x, y + 87, "tail just above the cone, never", 8.3, "start", MUTE)
    o += T(x, y + 98, "through the solder.", 8.3, "start", MUTE)
    return svg(440, 176, o)


def fig_defects():
    o = ""

    def base(x):
        return R(x, 60, 84, 9, PCB, INK, 1) + R(x + 28, 58, 28, 2, GOLD, INK, 0.6) + R(x + 40, 40, 4, 20, TIN, INK, 0.7)
    x = 8
    o += base(x) + PL([(x + 30, 58), (x + 40, 46), (x + 44, 46), (x + 54, 58)], SOLDER, INK, 1, True) + ok(x + 8, 88, "Good: concave cone")
    o += T(x, 101, "shiny, pad and wire both", 8.5, "start", MUTE) + T(x, 111, "wetted, wire outline visible", 8.5, "start", MUTE)
    x = 118
    o += base(x) + E(x + 42, 50, 9, 8.5) + bad(x + 8, 88, "Cold: a ball")
    o += T(x, 101, "sits on the pad, dull or", 8.5, "start", MUTE) + T(x, 111, "grainy: reheat with flux", 8.5, "start", MUTE)
    x = 228
    o += base(x) + PL([(x + 36, 58), (x + 41, 55), (x + 43, 55), (x + 48, 58)], SOLDER, INK, 1, True) + bad(x + 8, 88, "Starved")
    o += T(x, 101, "ring still shows gold:", 8.5, "start", MUTE) + T(x, 111, "add a little solder", 8.5, "start", MUTE)
    x = 338
    o += base(x) + E(x + 42, 50, 16, 10) + bad(x + 8, 88, "Too much")
    o += T(x, 101, "hides the wire, may reach", 8.5, "start", MUTE) + T(x, 111, "the next pad: wick it off", 8.5, "start", MUTE)
    return svg(440, 118, o)


def fig_two_in_pad():
    o = ""
    # option A: both wires twisted into one hole
    o += T(8, 14, "A · both in the hole", 10, "start", INK, True)
    o += R(20, 70, 150, 12, PCB, INK, 1) + R(83, 68, 24, 2, GOLD, INK, 0.6) + R(91, 70, 8, 12, "#0E2A66", INK, 0.6)
    o += PL([(60, 24), (86, 52), (93, 64)], "none", RED, 8) + PL([(130, 24), (104, 52), (97, 64)], "none", RED, 8)
    o += R(92.5, 60, 5, 26, TIN, INK, 0.7) + T(20, 104, "Twist the two bare ends together, tin as one,", 9, "start", MUTE) + T(20, 115, "then solder like a single wire.", 9, "start", MUTE)
    # option B: pigtail
    o += T(238, 14, "B · pigtail (if A is tight)", 10, "start", INK, True)
    o += R(250, 70, 60, 12, PCB, INK, 1) + R(268, 68, 24, 2, GOLD, INK, 0.6) + R(276.5, 30, 9, 38, RED, INK, 1, 3)
    o += PATH("M281 30 C281 14 300 12 318 22", "none", RED, 8) + E(330, 26, 12, 5)
    o += PL([(340, 24), (420, 14)], "none", RED, 8) + PL([(340, 29), (420, 40)], "none", RED, 8)
    o += R(316, 18, 30, 16, SHRINK, INK, 1, 3, 'fill-opacity="0.35" stroke-dasharray="4 2"')
    o += lead(330, 34, 340, 62, "3-wire splice (T8)", "start")
    o += T(250, 104, "One short tail in the pad. The two wires join", 9, "start", MUTE) + T(250, 115, "the tail in a sleeved splice 15 mm off the board.", 9, "start", MUTE)
    return svg(440, 122, o)


# ------------------------------------------------------------------ T4: wire to wire
def fig_lineman():
    o = ""
    y = 34
    o += stage(10, 14, 1, "Strip 12 mm each, sleeve parked, cross at the middle")
    o += ins(14, y, 130, RED) + ins(286, y, 130, RED) + shrink(30, y, 56)
    o += PL([(144, y), (230, y - 14)], "none", CU, 4.2) + PL([(286, y), (200, y + 14)], "none", CU, 4.2)
    y = 92
    o += stage(10, 72, 2, "Wrap each end 3 tight turns around the other wire")
    o += ins(14, y, 130, RED) + ins(286, y, 130, RED) + shrink(30, y, 56) + bare(144, y, 142)
    for i in range(3):
        o += E(160 + i * 9, y, 3.2, 6.2, CU, INK, 0.8) + E(252 + i * 9, y, 3.2, 6.2, CU, INK, 0.8)
    o += T(215, y + 19, "turns touch, ends pressed flat", 9, "middle", MUTE)
    y = 150
    o += stage(10, 130, 3, "Flux. Iron underneath, solder on top until it flows through")
    o += ins(14, y, 130, RED) + ins(286, y, 130, RED) + shrink(30, y, 56) + bare(144, y, 142, col=TIN)
    for i in range(3):
        o += E(160 + i * 9, y, 3.2, 6.2, TIN, INK, 0.8) + E(252 + i * 9, y, 3.2, 6.2, TIN, INK, 0.8)
    o += iron(215, y + 4, -30, 44) + solder_wire(215, y - 4, 70, 22, False)
    y = 214
    o += stage(10, 194, 4, "Cool, tug, then sleeve: 5 mm over the insulation each side")
    o += ins(14, y, 130, RED) + ins(286, y, 130, RED) + R(124, y - 6.5, 182, 13, SHRINK, INK, 1, 4)
    return svg(430, 232, o)


def fig_lap():
    o = ""
    y = 30
    o += T(8, 12, "Lap splice: for thin wires (28–30 AWG pod, Grove and plug-in cable cores)", 10, "start", INK, True)
    o += ins(14, y - 3, 150, YEL) + bare(164, y - 3, 44, col=TIN) + bare(170, y + 3, 44, col=TIN) + ins(214, y + 3, 150, YEL) + shrink(30, y - 3, 50, 12)
    o += dim(170, 208, y + 20, "overlap 6–8 mm", up=False)
    o += T(376, y - 2, "Tin both. Lay side by", 9, "start", MUTE) + T(376, y + 9, "side. One touch of", 9, "start", MUTE) + T(376, y + 20, "the iron melts both.", 9, "start", MUTE)
    return svg(480, 62, o)


def fig_stagger():
    o = ""
    y = 60
    o += R(8, y - 14, 80, 28, "#3B4250", INK, 1, 8) + T(48, y + 4, "3-core cable", 9, "middle", "#FFFFFF", True)
    o += R(392, y - 9, 70, 18, "#3B4250", INK, 1, 6) + T(427, y + 3.5, "pod cable", 8.5, "middle", "#FFFFFF", True)
    cols = [(WHT, -12, 150), (RED, 0, 220), (BLK, 12, 290)]
    for col, dy, xs in cols:
        o += PATH("M88 %.1f L%d %.1f" % (y + dy * 0.6, xs - 16, y + dy), "none", INK, 7.4) + PATH("M88 %.1f L%d %.1f" % (y + dy * 0.6, xs - 16, y + dy), "none", col, 6)
        o += PATH("M%d %.1f L392 %.1f" % (xs + 16, y + dy, y + dy * 0.4), "none", INK, 5.4) + PATH("M%d %.1f L392 %.1f" % (xs + 16, y + dy, y + dy * 0.4), "none", col, 4)
        o += R(xs - 20, y + dy - 5, 40, 10, SHRINK, INK, 0.9, 3)
    o += dim(150, 220, y - 28, "20 mm apart") + dim(220, 290, y - 28, "20 mm apart")
    o += R(96, y + 30, 292, 0.1, "none", "none", 0)
    o += R(64, y + 34, 350, 24, "#AEB6C4", INK, 1, 6, 'fill-opacity="0.4" stroke-dasharray="5 3"')
    o += T(239, y + 50, "outer sleeve last: over all three, 10 mm onto the cable jacket", 9.5, "middle", INK, True)
    o += T(8, 14, "Staggered splices: no two joints side by side, so they can never touch and the bundle stays slim", 10, "start", INK, True)
    return svg(480, 124, o)


# ------------------------------------------------------------------ T5: part in line
def fig_inline():
    o = ""
    y = 40
    o += stage(10, 14, 1, "Bend each leg 2 mm or more from the body; make a small hook")
    o += R(190, y - 9, 50, 18, "#E9D9B8", INK, 1.1, 6) + L(150, y, 190, y, TIN, 2.4) + L(240, y, 280, y, TIN, 2.4)
    o += PATH("M150 %.1f a5 5 0 1 0 6 6" % y, "none", TIN, 2.4) + PATH("M280 %.1f a5 5 0 1 1 -6 6" % y, "none", TIN, 2.4)
    o += T(215, y + 24, "pliers grip between the body and the bend", 9, "middle", MUTE)
    y = 100
    o += stage(10, 74, 2, "Hook the tinned wire through, squeeze shut, solder")
    o += R(190, y - 9, 50, 18, "#E9D9B8", INK, 1.1, 6) + L(152, y, 190, y, TIN, 2.4) + L(240, y, 278, y, TIN, 2.4)
    o += ins(20, y, 106, RED) + bare(126, y, 28, col=TIN) + E(146, y, 9, 5.5)
    o += bare(276, y, 28, col=TIN) + ins(304, y, 106, RED) + E(284, y, 9, 5.5)
    o += shrink(30, y, 70, 22)
    o += lead(146, y + 5, 22, y + 30, "hook closed around the wire", "start") + lead(262, y + 2, 262, y + 30, "heat sink clip on a diode leg", "start", "between the joint and the glass")
    y = 190
    o += stage(10, 166, 3, "One sleeve over the whole part and both joints")
    o += ins(20, y, 100, RED) + ins(310, y, 100, RED) + R(112, y - 12, 206, 24, SHRINK, INK, 1, 6) + R(186, y - 14, 58, 28, SHRINK, INK, 1, 6)
    o += dim(112, 126, y + 24, "≥ 5", up=False) + dim(304, 318, y + 24, "≥ 5", up=False)
    return svg(430, 238, o)


# ------------------------------------------------------------------ T6: solder cup
def fig_cup():
    o = ""

    def cup(x, y, fill=None, wire=False, col=RED):
        s = PL([(x, y), (x, y + 40), (x + 22, y + 40), (x + 22, y + 14)], "#D9DEE6", INK, 1.2, True)   # cup wall section (open front, cut at an angle)
        s += PL([(x + 3.5, y + 3), (x + 3.5, y + 36), (x + 18.5, y + 36), (x + 18.5, y + 16)], "#FFFFFF", INK, 0.8, True)
        s += R(x + 6, y + 40, 10, 22, "#D9DEE6", INK, 1)
        if fill:
            s += PL([(x + 3.5, y + 36 - fill), (x + 3.5, y + 36), (x + 18.5, y + 36), (x + 18.5, y + 36 - fill)], SOLDER, INK, 0.6, True)
        if wire:
            s += R(x + 8.5, y - 2, 5, 37, TIN, INK, 0.7) + R(x + 6, y - 44, 10, 42, col, INK, 1, 3)
        return s
    y = 46
    o += stage(8, 14, 1, "Fill the cup") + cup(40, y, fill=14) + iron(64, y + 30, 25, 38) + solder_wire(46, y + 14, 110, 26, False)
    o += T(8, y + 78, "Open side up. Tip on its back.", 9, "start", MUTE) + T(8, y + 89, "Feed solder until half full.", 9, "start", MUTE)
    o += stage(152, 14, 2, "Tin; strip = cup depth") + R(206, y + 4, 10, 46, RED, INK, 1, 3) + R(208.5, y + 50, 5, 12, TIN, INK, 0.7)
    o += dim(196, 196, y + 50, "") + L(222, y + 50, 240, y + 50, MUTE, 0.9) + L(222, y + 62, 240, y + 62, MUTE, 0.9) + T(244, y + 60, "≈ 3 mm", 9, "start", MUTE, True)
    o += T(152, y + 78, "Sleeve on the wire, parked.", 9, "start", MUTE) + T(152, y + 89, "Thin tin: it must still fit.", 9, "start", MUTE)
    o += stage(296, 14, 3, "Re-melt, slide in") + cup(350, y + 22, fill=30, wire=True) + iron(374, y + 52, 25, 34)
    o += lead(356, y + 19, 334, y + 4, "gap ≈ 1 wire width", "end")
    o += T(296, y + 100, "Melt the pool, push the wire", 9, "start", MUTE) + T(296, y + 111, "down, iron off, hold 5 s.", 9, "start", MUTE)
    return svg(440, 166, o)


def fig_cup_done():
    o = ""
    for i, col in enumerate((BLK, RED, WHT)):
        x = 40 + i * 70
        o += R(x, 46, 22, 30, "#D9DEE6", INK, 1.1) + R(x + 6, 76, 10, 14, "#D9DEE6", INK, 1) + R(x - 1, 18, 24, 44, SHRINK, INK, 1, 4, 'fill-opacity="0.85"') + R(x + 6, 4, 10, 18, col, INK, 1, 3)
    o += R(20, 88, 210, 16, "#C2C8D2", INK, 1.1, 3) + T(125, 99.5, "connector body", 9, "middle", INK)
    o += T(250, 40, "Each cup gets its own 10 mm sleeve", 9.5, "start", MUTE) + T(250, 52, "pushed right down to the connector.", 9.5, "start", MUTE)
    o += T(250, 70, "Sleeves must not be able to slide back:", 9.5, "start", MUTE) + T(250, 82, "shrink them fully.", 9.5, "start", MUTE)
    o = '<g transform="translate(0 18)">%s</g>' % o
    o += T(8, 11, "Finished: solder fills each cup and follows its rim, no blob outside.", 9.5, "start", INK, True)
    return svg(440, 126, o)


# ------------------------------------------------------------------ T7: lugs and tabs
def fig_lug():
    o = ""

    def lug(x, y, hole=True):
        s = R(x, y, 18, 46, "#D9DEE6", INK, 1.2, 3)
        if hole:
            s += E(x + 9, y + 12, 4, 5.5, "#FFFFFF", INK, 1)
        return s
    y = 34
    o += stage(8, 14, 1, "Hook through eye") + lug(60, y) + R(20, y + 9, 36, 8, RED, INK, 1, 3) + PATH("M56 %.1f L69 %.1f q8 0 8 8 l0 6" % (y + 13, y + 13), "none", TIN, 3.6)
    o += T(8, y + 66, "Strip 6 mm, tin lightly, pass", 9, "start", MUTE) + T(8, y + 77, "through from behind, bend.", 9, "start", MUTE)
    o += stage(152, 14, 2, "Squeeze, solder") + lug(204, y) + R(164, y + 9, 36, 8, RED, INK, 1, 3) + PATH("M200 %.1f L213 %.1f q8 0 8 8 l0 4 l-10 0" % (y + 13, y + 13), "none", TIN, 3.6)
    o += iron(222, y + 30, 20, 40) + solder_wire(206, y + 6, 120, 30)
    o += T(152, y + 66, "It should stay put on its own.", 9, "start", MUTE) + T(152, y + 77, "Heat the lug: the big metal.", 9, "start", MUTE)
    o += stage(296, 14, 3, "Sleeve to the body") + lug(350, y) + R(310, y + 9, 36, 8, RED, INK, 1, 3) + R(336, y - 3, 36, 32, SHRINK, INK, 1, 4, 'fill-opacity="0.88"')
    o += T(296, y + 66, "3.2 mm sleeve, 12 mm long,", 9, "start", MUTE) + T(296, y + 77, "pushed on to the part's body.", 9, "start", MUTE)
    return svg(440, 122, o)


def fig_tab_flat():
    o = ""
    o += T(8, 12, "Flat tab with no eye (or an eye too small): lap the wire along the tab", 10, "start", INK, True)
    o += R(120, 26, 70, 14, "#D9DEE6", INK, 1.2, 2) + R(30, 22, 80, 8, RED, INK, 1, 3) + R(110, 23.5, 56, 5, TIN, INK, 0.7) + E(140, 27, 26, 5.5)
    o += T(206, 26, "Tin the tab, tin the wire, then one re-melt joins", 9, "start", MUTE) + T(206, 37, "them. Wire lies along the tab for 4 to 5 mm.", 9, "start", MUTE)
    return svg(440, 48, o)


# ------------------------------------------------------------------ T8: many into one, part across two pads
def fig_bundle():
    o = ""
    y = 52
    o += stage(8, 14, 1, "Strip 12 mm, lay parallel, twist all together")
    for i, dy in enumerate((-16, 0, 16)):
        o += PATH("M14 %.1f C80 %.1f 100 %.1f 130 %.1f" % (y + dy, y + dy, y + dy * 0.3, y), "none", INK, 9.4) + PATH("M14 %.1f C80 %.1f 100 %.1f 130 %.1f" % (y + dy, y + dy, y + dy * 0.3, y), "none", BLK, 8)
    o += R(128, y - 3.5, 44, 7, CU, INK, 0.8, 2)
    for i in range(7):
        o += L(132 + i * 5.5, y + 3, 136 + i * 5.5, y - 3, "#8A4B1E", 0.7)
    o += PATH("M172 %.1f L290 %.1f" % (y, y), "none", INK, 9.4) + PATH("M173 %.1f L290 %.1f" % (y, y), "none", BLK, 8)
    o += shrink(206, y, 60, 15) + T(300, y - 6, "the tail's bare end joins the twist from", 9, "start", MUTE) + T(300, y + 6, "the other side (lineman, T4), sleeve parked", 9, "start", MUTE)
    y = 128
    o += stage(8, 98, 2, "Solder until it flows through the whole twist, cool, sleeve")
    for i, dy in enumerate((-16, 0, 16)):
        o += PATH("M14 %.1f C80 %.1f 100 %.1f 130 %.1f" % (y + dy, y + dy, y + dy * 0.3, y), "none", INK, 9.4) + PATH("M14 %.1f C80 %.1f 100 %.1f 130 %.1f" % (y + dy, y + dy, y + dy * 0.3, y), "none", BLK, 8)
    o += PATH("M172 %.1f L290 %.1f" % (y, y), "none", INK, 9.4) + PATH("M173 %.1f L290 %.1f" % (y, y), "none", BLK, 8)
    o += R(112, y - 9, 78, 18, SHRINK, INK, 1, 5)
    o += T(300, y - 6, "sleeve 3.2 or 4.8 mm: it must grip the three", 9, "start", MUTE) + T(300, y + 6, "wires on one side and the tail on the other", 9, "start", MUTE)
    return svg(520, 160, o)


def fig_across():
    o = ""
    o += R(40, 70, 220, 14, PCB, INK, 1)
    for x, nm in ((90, "VBUS"), (210, "GND")):
        o += R(x - 12, 68, 24, 2, GOLD, INK, 0.6) + T(x, 100, nm, 9.5, "middle", INK, True) + PL([(x - 9, 68), (x - 2, 58), (x + 2, 58), (x + 9, 68)], SOLDER, INK, 0.8, True)
    o += PATH("M90 60 L90 40 L116 40", "none", TIN, 2.6) + PATH("M210 60 L210 40 L184 40", "none", TIN, 2.6)
    o += R(116, 30, 68, 20, "#2B2F38", INK, 1.1, 3) + R(122, 30, 9, 20, "#C9CED6", INK, 0.8)
    o += R(98, 37, 14, 6, "#EDEFF3", INK, 0.6, 2) + R(188, 37, 14, 6, "#EDEFF3", INK, 0.6, 2)
    o += lead(126, 32, 150, 16, "band toward VBUS", "start") + lead(105, 40, 60, 28, "bare legs sleeved", "end", "1.5 mm tube")
    o += T(280, 36, "1. Bend the legs to the pad spacing first.", 9.5, "start", MUTE) + T(280, 48, "2. Slip a short sleeve on each leg.", 9.5, "start", MUTE)
    o += T(280, 60, "3. Put leg and wire in the pad together, or", 9.5, "start", MUTE) + T(280, 72, "    tack the leg to the finished joint.", 9.5, "start", MUTE)
    o += T(280, 84, "4. One heat, add solder, both must be wetted.", 9.5, "start", MUTE)
    o = '<g transform="translate(0 14)">%s</g>' % o
    o += T(8, 12, "A part across two pads that already hold wires (the surge diode)", 10, "start", INK, True)
    return svg(520, 120, o)


# ------------------------------------------------------------------ T9: screw terminal
def fig_term():
    o = ""

    def blk(x, y):
        s = R(x, y, 44, 48, "#3FA65B", INK, 1.2, 3) + C(x + 22, y + 14, 8, "#D9DEE6", INK, 1) + L(x + 16, y + 14, x + 28, y + 14, INK, 1.6)
        s += R(x + 12, y + 30, 20, 12, "#14331E", INK, 1)
        return s
    y = 30
    o += stage(8, 14, 1, "Bare copper, twisted: no solder") + blk(110, y) + R(20, y + 32, 70, 8, RED, INK, 1, 3) + R(90, y + 34, 38, 4.2, CU, INK, 0.8, 1)
    o += dim(90, 128, y + 54, "strip 5–6 mm", up=False)
    o += stage(190, 14, 2, "Or crimp a ferrule") + blk(300, y) + R(196, y + 28, 60, 7, RED, INK, 1, 3) + R(196, y + 37, 60, 7, RED, INK, 1, 3)
    o += R(254, y + 27, 16, 18, "#E8833A", INK, 1, 3) + R(270, y + 32, 48, 8, TIN, INK, 0.8, 1)
    o += stage(376, 14, 3, "Clamp, tug") + blk(420, y) + R(376, y + 32, 44, 8, RED, INK, 1, 3) + arrow(410, y + 60, 380, y + 60, INK)
    o += T(376, y + 76, "No copper showing", 9, "start", MUTE) + T(376, y + 87, "outside the block.", 9, "start", MUTE)
    return svg(480, 124, o)


# ------------------------------------------------------------------ pad rows and pin maps
def padrow(names, used, title, w=440, note_=None):
    """names: list of pad names. used: {name: (colour, label)}."""
    n = len(names)
    x0, dx = 40, (w - 80) / (n - 1)
    o = R(14, 24, w - 28, 44, PCB, INK, 1.2, 8) + T(w / 2, 16, title, 10, "middle", INK, True)
    lab = []
    for i, nm in enumerate(names):
        x = x0 + i * dx
        hit = nm in used
        o += C(x, 52, 8, GOLD if not hit else YEL, INK, 1.2 if not hit else 2) + C(x, 52, 3.2, "#FFFFFF", INK, 0.6) + T(x, 38, nm, 9, "middle", "#FFFFFF", True)
        if hit:
            col, text = used[nm]
            o += L(x, 60, x, 86, INK, 5.4) + L(x, 60, x, 86, col, 4)
            lab.append((x, text))
        else:
            o += T(x, 84, "empty", 8, "middle", MUTE, italic=True)
    for j, (x, text) in enumerate(lab):
        parts = text.split("|")
        for k, s in enumerate(parts):
            o += T(x, 98 + k * 10.5, s, 8.6, "middle", INK, k == 0)
    h = 98 + 10.5 * max((len(t.split("|")) for _, t in lab), default=1) + 4
    if note_:
        o += T(w / 2, h + 6, note_, 8.8, "middle", MUTE)
        h += 12
    return svg(w, int(h), o)


def fig_tb3m():
    cx = 220
    o = PATH("M%d 44 A46 46 0 0 1 %d 44 L%d 112 L%d 112 Z" % (cx - 42, cx + 42, cx + 42, cx - 42), "#D9DEE6", INK, 1.4) + L(cx - 42, 112, cx + 42, 112, INK, 3)
    for dx, y, nm, col, t, a, tx in ((-22, 62, "3", BLU, "pin 3 · data · brain 32", "end", cx - 56), (22, 62, "1", BLK, "pin 1 · GND · brain G", "start", cx + 56), (0, 92, "2", RED, "pin 2 · 5 V · brain 5V", "start", cx + 56)):
        x = cx + dx
        o += C(x, y, 9, col, INK, 1.2) + T(x, y + 3.5, nm, 10, "middle", "#FFFFFF", True)
        ty = y + (2 if nm != "2" else 12)
        o += L(x + (10 if a == "start" else -10), y, tx, ty, MUTE, 0.9) + T(tx + (3 if a == "start" else -3), ty + 3.5, t, 9, a, INK, True)
    o += T(cx, 126, "flat side", 9, "middle", MUTE) + T(cx, 140, "Read the numbers moulded beside the cups. They win over this drawing.", 8.8, "middle", MUTE)
    o = '<g transform="translate(0 12)">%s</g>' % o
    o += T(cx, 12, "Lights socket (TB3M), seen from INSIDE the box, flat down", 10, "middle", INK, True)
    return svg(440, 158, o)


def fig_switch():
    o = T(120, 12, "Power button (PVB3), seen from behind", 10, "middle", INK, True)
    o += C(120, 78, 54, "#D9DEE6", INK, 1.4)
    for x, nm, col, t in ((92, "C", GRY, "C → power board EN (W16)"), (120, "NO", None, "NO: empty"), (148, "NC", BLK, "NC → ground bundle (W17)")):
        o += R(x - 8, 70, 16, 16, col or "#FFFFFF", INK, 1.2, 2) + T(x, 64, nm, 9, "middle", INK, True)
    for x, y in ((84, 44), (156, 44), (84, 112), (156, 112)):
        o += R(x - 6, y - 6, 12, 12, "#FFFFFF", INK, 1, 2, 'stroke-dasharray="2 2"')
    o += lead(92, 84, 196, 60, "C → power board EN (W16)", "start") + lead(148, 84, 196, 84, "NC → ground bundle (W17)", "start")
    o += lead(156, 112, 196, 108, "4 outer tabs = ring light", "start", "leave empty, no sleeve needed")
    o += T(120, 146, "C, NO, NC are moulded on the body: read them.", 8.8, "middle", MUTE)
    return svg(380, 152, o)


def fig_jack():
    o = T(130, 12, "Earbud socket (35RM3LS), from inside the box", 10, "middle", INK, True)
    o += R(60, 40, 70, 46, "#3B4250", INK, 1.3, 6) + R(130, 52, 18, 22, "#C9CED6", INK, 1.1) + R(148, 30, 6, 66, "#B9824A", INK, 1, 0, 'fill-opacity="0.5"') + T(151, 108, "wall", 8.5, "middle", MUTE)
    o += R(40, 46, 20, 8, "#D9DEE6", INK, 1) + R(40, 72, 20, 8, "#D9DEE6", INK, 1) + R(26, 58, 34, 9, "#D9DEE6", INK, 1) + C(33, 62.5, 2.4, "#FFFFFF", INK, 0.8)
    o += PATH("M40 50 C18 50 18 76 40 76", "none", TIN, 2.4)
    o += lead(40, 50, 178, 40, "2 short lugs = tip + ring", "start", "one wire bridges both") + lead(30, 62, 178, 78, "long lug with a hole = sleeve", "start", "→ ground bundle (W17)")
    return svg(400, 114, o)


def fig_usbport():
    o = T(150, 12, "Charging port board (#5993), solder side", 10, "middle", INK, True)
    o += R(30, 24, 240, 44, BLK, INK, 1.2, 6)
    xs = [58, 84, 110, 136, 162, 188, 214, 240]
    for x, nm in zip(xs, ("CC2", "S2", "D-", "D+", "CC1", "S1", "VBUS", "GND")):
        hit = nm in ("VBUS", "GND")
        o += C(x, 52, 7, YEL if hit else GOLD, INK, 2 if hit else 1) + C(x, 52, 2.8, "#FFFFFF", INK, 0.6) + T(x, 38, nm, 7.6, "middle", "#FFFFFF", True)
    o += L(214, 59, 214, 86, INK, 5.4) + L(214, 59, 214, 86, RED, 4) + L(240, 59, 240, 86, INK, 5.4) + L(240, 59, 240, 86, BLK, 4)
    o += T(206, 98, "W15 red", 8.8, "end", INK, True) + T(248, 98, "black → bundle", 8.8, "start", INK, True)
    o += T(150, 112, "Pad order as printed on YOUR board wins. Only VBUS and GND are used.", 8.8, "middle", MUTE)
    return svg(330, 118, o)


# ------------------------------------------------------------------ system map
def fig_system():
    o = ""

    def box(x, y, w, h, title, sub=None, fill="#FFFFFF"):
        s = R(x, y, w, h, fill, INK, 1.4, 7) + T(x + w / 2, y + (h / 2 + 4 if not sub else h / 2 - 2), title, 10.5, "middle", INK, True)
        if sub:
            s += T(x + w / 2, y + h / 2 + 11, sub, 8.6, "middle", MUTE)
        return s

    def wire(pts, col, label=None, lx=None, ly=None, sw=3):
        d = "M" + " L".join("%.1f %.1f" % p for p in pts)
        s = '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (d, INK, sw + 1.4)
        s += '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (d, col, sw)
        if label:
            s += R(lx - 15, ly - 8, 30, 15, "#FFFFFF", INK, 0.9, 7) + T(lx, ly + 3.2, label, 8.6, "middle", INK, True)
        return s
    # zones
    o += R(6, 6, 668, 372, "#F4F6F9", LINE, 1, 12) + T(18, 22, "IN THE TRAY", 9, "start", MUTE, True)
    o += R(684, 6, 250, 250, "#F4F6F9", LINE, 1, 12) + T(696, 22, "IN THE HOOD", 9, "start", MUTE, True)
    o += R(684, 262, 250, 116, "#F4F6F9", LINE, 1, 12) + T(696, 278, "ON THE BALAFON", 9, "start", MUTE, True)
    # wires first (boxes drawn over the ends)
    o += wire([(110, 70), (250, 70)], RED, "W1", 180, 60) + wire([(110, 84), (250, 84)], BLK, "W2", 180, 94)
    o += wire([(110, 170), (200, 170), (200, 112), (250, 112)], RED, "W15", 170, 160)
    o += wire([(110, 250), (216, 250), (216, 126), (250, 126)], GRY, "W16", 186, 250)
    o += wire([(110, 184), (150, 184), (150, 318)], BLK) + wire([(110, 264), (150, 264)], BLK) + wire([(150, 318), (130, 318)], BLK)
    o += wire([(150, 300), (232, 300), (232, 140), (250, 140)], BLK, "W17", 196, 300)
    o += wire([(360, 64), (398, 64)], RED) + wire([(432, 64), (520, 64)], RED, "W3", 494, 54)
    o += wire([(360, 80), (520, 80)], BLK, "W4", 494, 90)
    o += wire([(360, 132), (398, 132)], RED) + wire([(432, 132), (450, 132), (450, 28), (730, 28), (730, 50)], RED, "W5", 590, 28)
    o += wire([(360, 146), (464, 146), (464, 40), (716, 40), (716, 50)], BLK, "W6", 540, 40)
    o += wire([(330, 156), (330, 200), (404, 200)], GRY) + wire([(436, 200), (540, 200), (540, 120)], GRY, "W7", 372, 200)
    o += wire([(560, 120), (560, 268), (420, 268), (420, 334), (130, 334)], ORG, "W8", 300, 334)
    o += wire([(630, 64), (664, 64), (664, 292), (610, 292)], RED, "W12", 664, 176) + wire([(630, 78), (652, 78), (652, 305), (610, 305)], BLU, "W13", 652, 200)
    o += wire([(630, 92), (640, 92), (640, 318), (610, 318)], BLK, "W14", 640, 224)
    o += wire([(600, 120), (600, 136), (760, 136), (760, 100)], YEL, "W9–11", 700, 136)
    o += wire([(580, 120), (580, 216), (500, 216)], PUR, "C1", 580, 170)
    o += wire([(500, 232), (720, 232), (720, 200)], PUR, "C3", 700, 232) + wire([(500, 246), (860, 246), (860, 200)], PUR, "C2", 800, 246)
    o += wire([(610, 305), (700, 305)], BLU, "C5", 684, 290, 4)
    # boxes: tray
    o += box(20, 54, 90, 46, "Battery holder", "+ 18650 cell") + box(20, 150, 90, 50, "Charging port", "+ surge diode") + box(20, 232, 90, 46, "Power button", "C · NC")
    o += box(20, 300, 110, 46, "Earbud socket", "tip+ring · sleeve")
    o += box(250, 46, 110, 110, "Power board")
    o += T(305, 170, "PowerBoost 1000C", 8.6, "middle", MUTE)
    o += T(256, 73, "Bat", 8, "start", MUTE) + T(256, 87, "GND", 8, "start", MUTE) + T(256, 115, "USB", 8, "start", MUTE) + T(256, 129, "EN", 8, "start", MUTE) + T(256, 143, "GND", 8, "start", MUTE)
    o += T(354, 67, "5V", 8, "end", MUTE) + T(354, 83, "G", 8, "end", MUTE) + T(354, 135, "5V", 8, "end", MUTE) + T(354, 149, "G", 8, "end", MUTE)
    o += T(318, 150, "LBO", 8, "end", MUTE)
    o += C(415, 64, 17, "#FFE08A", INK, 1.3) + T(415, 67.5, "fuse 1", 8.4, "middle", INK, True) + C(415, 132, 17, "#FFE08A", INK, 1.3) + T(415, 135.5, "fuse 2", 8.4, "middle", INK, True)
    o += R(404, 191, 32, 18, "#F6C9B8", INK, 1.2, 5) + R(407, 191, 5, 18, INK, INK, 0) + T(420, 222, "diode", 8.4, "middle", MUTE)
    o += box(520, 46, 110, 74, "The brain", "Sparkle Motion Mini")
    o += T(624, 67, "5V", 8, "end", MUTE) + T(624, 81, "32", 8, "end", MUTE) + T(624, 95, "G", 8, "end", MUTE)
    o += box(440, 206, 60, 50, "Splitter", "hub")
    o += box(500, 282, 110, 46, "Lights socket", "mini-XLR · 1 2 3")
    o += T(300, 354, "resistor 1 kΩ + capacitor 10 µF in line", 8.6, "middle", MUTE)
    # hood
    o += box(696, 50, 110, 50, "Touch screen", "CoreS3 SE") + T(812, 70, "USB-C plug board (C4)", 8.4, "start", MUTE) + T(812, 82, "+ talk port", 8.4, "start", MUTE)
    o += box(696, 150, 100, 50, "Glance screen", "1.5\" OLED") + box(816, 150, 100, 50, "Dial", "encoder + knob")
    # balafon
    o += box(700, 285, 100, 40, "Pod lead", "50 cm + 1000 µF") + wire([(800, 305), (830, 305)], BLU, None, 0, 0, 4)
    for i in range(6):
        o += C(838 + i * 16, 305, 6, "#FFE08A", INK, 1.1)
    o += T(878, 327, "12 pods, Out → In", 8.6, "middle", MUTE)
    # legend
    lg = [(RED, "5 V / battery +"), (BLK, "ground"), (BLU, "light data"), (YEL, "talk wire (UART)"), (PUR, "plug-in cable (I2C)"), (ORG, "click"), (GRY, "control")]
    for i, (c, t) in enumerate(lg):
        x = 18 + i * 132
        o += L(x, 392, x + 22, 392, INK, 5.4) + L(x, 392, x + 22, 392, c, 4) + T(x + 28, 395.5, t, 9, "start", INK)
    return svg(940, 404, o, "fig wide")


def fig_bench():
    o = ""
    o += R(10, 20, 500, 150, "#EEF1F5", LINE, 1, 10) + T(20, 14, "Lay the bench out like this (right-handed; mirror it if you are left-handed)", 10, "start", INK, True)
    o += R(30, 40, 90, 54, "#FFFFFF", INK, 1.2, 6) + T(75, 62, "parts tray", 9.5, "middle", INK, True) + T(75, 75, "only this step's parts", 8.4, "middle", MUTE)
    o += R(30, 104, 90, 54, "#FFFFFF", INK, 1.2, 6) + T(75, 126, "this booklet", 9.5, "middle", INK, True) + T(75, 139, "+ pencil for ticks", 8.4, "middle", MUTE)
    o += R(140, 50, 210, 100, "#DCE9DD", INK, 1.2, 6) + T(245, 92, "silicone mat: the work", 10, "middle", INK, True) + T(245, 106, "helping hands or putty hold the part,", 8.6, "middle", MUTE) + T(245, 117, "both your hands stay free", 8.6, "middle", MUTE)
    o += R(370, 40, 60, 54, "#FFFFFF", INK, 1.2, 6) + T(400, 62, "iron in", 9.5, "middle", INK, True) + T(400, 74, "its stand", 9.5, "middle", INK, True) + T(400, 86, "+ brass wool", 8.2, "middle", MUTE)
    o += R(440, 40, 60, 54, "#FFFFFF", INK, 1.2, 6) + T(470, 62, "solder,", 9.5, "middle", INK, True) + T(470, 74, "flux pen", 9.5, "middle", INK, True)
    o += R(370, 104, 130, 54, "#FFFFFF", INK, 1.2, 6) + T(435, 126, "cutters · strippers · tweezers", 9, "middle", INK, True) + T(435, 139, "heat gun · multimeter", 9, "middle", INK, True)
    o += T(245, 164, "lamp above and in front · fan or open window behind you, pulling the smoke away", 8.8, "middle", MUTE)
    return svg(520, 176, o)
