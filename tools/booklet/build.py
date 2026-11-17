"""Balafon rig bench booklet: landscape Letter PDF, built from content.py + figs.py.

    python tools/booklet/build.py          -> guide/Balafon Rig Bench Booklet.pdf (+ .html beside it)

Needs Google Chrome (headless print-to-PDF). Every page is a fixed 11 x 8.5 in sheet; the build fails if any page's
content overflows its sheet.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_DIR = os.path.join(ROOT, "guide")
NAME = "Balafon Rig Bench Booklet"
CHROME = [p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                      "/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if os.path.exists(p)]

CSS = """
@page { size: 11in 8.5in; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: "Segoe UI", Arial, Helvetica, sans-serif; color: #1F2430; font-size: 10.2pt; line-height: 1.33; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 11in; height: 8.5in; padding: 0.38in 0.45in 0.3in; position: relative; overflow: hidden; page-break-after: always; break-after: page; display: flex; flex-direction: column; }
.page:last-child { page-break-after: auto; }
.inner { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; }
header { display: flex; align-items: center; gap: 12px; margin-bottom: 7px; }
.tag { flex: 0 0 auto; min-width: 46px; height: 46px; padding: 0 9px; border-radius: 23px; background: #F2B705; border: 2px solid #1F2430; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 15pt; }
.tag.t { background: #2F6FDE; color: #fff; } .tag.k { background: #1F2430; color: #fff; }
h1 { font-size: 19pt; line-height: 1.1; margin: 0; letter-spacing: -0.2px; }
.sub { color: #5B6472; font-size: 10pt; margin-top: 2px; }
.kicker { font-size: 7.6pt; letter-spacing: 1.2px; font-weight: 700; color: #5B6472; text-transform: uppercase; }
footer { flex: 0 0 auto; border-top: 1px solid #C9CED6; margin-top: 6px; padding-top: 4px; display: flex; justify-content: space-between; color: #5B6472; font-size: 8pt; }
.cols { display: grid; gap: 12px; flex: 1 1 auto; min-height: 0; }
.c2 { grid-template-columns: 1fr 1fr; } .c3 { grid-template-columns: 1fr 1fr 1fr; } .c21 { grid-template-columns: 1.55fr 1fr; } .c12 { grid-template-columns: 1fr 1.55fr; } .c11 { grid-template-columns: 1.15fr 1fr; }
.col { min-width: 0; display: flex; flex-direction: column; gap: 8px; }
.card { border: 1.4px solid #1F2430; border-radius: 9px; padding: 8px 10px; background: #fff; }
.card.soft { border: 1px solid #C9CED6; background: #F4F6F9; }
.card h2, h2 { font-size: 11pt; margin: 0 0 4px; }
h3 { font-size: 9.6pt; margin: 6px 0 2px; }
p { margin: 0 0 5px; }
.fig { width: 100%; height: auto; display: block; }
.figbox { background: #F7F8FA; border: 1px solid #DCE0E6; border-radius: 7px; padding: 5px 6px; }
ol.steps { list-style: none; margin: 0; padding: 0; counter-reset: s; }
ol.steps > li { counter-increment: s; position: relative; padding: 0 0 0 39px; margin: 0 0 3px; }
ol.steps > li::before { content: counter(s); position: absolute; left: 15px; top: 0; width: 19px; text-align: right; font-weight: 700; color: #5B6472; font-size: 8.6pt; }
ol.steps > li::after { content: ""; position: absolute; left: 0; top: 2.5px; width: 9px; height: 9px; border: 1.2px solid #1F2430; border-radius: 2px; background: #fff; }
ol.steps.cont { counter-reset: s var(--from); }
ul { margin: 0 0 5px; padding-left: 15px; } li { margin-bottom: 2px; }
b.k { background: #FFF1C2; padding: 0 3px; border-radius: 3px; }
.why { color: #5B6472; }
.call { border-radius: 8px; padding: 6px 9px; font-size: 9.2pt; }
.call.warn { background: #FDECEC; border: 1.2px solid #D7263D; } .call.tip { background: #EAF6EE; border: 1.2px solid #2E9E5B; } .call.chk { background: #FFF6DA; border: 1.2px solid #C99700; } .call.note { background: #EEF3FD; border: 1.2px solid #2F6FDE; }
.call b:first-child { text-transform: uppercase; font-size: 7.8pt; letter-spacing: 0.8px; display: block; margin-bottom: 1px; }
table { border-collapse: collapse; width: 100%; font-size: 8.7pt; }
th { text-align: left; background: #1F2430; color: #fff; padding: 3.5px 6px; font-size: 7.8pt; letter-spacing: 0.6px; text-transform: uppercase; }
td { padding: 3px 6px; border-bottom: 1px solid #DCE0E6; vertical-align: top; }
tr:nth-child(even) td { background: #F7F8FA; }
td.tick { width: 16px; } td.tick::before { content: ""; display: inline-block; width: 9px; height: 9px; border: 1.2px solid #1F2430; border-radius: 2px; background: #fff; }
.sw { display: inline-block; width: 18px; height: 7px; border-radius: 4px; border: 1px solid #1F2430; vertical-align: middle; margin-right: 4px; }
.ref { display: inline-block; background: #2F6FDE; color: #fff; font-weight: 700; font-size: 7.6pt; border-radius: 8px; padding: 0 6px; line-height: 1.5; vertical-align: 1px; }
.cover { justify-content: center; }
.cover h1 { font-size: 40pt; letter-spacing: -1px; } .cover .sub { font-size: 14pt; margin-top: 8px; }
.toc { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 4px 22px; font-size: 9.6pt; margin-top: 20px; }
.toc div { display: flex; justify-content: space-between; border-bottom: 1px dotted #9AA3B2; padding: 2px 0; }
.small { font-size: 8.4pt; color: #5B6472; }
.grow { flex: 1 1 auto; }
"""

MEASURE = """
<script>
window.addEventListener('load', function () {
  var bad = [];
  document.querySelectorAll('.page').forEach(function (p, i) {
    var inner = p.querySelector('.inner');
    var over = inner.scrollHeight - inner.clientHeight;
    var wide = 0;
    p.querySelectorAll('.col, .card, table').forEach(function (e) { wide = Math.max(wide, e.scrollWidth - e.clientWidth); });
    bad.push((i + 1) + ':' + over + ':' + wide);
  });
  var pre = document.createElement('pre'); pre.id = 'm'; pre.textContent = bad.join(' '); document.body.appendChild(pre);
});
</script>
"""


def render(fs):
    """fs: {page index: font size in pt} for pages that needed shrinking to fit."""
    pages = content.pages()
    n = len(pages)
    out = []
    for i, pg in enumerate(pages):
        st = ' style="font-size:%.1fpt"' % fs[i] if i in fs else ""
        if pg.get("cover"):
            out.append('<section class="page cover"%s><div class="inner">%s</div></section>' % (st, pg["body"]))
            continue
        foot = '<footer><span>%s</span><span>Balafon rig bench booklet · page %d of %d</span></footer>' % (pg.get("foot", ""), i + 1, n)
        head = ('<header><div class="tag %s">%s</div><div><div class="kicker">%s</div><h1>%s</h1><div class="sub">%s</div></div></header>'
                % (pg.get("tagcls", ""), pg["tag"], pg.get("kicker", ""), pg["title"], pg.get("sub", "")))
        out.append('<section class="page"%s>%s<div class="inner">%s</div>%s</section>' % (st, head, pg["body"], foot))
    return n, "<!doctype html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>%s<!--MEASURE--></body></html>" % (NAME, CSS, "".join(out))


BASE_PT, MIN_PT = 10.2, 8.8


def measure(html):
    mp = os.path.join(OUT_DIR, "_measure.html")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(html.replace("<!--MEASURE-->", MEASURE).replace("@page { size: 11in 8.5in; margin: 0; }", ""))
    dom = subprocess.run([CHROME[0], "--headless=new", "--disable-gpu", "--virtual-time-budget=8000", "--window-size=1056,816", "--dump-dom", url(mp)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    os.remove(mp)
    m = dom.split('<pre id="m">')[-1].split("</pre>")[0].split()
    return [(int(x.split(":")[0]) - 1, int(x.split(":")[1]), int(x.split(":")[2])) for x in m]


def url(p):
    return "file:///" + p.replace("\\", "/").replace(" ", "%20")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if not CHROME:
        raise SystemExit("Chrome not found")
    fs = {}
    for _ in range(8):                      # shrink only the pages that overflow, 0.2 pt at a time
        n, html = render(fs)
        m = measure(html)
        over = [(i, h, w) for i, h, w in m if h > 1 or w > 1]
        if not over or len(m) != n:
            break
        for i, h, w in over:
            fs[i] = round(fs.get(i, BASE_PT) - 0.2, 1)
    hp = os.path.join(OUT_DIR, NAME + ".html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(html)
    print("pages:", n, "| measured:", len(m), "| shrunk pages (page: pt):", {i + 1: v for i, v in sorted(fs.items())} or "none")
    pdf = os.path.join(OUT_DIR, NAME + ".pdf")
    subprocess.run([CHROME[0], "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000", "--print-to-pdf=" + pdf, url(hp)],
                   capture_output=True)
    print("wrote", pdf, os.path.getsize(pdf) // 1024, "KB")
    bad = [(i + 1, h, w) for i, h, w in over] + [(i + 1, v) for i, v in fs.items() if v < MIN_PT]
    if bad or len(m) != n:
        raise SystemExit("FAIL: pages overflow or text below %.1f pt: %s" % (MIN_PT, bad))


if __name__ == "__main__":
    main()
