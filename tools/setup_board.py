"""One-time board setup over USB serial (the ESP32 has no USB drive).

    python tools/setup_board.py            # finds the board's COM port
    python tools/setup_board.py --port COM5

Asks for your WiFi name and password in THIS terminal (the password is not echoed or logged).
It generates the Web Workflow password itself, then writes settings.toml onto the board,
resets it, and saves the board's IP address and web password to board/.host and board/.webpass
(both git-ignored) for deploy.py.
"""
import argparse
import getpass
import os
import re
import secrets
import sys
import time

import serial
from serial.tools import list_ports

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "board")
USB_SERIAL_VIDS = {0x1A86: "WCH CH343 (the Mini Sparkle Motion's USB-serial chip)"}


def find_port():
    found = [p for p in list_ports.comports() if p.vid in USB_SERIAL_VIDS]
    if len(found) == 1:
        return found[0].device
    if not found:
        sys.exit("No board found. Is it plugged in with a DATA USB-C cable? Is the serial driver installed?")
    sys.exit("Several boards found: %s. Pass --port." % ", ".join(p.device for p in found))


class Repl:
    def __init__(self, port):
        self.s = serial.Serial(port, 115200, timeout=0.2)

    def read_until(self, marker, seconds):
        buf = b""
        end = time.time() + seconds
        while time.time() < end:
            buf += self.s.read(256)
            if marker in buf:
                return buf.decode(errors="replace")
        raise TimeoutError("no %r from the board; got: %r" % (marker, buf[-200:]))

    def prompt(self):
        for _ in range(3):
            self.s.write(b"\x03")      # Ctrl-C: stop code.py
            time.sleep(0.3)
        self.s.reset_input_buffer()
        self.s.write(b"\r\n")
        try:
            self.read_until(b">>> ", 3)
        except TimeoutError:
            self.s.write(b"\r\n")      # "Press any key to enter the REPL"
            self.read_until(b">>> ", 5)
        self.settle()

    def settle(self):
        """Wait until the board stops printing (banner, status line) before typing."""
        quiet_since = time.time()
        end = time.time() + 3
        while time.time() < end and time.time() - quiet_since < 0.5:
            if self.s.read(256):
                quiet_since = time.time()

    def run(self, line, seconds=10, tries=3):
        """Run one line of Python at the >>> prompt and return its printed output.

        The REPL sometimes drops the first character typed (seen on this board), so the echo
        is checked and the line retried if it came back mangled."""
        for _ in range(tries):
            self.s.reset_input_buffer()
            self.s.write(line.encode() + b"\r\n")
            out = self.read_until(b">>> ", seconds)
            echo, _, rest = out.partition("\n")
            if line[:20] in echo:
                return rest.rsplit(">>> ", 1)[0].strip()
            self.settle()
        raise RuntimeError("the board kept mangling the command echo")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port")
    a = ap.parse_args()
    port = a.port or find_port()
    print("Board on", port)

    ssid = input("WiFi name (2.4 GHz network): ").strip()
    wifi_pw = getpass.getpass("WiFi password (not shown): ")
    web_pw = secrets.token_urlsafe(12)
    toml = ('CIRCUITPY_WIFI_SSID = "%s"\nCIRCUITPY_WIFI_PASSWORD = "%s"\nCIRCUITPY_WEB_API_PASSWORD = "%s"\n'
            % (ssid.replace('"', '\\"'), wifi_pw.replace('"', '\\"'), web_pw))

    r = Repl(port)
    r.prompt()
    print("Writing settings.toml ...")
    out = r.run("f=open('/settings.toml','w');n=f.write(%r);f.close();print('wrote',n)" % toml)
    if not out.startswith("wrote"):
        sys.exit("Could not write settings.toml: " + out)
    r.s.write(b"import microcontroller;microcontroller.reset()\r\n")
    r.s.close()
    del wifi_pw, toml

    print("Resetting and joining WiFi ...")
    time.sleep(8)
    ip = None
    for _ in range(4):
        try:
            r = Repl(port)
            r.prompt()
            out = r.run("import wifi;print(wifi.radio.ipv4_address)")
            r.s.close()
            m = re.search(r"\d+\.\d+\.\d+\.\d+", out)
            if m:
                ip = m.group(0)
                break
        except (TimeoutError, serial.SerialException):
            pass
        time.sleep(3)

    with open(os.path.join(BOARD, ".webpass"), "w") as f:
        f.write(web_pw)
    if not ip:
        sys.exit("settings.toml written, but the board has no IP yet. Check the WiFi name/password "
                 "(2.4 GHz only) and run this again.")
    with open(os.path.join(BOARD, ".host"), "w") as f:
        f.write(ip)
    print("Board is on WiFi at http://%s/  (saved for deploy.py)" % ip)


if __name__ == "__main__":
    main()
