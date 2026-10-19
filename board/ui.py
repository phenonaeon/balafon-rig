# Dial gestures and the optional OLED status screen.
# Gestures and Screen are plain logic (tests drive them with fake times and a fake display);
# displayio and friends are only imported when open_screen() runs on the board.

DIM_LEVEL = 0.05       # OLED contrast looks nearly linear-to-dark: 5 % is dim but readable
LINE_PX = 16           # 4 lines of terminalio text (6x14) on 64 rows
OLED_ADDRS = (0x3D, 0x3C)   # #938 ships at 0x3D; a jumper moves it to 0x3C

# ticks_ms wraps; same arithmetic as code.py
_PERIOD = 1 << 29
_HALF = _PERIOD // 2


def ticks_diff(a, b):
    return ((a - b + _HALF) % _PERIOD) - _HALF


class Gestures:
    """Turns dial samples (time, button down, clicks turned) into events:
    ("speed", n)    turn
    ("piece", n)    hold + turn; ("piece_done",) when that press is released
    ("toggle",)     single press, decided double_ms after release (it might become a double)
    ("mode",)       second press within double_ms of the first one's release
    ("loop",)       press held long_ms..very_long_ms, decided on release
    ("click",)      press held very_long_ms: fires while still held, so you know when to let go
    """

    def __init__(self, double_ms, long_ms, very_long_ms):
        self.double_ms = double_ms
        self.long_ms = long_ms
        self.very_long_ms = very_long_ms
        self.down_at = None     # when the current press started
        self.turned = False     # turned during this press: it chooses a piece
        self.second = False     # this press is the second half of a double
        self.fired = False      # this press already fired "click"
        self.single_at = None   # a short press ended here and may still become a double

    @property
    def choosing(self):
        return self.down_at is not None and self.turned

    def update(self, now, down, delta):
        out = []
        if self.single_at is not None and ticks_diff(now, self.single_at) >= self.double_ms:
            self.single_at = None
            out.append(("toggle",))
        if down and self.down_at is None:
            self.down_at = now
            self.turned = self.fired = False
            self.second = self.single_at is not None
            self.single_at = None
        if delta:
            out.append(("piece" if self.down_at is not None else "speed", delta))
            if self.down_at is not None:
                self.turned = True
        if self.down_at is not None:
            held = ticks_diff(now, self.down_at)
            if not down:
                self.down_at = None
                if self.turned:
                    out.append(("piece_done",))
                elif self.second:
                    out.append(("mode",))
                elif self.fired:
                    pass
                elif held >= self.long_ms:
                    out.append(("loop",))
                else:
                    self.single_at = now
            elif not (self.turned or self.second or self.fired) and held >= self.very_long_ms:
                self.fired = True
                out.append(("click",))
        return out


class Screen:
    """Four text lines. Sends to the panel only when a line changed (each send blocks the loop
    for tens of ms at 100 kHz I2C); dims after dim_ms without dial input."""

    def __init__(self, display, labels, dim_ms, now):
        self.display = display
        self.labels = labels
        self.dim_ms = dim_ms
        self.active = now
        self.dimmed = False

    def show(self, lines):
        changed = False
        for lb, text in zip(self.labels, lines):
            if lb.text != text:
                lb.text = text
                changed = True
        if changed:
            self.display.refresh()

    def wake(self, now):
        self.active = now
        if self.dimmed:
            self.display.brightness = 1.0
            self.dimmed = False

    def tick(self, now):
        if not self.dimmed and ticks_diff(now, self.active) >= self.dim_ms:
            self.display.brightness = DIM_LEVEL
            self.dimmed = True


def release_displays():
    """A display survives soft reloads and holds the I2C bus: free it before anything uses I2C."""
    try:
        import displayio
        displayio.release_displays()
    except ImportError:
        pass


OLED_ROTATION = 90   # the #4741 sits landscape on the slope (sockets up/down the slope); use 270 if the text is upside down


def open_screen(i2c, dim_ms, now):
    """The #4741 SSD1327 (1.5" 128x128 grayscale) on the shared I2C bus, or an exception if it (or its libraries) is missing."""
    import displayio
    import terminalio
    import adafruit_ssd1327
    from adafruit_display_text import label
    from i2cdisplaybus import I2CDisplayBus

    if not i2c.try_lock():
        raise RuntimeError("I2C bus busy")
    try:
        found = i2c.scan()
    finally:
        i2c.unlock()
    addrs = [a for a in OLED_ADDRS if a in found]
    if not addrs:
        raise RuntimeError("no OLED at 0x3D or 0x3C")
    bus = I2CDisplayBus(i2c, device_address=addrs[0])
    display = adafruit_ssd1327.SSD1327(bus, width=128, height=128, auto_refresh=False, rotation=OLED_ROTATION)
    group = displayio.Group()
    labels = []
    for i in range(4):
        lb = label.Label(terminalio.FONT, text="", x=0, y=LINE_PX // 2 - 1 + LINE_PX * i)
        group.append(lb)
        labels.append(lb)
    display.root_group = group
    return Screen(display, labels, dim_ms, now)
