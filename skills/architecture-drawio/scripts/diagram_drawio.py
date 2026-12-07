"""Export architecture-diagram specs to editable draw.io (diagrams.net) files in the same design as the PNGs.

The spec format, validation and automatic layout are shared with the architecture-diagrams skill
(sibling folder). Colours come from its assets/diagram.css themes, so PNG and .drawio always match.

    python diagram_drawio.py spec.json [--theme slate|midnight|paper] [--font Helvetica] [--out DIR]

Writes <n>-<id>.drawio next to the spec. Optional per node: "props": {"key": "value"} are stored as
draw.io shape data (Edit Data), e.g. {"type": "Application", "externalId": "A-123"} for EA tools.
"""
import os
import re
import sys
from xml.sax.saxutils import escape, quoteattr

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "architecture-diagrams")
sys.path.insert(0, os.path.join(ENGINE, "scripts"))

import diagram_spec as ds  # noqa: E402  (path set above)

CSS = os.path.join(ENGINE, "assets", "diagram.css")
MONO_FONT = "Consolas"
TOP = 78            # room for title and subtitle
SEQ_COL, SEQ_ROW, SEQ_BOX = 260, 52, (190, 56)
PLAIN = dict(html=1, strokeColor="none", fillColor="none")


# ------------------------------------------------------------------ theme
def load_theme(name):
    css = open(CSS, encoding="utf-8").read()
    base = re.search(r':root,:root\[data-theme="slate"\]\{(.*?)\}', css, re.S).group(1)
    values = dict(re.findall(r"--([\w-]+):\s*([^;]+?)\s*(?:;|$)", base))
    if name != "slate":
        m = re.search(r':root\[data-theme="%s"\]\{(.*?)\}' % re.escape(name), css, re.S)
        if not m:
            raise SystemExit("unknown theme %r" % name)
        values.update(dict(re.findall(r"--([\w-]+):\s*([^;]+?)\s*(?:;|$)", m.group(1))))
    return values


def _hex(color, over=None):
    """CSS colour to #RRGGBB; rgba() is blended over `over` because draw.io fills need opaque hex."""
    color = color.strip()
    if color.startswith("#"):
        return color.upper()
    r, g, b, a = [float(x) for x in re.findall(r"[\d.]+", color)][:4]
    base = [int(over[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(c * a + bc * (1 - a)) for c, bc in zip((r, g, b), base))


class Palette:
    def __init__(self, name):
        v = load_theme(name)
        self.panel = _hex(v["panel"])
        for key in ("bg", "ring2", "ink", "muted", "line", "line-strong", "accent", "accent-text", "on-accent",
                    "event", "event-soft", "accent-soft"):
            setattr(self, key.replace("-", "_"), _hex(v[key], self.panel))


# ------------------------------------------------------------------ cell builders
class Page:
    def __init__(self):
        self.cells, self.n = [], 1

    def _id(self):
        self.n += 1
        return "c%d" % self.n

    def vertex(self, x, y, w, h, style, value="", cid=None, props=None):
        cid = cid or self._id()
        geo = '<mxGeometry x="%g" y="%g" width="%g" height="%g" as="geometry"/>' % (x, y, w, h)
        if props:
            attrs = " ".join("%s=%s" % (ds.prop_attr(k), quoteattr(str(v))) for k, v in props.items())
            self.cells.append('<object label=%s id=%s %s><mxCell style=%s vertex="1" parent="1">%s</mxCell></object>' % (
                quoteattr(value), quoteattr(cid), attrs, quoteattr(style), geo))
        else:
            self.cells.append('<mxCell id=%s value=%s style=%s vertex="1" parent="1">%s</mxCell>' % (
                quoteattr(cid), quoteattr(value), quoteattr(style), geo))
        return cid

    def edge(self, style, points, source=None, target=None, value="", label_pos=None, ends=None):
        cid = self._id()
        refs = (" source=%s" % quoteattr(source) if source else "") + (" target=%s" % quoteattr(target) if target else "")
        geo = ['<mxGeometry relative="1" as="geometry"%s>' % (' x="%.4f"' % label_pos[0] if label_pos else "")]
        if ends:
            geo.append('<mxPoint x="%g" y="%g" as="sourcePoint"/><mxPoint x="%g" y="%g" as="targetPoint"/>' % ends)
        if points:
            geo.append('<Array as="points">%s</Array>' % "".join('<mxPoint x="%g" y="%g"/>' % p for p in points))
        if label_pos:
            geo.append('<mxPoint x="%g" y="%g" as="offset"/>' % label_pos[1])
        geo.append("</mxGeometry>")
        self.cells.append('<mxCell id="%s" value=%s style=%s edge="1" parent="1"%s>%s</mxCell>' % (
            cid, quoteattr(value), quoteattr(style), refs, "".join(geo)))

    def text(self, x, y, w, h, value, **style):
        self.vertex(x, y, w, h, _style(text=1, **dict(PLAIN, **style)), value)

    def xml(self, name, width, height, background):
        body = '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells)
        return ('<mxfile host="fpskills" version="1"><diagram name=%s id="d1"><mxGraphModel grid="0" gridSize="10" '
                'guides="1" tooltips="1" connect="1" arrows="1" page="1" pageWidth="%d" pageHeight="%d" '
                'background=%s math="0" shadow="0"><root>%s</root></mxGraphModel></diagram></mxfile>\n') % (
            quoteattr(name), width, height, quoteattr(background), body)


def _style(**kw):
    return ";".join("%s=%s" % (k, v) for k, v in kw.items()) + ";"


def _label(title, sub, title_color, sub_color, mono=False):
    t = "<b>%s</b>" % escape(title)
    if mono:
        t = '<font face="%s">%s</font>' % (MONO_FONT, t)
    if sub:
        t += '<br><font style="font-size:11px" color="%s">%s</font>' % (sub_color, escape(sub))
    return '<font color="%s">%s</font>' % (title_color, t)


# ------------------------------------------------------------------ node and edge styling
def node_style(kind, p, font, arc=16):
    base = dict(html=1, whiteSpace="wrap", rounded=1, absoluteArcSize=1, arcSize=arc, fontFamily=font, fontSize=14,
                fontColor=p.ink, align="center", verticalAlign="middle", strokeWidth=1.25)
    if kind == "core":
        base.update(fillColor=p.ink, strokeColor=p.ink, fontColor=p.bg)
    elif kind == "internal":
        base.update(fillColor=p.ring2, strokeColor=p.line, strokeWidth=1)
    elif kind == "unverified":
        base.update(fillColor=p.panel, strokeColor=p.muted, dashed=1, dashPattern="5 4")
    elif kind == "event":
        base.update(fillColor=p.event_soft, strokeColor=p.event)
    elif kind == "accent":
        base.update(fillColor=p.accent, strokeColor=p.accent, fontColor=p.on_accent)
    elif kind == "db":
        base.update(shape="cylinder3", size=8, boundedLbl=1, rounded=0, fillColor=p.panel, strokeColor=p.ink,
                    strokeWidth=1.4)
        del base["absoluteArcSize"], base["arcSize"]
    elif kind == "person":
        base.update(fillColor=p.panel, strokeColor=p.line_strong, arcSize=60)
    else:
        base.update(fillColor=p.panel, strokeColor=p.line_strong)
    return _style(**base)


def text_colors(kind, p):
    if kind == "core":
        return p.bg, p.bg
    if kind == "accent":
        return p.on_accent, p.on_accent
    return p.ink, p.muted


def zone_style(kind, p, font):
    base = dict(html=1, rounded=1, absoluteArcSize=1, arcSize=16, fontFamily=font, fontSize=13, fontStyle=1,
                align="left", verticalAlign="top", spacingLeft=14, spacingTop=10, whiteSpace="wrap")
    if kind == "system":
        base.update(fillColor=p.accent_soft, strokeColor=p.accent, strokeWidth=1.6, fontColor=p.accent_text)
    elif kind == "boundary":
        base.update(fillColor="none", strokeColor=p.ink, strokeWidth=1.25, fontColor=p.muted)
    else:
        base.update(fillColor="none", strokeColor=p.line_strong, strokeWidth=1, dashed=1, dashPattern="2 5",
                    fontColor=p.muted)
    return _style(**base)


def edge_style(kind, both, p, exit_xy=None, entry_xy=None):
    color = {"call": p.ink, "weak": p.muted, "event": p.event}[kind]
    st = dict(html=1, rounded=1, arcSize=9, endArrow="block", endFill=1, strokeColor=color,
              strokeWidth={"call": 1.5, "weak": 1.3, "event": 1.75}[kind], fontFamily=MONO_FONT, fontSize=10,
              fontColor=p.event if kind == "event" else p.muted, labelBackgroundColor=p.panel)
    if kind == "weak":
        st.update(dashed=1, dashPattern="3 4")
    elif kind == "event":
        st.update(dashed=1, dashPattern="7 5")
    if both:
        st.update(startArrow="block", startFill=1)
    for xy, pre in ((exit_xy, "exit"), (entry_xy, "entry")):
        if xy:
            st.update({pre + "X": round(xy[0], 4), pre + "Y": round(xy[1], 4), pre + "Perimeter": 0})
    return _style(**st)


def _rel(pt, n):
    return min(max((pt[0] - n["x"]) / n["w"], 0), 1), min(max((pt[1] - n["y"]) / n["h"], 0), 1)


def _label_pos(pts, run, text):
    """Centre the label on one run of the polyline, as the PNG renderer does."""
    lens = [abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(lens) or 1
    mid = sum(lens[:run]) + lens[run] / 2
    (x1, y1), (x2, y2) = pts[run], pts[run + 1]
    offset = (0, -10) if abs(x2 - x1) >= abs(y2 - y1) else (len(text) * 3 + 10, 0)
    return 2 * mid / total - 1, offset


# ------------------------------------------------------------------ figures
def _caption(page, fig, p, font, width, height):
    """Add the caption below the figure and return the new height."""
    if not fig.get("caption"):
        return height
    page.text(24, height - 14, width - 48, 36, escape(fig["caption"]), whiteSpace="wrap", fontFamily=font,
              fontSize=12, fontColor=p.ink, align="left", verticalAlign="top")
    return height + 40


def _header(page, fig, p, font):
    page.text(24, 14, 800, 30, escape(fig.get("title", "")), fontFamily=font, fontSize=22, fontStyle=1,
              fontColor=p.ink, align="left", verticalAlign="top")
    subtitle = fig.get("subtitle") or ds.LEVELS.get(fig.get("level"), "")
    if subtitle:
        page.text(24, 46, 800, 20, escape(subtitle), fontFamily=MONO_FONT, fontSize=11, fontColor=p.muted,
                  align="left", verticalAlign="top")


def architecture_page(fig, number, p, font):
    _, model = ds.layout_architecture(fig, number)
    page = Page()
    _header(page, fig, p, font)
    for col in model["columns"]:
        page.text(col["x"], col["y"] + TOP - 14, 240, 20, escape(col["label"].upper()), fontFamily=font, fontSize=12,
                  fontStyle=1, letterSpacing=2, fontColor=p.muted, align="left", verticalAlign="middle")
    for z in model["zones"]:
        page.vertex(z["x"], z["y"] + TOP, z["w"], z["h"], zone_style(z["spec"].get("kind", "zone"), p, font),
                    escape(z["spec"].get("label", "")))
    by_id = {}
    for n in model["nodes"]:
        spec = n["spec"]
        kind = spec.get("kind", "external")
        t_col, s_col = text_colors(kind, p)
        props = {"elementKind": kind, "specId": spec["id"]}
        props.update(spec.get("props") or {})
        cid = "n_" + ds.prop_attr(spec["id"])
        page.vertex(n["x"], n["y"] + TOP, n["w"], n["h"], node_style(kind, p, font),
                    _label(spec["title"], spec.get("sub"), t_col, s_col, spec.get("mono", False)), cid, props)
        by_id[spec["id"]] = (cid, dict(n, y=n["y"] + TOP))
    for e in model["edges"]:
        spec = e["spec"]
        pts = [(x, y + TOP) for x, y in e["pts"]]
        src, dst = by_id[spec["from"]], by_id[spec["to"]]
        style = edge_style(spec.get("kind", "call"), spec.get("both"), p, _rel(pts[0], src[1]), _rel(pts[-1], dst[1]))
        label = spec.get("label", "")
        page.edge(style, pts[1:-1], src[0], dst[0], escape(label),
                  _label_pos(pts, e["label_run"], label) if label else None)
    legend_y, lx = model["legend_y"] + TOP, ds.MARGIN
    legend_text = dict(fontFamily=MONO_FONT, fontSize=10, fontColor=p.muted, align="left", verticalAlign="middle")
    for k in model["used_nodes"]:
        page.vertex(lx, legend_y - 11, 24, 14, node_style(k, p, font, arc=6))
        page.text(lx + 32, legend_y - 14, len(ds.LEGEND_NODE[k]) * ds.LABEL_PX + 8, 20, escape(ds.LEGEND_NODE[k]),
                  **legend_text)
        lx += 32 + len(ds.LEGEND_NODE[k]) * ds.LABEL_PX + 22
    for k in model["used_edges"]:
        page.edge(edge_style(k, False, p), [], ends=(lx, legend_y - 4, lx + 28, legend_y - 4))
        page.text(lx + 38, legend_y - 14, len(ds.LEGEND_EDGE[k]) * ds.LABEL_PX + 8, 20, escape(ds.LEGEND_EDGE[k]),
                  **legend_text)
        lx += 38 + len(ds.LEGEND_EDGE[k]) * ds.LABEL_PX + 22
    width, height = max(model["width"], lx), model["height"] + TOP
    return page, width, _caption(page, fig, p, font, width, height)


def sequence_page(fig, number, p, font):
    page = Page()
    _header(page, fig, p, font)
    parts, x0 = fig["participants"], 40
    bw, bh = SEQ_BOX
    top = 70
    rows = sum(1 for m in fig["messages"] if m[0] not in ("end", "else"))
    bottom = top + bh + 30 + rows * SEQ_ROW
    lifeline = _style(endArrow="none", dashed=1, dashPattern="2 5", strokeColor=p.line_strong, strokeWidth=1)
    cx = {}
    for i, part in enumerate(parts):
        x = x0 + i * SEQ_COL
        cx[part["id"]] = x + bw / 2
        kind = part.get("kind", "external")
        t_col, s_col = text_colors(kind, p)
        page.vertex(x, top, bw, bh, node_style(kind, p, font), _label(part["title"], part.get("sub"), t_col, s_col),
                    "p_" + ds.prop_attr(part["id"]))
        page.edge(lifeline, [], ends=(x + bw / 2, top + bh, x + bw / 2, bottom))
    y, frames, count, reach = top + bh + 40, [], 0, 0
    left, right = x0 - 20, x0 + (len(parts) - 1) * SEQ_COL + bw + 20
    note = dict(fontFamily=MONO_FONT, fontSize=11, fontColor=p.muted, align="left", verticalAlign="top")
    for m in fig["messages"]:
        kind = m[0]
        if kind == "alt":
            frames.append((y - 20, m[1]))
            continue
        if kind == "else":
            page.edge(lifeline, [], ends=(left, y - 20, right, y - 20))
            page.text(left + 12, y - 18, 300, 18, escape("else " + m[1]), **note)
            continue
        if kind == "end":
            top_y, cond = frames.pop()
            page.vertex(left, top_y, right - left, y - 20 - top_y, _style(
                html=1, rounded=1, absoluteArcSize=1, arcSize=12, fillColor="none", strokeColor=p.line_strong,
                strokeWidth=1, dashed=1, dashPattern="2 5", fontColor=p.muted, fontFamily=MONO_FONT, fontSize=11,
                align="left", verticalAlign="top", spacingLeft=12, spacingTop=2), escape("alt " + cond))
            continue
        if kind == "note":
            page.vertex(x0, y - 14, 320, 28, _style(html=1, whiteSpace="wrap", fillColor=p.ring2, strokeColor=p.line,
                                                    fontColor=p.ink, fontFamily=font, fontSize=11), escape(m[1]))
        else:
            count += 1
            label = "%d  %s" % (count, m[2])
            style = edge_style(m[3] if len(m) > 3 else "call", False, p)
            xa, xb = cx[m[0]], cx[m[1]]
            if m[0] == m[1]:  # self-call: a loop beside the lifeline, label to its right
                page.edge(style, [(xa + 34, y - 8), (xa + 34, y + 8)], ends=(xa, y - 8, xa + 3, y + 8))
                label_w = len(label) * 7 + 8
                page.text(xa + 42, y - 10, label_w, 20, escape(label), fontFamily=MONO_FONT, fontSize=10,
                          fontColor=p.muted, align="left", verticalAlign="middle")
                reach = max(reach, xa + 42 + label_w)
            else:
                page.edge(style, [], value=escape(label), ends=(xa, y, xb, y), label_pos=(0, (0, -10)))
        y += SEQ_ROW
    width = max(right + 40, reach + 24)
    return page, width, _caption(page, fig, p, font, width, y + 20)


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        raise SystemExit("usage: python diagram_drawio.py <spec.json|yaml> [--theme slate|midnight|paper] "
                         "[--font Helvetica] [--out DIR]")
    opt = lambda name, default=None: argv[argv.index(name) + 1] if name in argv else default
    spec_path = argv[0]
    spec = ds.load_spec(spec_path)
    out_dir = opt("--out") or os.path.join(os.path.dirname(os.path.abspath(spec_path)), spec.get("out", "."))
    theme, font = opt("--theme"), opt("--font", "Helvetica")
    os.makedirs(out_dir, exist_ok=True)
    for fig in spec["figures"]:
        ds.validate(fig)
    for number, fig in enumerate(spec["figures"], 1):
        p = Palette(theme or fig.get("theme") or spec.get("theme", "slate"))
        build = sequence_page if fig.get("type") == "sequence" else architecture_page
        page, w, h = build(fig, number, p, font)
        path = os.path.join(out_dir, "%d-%s.drawio" % (number, fig["id"]))
        with open(path, "w", encoding="utf-8") as f:
            f.write(page.xml(fig.get("title", fig["id"]), int(w) + 48, int(h) + 24, p.panel))
        print("wrote", path)


if __name__ == "__main__":
    main()
