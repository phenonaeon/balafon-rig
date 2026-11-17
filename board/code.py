# Balafon light rig: Adafruit Mini Sparkle Motion (ESP32) + 12 NeoPixel pods + I2C rotary encoder,
# plus (all optional) a 128x64 OLED, an earbud click on D27 and the PowerBoost's low-battery pin on D14.
# D33 is unused. The pods' chain order comes from the `chain:` line in balafon.txt; everything
# below works in blade order (0 = lowest) and show() alone maps blades to pods.
#
# Optional CoreS3 on the UART (TX/RX pads): see link.py for the messages. The CoreS3 can set
# everything the dial sets, load a piece, and report struck blades (score and wait modes). The
# rig plays on alone whenever the CoreS3 is silent for LINK_TIMEOUT_MS.
#
# Dial:  turn                = speed (5% steps, 40-120%)
#        hold + turn         = choose the piece (piece N lights blade N, counted from the lowest),
#                              starts when released
#        short press         = play / pause (acts 0.3 s after release, in case a second press follows)
#        double press        = next guide mode: full, beats, alternate bars, fading, off
#        long press 0.8-2 s  = loop: off -> section -> section + tempo ladder
#        hold > 2 s          = click: earbud <-> off (1 / 0 pods)
import os
import time

import board
import microcontroller
import neopixel
import supervisor

import link
from judge import Judge
from piece import PieceError, blade_count, parse_balafon, parse_piece, pod_blades
from player import (GUIDE_MODES, HAND_COLORS, LADDER_STEP, LADDER_TOP, LOOP_MODES, Player,
                    bar_display, ladder_speed, limit_current)
from ui import Gestures, open_screen, release_displays, ticks_diff

PODS_PIN = board.D32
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
ACCENT_HZ = 4000         # beat 1: higher
CLICK_MS = 15            # the beep stops on the first loop pass after this (one pass is ~18 ms)
EARBUD_DUTY = 0.15       # earbud volume: level ~ sin(pi * duty), 50 % = the 1 kohm ceiling, 15 % = -7 dB
CLICK_OUTPUTS = ("earbud", "off")   # hold > 2 s toggles between these
CLICK_PODS = (1, 0)      # pods lit to show each output
LBO_LOW_MS = 2000        # rides through boost sag during bright flashes
WIFI_OFF_MS = 10 * 60 * 1000   # saves an expected 20-40 mA (to be measured)
OLED_DIM_MS = 60 * 1000
NVM_MAGIC = 0xBA
NVM_SAVE_DELAY_MS = 3000
LINK_BAUD = 115200
LINK_TIMEOUT_MS = 3000   # no valid line for this long: the CoreS3 is gone, play on alone
STATE_MS = 100           # state goes to the CoreS3 this often, and at once after a change
INFO_MS = 5000           # loop rate and worst pass gap go to the CoreS3 this often
HIT_WINDOW_MS = 150      # a strike this close to its stroke counts as that stroke
FLASH_MS = 150           # how long a hit / wrong / miss colour stays on a pod
CLEAN_PASS = 0.9         # ladder with listening on: speed up after a pass at least this accurate
OK_COLOR = (0, 160, 0)
WRONG_COLOR = (160, 0, 0)
MISS_COLOR = (60, 0, 0)
CAL_COLOR = (80, 80, 80)
LISTEN_NAMES = ("off", "score", "wait")


# --- load files -------------------------------------------------------------------------
def read(path):
    with open(path) as f:
        return f.read()


blade_of, chain = parse_balafon(read("/balafon.txt"))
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
pod_blade = pod_blades(n_blades, chain)   # pod_blade[pod] = blade it sits under
print("pod chain", chain)


def show(colors):
    """colors in blade order (0 = lowest); the only place that knows the chain order."""
    for pod, blade in enumerate(pod_blade):
        pods[pod] = colors[blade]
    pods.show()


if not pieces:
    print("No playable pieces in /pieces")
    while True:   # blink all pods dim red
        show([(30, 0, 0)] * n_blades)
        time.sleep(0.5)
        show([(0, 0, 0)] * n_blades)
        time.sleep(0.5)

# --- saved state: piece, speed, guide mode and click survive power cycles ----------------
# Click output byte: 1 = off (the old "muted"), 2 = earbud. Anything else (0x00 / 0xFF, the old
# "piezo", never written now) reads as earbud.
CLICK_NVM = (2, 1)       # per CLICK_OUTPUTS
state = {"piece": 0, "speed": 100, "mode": 0, "click": "earbud"}
nvm = getattr(microcontroller, "nvm", None)
if nvm is not None and nvm[0] == NVM_MAGIC:
    state["piece"] = min(nvm[1], len(pieces) - 1)
    state["speed"] = max(SPEED_MIN, min(SPEED_MAX, nvm[2]))
    state["mode"] = nvm[3] if nvm[3] < len(GUIDE_MODES) else 0
    state["click"] = "off" if nvm[4] == 1 else "earbud"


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

earbud = None
EARBUD_ON = int(EARBUD_DUTY * 65535)
try:
    import pwmio

    earbud = pwmio.PWMOut(EARBUD_PIN, frequency=CLICK_HZ, duty_cycle=0, variable_frequency=True)
except Exception as e:
    print("no earbud:", e)

if state["click"] == "earbud" and earbud is None:
    # Not saved here: the stored choice comes back once the earbud output works again.
    state["click"] = "off"
    print("click off instead of earbud")

lbo = None
try:
    import digitalio

    lbo = digitalio.DigitalInOut(LBO_PIN)
    lbo.switch_to_input(pull=digitalio.Pull.UP)   # unwired pin reads high = battery fine
except Exception as e:
    print("no low-battery input:", e)

uart = None
try:
    import busio

    uart = busio.UART(board.TX, board.RX, baudrate=LINK_BAUD, receiver_buffer_size=4096, timeout=0)
except Exception as e:  # no UART on this build, or the pins are taken
    print("no link:", e)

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


link_piece = None      # (name, Piece) loaded over the link; None = the chosen piece from /pieces
pending_piece = None   # a loaded piece waiting for the next bar start


def cur():
    return link_piece if link_piece is not None else pieces[state["piece"]]


def new_player():
    p = Player(cur()[1], blade_notes)
    p.mode = GUIDE_MODES[state["mode"]]
    return p


def cur_title():
    name, piece = cur()
    if piece.title:
        return piece.title
    return name if link_piece is not None else name[:-4]


def send(body):
    """One line to the CoreS3, if it is there. Never raises."""
    if uart is not None and peer_at is not None:
        try:
            uart.write(link.encode(body))
        except Exception as e:
            print("link write:", e)


def status_lines():
    if low_battery:
        last = "LOW BATTERY"
    elif listen:
        last = "%s ok%d x%d" % (LISTEN_NAMES[listen], totals[0], totals[1] + totals[2])
    else:
        # 21 characters fit: the loop is named only when it's on ("click: earbud section")
        loop = player.loop_name()
        last = "click: " + state["click"] if loop == LOOP_MODES[0] else "click: %-6s %s" % (state["click"], loop)
    return (cur_title()[:21],
            "%d bpm x %d%%" % (int(cur()[1].bpm + 0.5), state["speed"]),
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
low_since = None
low_battery = False
last = boot

# --- link and listening state --------------------------------------------------------------
decoder = link.Decoder()
loader = link.Loader()
load_reply = None        # the answer to the last finished load, repeated if E comes again
peer_at = None           # when the last valid line arrived; None = no CoreS3
listen = 0               # 0 off, 1 score (timing), 2 wait (the clock holds at each stroke)
grab = False             # dial events go to the CoreS3
notify = False           # send an N line for every stroke as it falls due
cal = -1                 # blade lit alone for calibration, -1 = none
seq = 0
state_at = boot
sent_key = None          # the state fields last sent, to send at once when one changes
judge = None             # rebuilt whenever the player or its loop changes
judge_rng = None
abs_pos = 0.0            # position in cells that never wraps (see judge.py)
score = [0, 0, 0]        # ok, miss, wrong in the current pass
totals = [0, 0, 0]       # the same since listening was switched on
flashes = {}             # blade -> (colour, until)
loops = 0
worst_ms = 0
info_at = boot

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
        if grab:
            for ev in events:
                if ev[0] == "speed":
                    send("DL %d" % ev[1])
                elif ev[0] == "toggle":
                    send("DP")
            events = ()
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
                link_piece = pending_piece = None
                player = new_player()
                judge = None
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
                judge = None
                show_frame = bar_display(n_blades, 1 + LOOP_MODES.index(name))
                print("loop", name)
            elif kind == "click":
                state["click"] = "earbud" if state["click"] == "off" and earbud is not None else "off"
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

    # --- link: read and act on the CoreS3's lines -------------------------------------------
    lines = ()
    if uart is not None:
        try:
            n = uart.in_waiting
            if n:
                lines = decoder.feed(uart.read(n) or b"")
        except Exception as e:
            print("link read:", e)
    for body in lines:
        peer_at = now
        cmd, arg = link.split(body)
        v = link.ints(arg, 1)
        try:
            if cmd == "HI":
                send("HI %d %d" % (link.PROTO, n_blades))
                sent_key = None
            elif cmd == "T" and v:
                state["speed"] = max(SPEED_MIN, min(SPEED_MAX, v[0]))
                dirty_since = now
            elif cmd == "P" and v:
                player.playing = bool(v[0])
            elif cmd == "R":
                player.restart()
                judge = None
            elif cmd == "M" and v and 0 <= v[0] < len(GUIDE_MODES):
                state["mode"] = v[0]
                player.mode = GUIDE_MODES[v[0]]
                dirty_since = now
            elif cmd == "O" and v and 0 <= v[0] < len(LOOP_MODES):
                player.loop_section = v[0] >= 1
                player.ladder = v[0] == 2
                player.passes = 0
                judge = None
            elif cmd == "K" and v:
                state["click"] = "earbud" if v[0] and earbud is not None else "off"
                dirty_since = now
            elif cmd == "W" and v and 0 <= v[0] < len(LISTEN_NAMES):
                if v[0] != listen:
                    listen = v[0]
                    score = [0, 0, 0]
                    totals = [0, 0, 0]
                    flashes = {}
                    if judge is not None:
                        judge.forget()
            elif cmd == "H":
                v = link.ints(arg, 2)
                if v and listen and player.playing and judge is not None and 0 <= v[0] < n_blades:
                    cps = player.cells_per_second(state["speed"] / 100.0)
                    window = HIT_WINDOW_MS / 1000.0 * cps
                    late = None
                    if listen == 2:
                        if judge.hit_wait(v[0], abs_pos, window):
                            late = 0
                    else:
                        d = judge.hit_timed(v[0], abs_pos - max(0, v[1]) / 1000.0 * cps, window)
                        if d is not None:
                            late = int(d / cps * 1000)
                    if late is None:
                        score[2] += 1
                        totals[2] += 1
                        flashes[v[0]] = (WRONG_COLOR, now + FLASH_MS)
                        send("J %d wrong 0" % v[0])
                    else:
                        score[0] += 1
                        totals[0] += 1
                        flashes[v[0]] = (OK_COLOR, now + FLASH_MS)
                        send("J %d ok %d" % (v[0], late))
            elif cmd == "C" and v and -1 <= v[0] < n_blades:
                cal = v[0]
            elif cmd == "G" and v:
                grab = bool(v[0])
            elif cmd == "B" and v:
                notify = bool(v[0])
            elif cmd == "L":
                load_reply = None
                if not loader.begin(arg):
                    send("LE bad load request")
            elif cmd == "D":
                i = loader.data(arg)
                if i is not None:
                    send("A %d" % i)
            elif cmd == "E":
                if loader.name is None and load_reply is not None:
                    send(load_reply)   # a repeated E: our answer was lost, say it again
                else:
                    loaded = loader.end()
                    if loaded is None:
                        load_reply = "LE lines missing"
                    else:
                        try:
                            pending_piece = (loaded[0], parse_piece(loaded[1], blade_of))
                            load_reply = "LK"
                        except PieceError as e:
                            why = "".join([c if " " <= c <= "~" else "?" for c in e.errors[0]])
                            load_reply = "LE " + why[:150]
                    send(load_reply)
        except Exception as e:  # nothing the CoreS3 sends may stop the player
            print("link:", body, e)

    if peer_at is not None and ticks_diff(now, peer_at) > LINK_TIMEOUT_MS:
        # The CoreS3 went quiet: drop everything that depends on it, keep playing.
        peer_at = None
        listen = 0
        grab = notify = False
        cal = -1
        flashes = {}
        loader.reset()
        if judge is not None:
            judge.forget()
        print("link lost")

    if beep_at is not None and ticks_diff(now, beep_at) >= CLICK_MS:
        earbud.duty_cycle = 0
        beep_at = None

    # --- move the clock ----------------------------------------------------------------------
    rng = player.loop_range()
    if judge is None or rng != judge_rng:
        judge_rng = rng
        judge = Judge(player.loop_strokes(), rng[1] - rng[0])
        abs_pos = player.pos - rng[0]
        judge.start(abs_pos)
        score = [0, 0, 0]
    span = rng[1] - rng[0]
    cps = player.cells_per_second(state["speed"] / 100.0)
    passes = player.passes
    beats = []
    if player.playing:
        cells = dt * cps
        if listen == 2:
            stop = judge.hold(abs_pos + cells)   # wait mode: the clock may not pass an unhit stroke
            if stop is not None:
                cells = max(0.0, stop - abs_pos)
        if cells > 0:
            beats = player.advance_cells(cells)
            abs_pos += cells
            rel = player.pos - rng[0]            # re-seat abs_pos on the player: no drift
            abs_pos = int((abs_pos - rel) / span + 0.5) * span + rel
        for k in judge.reached(abs_pos + 1e-6):   # a hair past, so a held stroke counts as reached
            if notify:
                send("N %d" % judge.blade(k))
        if listen == 1:
            for b in judge.misses(abs_pos, HIT_WINDOW_MS / 1000.0 * cps):
                score[1] += 1
                totals[1] += 1
                flashes[b] = (MISS_COLOR, now + FLASH_MS)
                send("J %d miss 0" % b)
        elif listen == 0:
            judge.forget()
    if player.passes != passes:
        if player.ladder:
            if listen:   # speed up after a clean pass, not after a fixed number of passes
                total = score[0] + score[1] + score[2]
                clean = total > 0 and score[0] >= CLEAN_PASS * total
                faster = state["speed"]
                if clean and faster < LADDER_TOP:
                    faster = min(LADDER_TOP, faster + LADDER_STEP)
            else:
                faster = ladder_speed(state["speed"], player.passes)
            if faster != state["speed"]:
                state["speed"] = faster
                print("ladder speed", faster, "%")
        score = [0, 0, 0]
    if beats and state["click"] == "earbud":
        earbud.frequency = ACCENT_HZ if beats[-1][1] else CLICK_HZ   # frequency first, then duty
        earbud.duty_cycle = EARBUD_ON
        beep_at = now

    if pending_piece is not None and (not player.playing or [b for b in beats if b[1]]):
        # A loaded piece starts while paused or on a bar start, never mid-bar.
        was_playing = player.playing
        link_piece = pending_piece
        pending_piece = None
        player = new_player()
        player.playing = was_playing
        judge = None
        print("playing link piece", link_piece[0])

    # --- pods --------------------------------------------------------------------------------
    if cal >= 0:
        frame = [(0, 0, 0)] * n_blades
        frame[cal] = CAL_COLOR
        show(frame)
    elif gestures.choosing and show_frame is not None:
        show(show_frame)
    elif show_frame is not None and ticks_diff(now, show_until) < SHOW_MS:
        show(show_frame)
    elif low_battery:
        show(player.stickers)
    elif listen and player.playing and judge is not None:
        frame = list(player.frame())
        if listen == 2 and player.mode != "off":
            for k in judge.pending():            # the stroke the clock is waiting for stays lit
                frame[judge.blade(k)] = HAND_COLORS[judge.hand(k)]
        for b in list(flashes):
            if ticks_diff(flashes[b][1], now) > 0:
                frame[b] = flashes[b][0]
            else:
                del flashes[b]
        show(limit_current(frame))
    else:
        show(player.frame())

    # --- link: state and loop figures to the CoreS3 -------------------------------------------
    loops += 1
    if int(dt * 1000) > worst_ms:
        worst_ms = int(dt * 1000)
    if peer_at is not None:
        key = (player.playing, state["speed"], state["mode"], player.loop_name(), state["click"],
               listen, low_battery, grab, link_piece is None, state["piece"])
        if key != sent_key or ticks_diff(now, state_at) >= STATE_MS:
            sent_key = key
            state_at = now
            seq = (seq + 1) % 10000
            cell = int(player.pos)
            per_bar = player.piece.cells_per_bar
            name = cur()[0] if link_piece is None else "link:" + link_piece[0]
            send(link.state_line(
                (seq, player.playing, state["speed"], state["mode"],
                 LOOP_MODES.index(player.loop_name()), state["click"] == "earbud", listen,
                 low_battery, grab, cell // per_bar + 1,
                 cell % per_bar // player.piece.cells_per_beat + 1, player.length // per_bar,
                 player.passes), link.clip(name, 80)))
        if ticks_diff(now, info_at) >= INFO_MS:
            send("I %d %d" % (loops * 1000 // INFO_MS, worst_ms))
    if ticks_diff(now, info_at) >= INFO_MS:
        info_at = now
        loops = 0
        worst_ms = 0

    if screen:
        screen.show(status_lines())   # sends only lines that changed
        screen.tick(now)
