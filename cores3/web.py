# The phone / PC page: routes for adafruit_httpserver. No hardware here: `pool` is the board's
# socketpool.SocketPool or, in the tests, Python's socket module.
# Everything the page does goes through Hub.command(), the same as the touch screen.
from adafruit_httpserver import BAD_REQUEST_400, GET, NOT_FOUND_404, POST, FileResponse, JSONResponse, Response, Server

from library import clean_name


def _text(request):
    """The request body as text, or None if it isn't UTF-8."""
    try:
        return (request.body or b"").decode("utf-8")
    except UnicodeError:
        return None


def unquote(text):
    """URL-decoding ('my%20piece' or 'my+piece' -> 'my piece'); the server library leaves it to us.
    Returns "" for anything that does not decode to UTF-8 text."""
    data = text.replace("+", " ").encode("utf-8")
    out = bytearray()
    i = 0
    while i < len(data):
        if data[i] == 37 and i + 3 <= len(data):
            try:
                out.append(int(data[i + 1:i + 3].decode("utf-8"), 16))
                i += 3
                continue
            except (ValueError, UnicodeError):
                pass
        out.append(data[i])
        i += 1
    try:
        return bytes(out).decode("utf-8")
    except UnicodeError:
        return ""


def _name(request):
    return unquote(request.query_params.get("name", "", safe=False) or "")


def make_server(pool, hub, lib, www, now, set_clock=None):
    """www: the folder holding index.html. now: () -> ms. set_clock: (y, mo, d, h, mi, s) -> None."""
    server = Server(pool, root_path=www, debug=False)
    server.request_buffer_size = 2048

    def bad(request, why):
        return JSONResponse(request, {"ok": False, "error": why}, status=BAD_REQUEST_400)

    @server.route("/", GET)
    def index(request):
        return FileResponse(request, "index.html", www)

    @server.route("/api/state", GET)
    def state(request):
        return JSONResponse(request, hub.snapshot())

    @server.route("/api/cmd", POST)
    def cmd(request):
        try:
            data = request.json()
        except ValueError:
            data = None
        if not isinstance(data, dict) or not isinstance(data.get("c"), str):
            return bad(request, 'send {"c": command, "v": value}')
        err = hub.command(data["c"], data.get("v"), now())
        return JSONResponse(request, {"ok": not err, "error": err})

    @server.route("/api/piece", GET)
    def piece_get(request):
        text = lib.read(_name(request))
        if text is None:
            return Response(request, "no such piece", status=NOT_FOUND_404)
        return Response(request, text, content_type="text/plain; charset=utf-8")

    @server.route("/api/piece", POST)
    def piece_put(request):
        name = _name(request)
        text = _text(request)
        if text is None:
            return bad(request, "the piece must be UTF-8 text")
        errors = lib.write(name, text)
        if not errors:
            hub.refresh()
            if hub.piece_name and hub.piece_name == clean_name(name):
                hub.command("select", hub.piece_name, now())   # the edited piece is playing: reload it
        return JSONResponse(request, {"ok": not errors, "errors": errors})

    @server.route("/api/check", POST)
    def check(request):
        text = _text(request)
        if text is None:
            return bad(request, "the piece must be UTF-8 text")
        return JSONResponse(request, {"ok": True, "errors": lib.check(text)[1]})

    @server.route("/api/delete", POST)
    def delete(request):
        name = _name(request)
        err = lib.delete(name)
        if not err:
            hub.forget(clean_name(name))
        hub.refresh()
        return JSONResponse(request, {"ok": not err, "error": err})

    @server.route("/api/log", GET)
    def log(request):
        return Response(request, lib.read_log(), content_type="text/plain; charset=utf-8")

    @server.route("/api/time", POST)
    def time_set(request):
        try:
            t = request.json().get("t")
            parts = [int(v) for v in t]
        except (ValueError, TypeError, AttributeError):
            return bad(request, 'send {"t": [year, month, day, hour, minute, second]}')
        if len(parts) != 6 or not (2024 <= parts[0] <= 2099 and 1 <= parts[1] <= 12 and 1 <= parts[2] <= 31
                                   and 0 <= parts[3] <= 23 and 0 <= parts[4] <= 59 and 0 <= parts[5] <= 59):
            return bad(request, "not a date and time")
        if set_clock is not None:
            set_clock(*parts)
        return JSONResponse(request, {"ok": True})

    return server
