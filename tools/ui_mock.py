"""Draw UI mockups at the real screen resolutions (CoreS3 320x240 colour, OLED 128x128 grey), scaled up for viewing.

    python tools/ui_mock.py   ->  tasks/ui_mockups/*.png
Mockups only; the real UI is CircuitPython displayio. Colours match the pods (Boomwhackers note colours).
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "tasks", "ui_mockups")
os.makedirs(OUT, exist_ok=True)
F = "C:/Windows/Fonts/"


def font(size, bold=False):
    return ImageFont.truetype(F + ("arialbd.ttf" if bold else "arial.ttf"), size)


NOTE = {"C": (255, 0, 0), "D": (255, 100, 0), "F": (60, 220, 0), "G": (0, 200, 120), "A": (110, 40, 255)}
BG, FG, DIM, PANEL, ACC = (12, 12, 14), (235, 235, 235), (120, 120, 128), (32, 32, 38), (255, 190, 40)
# Kpanlogo 1B, bar 1 (R and L rows, 16 cells)
R = "D . D G | . . G . | . . G . | A . G .".replace("|", "").split()
L = "A, . . . | F . . . | F . . . | F . . .".replace("|", "").split()


def cell_colour(tok):
    return NOTE[tok[0]] if tok != "." else None


def chip(d, xy, w, h, label, value, on=True):
    x, y = xy
    d.rounded_rectangle((x, y, x + w, y + h), 8, fill=PANEL, outline=ACC if on else PANEL, width=2)
    d.text((x + 8, y + 4), label, font=font(10), fill=DIM)
    d.text((x + 8, y + 17), value, font=font(15, True), fill=FG)


def battery(d, x, y, pct):
    d.rectangle((x, y, x + 22, y + 11), outline=FG)
    d.rectangle((x + 22, y + 3, x + 24, y + 8), fill=FG)
    d.rectangle((x + 2, y + 2, x + 2 + int(18 * pct / 100), y + 9), fill=(80, 220, 120))
    d.text((x - 30, y - 1), "%d%%" % pct, font=font(11), fill=DIM)


def grid(d, x0, y0, cw, ch, cells, playhead=None, labels=True):
    for row, toks in enumerate(cells):
        for i, tok in enumerate(toks):
            x, y = x0 + i * cw, y0 + row * (ch + 4)
            col = cell_colour(tok)
            beat = i % 4 == 0
            d.rectangle((x, y, x + cw - 2, y + ch), fill=col if col else ((44, 44, 52) if beat else (28, 28, 34)))
            if col and labels:
                t = tok.replace(",", "")
                d.text((x + cw / 2 - 1, y + ch / 2), t, font=font(11, True), fill=(0, 0, 0), anchor="mm")
            if playhead is not None and i == playhead:
                d.rectangle((x - 1, y - 1, x + cw - 1, y + ch + 1), outline=FG, width=2)


def save(img, name, scale):
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(os.path.join(OUT, name))


# 1. PLAY (home)
im = Image.new("RGB", (320, 240), BG); d = ImageDraw.Draw(im)
d.text((10, 6), "Kpanlogo", font=font(15, True), fill=FG)
d.text((92, 8), "· Pattern 1B", font=font(12), fill=DIM)
battery(d, 286, 8, 78)
d.text((14, 30), "100", font=font(64, True), fill=FG)
d.text((136, 50), "bpm", font=font(14), fill=DIM)
d.text((136, 68), "× 1.00", font=font(14), fill=DIM)
d.text((136, 86), "bar 1 / 2", font=font(14), fill=DIM)
d.ellipse((236, 32, 304, 100), fill=ACC)
d.polygon([(260, 48), (260, 84), (290, 66)], fill=BG)                      # play
d.text((10, 112), "R", font=font(12, True), fill=(255, 255, 255))
d.text((10, 135), "L", font=font(12, True), fill=(90, 150, 255))
grid(d, 24, 108, 18, 18, [R, L], playhead=6)
chip(d, (10, 178), 96, 40, "GUIDE", "Full")
chip(d, (112, 178), 96, 40, "LOOP", "Section")
chip(d, (214, 178), 96, 40, "CLICK", "Earbud")
d.text((160, 226), "Library      Edit      Practice", font=font(11), fill=DIM, anchor="mm")
save(im, "1_play.png", 3)

# 2. LIBRARY
im = Image.new("RGB", (320, 240), BG); d = ImageDraw.Draw(im)
d.text((10, 6), "Library", font=font(15, True), fill=FG); battery(d, 286, 8, 78)
rows = [("Kpanlogo", "100 bpm · 2 sections", "best 95 bpm"), ("Lamban", "120 bpm · 3 sections", "new"),
        ("Djole", "110 bpm · 2 sections", "best 80 bpm"), ("Exercise: pentatonic run", "80 bpm · 1 section", "")]
for i, (t, s, b) in enumerate(rows):
    y = 30 + i * 46
    d.rounded_rectangle((8, y, 312, y + 40), 8, fill=PANEL, outline=ACC if i == 0 else PANEL, width=2)
    d.text((18, y + 5), t, font=font(14, True), fill=FG)
    d.text((18, y + 23), s, font=font(11), fill=DIM)
    d.text((300, y + 20), b, font=font(11), fill=ACC if b and b != "new" else DIM, anchor="rm")
for i, lab in enumerate(["New", "Edit", "Play ▶"]):
    x = 8 + i * 104
    d.rounded_rectangle((x, 216 - 6, x + 96, 236), 8, fill=ACC if i == 2 else PANEL)
    d.text((x + 48, 223), lab, font=font(13, True), fill=BG if i == 2 else FG, anchor="mm")
save(im, "2_library.png", 3)

# 3. EDITOR (one half-bar per view: cells big enough for a fingertip)
im = Image.new("RGB", (320, 240), BG); d = ImageDraw.Draw(im)
d.text((10, 6), "Edit · Kpanlogo · bar 1", font=font(14, True), fill=FG)
d.text((310, 8), "beats 1-2  >", font=font(12), fill=DIM, anchor="ra")
d.text((10, 44), "R", font=font(14, True), fill=(255, 255, 255)); d.text((10, 92), "L", font=font(14, True), fill=(90, 150, 255))
for row, toks in enumerate([R[:8], L[:8]]):
    for i, tok in enumerate(toks):
        x, y = 28 + i * 36, 30 + row * 48
        col = cell_colour(tok)
        d.rectangle((x, y, x + 33, y + 42), fill=col if col else ((44, 44, 52) if i % 4 == 0 else (28, 28, 34)),
                    outline=ACC if (row, i) == (0, 3) else None, width=3)
        if col:
            d.text((x + 17, y + 21), tok, font=font(14, True), fill=(0, 0, 0), anchor="mm")
d.text((10, 132), "Tap a cell, then a blade (low → high):", font=font(11), fill=DIM)
blades = ["A,", "C", "D", "F", "G", "A", "C'", "D'", "F'", "G'", "A'", "C''"]
for i, b in enumerate(blades):
    x, y = 8 + (i % 6) * 52, 148 + (i // 6) * 36
    d.rounded_rectangle((x, y, x + 48, y + 32), 6, fill=NOTE[b[0]])
    d.text((x + 24, y + 16), b, font=font(13, True), fill=(0, 0, 0), anchor="mm")
d.rounded_rectangle((8, 222, 100, 238), 5, fill=PANEL); d.text((54, 230), "rest", font=font(11), fill=FG, anchor="mm")
d.rounded_rectangle((220, 222, 312, 238), 5, fill=ACC); d.text((266, 230), "Save", font=font(11, True), fill=BG, anchor="mm")
save(im, "3_editor.png", 3)

# 4. PRACTICE
im = Image.new("RGB", (320, 240), BG); d = ImageDraw.Draw(im)
d.text((10, 6), "Practice", font=font(15, True), fill=FG); battery(d, 286, 8, 78)
d.text((10, 34), "GUIDE (lights fade as you learn)", font=font(10), fill=DIM)
for i, g in enumerate(["Full", "Beats", "Alt bars", "Fading", "Off"]):
    x = 10 + i * 61
    d.rounded_rectangle((x, 48, x + 57, 74), 6, fill=ACC if i == 0 else PANEL)
    d.text((x + 28, 61), g, font=font(11, True), fill=BG if i == 0 else FG, anchor="mm")
d.text((10, 86), "SPEED LADDER", font=font(10), fill=DIM)
d.text((10, 100), "start 70%  →  +5% every 4 loops  →  stop at 100%", font=font(12), fill=FG)
d.text((10, 128), "EARBUD VOLUME", font=font(10), fill=DIM)
d.rounded_rectangle((10, 144, 310, 154), 5, fill=PANEL); d.rounded_rectangle((10, 144, 130, 154), 5, fill=ACC)
d.ellipse((124, 140, 138, 158), fill=FG)
d.text((10, 170), "TODAY", font=font(10), fill=DIM)
d.text((10, 184), "24 min · Kpanlogo up to 95 bpm · 12 loops", font=font(12), fill=FG)
save(im, "4_practice.png", 3)

# 5. OLED (128x128 grey): at-a-glance while playing, read with mallets in hand
im = Image.new("L", (128, 128), 0); d = ImageDraw.Draw(im)
d.text((4, 2), "Kpanlogo 1B", font=font(12, True), fill=200)
d.text((64, 52), "100", font=font(44, True), fill=255, anchor="mm")
d.text((64, 82), "bpm   bar 1·3", font=font(11), fill=150, anchor="mm")
d.text((4, 100), "FULL  LOOP  EAR", font=font(11, True), fill=120)
d.rectangle((100, 4, 122, 13), outline=200); d.rectangle((102, 6, 116, 11), fill=200)
save(im.convert("RGB"), "5_oled.png", 4)
print("written to", os.path.abspath(OUT))
