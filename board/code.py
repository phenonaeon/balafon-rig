# Balafon light rig: Adafruit Mini Sparkle Motion (ESP32) + 12 NeoPixel pods + I2C rotary encoder.
# v1: plays a fixed light sequence. The dial only changes speed and picks the piece.
#
# Dial:  turn         = speed (5% steps, 40-120%)
#        short press  = play / pause
#        hold + turn  = choose the piece (piece N lights blade N), starts when released
#        long press   = loop the current section on/off
import os
import time

import board
import microcontroller
import neopixel
import supervisor

from piece import PieceError, blade_count, parse_blade_map, parse_piece
from player import Player, bar_display

PODS_PIN = board.D32
DIAL_ADDR = 0x36
DIAL_DIRECTION = -1      # Adafruit's example negates the count so clockwise = up; flip if it's backwards
SPEED_MIN, SPEED_MAX, SPEED_STEP = 40, 120, 5
LONG_PRESS_MS = 800
SHOW_MS = 1200           # how long the speed / piece display stays up after the dial moves
NVM_MAGIC = 0xBA
NVM_SAVE_DELAY_MS = 3000

# --- time (ticks_ms wraps; monotonic() loses precision after hours of uptime) ----------
_PERIOD = 1 << 29
_HALF = _PERIOD // 2


def ticks_diff(a, b):
    return ((a - b + _HALF) % _PERIOD) - _HALF


# --- load files -------------------------------------------------------------------------
def read(path):
    with open(path) as f:
        return f.read()


blade_of = parse_blade_map(read("/balafon.txt"))
n_blades = blade_count(blade_of)
blade_notes = [None] * n_blades
for (letter, _octave), i in blade_of.items():
    blade_notes[i] = letter

pieces = []   # (filename, Piece)
for name in sorted(os.listdir("/pieces")):
    if not name.endswith(".txt") or name.startswith("."):
        continue
    try:
        pieces.append((name, parse_piece(read("/pieces/" + name), blade_of)))
        print("loaded", name)
    except PieceError as e:
        print("SKIPPED", name)
        for err in e.errors:
            print("   ", err)
pieces = pieces[:n_blades]   # selection shows piece N on blade N

pods = neopixel.NeoPixel(PODS_PIN, n_blades, brightness=1.0, auto_write=False)


def show(colors):
    for i, c in enumerate(colors):
        pods[i] = c
    pods.show()


if not pieces:
    print("No playable pieces in /pieces")
    while True:   # blink all pods dim red
        show([(30, 0, 0)] * n_blades)
        time.sleep(0.5)
        show([(0, 0, 0)] * n_blades)
        time.sleep(0.5)

# --- saved state: piece index and speed survive power cycles -----------------------------
state = {"piece": 0, "speed": 100}
nvm = getattr(microcontroller, "nvm", None)
if nvm is not None and nvm[0] == NVM_MAGIC:
    state["piece"] = min(nvm[1], len(pieces) - 1)
    state["speed"] = max(SPEED_MIN, min(SPEED_MAX, nvm[2]))


def save_state():
    if nvm is not None:
        nvm[0:3] = bytes((NVM_MAGIC, state["piece"], state["speed"]))


# --- dial (optional: without it the rig just plays at the saved speed) -------------------
dial = None
try:
    from adafruit_seesaw import digitalio, rotaryio, seesaw

    ss = seesaw.Seesaw(board.STEMMA_I2C(), addr=DIAL_ADDR)
    ss.pin_mode(24, ss.INPUT_PULLUP)
    dial = (rotaryio.IncrementalEncoder(ss), digitalio.DigitalIO(ss, 24))
except Exception as e:  # no dial plugged in, or library missing
    print("dial not found:", e)

player = Player(pieces[state["piece"]][1], blade_notes)
print("playing", pieces[state["piece"]][0], "at", state["speed"], "%")

last_pos = DIAL_DIRECTION * dial[0].position if dial else 0
pressed_at = None
turned_while_held = False
show_until = 0
show_frame = None
dirty_since = None
last = supervisor.ticks_ms()

while True:
    now = supervisor.ticks_ms()
    dt = ticks_diff(now, last) / 1000.0
    last = now

    if dial:
        pos = DIAL_DIRECTION * dial[0].position
        delta = pos - last_pos
        last_pos = pos
        down = not dial[1].value

        if down and pressed_at is None:
            pressed_at = now
            turned_while_held = False
        if delta:
            if down:   # hold + turn: choose the piece
                turned_while_held = True
                state["piece"] = (state["piece"] + delta) % len(pieces)
                show_frame = bar_display(n_blades, 0)
                show_frame[state["piece"]] = (60, 60, 60)
            else:      # turn: speed
                state["speed"] = max(SPEED_MIN, min(SPEED_MAX, state["speed"] + delta * SPEED_STEP))
                level = 1 + (state["speed"] - SPEED_MIN) * (n_blades - 1) // (SPEED_MAX - SPEED_MIN)
                show_frame = bar_display(n_blades, level)
                print("speed", state["speed"], "%")
            show_until = now
            dirty_since = now
        if not down and pressed_at is not None:
            held = ticks_diff(now, pressed_at)
            pressed_at = None
            if turned_while_held:
                player = Player(pieces[state["piece"]][1], blade_notes)
                print("playing", pieces[state["piece"]][0])
                show_frame = None
            elif held >= LONG_PRESS_MS:
                player.loop_section = not player.loop_section
                print("loop section", player.loop_section)
            else:
                player.playing = not player.playing
                print("playing" if player.playing else "paused")

    if dirty_since is not None and ticks_diff(now, dirty_since) > NVM_SAVE_DELAY_MS:
        save_state()   # flash wears out: only write once the dial has been still for a while
        dirty_since = None

    player.advance(dt, state["speed"] / 100.0)
    if pressed_at is not None and turned_while_held:
        show(show_frame)
    elif show_frame is not None and ticks_diff(now, show_until) < SHOW_MS:
        show(show_frame)
    else:
        show(player.frame())
