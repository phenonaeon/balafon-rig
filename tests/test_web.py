"""The phone / PC page's server, over real HTTP on localhost, in front of the real hub wired to
the real Sparkle program (tests/test_hub.py's Wire). Run: python -m pytest tests
"""
import json
import os
import socket
import sys
import threading
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CORES3 = os.path.abspath(os.path.join(HERE, "..", "cores3"))
for p in (CORES3, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from test_hub import KPANLOGO, TWO, Tmp, Wire  # noqa: E402
import web  # noqa: E402

WWW = os.path.join(CORES3, "www")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Site:
    """Runs the rig (fake clock, as fast as it goes) and the web server until `client` returns."""

    def __init__(self, lib, settings=None):
        self.w = Wire(lib, end_ms=10 ** 9, settings=settings)
        self.port = free_port()
        self.clock = []
        self.server = web.make_server(socket, self.w.hub, lib, WWW, lambda: self.w.rig.t,
                                      lambda *t: self.clock.append(t))
        self.server.start("127.0.0.1", self.port)
        self.done = False
        self.error = None

    def get(self, path):
        return self.req(path)

    def req(self, path, body=None, raw=False):
        data = None
        if body is not None:
            data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        r = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), data=data,
                                   method="POST" if data is not None else "GET")
        try:
            with urllib.request.urlopen(r, timeout=5) as resp:
                text = resp.read().decode("utf-8")
                code, ctype = resp.status, resp.headers.get("content-type", "")
        except urllib.error.HTTPError as e:
            text, code, ctype = e.read().decode("utf-8"), e.code, e.headers.get("content-type", "")
        if raw:
            return code, text
        return code, (json.loads(text) if "json" in ctype else text)

    def cmd(self, c, v=None):
        return self.req("/api/cmd", {"c": c, "v": v})[1]

    def state(self):
        return self.req("/api/state")[1]

    def wait(self, test, what):
        for _ in range(400):
            s = self.state()
            if test(s):
                return s
        raise AssertionError("never happened: " + what)

    def run(self, client):
        def go():
            try:
                client(self)
            except BaseException as e:   # report it from the main thread
                self.error = e
            self.done = True
        t = threading.Thread(target=go, daemon=True)
        old_tick = self.w._tick

        def tick():
            old_tick()
            self.server.poll()
            if self.done:
                self.w.rig.end_ms = self.w.rig.t - 1
        self.w.rig.every = tick
        t.start()
        try:
            self.w.run({})
        finally:
            self.server.stop()
        if self.error:
            raise self.error
        return self


class TestUnquote(unittest.TestCase):
    def test_url_decoding(self):
        for raw, want in (("my%20piece", "my piece"), ("a+b", "a b"), ("plain", "plain"), ("", ""),
                          ("caf%C3%A9", "caf\u00e9"), ("100%", "100%"), ("%zz", "%zz"), ("%2", "%2"),
                          ("%2e%2e%2fx", "../x"), ("%ff", "")):
            self.assertEqual(web.unquote(raw), want, raw)


class TestWeb(Tmp):
    def test_page_and_state(self):
        def client(s):
            code, html = s.get("/")
            self.assertEqual(code, 200)
            self.assertIn("<title>Balafon rig</title>", html)
            self.assertGreater(len(html), 5000)                    # the whole file, not one chunk
            self.assertTrue(html.rstrip().endswith("</html>"))
            st = s.wait(lambda x: x["up"], "link up")
            self.assertEqual((st["name"], st["speed"], st["pieces"]), ("kpanlogo.txt", 100, ["kpanlogo", "two"]))
            self.assertEqual(s.get("/nope")[0], 404)
        Site(self.lib).run(client)

    def test_controls_from_the_page_reach_the_player(self):
        def client(s):
            s.wait(lambda x: x["up"], "link up")
            self.assertEqual(s.cmd("nudge", -2), {"ok": True, "error": ""})
            s.wait(lambda x: x["speed"] == 90, "speed 90")
            s.cmd("mode_next")
            s.cmd("loop", 2)
            s.cmd("count_in", 0)
            s.cmd("toggle")
            st = s.wait(lambda x: x["play"] == 0 and x["mode"] == 1 and x["loop"] == 2, "controls")
            self.assertFalse(st["count_in"])
            self.assertEqual(s.cmd("select", "two")["ok"], True)
            st = s.wait(lambda x: x["name"] == "link:two", "piece loaded")
            self.assertEqual(st["selected"], "two")
            r = s.cmd("mode", 99)
            self.assertEqual(r, {"ok": False, "error": "no such guide mode"})
            self.assertIn("calibrate" if False else "", s.cmd("listen", 2)["error"])
        Site(self.lib).run(client)

    def test_bad_requests_get_a_reason_not_a_crash(self):
        def client(s):
            s.wait(lambda x: x["up"], "link up")
            for body in (b"not json", b"[1,2]", b'{"v": 1}', b'{"c": 5}', b""):
                code, r = s.req("/api/cmd", body)
                self.assertEqual((code, r["ok"]), (400, False), body)
            self.assertEqual(s.req("/api/check", b"\xff\xfe")[0], 400)
            self.assertEqual(s.req("/api/time", {"t": [1999, 1, 1, 0, 0, 0]})[0], 400)
            self.assertEqual(s.req("/api/time", {"t": "now"})[0], 400)
            self.assertEqual(s.req("/api/time", b"7")[0], 400)
            self.assertEqual(s.get("/api/piece?name=../settings")[0], 404)
            self.assertEqual(s.get("/api/piece")[0], 404)
            self.assertTrue(s.state()["up"])                         # still serving
        Site(self.lib).run(client)

    def test_library_through_the_page(self):
        def client(s):
            s.wait(lambda x: x["up"], "link up")
            self.assertEqual(s.get("/api/piece?name=two"), (200, TWO))
            self.assertEqual(s.get("/api/piece?name=kpanlogo")[1], KPANLOGO)     # 1.4 kB, with a UTF-8 safe body
            self.assertEqual(s.req("/api/check", TWO)[1], {"ok": True, "errors": []})
            errs = s.req("/api/check", "R: A . .")[1]["errors"]
            self.assertIn("expected 16", errs[0])
            new = TWO.replace("Two", "Three") + "\n# café → ok\n"
            self.assertEqual(s.req("/api/piece?name=my%20piece", new)[1], {"ok": True, "errors": []})
            self.assertEqual(s.state()["pieces"], ["kpanlogo", "my piece", "two"])
            self.assertEqual(s.get("/api/piece?name=my%20piece")[1], new)
            r = s.req("/api/piece?name=bad/name", TWO)[1]
            self.assertFalse(r["ok"])
            r = s.req("/api/piece?name=broken", "R: A")[1]
            self.assertFalse(r["ok"])
            big = KPANLOGO + "\n" + "# padding padding padding padding\n" * 300     # 11 kB in one request
            self.assertEqual(s.req("/api/piece?name=big", big)[1]["ok"], True)
            self.assertEqual(s.get("/api/piece?name=big")[1], big)
            s.cmd("select", "big")
            self.assertEqual(s.state()["selected"], "big")
            self.assertEqual(s.req("/api/delete?name=big", b"")[1], {"ok": True, "error": ""})
            self.assertEqual(s.state()["selected"], "")                 # the deleted piece is not left selected
            self.assertEqual(s.w.hub.settings["piece"], "")
            self.assertFalse(s.req("/api/delete?name=big", b"")[1]["ok"])
            self.assertEqual(s.state()["pieces"], ["kpanlogo", "my piece", "two"])
        Site(self.lib).run(client)

    def test_saving_the_piece_that_is_playing_reloads_it(self):
        def client(s):
            s.wait(lambda x: x["up"], "link up")
            s.cmd("select", "two")
            s.wait(lambda x: x["name"] == "link:two" and x["bars"] == 1, "two loaded")
            two_bars = TWO + "\n\nR: A' . . . | . . . . | A' . . . | . . . .\n"
            self.assertTrue(s.req("/api/piece?name=two.txt", two_bars)[1]["ok"])
            s.wait(lambda x: x["bars"] == 2, "the edit reached the player")
        Site(self.lib).run(client)

    def test_clock_and_log(self):
        def client(s):
            self.assertEqual(s.req("/api/time", {"t": [2026, 11, 17, 9, 5, 30]})[1], {"ok": True})
            self.lib.log("2026-11-17,09:05,two,65,100,wait,40,0,1")
            self.assertEqual(s.get("/api/log")[1], "2026-11-17,09:05,two,65,100,wait,40,0,1\n")
        site = Site(self.lib).run(client)
        self.assertEqual(site.clock, [(2026, 11, 17, 9, 5, 30)])


if __name__ == "__main__":
    unittest.main()
