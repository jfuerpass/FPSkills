"""Grid layout for free-form diagrams: flows (top-down), landscapes with nested containers, mixed zones.

Selected with  "layout": "grid"  on a figure of type "architecture". Nodes are placed in grid cells
("col"/"row", fractions allowed, optional "colspan"/"rowspan"; or absolute "x"/"y"); groups fit around their
members and may be nested ("parent"); edges are routed orthogonally around boxes (A* on a 10 px grid),
with ports spread per side. Returns the same (Svg, model) pair as the column layout, so the draw.io export
shares it. See SKILL.md for the spec.
"""
import sys

from diagram_route import DIRS, G, SIDE_DIR, WARNINGS, Router, _auto_sides, _port, _route_edges, _simplify, _snap, _warn  # noqa: F401
from diagram_svg import Svg

MARGIN = 70                               # free lane around the content for edges
TITLE_PX, SUB_PX, LABEL_PX = 8.4, 6.4, 6.4

KIND_CLASS = {"core": "n-core", "external": "n", "internal": "n2", "unverified": "n-open", "event": "n-evt",
              "accent": "n-acc", "db": "n-db", "person": "n", "service": "n-svc", "topic": "n-warm",
              "infra": "n-ok", "note": "n-warm", "stamp": "n-stamp", "label": ""}
KIND_SHAPE = {"db": "cylinder", "topic": "ellipse", "person": "person", "stamp": "rect"}
SHAPES = ("rect", "pill", "ellipse", "cylinder", "component", "document", "parallelogram", "person")
INVERSE = {"core": ("tt c inv", "ts c inv2"), "accent": ("tt c onacc", "ts c onacc2")}
GROUP_KINDS = ("system", "boundary", "zone", "container", "cloud", "onprem")
TONES = {"ink": "h-ink", "ok": "h-ok", "accent": "h-acc", "service": "h-svc", "topic": "h-warm", "event": "h-evt"}
DASH = {"solid": "none", "dashed": "7 5", "dotted": "3 4"}


# ------------------------------------------------------------------ sizes and placement
def _lines(text):
    return str(text).split("\n") if text else []


def _up(v, unit):
    return int(-(-v // unit) * unit)


def _node_size(n, cell):
    kind, shape = n.get("kind", "external"), n.get("shape") or KIND_SHAPE.get(n.get("kind", "external"), "rect")
    tl, sl = _lines(n["title"]), _lines(n.get("sub"))
    w = max([len(t) * TITLE_PX * (1.1 if n.get("mono") else 1) for t in tl] + [len(t) * SUB_PX for t in sl] + [0]) + 36
    h = 17 * len(tl) + 15 * len(sl) + 22
    if shape == "ellipse":
        w, h = w * 1.2, h * 1.25
    elif shape == "cylinder":
        h += 20
    elif shape == "person":
        h += 44
    elif kind == "stamp":
        w, h = w * 1.6, h + 14
    w, h = max(_up(w, 2 * G), 100 if kind != "label" else 20), max(_up(h, 2 * G), 40 if kind != "label" else 20)
    if n.get("colspan"):
        w = n["colspan"] * cell[0] - cell[2]
    if n.get("rowspan"):
        h = n["rowspan"] * cell[1] - cell[2]
    return n.get("w", w), n.get("h", h)


def _origin(spec, cell):
    if "x" in spec or "y" in spec:
        return spec.get("x", 0), spec.get("y", 0)
    return spec.get("col", 0) * cell[0], spec.get("row", 0) * cell[1]


def _union(rects):
    x1, y1 = min(r[0] for r in rects), min(r[1] for r in rects)
    x2, y2 = max(r[0] + r[2] for r in rects), max(r[1] + r[3] for r in rects)
    return [x1, y1, x2 - x1, y2 - y1]


def _place(fig):
    grid = fig.get("grid", {})
    cell = (grid.get("col", 240), grid.get("row", 100), grid.get("gap", 40))
    rect = {}
    for n in fig["nodes"]:
        w, h = _node_size(n, cell)
        x, y = _origin(n, cell)
        rect[n["id"]] = [_snap(x), _snap(y), _up(w, 2 * G), _up(h, 2 * G)]
    groups = {g["id"]: g for g in fig.get("groups", [])}
    done = {}

    def fit(gid):
        if gid in done:
            return done[gid]
        g = groups[gid]
        rs = [rect[n["id"]] for n in fig["nodes"] if n.get("group") == gid]
        rs += [fit(c["id"]) for c in groups.values() if c.get("parent") == gid]
        top = 36 if g.get("kind", "zone") in ("container", "cloud", "onprem") else 34
        if rs:
            x, y, w, h = _union(rs)
            box = [x - 20, y - top - 8, w + 40, h + top + 8 + 20]
        else:
            box = None
        if any(k in g for k in ("x", "y", "col", "row", "w", "h", "colspan", "rowspan")):
            x, y = _origin(g, cell)
            w = g.get("w") or (g.get("colspan", 1) * cell[0] - cell[2])
            h = g.get("h") or (g.get("rowspan", 1) * cell[1] - cell[2])
            fixed = [_snap(x), _snap(y), _up(w, 2 * G), _up(h, 2 * G)]
            box = _union([box, fixed]) if box else fixed
        need = len(str(g.get("label", ""))) * 8 + 50
        box[2] = max(box[2], need)
        box = [_snap(box[0]), _snap(box[1]), _up(box[2], 2 * G), _up(box[3], 2 * G)]
        done[gid] = box
        return box
    for gid in groups:
        fit(gid)
    return rect, done



# ------------------------------------------------------------------ drawing
def _text_block(s, x, top, h, title, sub, tcls, scls, style=None, left=False):
    tl, sl = _lines(title), _lines(sub)
    total = 17 * len(tl) + 15 * len(sl)
    y = top + (h - total) / 2 + 13
    for t in tl:
        s.text(x, y, t, tcls, None if left else "c", style)
        y += 17
    for t in sl:
        s.text(x, y - 1, t, scls, None if left else "c", style)
        y += 15


def _style(n):
    st = []
    if n.get("fill"):
        st.append("fill:%s" % n["fill"])
    if n.get("stroke"):
        st.append("stroke:%s" % n["stroke"])
    if n.get("opacity") is not None:
        st.append("opacity:%s" % n["opacity"])
    if n.get("dashed"):
        st.append("stroke-dasharray:6 4")
    return ";".join(st)


def draw_shape(s, kind, shape, x, y, w, h, style=""):
    cls = KIND_CLASS[kind]
    st = ' style="%s"' % style if style else ""
    if kind == "label":
        return
    if kind == "stamp":
        s.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="14"%s/>' % (cls, x, y, w, h, st))
    elif shape == "ellipse":
        s.add('<ellipse class="%s" cx="%g" cy="%g" rx="%g" ry="%g"%s/>' % (cls, x + w / 2, y + h / 2, w / 2, h / 2, st))
    elif shape == "cylinder":
        rx = w / 2
        s.add('<ellipse class="%s" cx="%g" cy="%g" rx="%g" ry="9"%s/>' % (cls, x + rx, y + 9, rx, st))
        s.add('<path class="%s" d="M%g,%g v%g a%g,9 0 0 0 %g,0 v-%g"%s/>' % (cls, x, y + 9, h - 18, rx, w, h - 18, st))
    elif shape == "document":
        s.add('<path class="%s" d="M%g,%g H%g V%g C%g,%g %g,%g %g,%g Z"%s/>' % (
            cls, x, y, x + w, y + h - 8, x + w * .75, y + h - 18, x + w * .25, y + h + 2, x, y + h - 8, st))
    elif shape == "parallelogram":
        s.add('<polygon class="%s" points="%g,%g %g,%g %g,%g %g,%g"%s/>' % (
            cls, x + 14, y, x + w, y, x + w - 14, y + h, x, y + h, st))
    elif shape == "person":
        r = min(18, w * .16)
        s.add('<circle class="%s" cx="%g" cy="%g" r="%g"%s/>' % (cls, x + w / 2, y + r, r, st))
        s.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"%s/>' % (
            cls, x, y + r * 1.7, w, h - r * 1.7, min(22, (h - r * 1.7) / 2), st))
    else:
        rx = h / 2 if shape == "pill" else 8
        s.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"%s/>' % (cls, x, y, w, h, rx, st))
        if shape == "component":
            s.add('<rect class="n-ring" x="%g" y="%g" width="16" height="11" rx="2"/>' % (x + w - 26, y + 7))
            for dy in (10, 15):
                s.add('<rect class="n-ring" x="%g" y="%g" width="8" height="3"/>' % (x + w - 30, y + dy))


def draw_node(s, n, x, y, w, h):
    kind = n.get("kind", "external")
    shape = n.get("shape") or KIND_SHAPE.get(kind, "rect")
    st = _style(n)
    draw_shape(s, kind, shape, x, y, w, h, st)
    tcls, scls = INVERSE.get(kind, ("tt c", "ts c"))
    if n.get("mono"):
        tcls = tcls.replace("tt", "tk") + " b"
    tstyle = "fill:%s" % n["text"] if n.get("text") else None
    if kind == "stamp":
        _text_block(s, x + w / 2, y, h, n["title"], None, "tstamp c", "ts c", tstyle)
    elif kind == "note":
        _text_block(s, x + 10, y, h, n["title"], n.get("sub"), "tn b", "tn", tstyle, left=True)
    elif kind == "label":
        _text_block(s, x, y, h, n["title"], n.get("sub"), "tt", "ts", tstyle, left=True)
    else:
        ty = y + (9 if shape == "cylinder" else (22 if shape == "person" else 0))
        th = h - (9 if shape == "cylinder" else (22 if shape == "person" else 0))
        _text_block(s, x + w / 2, ty, th, n["title"], n.get("sub"), tcls, scls, tstyle)
    s.b[n["id"]] = (x, y, w, h)


def draw_group(s, g, x, y, w, h):
    kind, label, st = g.get("kind", "zone"), g.get("label"), _style(g)
    sa = ' style="%s"' % st if st else ""
    if kind == "container":
        tone = TONES.get(g.get("tone", "ink"), "h-ink")
        s.add('<rect class="z-cont" x="%g" y="%g" width="%g" height="%g" rx="6"%s/>' % (x, y, w, h, sa))
        hs = ' style="fill:%s"' % g["header"] if g.get("header") else ""
        s.add('<rect class="%s" x="%g" y="%g" width="%g" height="28" rx="5"%s/>' % (tone, x, y, w, hs))
        if label:
            s.text(x + 12, y + 19, label, "tg")
    elif kind in ("cloud", "onprem"):
        s.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="28"%s/>' % (
            "z-cloud" if kind == "cloud" else "z-prem", x, y, w, h, sa))
        if label:
            if kind == "cloud":
                s.text(x + w - 24, y + 26, label, "tg-ink", "r")
            else:
                s.text(x + 22, y + 26, label, "tz")
    else:
        s.zone(x, y, w, h, label, {"system": "sher", "boundary": "aks", "zone": "z"}[kind])


def _pick_run(pts, text, placed, solid):
    """Longest segment whose label box is free of other labels and boxes (falls back to the longest)."""
    lens = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    order = sorted(range(len(lens)), key=lambda i: -lens[i])
    if not text:
        return order[0] if order else 0
    lines = str(text).split("\n")
    lw, lh = max(len(t) for t in lines) * LABEL_PX + 8, 12 * len(lines) + 4
    hit = lambda a, b: a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
    for i in order:
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        box = [(x1 + x2) / 2 - lw / 2, (y1 + y2) / 2 - lh / 2, lw, lh]
        if not any(hit(box, o) for o in placed + solid):
            placed.append(box)
            return i
    (x1, y1), (x2, y2) = pts[order[0]], pts[order[0] + 1]
    placed.append([(x1 + x2) / 2 - lw / 2, (y1 + y2) / 2 - lh / 2, lw, lh])
    return order[0]


def _warn_overlaps(nodes, groups, nrect, grect):
    inside = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[0] + a[2] <= b[0] + b[2] and a[1] + a[3] <= b[1] + b[3]
    hit = lambda a, b: a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
    ids = list(nrect)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if hit(nrect[a], nrect[b]) and "label" not in (nodes[a].get("kind"), nodes[b].get("kind")):
                _warn("nodes %s and %s overlap" % (a, b))
    gids = list(grect)
    for i, a in enumerate(gids):
        for b in gids[i + 1:]:
            if hit(grect[a], grect[b]) and not inside(grect[a], grect[b]) and not inside(grect[b], grect[a]):
                _warn("groups %s and %s overlap partially; move one of them" % (a, b))
    for nid, r in nrect.items():
        for gid, g in grect.items():
            if hit(r, g) and not inside(r, g) and nodes[nid].get("group") != gid:
                _warn("node %s crosses the border of group %s" % (nid, gid))


def _label(s, pts, run, text, kind):
    (x1, y1), (x2, y2) = pts[run], pts[run + 1]
    lines = str(text).split("\n")
    half = max(len(t) for t in lines) * LABEL_PX / 2 + 6
    cx, cy = min(max((x1 + x2) / 2, half), s.w - half), (y1 + y2) / 2
    for k, line in enumerate(lines):
        s.text(cx, cy - (len(lines) - 1) * 6 + 4 + 12 * k, line, "tpe" if kind == "event" else "tp", "c")


def _legend(fig, nodes, edges, ds, origin, cell):
    """Return (items, bottom_row). items: dict(x, y, label, kind|edge, w)."""
    lg = fig.get("legend", "auto")
    if lg in (False, "none"):
        return [], None
    box = lg if isinstance(lg, dict) else {}
    items = box.get("items") if box else (lg if isinstance(lg, list) else None)
    if not items:
        used = [k for k in ds.LEGEND_NODE if any(n.get("kind", "external") == k for n in nodes)]
        items = [{"kind": k, "label": ds.LEGEND_NODE[k]} for k in used if k not in ("note", "label", "stamp")]
        items += [{"edge": k, "label": ds.LEGEND_EDGE[k]} for k in ds.LEGEND_EDGE
                  if any(e.get("kind", "call") == k for e in edges)]
    for it in items:
        it["w"] = 46 + len(it["label"]) * LABEL_PX
    positioned = any(k in box for k in ("x", "y", "col", "row"))
    return items, (_origin(box, cell) if positioned else None)


def layout(fig, number=1, ds=None):
    if ds is None:
        import diagram_spec as ds
    ds.validate(fig)
    nodes = {n["id"]: n for n in fig["nodes"]}
    groups = {g["id"]: g for g in fig.get("groups", [])}
    edges = fig.get("edges", [])
    cell = (fig.get("grid", {}).get("col", 240), fig.get("grid", {}).get("row", 100), fig.get("grid", {}).get("gap", 40))
    nrect, grect = _place(fig)
    items, lpos = _legend(fig, fig["nodes"], edges, ds, None, cell)
    legend_box = None
    if items and lpos:
        legend_box = [_snap(lpos[0]), _snap(lpos[1]), _up(max(i["w"] for i in items) + 10, 2 * G), 24 * len(items) + 10]
    everything = list(nrect.values()) + list(grect.values()) + ([legend_box] if legend_box else [])
    x0, y0, cw, ch = _union(everything)
    dx, dy = MARGIN - x0, MARGIN - y0
    shift = lambda r: [r[0] + dx, r[1] + dy, r[2], r[3]]
    nrect, grect = {k: shift(v) for k, v in nrect.items()}, {k: shift(v) for k, v in grect.items()}
    if legend_box:
        legend_box = shift(legend_box)
    legend_h = 0 if (lpos or not items) else 50
    width, height = _up(cw + 2 * MARGIN, G), _up(ch + 2 * MARGIN + legend_h, G)
    rects = dict(grect)
    rects.update(nrect)
    keep = [k for k in nrect if nodes[k].get("kind") != "label"]
    bands = [[r[0], r[1], r[2], 36] for r in grect.values()]
    pts = _route_edges(edges, rects, keep, width, height, [legend_box] if legend_box else [], bands) if edges else []
    _warn_overlaps(nodes, groups, nrect, grect)
    name = lambda i: (nodes[i]["title"] if i in nodes else groups[i].get("label", i)).replace("\n", " ")
    alt = fig.get("alt") or "%s. %s" % (fig.get("title", ""), "; ".join(
        "%s to %s" % (name(e["from"]), name(e["to"])) for e in edges))
    s = Svg(width, height, "f%s" % number, alt)
    model = {"width": width, "height": height, "columns": [], "zones": [], "nodes": [], "edges": [],
             "used_nodes": [], "used_edges": [], "legend_y": height, "legend_items": [], "grid": True}
    placed = []
    solid = [nrect[k] for k in nrect if nodes[k].get("kind") != "label"]
    for gid in sorted(groups, key=lambda k: -grect[k][2] * grect[k][3]):
        x, y, w, h = grect[gid]
        draw_group(s, groups[gid], x, y, w, h)
        model["zones"].append({"id": gid, "x": x, "y": y, "w": w, "h": h, "spec": groups[gid]})
    for nid, n in nodes.items():
        x, y, w, h = nrect[nid]
        model["nodes"].append({"id": nid, "x": x, "y": y, "w": w, "h": h, "spec": n,
                               "shape": n.get("shape") or KIND_SHAPE.get(n.get("kind", "external"), "rect")})
    for i, e in enumerate(edges):
        p = pts[i]
        kind = e.get("kind", "call")
        cls = ds.EDGE_KINDS[kind]
        mk = {"call": "a", "weak": "m", "event": "e"}[kind]
        style = []
        if e.get("color"):
            style.append("stroke:%s" % e["color"])
            mk = s.marker(e["color"])
        if e.get("dash"):
            style.append("stroke-dasharray:%s" % DASH[e["dash"]])
        arrow = e.get("arrow", "end")
        mid = ("" if arrow == "none" else ' marker-end="url(#%s%s)"' % (s.p, mk))
        mid += ' marker-start="url(#%s%s)"' % (s.p, mk) if (e.get("both") or arrow == "both") else ""
        d = ds._rounded(p)
        s.add('<path class="%s" d="%s"%s%s/>' % (cls, d, mid, ' style="%s"' % ";".join(style) if style else ""))
        run = _pick_run(p, e.get("label"), placed, solid)
        model["edges"].append({"spec": e, "pts": p, "label_run": run})
    for nid, n in nodes.items():
        draw_node(s, dict(n, id=nid), *nrect[nid])
    for i, e in enumerate(edges):
        if e.get("label"):
            _label(s, pts[i], model["edges"][i]["label_run"], e["label"], e.get("kind", "call"))
    # legend
    lx, ly = (legend_box[0], legend_box[1] + 8) if legend_box else (MARGIN, height - 40)
    for it in items:
        if "kind" in it:
            kind = it["kind"]
            shape = it.get("shape") or KIND_SHAPE.get(kind, "rect")
            st = _style(it)
            draw_shape(s, kind, shape, lx, ly, 36, 18, st)
        else:
            cls = ds.EDGE_KINDS[it["edge"]]
            mk = {"call": "a", "weak": "m", "event": "e"}[it["edge"]]
            s.add('<path class="%s" d="M%g,%g H%g" marker-end="url(#%s%s)"/>' % (cls, lx, ly + 9, lx + 36, s.p, mk))
        s.text(lx + 46, ly + 13, it["label"], "tp")
        model["legend_items"].append(dict(it, x=lx, y=ly))
        if legend_box:
            ly += 24
        else:
            lx += it["w"] + 16
    return s, model
