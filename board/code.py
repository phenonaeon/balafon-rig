# Balafon light rig: Adafruit Mini Sparkle Motion (ESP32) + 12 NeoPixel pods + I2C rotary encoder,
# plus (all optional) a 128x64 OLED, a piezo click on D33, an earbud click on D27
# and the PowerBoost's low-battery pin on D14.
#
# Dial:  turn                = speed (5% steps, 40-120%)
#        hold + turn         = choose the piece (piece N lights blade N), starts when released
#        short press         = play / pause (acts 0.3 s after release, in case a second press follows)
#        double press        = next guide mode: full, beats, alternate bars, fading, off
#        long press 0.8-2 s  = loop: off -> section -> section + tempo ladder
#        hold > 2 s          = click output: piezo -> earbud -> off (1 / 2 / 0 pods)
import os
import time

import board
import microcontroller
import neopixel
import supervisor

from piece import PieceError, blade_count, parse_blade_map, parse_piece
from player import GUIDE_MODES, LOOP_MODES, Player, bar_display, ladder_speed
from ui import Gestures, open_screen, release_displays, ticks_diff

PODS_PIN = board.D32
CLICK_PIN = board.D33    # piezo, through the 74LVC2G34 buffer and 100 ohm
EARBUD_PIN = board.D27   # earbud jack, through 1 kohm and 10 uF (+ toward D27)
LBO_PIN = board.D14      # PowerBoost LBO through a 1N4148 (cathode at LBO): low = battery low
DIAL_ADDR = 0x36
DIAL_DIRECTION = -1      # Adafruit's example negates the count so clockwise = up; flip if it's backwards
SPEED_MIN, SPEED_MAX, SPEED_STEP = 40, 120, 5
DOUBLE_MS = 300
LONG_PRESS_MS = 800
VERY_LONG_PRESS_MS = 2000
SHOW_MS = 1200           # how long the speed / piece / mode display stays up after the dial moves
CLICK_HZ = 2700          # ordinary beat
ACCENT_HZ = 4000         # beat 1: higher, and the PS1240 is loudest near 4 kHz
CLICK_MS = 15            # the beep stops on the first loop pass after this (one pass is ~18 ms)
CLICK_ON = 32768         # 50 % duty = square wave (piezo)
EARBUD_DUTY = 0.15       # earbud volume: level ~ sin(pi * duty), 50 % = the 1 kohm ceiling, 15 % = -7 dB
CLICK_OUTPUTS = ("piezo", "earbud", "off")   # hold > 2 s steps through these
CLICK_PODS = (1, 2, 0)   # pods lit to show each output
LBO_LOW_MS = 2000        # rides through boost sag during bright flashes
WIFI_OFF_MS = 10 * 60 * 1000   # saves an expected 20-40 mA (to be measured)
OLED_DIM_MS = 60 * 1000
NVM_MAGIC = 0xBA
NVM_SAVE_DELAY_MS = 3000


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

# --- saved state: piece, speed, guide mode and click survive power cycles ----------------
# Click output byte: 1 = off (the old "muted"), 2 = earbud, anything else (0x00 or 0xFF, never
# written) = piezo.
CLICK_NVM = (0, 2, 1)    # per CLICK_OUTPUTS
state = {"piece": 0, "speed": 100, "mode": 0, "click": "piezo"}
nvm = getattr(microcontroller, "nvm", None)
if nvm is not None and nvm[0] == NVM_MAGIC:
    state["piece"] = min(nvm[1], len(pieces) - 1)
    state["speed"] = max(SPEED_MIN, min(SPEED_MAX, nvm[2]))
    state["mode"] = nvm[3] if nvm[3] < len(GUIDE_MODES) else 0
    state["click"] = {1: "off", 2: "earbud"}.get(nvm[4], "piezo")


def save_state():
    if nvm is not None:
        nvm[0:5] = bytes((NVM_MAGIC, state["piece"], state["speed"], state["mode"],
                          CLICK_NVM[CLICK_OUTPUTS.index(state["click"])]))


# --- optional hardware: each part may be missing and the rig still plays -----------------
release_displays()   # before anything touches I2C
i2c = None
try:
    i2c = board.STEMMA_I2C()
except Exception as e:  # nothing on the STEMMA port (no pull-ups)
    print("no I2C:", e)

dial = None
try:
    from adafruit_seesaw import digitalio as ss_digitalio, rotaryio, seesaw

    ss = seesaw.Seesaw(i2c, addr=DIAL_ADDR)
    ss.pin_mode(24, ss.INPUT_PULLUP)
    dial = (rotaryio.IncrementalEncoder(ss), ss_digitalio.DigitalIO(ss, 24))
except Exception as e:  # no dial plugged in, or library missing
    print("dial not found:", e)

# Each click output gets its own PWM (one LEDC timer each); either may be missing.
beepers = {}   # output name -> (PWMOut, duty while beeping)
for name, pin, duty in (("piezo", CLICK_PIN, CLICK_ON), ("earbud", EARBUD_PIN, int(EARBUD_DUTY * 65535))):
    try:
        import pwmio

        beepers[name] = (pwmio.PWMOut(pin, frequency=CLICK_HZ, duty_cycle=0, variable_frequency=True), duty)
    except Exception as e:
        print("no", name + ":", e)


def next_click(name):
    """The next output in CLICK_OUTPUTS that works ("off" always does)."""
    i = CLICK_OUTPUTS.index(name)
    while True:
        i = (i + 1) % len(CLICK_OUTPUTS)
        if CLICK_OUTPUTS[i] == "off" or CLICK_OUTPUTS[i] in beepers:
            return CLICK_OUTPUTS[i]


if state["click"] != "off" and state["click"] not in beepers:
    # Not saved here: the stored choice comes back once that output works again.
    wanted = state["click"]
    state["click"] = "piezo" if "piezo" in beepers else "earbud" if "earbud" in beepers else "off"
    print("click", state["click"], "instead of", wanted)

lbo = None
try:
    import digitalio

    lbo = digitalio.DigitalInOut(LBO_PIN)
    lbo.switch_to_input(pull=digitalio.Pull.UP)   # unwired pin reads high = battery fine
except Exception as e:
    print("no low-battery input:", e)

radio = None
try:
    import wifi

    radio = wifi.radio
except Exception as e:
    print("no wifi module:", e)

boot = supervisor.ticks_ms()

screen = None
try:
    screen = open_screen(i2c, OLED_DIM_MS, boot)
except Exception as e:  # no OLED plugged in, or libraries missing
    print("no screen:", e)


def new_player():
    p = Player(pieces[state["piece"]][1], blade_notes)
    p.mode = GUIDE_MODES[state["mode"]]
    return p


def piece_name(k):
    name, piece = pieces[k]
    return piece.title or name[:-4]


def status_lines():
    if low_battery:
        last = "LOW BATTERY"
    else:
        # 21 characters fit: the loop is named only when it's on ("click: earbud section")
        loop = player.loop_name()
        last = "click: " + state["click"] if loop == LOOP_MODES[0] else "click: %-6s %s" % (state["click"], loop)
    return (piece_name(state["piece"])[:21],
            "%d bpm x %d%%" % (int(pieces[state["piece"]][1].bpm + 0.5), state["speed"]),
            "guide: " + GUIDE_MODES[state["mode"]],
            last)


player = new_player()
print("playing", pieces[state["piece"]][0], "at", state["speed"], "%")

gestures = Gestures(DOUBLE_MS, LONG_PRESS_MS, VERY_LONG_PRESS_MS)
last_pos = DIAL_DIRECTION * dial[0].position if dial else 0
show_until = 0
show_frame = None
dirty_since = None
beep_at = None           # when the current beep started
beeping = None           # the PWMOut sounding it
low_since = None
low_battery = False
last = boot

while True:
    now = supervisor.ticks_ms()
    dt = ticks_diff(now, last) / 1000.0
    last = now

    if dial:
        pos = DIAL_DIRECTION * dial[0].position
        delta = pos - last_pos
        last_pos = pos
        down = not dial[1].value
        events = gestures.update(now, down, delta)
        if screen and (events or down):
            screen.wake(now)
        for ev in events:
            kind = ev[0]
            if kind == "speed":
                state["speed"] = max(SPEED_MIN, min(SPEED_MAX, state["speed"] + ev[1] * SPEED_STEP))
                level = 1 + (state["speed"] - SPEED_MIN) * (n_blades - 1) // (SPEED_MAX - SPEED_MIN)
                show_frame = bar_display(n_blades, level)
                print("speed", state["speed"], "%")
            elif kind == "piece":
                state["piece"] = (state["piece"] + ev[1]) % len(pieces)
                show_frame = bar_display(n_blades, 0)
                show_frame[state["piece"]] = (60, 60, 60)
            elif kind == "piece_done":
                player = new_player()
                print("playing", pieces[state["piece"]][0])
                show_frame = None
            elif kind == "toggle":
                player.playing = not player.playing
                print("playing" if player.playing else "paused")
            elif kind == "mode":
                state["mode"] = (state["mode"] + 1) % len(GUIDE_MODES)
                player.mode = GUIDE_MODES[state["mode"]]
                show_frame = bar_display(n_blades, state["mode"] + 1)   # mode N lights N pods
                print("guide", player.mode)
            elif kind == "loop":
                name = player.cycle_loop()
                show_frame = bar_display(n_blades, 1 + LOOP_MODES.index(name))
                print("loop", name)
            elif kind == "click":
                state["click"] = next_click(state["click"])
                show_frame = bar_display(n_blades, CLICK_PODS[CLICK_OUTPUTS.index(state["click"])])
                print("click", state["click"])
            if kind in ("speed", "piece", "mode", "loop", "click"):
                show_until = now
            if kind in ("speed", "piece", "mode", "click"):
                dirty_since = now

    if dirty_since is not None and ticks_diff(now, dirty_since) > NVM_SAVE_DELAY_MS:
        save_state()   # flash wears out: only write once the dial has been still for a while
        dirty_since = None

    if lbo is not None and not low_battery:
        if lbo.value:
            low_since = None
        elif low_since is None:
            low_since = now
        elif ticks_diff(now, low_since) >= LBO_LOW_MS:
            # Latched until power-off: the rig stays usable as a click with sticker glow.
            low_battery = True
            print("LOW BATTERY")
            if radio is not None:
                radio.enabled = False
                radio = None

    if radio is not None and ticks_diff(now, boot) >= WIFI_OFF_MS:
        # Web Workflow only comes back after a reload or power cycle, not by re-enabling.
        radio.enabled = False
        radio = None
        print("wifi off (reload or power-cycle to upload)")

    if beep_at is not None and ticks_diff(now, beep_at) >= CLICK_MS:
        beeping.duty_cycle = 0
        beep_at = beeping = None

    passes = player.passes
    beats = player.advance(dt, state["speed"] / 100.0)
    if player.ladder and player.passes != passes:
        faster = ladder_speed(state["speed"], player.passes)
        if faster != state["speed"]:
            state["speed"] = faster
            print("ladder speed", faster, "%")
    if beats and state["click"] in beepers:
        if beeping is not None:
            beeping.duty_cycle = 0   # only one output ever sounds
        beeping, duty = beepers[state["click"]]
        beeping.frequency = ACCENT_HZ if beats[-1][1] else CLICK_HZ   # frequency first, then duty
        beeping.duty_cycle = duty
        beep_at = now

    if gestures.choosing:
        show(show_frame)
    elif show_frame is not None and ticks_diff(now, show_until) < SHOW_MS:
        show(show_frame)
    elif low_battery:
        show(player.stickers)
    else:
        show(player.frame())

    if screen:
        screen.show(status_lines())   # sends only lines that changed
        screen.tick(now)
