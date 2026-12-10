"""Render SVG diagrams to cropped PNGs through headless Chrome/Edge (needs Pillow).

    from diagram_render import render_png
    render_png(svg_markup, "out/fig1.png", number=1, title="System context",
               subtitle="callers · system · counterparts", caption="One sentence of insight.")
"""
import io
import os
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageChops

from diagram_svg import esc

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
CSS = io.open(os.path.join(ASSETS, "diagram.css"), encoding="utf-8").read()
SVG_WIDTH = 1400
PAGE_WIDTH = SVG_WIDTH + 64
PNG_WIDTH = 2000
FIG_LABEL = "Fig."
BROWSER_CANDIDATES = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)


def find_browser():
    override = os.environ.get("DIAGRAM_BROWSER")
    if override and os.path.exists(override):
        return override
    for path in BROWSER_CANDIDATES:
        if os.path.exists(path):
            return path
    found = shutil.which("chrome") or shutil.which("msedge") or shutil.which("google-chrome")
    if not found:
        raise RuntimeError("No Chrome/Edge found; set DIAGRAM_BROWSER to the executable path.")
    return found


def page(number, title, subtitle, svg, caption, lang="en", theme="slate"):
    fonts = ("https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800"
             "&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap")
    return ('<!doctype html><html lang="%s" class="solo" data-theme="%s"><head><meta charset="utf-8">'
            '<link rel="stylesheet" href="%s"><style>%s</style></head><body><div class="wrap">'
            '<section class="fig"><header><span class="no">%s %s</span><h2>%s</h2><span class="sub">%s</span></header>'
            '<figure><div class="scroll">%s</div><figcaption>%s</figcaption></figure></section></div></body></html>'
            % (lang, theme, fonts, CSS, FIG_LABEL, number, esc(title), esc(subtitle), svg, esc(caption)))


def browser_timeout():
    return int(os.environ.get("DIAGRAM_TIMEOUT", "90"))


def _kill_tree(proc):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, 9)
        except ProcessLookupError:
            pass
    proc.kill()


def _run_browser(cmd, timeout):
    """Run the browser; on timeout kill it and all its children (headless Chrome can hang and leave orphans)."""
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            start_new_session=(os.name != "nt"))
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
        proc.wait()
        raise RuntimeError("browser timed out after %ds (set DIAGRAM_TIMEOUT, or DIAGRAM_BROWSER to another Chrome/Edge)"
                           % timeout)
    if proc.returncode:
        raise RuntimeError("browser exited with code %d" % proc.returncode)


def render_png(svg, png_path, number, title, subtitle, caption, lang="en", theme="slate"):
    # wide or tall canvases (grid layout) are shown at their natural width so labels stay readable
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    vw, vh = (float(vb.group(1)), float(vb.group(2))) if vb else (SVG_WIDTH, 800)
    svg_width = int(max(SVG_WIDTH, min(vw, 2400)))
    svg = svg.replace('<svg class="d"', '<svg class="d" style="width:%dpx"' % svg_width, 1)
    page_width = svg_width + 64
    window_h = max(1500, int(svg_width * vh / vw) + 400)
    html_doc = page(number, title, subtitle, svg, caption, lang, theme)
    os.makedirs(os.path.dirname(os.path.abspath(png_path)), exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html_file = os.path.join(tmp, "p.html")
        io.open(html_file, "w", encoding="utf-8").write(html_doc)
        raw = os.path.join(tmp, "raw.png")
        scale = max(PNG_WIDTH, page_width) / page_width
        _run_browser([find_browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                      "--no-first-run", "--no-default-browser-check", "--user-data-dir=" + os.path.join(tmp, "profile"),
                      "--virtual-time-budget=8000", "--force-device-scale-factor=%f" % scale,
                      "--window-size=%d,%d" % (page_width, window_h), "--screenshot=" + raw,
                      "file:///" + html_file.replace("\\", "/")], browser_timeout())
        im = Image.open(raw).convert("RGB")
        bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
        box = ImageChops.difference(im, bg).getbbox()
        im.crop((0, 0, im.width, min(im.height, box[3] + int(28 * scale)))).save(png_path)
