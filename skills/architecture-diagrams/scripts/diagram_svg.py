"""SVG primitives and the sequence diagram template, using the CSS classes of assets/diagram.css.

Use the Svg class (box/db/zone/edge/line/text) for free drawing and seq() for sequences.
Built-in labels live in LABELS and can be overridden, e.g. diagram_svg.LABELS.update(...).
"""
import html

LABELS = {"if": "if", "else": "else"}


def esc(s):
    return html.escape(str(s), quote=False)

TITLE = {"core": "tt c inv", "acc": "tt c onacc"}
SUB = {"core": "ts c inv2", "acc": "ts c onacc2", "evt": "tpe c"}
CLS = {"n": "n", "n2": "n2", "core": "n-core", "acc": "n-acc", "open": "n-open", "evt": "n-evt",
       "evtbox": "n-evtbox", "ring": "n-ring", "dec": "n-dec"}


class Svg:
    def __init__(self, w, h, pfx, aria):
        self.w, self.h, self.p, self.aria = w, h, pfx, aria
        self.parts, self.b = [], {}

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, t, cls="tp", anchor=None, style=None):
        a = {"c": " c", "r": " r"}.get(anchor, "")
        st = ' style="%s"' % style if style else ""
        self.add('<text class="%s%s" x="%g" y="%g"%s>%s</text>' % (cls, a, x, y, st, esc(t)))

    def zone(self, x, y, w, h, label=None, kind="z"):
        cls = {"z": "z", "system": "z-system", "boundary": "z-boundary"}[kind]
        self.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="16"/>' % (cls, x, y, w, h))
        if label:
            self.text(x + 18, y + 26, label, "tz tz-acc" if kind == "system" else "tz")

    def box(self, key, x, y, w, h, title, sub=None, kind="n", rx=8, mono=False):
        if kind == "evt" or rx == "pill":
            rx = h / 2
        self.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (CLS[kind], x, y, w, h, rx))
        cx = x + w / 2
        tcls = TITLE.get(kind, "tt c")
        if mono:
            tcls = tcls.replace("tt", "tk") + " b"
        if sub:
            self.text(cx, y + h / 2 - 2, title, tcls)
            self.text(cx, y + h / 2 + 15, sub, SUB.get(kind, "ts c"))
        else:
            self.text(cx, y + h / 2 + 5, title, tcls)
        self.b[key] = (x, y, w, h)

    def db(self, key, x, y, w, h, title, sub=None):
        rx = w / 2
        self.add('<ellipse class="n-db" cx="%g" cy="%g" rx="%g" ry="8"/>' % (x + rx, y + 8, rx))
        self.add('<path class="n-db" d="M%g,%g v%g a%g,8 0 0 0 %g,0 v-%g"/>' % (x, y + 8, h - 16, rx, w, h - 16))
        self.text(x + rx, y + h / 2 + 4, title, "tt c")
        if sub:
            self.text(x + rx, y + h / 2 + 21, sub, "ts c")
        self.b[key] = (x, y, w, h)

    def pt(self, key, side, off=0):
        x, y, w, h = self.b[key]
        return {"l": (x, y + h / 2 + off), "r": (x + w, y + h / 2 + off),
                "t": (x + w / 2 + off, y), "b": (x + w / 2 + off, y + h)}[side]

    def edge(self, a, sa, b, sb, kind="e", label=None, at=None, both=False, via=None, aoff=0, boff=0, lcls=None):
        x1, y1 = self.pt(a, sa, aoff)
        x2, y2 = self.pt(b, sb, boff)
        g = 2.5
        if sb == "l": x2 -= g
        if sb == "r": x2 += g
        if sb == "t": y2 -= g
        if sb == "b": y2 += g
        if sa in "lr" and sb in "lr":
            if abs(y1 - y2) < .5:
                d = "M%g,%g H%g" % (x1, y1, x2); mid = ((x1 + x2) / 2, y1 - 7, "c")
            else:
                mx = via if via is not None else (x1 + x2) / 2
                d = "M%g,%g H%g V%g H%g" % (x1, y1, mx, y2, x2); mid = (mx + 7, (y1 + y2) / 2 + 4, None)
        elif sa in "tb" and sb in "tb":
            if abs(x1 - x2) < .5:
                d = "M%g,%g V%g" % (x1, y1, y2); mid = (x1 + 8, (y1 + y2) / 2 + 4, None)
            else:
                my = via if via is not None else (y1 + y2) / 2
                d = "M%g,%g V%g H%g V%g" % (x1, y1, my, x2, y2); mid = ((x1 + x2) / 2, my - 7, "c")
        elif sa in "lr":
            d = "M%g,%g H%g V%g" % (x1, y1, x2, y2); mid = ((x1 + x2) / 2, y1 - 7, "c")
        else:
            d = "M%g,%g V%g H%g" % (x1, y1, y2, x2); mid = (x1 + 8, (y1 + y2) / 2 + 4, None)
        cls = {"e": "e", "evt": "e-evt", "mut": "e-mut"}[kind]
        mk = {"e": "a", "evt": "e", "mut": "m"}[kind]
        ms = ' marker-start="url(#%s%s)"' % (self.p, mk) if both else ""
        self.add('<path class="%s" d="%s"%s marker-end="url(#%s%s)"/>' % (cls, d, ms, self.p, mk))
        if label:
            x, y, anc = at if at else mid
            self.text(x, y, label, lcls or ("tpe" if kind == "evt" else "tp"), anc)

    def line(self, d, kind="e", end=True, both=False):
        cls = {"e": "e", "evt": "e-evt", "mut": "e-mut", "div": "div"}[kind]
        mk = {"e": "a", "evt": "e", "mut": "m", "div": "m"}[kind]
        me = ' marker-end="url(#%s%s)"' % (self.p, mk) if end else ""
        ms = ' marker-start="url(#%s%s)"' % (self.p, mk) if both else ""
        self.add('<path class="%s" d="%s"%s%s/>' % (cls, d, me, ms))

    def svg(self):
        m = lambda i, c: ('<marker id="%s%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                          'orient="auto-start-reverse"><path class="%s" d="M0,1 L10,5 L0,9 z"/></marker>') % (self.p, i, c)
        defs = "<defs>%s%s%s</defs>" % (m("a", "mk"), m("e", "mk-e"), m("m", "mk-m"))
        return ('<svg class="d" viewBox="0 0 %g %g" role="img" aria-label="%s">%s%s</svg>'
                % (self.w, self.h, html.escape(self.aria, quote=True), defs, "".join(self.parts)))


# ---------------------------------------------------------------- Sequence
def seq(pfx, parts, msgs, aria, W=1200):
    """parts: list of (key, title, subtitle, kind); msgs: (from, to, text, kind) or ('alt', Text) / ('else', Text) / ('end',) / ('note', Text)"""
    n = len(parts)
    gap = (W - 80) / n
    xs = {p[0]: 40 + gap * i + gap / 2 for i, p in enumerate(parts)}
    y0, step = 110, 44
    rows = sum(1 for m in msgs if m[0] not in ("end",))
    H = y0 + rows * step + 60
    s = Svg(W, H, pfx, aria)
    for k, t, sub, art in parts:
        x = xs[k]
        bw = min(gap - 18, 200)
        s.box("P" + k, x - bw / 2, 30, bw, 52, t, sub, kind={"n": "n", "core": "core", "acc": "acc", "evt": "evt", "open": "open"}[art])
        s.line("M%g,82 V%g" % (x, H - 20), "div", end=False)
    y = y0
    num = 1
    frames = []
    for m in msgs:
        if m[0] == "alt":
            frames.append([y - 26, m[1], []]); s.text(60, y - 8, LABELS["if"] + " " + m[1], "tp"); y += step - 18; continue
        if m[0] == "else":
            frames[-1][2].append(y - 18); s.text(60, y - 2, LABELS["else"] + " " + m[1], "tp"); y += step - 12; continue
        if m[0] == "end":
            f = frames.pop()
            s.add('<rect class="z" x="44" y="%g" width="%g" height="%g" rx="10"/>' % (f[0], W - 88, y - f[0] - 14))
            for dy in f[2]:
                s.line("M44,%g H%g" % (dy, W - 44), "div", end=False)
            y += 8; continue
        if m[0] == "note":
            s.add('<rect class="n-dec" x="%g" y="%g" width="%g" height="30" rx="8"/>' % (80, y - 18, W - 160))
            s.text(W / 2, y + 2, m[1], "tp c", style="fill:var(--ink)")
            y += step; continue
        a, b, t, art = m
        xa, xb = xs[a], xs[b]
        kind = "evt" if art == "evt" else ("mut" if art == "mut" else "e")
        if a == b:
            s.line("M%g,%g h34 v16 h-31" % (xa, y - 8), kind)
            s.text(xa + 42, y + 4, t, "tpe" if kind == "evt" else "tp")
        else:
            dirn = 1 if xb > xa else -1
            s.line("M%g,%g H%g" % (xa, y, xb - dirn * 2.5), kind)
            s.text((xa + xb) / 2, y - 7, t, "tpe c" if kind == "evt" else "tp c", style=None if kind == "evt" else "fill:var(--ink)")
        s.add('<circle cx="%g" cy="%g" r="9" class="n-acc"/>' % (xa, y))
        s.text(xa, y + 3.5, str(num), "tp c", style="fill:var(--on-accent);font-weight:600;stroke:none")
        num += 1
        y += step
    return s.svg()
