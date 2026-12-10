"""Architecture diagram generator.

Produces clean, hand-drawn-looking SVGs that use the CSS classes of assets/diagram.css.
Templates: arch() layered context architecture, process() flow, seq() sequence diagram,
plus free drawing through the Svg class (box/db/zone/edge/line/text).
Fixed built-in labels live in LABELS and can be overridden, e.g. diagram_svg.LABELS.update(...).
"""
import html

LABELS = {
    "frontend_col": "Frontend · Entry", "target_col": "Counterpart · Protocol", "ports": "Ports",
    "application": "Application · Use Cases", "domain": "Domain", "uses": "uses", "calls": "calls",
    "via_ports": "via ports", "context": "Context %s · Schema %s", "context_short": "Context %s",
    "if": "if", "else": "else", "yes": "yes", "no": "no",
}


def esc(s):
    return html.escape(str(s), quote=False)

TITLE = {"core": "tt c inv", "acc": "tt c onacc"}
SUB = {"core": "ts c inv2", "acc": "ts c onacc2", "evt": "tpe c"}
CLS = {"n": "n", "n2": "n2", "core": "n-core", "acc": "n-acc", "open": "n-open", "evt": "n-evt",
       "evtbox": "n-evtbox", "ring": "n-ring", "dec": "n-dec", "good": "n-good", "bad": "n-bad",
       "svc": "n-svc", "warm": "n-warm", "ok": "n-ok"}


class Svg:
    def __init__(self, w, h, pfx, aria):
        self.w, self.h, self.p, self.aria = w, h, pfx, aria
        self.parts, self.b, self.markers = [], {}, {}

    def marker(self, color):
        """Arrowhead marker in a custom colour; returns the id suffix to use like 'a', 'e', 'm'."""
        key = "c" + color.lstrip("#").replace("(", "").replace(")", "").replace(",", "").replace(" ", "")
        self.markers[key] = color
        return key

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, t, cls="tp", anchor=None, style=None):
        a = {"c": " c", "r": " r"}.get(anchor, "")
        st = ' style="%s"' % style if style else ""
        self.add('<text class="%s%s" x="%g" y="%g"%s>%s</text>' % (cls, a, x, y, st, esc(t)))

    def zone(self, x, y, w, h, label=None, kind="z"):
        cls = {"z": "z", "sher": "z-sher", "system": "z-sher", "tx": "z-tx", "aks": "z-aks"}[kind]
        self.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="16"/>' % (cls, x, y, w, h))
        if label:
            self.text(x + 18, y + 26, label, "tz tz-acc" if kind == "sher" else "tz")

    def box(self, key, x, y, w, h, title, sub=None, kind="n", rx=8, mono=False):
        if kind in ("evt",) or kind in ("good", "bad") and rx == "pill":
            rx = h / 2
        if rx == "pill":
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
        custom = "".join(m(k, "mk").replace('<path class="mk"', '<path class="mk" style="fill:%s"' % c)
                         for k, c in self.markers.items())
        defs = "<defs>%s%s%s%s</defs>" % (m("a", "mk"), m("e", "mk-e"), m("m", "mk-m"), custom)
        return ('<svg class="d" viewBox="0 0 %g %g" role="img" aria-label="%s">%s%s</svg>'
                % (self.w, self.h, html.escape(self.aria, quote=True), defs, "".join(self.parts)))


# ---------------------------------------------------------------- Architektur
def arch(pfx, ctx, schema, ui, app, dom, ports, aria, inbound=None):
    """ports: Liste (Port, Ziel, Protokoll, Art) mit Art in post|open|acc|ring|evt"""
    n = len(ports)
    lines_app, lines_dom = len(app), len(dom)
    app_h = 52 + lines_app * 21
    dom_h = 52 + lines_dom * 21
    H = max(n * 58 + 10, len(ui) * 52 + 10, app_h + dom_h + 50)
    top = 96
    W = 1200
    s = Svg(W, top + H + 40, pfx, aria)
    # Spaltenköpfe
    s.text(20, 66, LABELS["frontend_col"], "tz")
    zl = LABELS["context"] % (ctx, schema)
    if len(zl) > 46:
        zl = LABELS["context_short"] % ctx
    s.zone(236, 40, 650, H + 76, zl, "sher")
    s.text(918, 66, LABELS["target_col"], "tz")
    # Frontend
    for i, u in enumerate(ui):
        k = "evt" if u.startswith("API") or "Inbound" in u or "Kafka" in u else "n"
        s.box("u%d" % i, 20, top + i * 52, 190, 42, u, kind="n")
    # Application
    s.add('<rect class="n2" x="258" y="%g" width="300" height="%g" rx="10"/>' % (top, app_h))
    s.text(276, top + 26, LABELS["application"], "tz")
    for i, a in enumerate(app):
        s.text(276, top + 50 + i * 21, a, "tk")
    s.b["app"] = (258, top, 300, app_h)
    # Domain
    dy = top + app_h + 46
    s.add('<rect class="n-core" x="258" y="%g" width="300" height="%g" rx="10"/>' % (dy, dom_h))
    s.text(276, dy + 26, LABELS["domain"], "tz", style="fill:var(--accent)")
    for i, d in enumerate(dom):
        s.text(276, dy + 50 + i * 21, d, "tk", style="fill:var(--bg)")
    s.b["dom"] = (258, dy, 300, dom_h)
    s.edge("app", "b", "dom", "t", label=LABELS["uses"])
    # Frontend -> Application
    uy = top + min(len(ui), 3) * 52 / 2 - 5
    s.add('<path class="e" d="M210,%g H256" marker-end="url(#%sa)"/>' % (top + 21, pfx))
    s.line("M215,%g V%g" % (top + 21, top + (len(ui) - 1) * 52 + 21), "e", end=False)
    for i in range(1, len(ui)):
        s.line("M210,%g H215" % (top + i * 52 + 21), "e", end=False)
    s.text(233, top + 12, LABELS["calls"], "tp", "c")
    # Ports
    px, pw, tx, tw = 630, 230, 918, 262
    s.text(px, top - 12, LABELS["ports"], "tz")
    bus_x = 596
    for i, (port, target, proto, art) in enumerate(ports):
        y = top + i * 58
        s.box("p%d" % i, px, y, pw, 44, port, kind="n", mono=True)
        kind = {"post": "n", "open": "open", "acc": "acc", "ring": "ring", "evt": "evt"}[art]
        s.box("t%d" % i, tx, y, tw, 44, target, proto, kind=kind)
        s.edge("p%d" % i, "r", "t%d" % i, "l", kind="evt" if art == "evt" else ("mut" if art == "open" else "e"))
        s.line("M%g,%g H%g" % (bus_x, y + 22, px - 2.5), "e")
    s.line("M558,%g H%g" % (top + 22, bus_x), "e", end=False)
    s.line("M%g,%g V%g" % (bus_x, top + 22, top + (n - 1) * 58 + 22), "e", end=False)
    s.text(577, top + 12, LABELS["via_ports"], "tp", "c")
    return s.svg()


# ---------------------------------------------------------------- Prozess
def process(pfx, steps, aria, per_row=6):
    pitch, bw, bh = 218, 166, 60
    rows = (len(steps) + per_row - 1) // per_row
    row_h = 270
    W = 30 + per_row * pitch
    last_has_branch = any(st.get("br") for st in steps[(rows - 1) * per_row:])
    for st in steps:
        br = st.get("br")
        if br and br.get("lab") in (LABELS["yes"], LABELS["no"]) and st.get("lab") is None:
            st["lab"] = LABELS["no"] if br["lab"] == LABELS["yes"] else LABELS["yes"]
    s = Svg(W, 40 + (rows - 1) * row_h + (215 if last_has_branch else 95), pfx, aria)
    pos = []
    for i, st in enumerate(steps):
        r, c = divmod(i, per_row)
        x, y = 24 + c * pitch, 40 + r * row_h
        pos.append((x, y))
        k = st.get("k", "step")
        kind = {"start": "n", "step": "core", "dec": "dec", "end": "good", "bad": "bad", "acc": "acc", "open": "open"}[k]
        rx = "pill" if k in ("start", "end", "bad") else 8
        s.box("m%d" % i, x, y, bw, bh, st["t"], st.get("s"), kind=kind, rx=rx)
        br = st.get("br")
        if br:
            bk = {"bad": "bad", "end": "good", "step": "core", "acc": "acc", "open": "open", "n": "n"}[br.get("k", "step")]
            s.box("b%d" % i, x, y + 140, bw, bh, br["t"], br.get("s"), kind=bk, rx="pill" if bk in ("bad", "good") else 8)
            s.edge("m%d" % i, "b", "b%d" % i, "t", kind=br.get("e", "e"), label=br.get("lab"))
    for i in range(len(steps) - 1):
        r1, r2 = i // per_row, (i + 1) // per_row
        lab = steps[i].get("lab")
        if r1 == r2:
            s.edge("m%d" % i, "r", "m%d" % (i + 1), "l", label=lab)
        else:
            x1, y1 = pos[i]; x2, y2 = pos[i + 1]
            ymid = y1 + bh + 175
            d = "M%g,%g H%g V%g H%g V%g" % (x1 + bw, y1 + bh / 2, x1 + bw + 15, ymid, x2 + bw / 2, y2 - 2.5)
            s.line(d, "e")
            if lab:
                s.text(x1 + bw + 22, ymid - 6, lab, "tp")
    for i, st in enumerate(steps):
        br = st.get("br")
        if br and br.get("join") is not None:
            j = br["join"]
            if j // per_row == i // per_row:
                s.edge("b%d" % i, "r", "m%d" % j, "b", kind="mut")
    return s.svg()


# ---------------------------------------------------------------- Sequenz
def seq(pfx, parts, msgs, aria, W=1200):
    """parts: Liste (Key, Titel, Untertitel, Art); msgs: (von, nach, Text, Art) oder ('alt', Text) / ('else', Text) / ('end',) / ('note', Text)"""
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
