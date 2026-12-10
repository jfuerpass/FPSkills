"""Declarative architecture diagrams: a spec (JSON, or YAML if PyYAML is installed) is validated,
laid out automatically in columns and rendered through the Svg class. No coordinates in the spec.

Figure spec (type "architecture", the default):
    {"id": "context", "level": "context", "title": "...", "subtitle": "...", "caption": "...",
     "columns": ["Callers", "System", "Counterparts"],              # optional column headers
     "nodes": [{"id": "a", "title": "API", "sub": "REST", "kind": "core", "group": "sys", "mono": false}],
     "groups": [{"id": "sys", "label": "My system", "kind": "system"}],
     "edges": [{"from": "a", "to": "b", "label": "SQL", "kind": "call", "both": false}]}
Optional per node/group: "column" (pin a column, 0-based). Everything else is derived from the edges.

Figure spec (type "sequence"):
    {"id": "login", "type": "sequence", "title": "...", "participants": [{"id": "u", "title": "User", "kind": "external"}],
     "messages": [["u", "api", "POST /login", "call"], ["note", "text"]]}

Node kinds: core, external, internal, unverified, event, accent, db, person.
Edge kinds: call, weak, event. Group kinds: system, boundary, zone.
"""
import io
import json
import math
import os
import re
import sys

from diagram_svg import Svg, seq

NODE_KINDS = {"core": "core", "external": "n", "internal": "n2", "unverified": "open", "event": "evt",
              "accent": "acc", "db": "db", "person": "n", "service": "svc", "topic": "warm", "infra": "ok",
              "note": "warm", "stamp": "ok", "label": "n"}
GRID_ONLY_KINDS = {"note", "stamp", "label"}
EDGE_KINDS = {"call": "e", "weak": "e-mut", "event": "e-evt"}
GROUP_KINDS = {"system": "sher", "boundary": "aks", "zone": "z", "container": "z", "cloud": "z", "onprem": "z"}
GRID_ONLY_GROUPS = {"container", "cloud", "onprem"}
LEVELS = {"context": "C4 level 1 · System context", "container": "C4 level 2 · Containers",
          "component": "C4 level 3 · Components", "deployment": "Deployment"}
LEGEND_NODE = {"core": "system under description", "external": "external system", "internal": "internal part",
               "unverified": "unverified", "event": "events / messaging", "accent": "highlight",
               "db": "data store", "person": "person", "service": "service", "topic": "topic / queue",
               "infra": "infrastructure", "note": "note", "stamp": "stamp", "label": "label"}
LEGEND_EDGE = {"call": "call", "weak": "weak / unverified", "event": "event"}

TITLE_PX, SUB_PX, LABEL_PX = 8.4, 6.4, 6.4
MIN_NODE_W, MAX_NODE_W = 170, 300
GROUP_PAD, GROUP_TOP, UNIT_GAP, NODE_GAP = 18, 46, 30, 30
MARGIN, LANE, MIN_GUTTER, SKIP_STEP = 24, 14, 76, 14
PORT_PITCH = 18
CORNER = 9


# ------------------------------------------------------------------ loading and validation
def load_spec(path):
    with io.open(path, encoding="utf-8") as f:
        if path.lower().endswith((".yml", ".yaml")):
            try:
                import yaml
            except ImportError:
                raise SystemExit("YAML spec needs PyYAML (pip install pyyaml); JSON works without it.")
            return yaml.safe_load(f)
        return json.load(f)


COLOR_RE = re.compile(r"^(#[0-9a-fA-F]{3,8}|rgba?\(\s*[\d.,%\s]+\)|[a-zA-Z]+)$")


def validate(fig):
    """Raise ValueError listing every problem, so the author can fix the spec in one pass."""
    errs, name = [], fig.get("id", "?")
    errs += ["missing required field %r" % k for k in ("id", "title") if not fig.get(k)]
    if fig.get("type", "architecture") == "sequence":
        ids = [p["id"] for p in fig.get("participants", [])]
        for m in fig.get("messages", []):
            if m[0] not in ("alt", "else", "end", "note"):
                errs += ["message %r: unknown participant %r" % (m, x) for x in m[:2] if x not in ids]
    else:
        nodes = fig.get("nodes", [])
        ids = [n["id"] for n in nodes]
        grid = fig.get("layout") == "grid"
        errs += ["duplicate node id %r" % i for i in set(ids) if ids.count(i) > 1]
        groups = {g["id"] for g in fig.get("groups", [])}
        if grid:
            ids = ids + sorted(groups)  # edges may start or end at a group
            for n in nodes:
                if not ({"col", "row", "x", "y"} & set(n)):
                    errs.append("node %r: grid layout needs col/row or x/y" % n["id"])
                if n.get("shape") and n["shape"] not in ("rect", "pill", "ellipse", "cylinder", "component", "document",
                                                         "parallelogram", "person"):
                    errs.append("node %r: unknown shape %r" % (n["id"], n["shape"]))
            for g in fig.get("groups", []):
                has_members = any(n.get("group") == g["id"] for n in nodes) or any(
                    c.get("parent") == g["id"] for c in fig.get("groups", []))
                if not has_members and not ({"col", "row", "x", "y", "w", "h"} & set(g)):
                    errs.append("group %r: no members and no col/row/x/y geometry" % g["id"])
                if g.get("parent") and g["parent"] not in groups:
                    errs.append("group %r: unknown parent %r" % (g["id"], g["parent"]))
        else:
            errs += ["node %r: kind %r needs layout grid" % (n["id"], n["kind"]) for n in nodes
                     if n.get("kind") in GRID_ONLY_KINDS]
            errs += ["group %r: kind %r needs layout grid" % (g["id"], g["kind"]) for g in fig.get("groups", [])
                     if g.get("kind") in GRID_ONLY_GROUPS]
        for g in fig.get("groups", []):
            seen, cur = set(), g["id"]
            by_id = {x["id"]: x for x in fig.get("groups", [])}
            while cur in by_id and by_id[cur].get("parent"):
                seen.add(cur)
                cur = by_id[cur]["parent"]
                if cur in seen:
                    errs.append("group %r: parent chain is cyclic" % g["id"])
                    break
        for obj in nodes + fig.get("groups", []) + fig.get("edges", []):
            for key in ("fill", "stroke", "text", "color", "header"):
                if obj.get(key) is not None and not COLOR_RE.match(str(obj[key])):
                    errs.append("%r: invalid %s colour %r (use #hex, rgb() or a colour name)"
                                % (obj.get("id") or "%s->%s" % (obj.get("from"), obj.get("to")), key, obj[key]))
        for n in nodes:
            if n.get("kind", "external") not in NODE_KINDS:
                errs.append("node %r: unknown kind %r (use %s)" % (n["id"], n.get("kind"), "/".join(NODE_KINDS)))
            if n.get("group") and n["group"] not in groups:
                errs.append("node %r: unknown group %r" % (n["id"], n["group"]))
        for g in fig.get("groups", []):
            if g.get("kind", "zone") not in GROUP_KINDS:
                errs.append("group %r: unknown kind %r" % (g["id"], g.get("kind")))
        for e in fig.get("edges", []):
            errs += ["edge %s->%s: unknown node %r" % (e["from"], e["to"], x) for x in (e["from"], e["to"]) if x not in ids]
            if e.get("kind", "call") not in EDGE_KINDS:
                errs.append("edge %s->%s: unknown kind %r" % (e["from"], e["to"], e.get("kind")))
    if errs:
        raise ValueError("figure %r:\n  " % name + "\n  ".join(errs))


# ------------------------------------------------------------------ layout
def _node_size(n):
    title_px = TITLE_PX * (1.1 if n.get("mono") else 1)
    w = max(len(n["title"]) * title_px, len(n.get("sub", "")) * SUB_PX) + 40
    return min(max(w, MIN_NODE_W), MAX_NODE_W), (64 if n.get("kind") == "db" else (56 if n.get("sub") else 46))


def _units(fig):
    units, unit_of = {}, {}
    for n in fig["nodes"]:
        key = "g:" + n["group"] if n.get("group") else "n:" + n["id"]
        unit = units.setdefault(key, {"key": key, "nodes": [], "col": None, "group": n.get("group")})
        unit["nodes"].append(n)
        unit_of[n["id"]] = key
        if unit["col"] is None:
            unit["col"] = n.get("column")
    for g in fig.get("groups", []):
        key = "g:" + g["id"]
        if key in units and g.get("column") is not None:
            units[key]["col"] = g["column"]
    return units, unit_of


def _assign_columns(units, unit_of, edges):
    order = list(units)
    succ = {u: [] for u in units}
    pred = {u: 0 for u in units}
    for e in edges:
        a, b = unit_of[e["from"]], unit_of[e["to"]]
        if a != b and b not in succ[a]:
            succ[a].append(b)
            pred[b] += 1
    dag, state = {u: [] for u in units}, {}

    def visit(u):
        state[u] = 1
        for v in succ[u]:
            if state.get(v) == 1:
                continue  # back edge: drawn, but does not influence the column order
            dag[u].append(v)
            if v not in state:
                visit(v)
        state[u] = 2
    for u in [u for u in order if pred[u] == 0] + order:
        if u not in state:
            visit(u)
    col = {u: 0 for u in units}
    for _ in range(len(units)):
        for u in order:
            for v in dag[u]:
                col[v] = max(col[v], col[u] + 1)
    has_pred = {v for u in order for v in dag[u]}
    for u in order:  # pull pure sources next to their consumers to avoid long skip edges
        if u not in has_pred and dag[u] and units[u]["col"] is None:
            col[u] = min(col[v] for v in dag[u]) - 1
    for u in order:
        if units[u]["col"] is not None:
            col[u] = units[u]["col"]
    used = sorted(set(col.values()))
    return {u: used.index(c) for u, c in col.items()}


def _order_columns(cols, unit_col, nbrs):
    norm = {}

    def renorm(c):
        for i, u in enumerate(cols[c]):
            norm[u] = (i + .5) / len(cols[c])
    for c in cols:
        renorm(c)
    for sweep in range(6):
        for c in (sorted(cols) if sweep % 2 == 0 else sorted(cols, reverse=True)):
            scored = []
            for i, u in enumerate(cols[c]):
                ns = [norm[v] for v in nbrs[u] if unit_col[v] != c]
                scored.append((sum(ns) / len(ns) if ns else norm[u], i, u))
            cols[c] = [u for _, _, u in sorted(scored)]
            renorm(c)


def _rounded(points, r=CORNER):
    pts = [points[0]]
    for p in points[1:]:
        if p != pts[-1]:
            pts.append(p)
    d = "M%g,%g" % pts[0]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.dist(p0, p1), math.dist(p1, p2)
        rr = min(r, l1 / 2, l2 / 2)
        a = (p1[0] + (p0[0] - p1[0]) / l1 * rr, p1[1] + (p0[1] - p1[1]) / l1 * rr)
        b = (p1[0] + (p2[0] - p1[0]) / l2 * rr, p1[1] + (p2[1] - p1[1]) / l2 * rr)
        d += " L%g,%g Q%g,%g %g,%g" % (a + p1 + b)
    return d + " L%g,%g" % pts[-1]


def _lanes(legs):
    """Greedy interval colouring: legs overlapping in y get different lanes within one gutter."""
    lanes, taken = {}, []
    for key, (y1, y2) in sorted(legs.items(), key=lambda kv: (min(kv[1]), max(kv[1]))):
        lo, hi = min(y1, y2) - 6, max(y1, y2) + 6
        lane = 0
        while any(l == lane and not (hi < a or lo > b) for l, a, b in taken):
            lane += 1
        taken.append((lane, lo, hi))
        lanes[key] = lane
    return lanes


def _stack_order(members, edges):
    """Order the nodes of one group so that producers sit above their consumers (stable)."""
    ids = [n["id"] for n in members]
    succ = {i: [] for i in ids}
    indeg = {i: 0 for i in ids}
    for e in edges:
        a, b = e["from"], e["to"]
        if a in succ and b in succ and a != b and b not in succ[a]:
            succ[a].append(b)
            indeg[b] += 1
    out, ready = [], [i for i in ids if indeg[i] == 0]
    while ready:
        i = ready.pop(0)
        out.append(i)
        for j in succ[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                ready.append(j)
    out += [i for i in ids if i not in out]  # cycles keep their authored order
    by_id = {n["id"]: n for n in members}
    return [by_id[i] for i in out]


def build_architecture(fig, number=1):
    return layout_architecture(fig, number)[0].svg()


def layout_architecture(fig, number=1):
    """Return (Svg, model). The model holds the resolved geometry so other renderers (draw.io) share the layout."""
    validate(fig)
    if fig.get("layout") == "grid":
        import diagram_grid
        return diagram_grid.layout(fig, number, sys.modules[__name__])
    model = {"width": 0, "height": 0, "columns": [], "zones": [], "nodes": [], "edges": []}
    nodes = {n["id"]: n for n in fig["nodes"]}
    groups = {g["id"]: g for g in fig.get("groups", [])}
    edges = fig.get("edges", [])
    units, unit_of = _units(fig)
    unit_col = _assign_columns(units, unit_of, edges)
    ncols = max(unit_col.values()) + 1
    cols = {c: [u for u in units if unit_col[u] == c] for c in range(ncols)}
    nbrs = {u: set() for u in units}
    for e in edges:
        a, b = unit_of[e["from"]], unit_of[e["to"]]
        if a != b:
            nbrs[a].add(b)
            nbrs[b].add(a)
    _order_columns(cols, unit_col, nbrs)
    node_col = {nid: unit_col[unit_of[nid]] for nid in nodes}

    # neighbours inside a group are connected by a short vertical arrow instead of a loop through the gutter
    for unit in units.values():
        unit["nodes"] = _stack_order(unit["nodes"], edges)
    vertical = set()
    for i, e in enumerate(edges):
        u = unit_of[e["from"]]
        if u == unit_of[e["to"]] and e["from"] != e["to"]:
            ids = [n["id"] for n in units[u]["nodes"]]
            if abs(ids.index(e["from"]) - ids.index(e["to"])) == 1:
                vertical.add(i)

    # port sides and counts decide node height
    sides = {}
    for i, e in enumerate(edges):
        if i in vertical:
            continue
        cs, cd = node_col[e["from"]], node_col[e["to"]]
        ss, ds = ("r", "l") if cs < cd else (("l", "r") if cs > cd else ("r", "r"))
        sides[i] = (ss, ds)
    ports = {}
    for i, e in enumerate(edges):
        if i in vertical:
            continue
        ports.setdefault((e["from"], sides[i][0]), []).append(i)
        ports.setdefault((e["to"], sides[i][1]), []).append(i)

    inner_w, size = {}, {}
    for c in range(ncols):
        members = [n for u in cols[c] for n in units[u]["nodes"]]
        inner_w[c] = max(_node_size(n)[0] for n in members)
    for nid, n in nodes.items():
        w, h = _node_size(n)
        k = max(len(ports.get((nid, "l"), [])), len(ports.get((nid, "r"), [])))
        size[nid] = (inner_w[node_col[nid]], max(h, PORT_PITCH * k + 14))
    col_w = {}
    for c in range(ncols):
        grouped = any(units[u]["group"] for u in cols[c])
        col_w[c] = inner_w[c] + (2 * GROUP_PAD if grouped else 0)

    # vertical placement: columns centred on the tallest one
    def unit_h(u):
        hs = [size[n["id"]][1] for n in units[u]["nodes"]]
        base = sum(hs) + NODE_GAP * (len(hs) - 1)
        return base + (GROUP_TOP + GROUP_PAD if units[u]["group"] else 0)
    col_h = {c: sum(unit_h(u) for u in cols[c]) + UNIT_GAP * (len(cols[c]) - 1) for c in cols}
    content_h = max(col_h.values())
    skip = [i for i, e in enumerate(edges) if abs(node_col[e["from"]] - node_col[e["to"]]) > 1]
    has_cols = bool(fig.get("columns"))
    ch_base = 14
    ch_y = {i: ch_base + k * SKIP_STEP for k, i in enumerate(skip)}
    header_y = (ch_base + len(skip) * SKIP_STEP + 18) if has_cols else 0
    top = (header_y + 26) if has_cols else (ch_base + len(skip) * SKIP_STEP + (14 if skip else 0))
    pos, zones = {}, []
    ycur = {}
    for c in cols:
        y = top + (content_h - col_h[c]) / 2
        ycur[c] = y
        for u in cols[c]:
            unit = units[u]
            uh = unit_h(u)
            if unit["group"]:
                zones.append((c, y, uh, groups[unit["group"]]))
                ny = y + GROUP_TOP
            else:
                ny = y
            for n in unit["nodes"]:
                pos[n["id"]] = [None, ny]
                ny += size[n["id"]][1] + NODE_GAP
            y += uh + UNIT_GAP

    # port offsets (edges sorted by the y of the other end), then lane legs
    other_y = lambda i, nid: (lambda e: pos[e["to"] if e["from"] == nid else e["from"]][1] + 1)(edges[i])
    port_off = {}
    for (nid, side), idxs in ports.items():
        idxs.sort(key=lambda i: other_y(i, nid))
        k = len(idxs)
        for j, i in enumerate(idxs):
            port_off[(i, nid, side)] = (j - (k - 1) / 2) * PORT_PITCH
    ys, yd = {}, {}
    for i, e in enumerate(edges):
        if i in vertical:
            continue
        a, b = e["from"], e["to"]
        ys[i] = pos[a][1] + size[a][1] / 2 + port_off[(i, a, sides[i][0])]
        yd[i] = pos[b][1] + size[b][1] / 2 + port_off[(i, b, sides[i][1])]
    legs = {}
    for i, e in enumerate(edges):
        if i in vertical:
            continue
        cs, cd = node_col[e["from"]], node_col[e["to"]]
        if cs == cd:
            legs[(i, "a")] = (cs, ys[i], yd[i])
        elif abs(cs - cd) == 1:
            if abs(ys[i] - yd[i]) > .5:
                legs[(i, "a")] = (min(cs, cd), ys[i], yd[i])
        else:
            lo, hi = (cs, cd) if cs < cd else (cd, cs)
            first, second = (cs if cs < cd else cs - 1), (cd - 1 if cs < cd else cd)
            legs[(i, "a")] = (first, ys[i], ch_y[i])
            legs[(i, "b")] = (second, ch_y[i], yd[i])
    n_gut = ncols  # one trailing gutter for same-column loops
    lane_of, lane_cnt = {}, {}
    for g in range(n_gut):
        mine = {k: v[1:] for k, v in legs.items() if v[0] == g}
        lane_of.update(_lanes(mine))
        lane_cnt[g] = 1 + max([lane_of[k] for k in mine] + [-1])
    label_w = {i: len(e["label"]) * LABEL_PX + 18 for i, e in enumerate(edges) if e.get("label")}
    final_gut = {}
    for i, e in enumerate(edges):
        if i in vertical:
            continue
        cs, cd = node_col[e["from"]], node_col[e["to"]]
        final_gut[i] = cd - 1 if cs < cd else (cd if cs > cd else cs)
    gutter_w = {}
    for g in range(n_gut):
        need = max([label_w[i] for i in label_w if final_gut.get(i) == g] + [0])
        gutter_w[g] = max(MIN_GUTTER if g < ncols - 1 else 60, 22 + lane_cnt[g] * LANE + need + 14)
    col_x, x = {}, MARGIN
    for c in range(ncols):
        col_x[c] = x
        x += col_w[c] + gutter_w[c]
    width = x - gutter_w[ncols - 1] + (gutter_w[ncols - 1] if any(v[0] == ncols - 1 for v in legs.values()) else 0) + MARGIN
    gut_x = {g: col_x[g] + col_w[g] for g in range(n_gut)}

    # legend and canvas
    used_nodes = [k for k in LEGEND_NODE if any(n.get("kind", "external") == k for n in nodes.values())]
    used_edges = [k for k in LEGEND_EDGE if any(e.get("kind", "call") == k for e in edges)]
    legend_y = top + content_h + 34
    height = legend_y + 40
    alt = fig.get("alt") or "%s. %s" % (fig.get("title", ""), "; ".join(
        "%s to %s" % (nodes[e["from"]]["title"], nodes[e["to"]]["title"]) for e in edges))
    s = Svg(max(width, 760), height, "f%s" % number, alt)

    for k, label in enumerate(fig.get("columns", [])):
        if k < ncols and label:
            s.text(col_x[k], header_y + 4, label, "tz")
            model["columns"].append({"x": col_x[k], "y": header_y + 4, "label": label})
    for c, y, h, g in zones:
        s.zone(col_x[c], y, col_w[c], h, g.get("label"), GROUP_KINDS[g.get("kind", "zone")])
        model["zones"].append({"x": col_x[c], "y": y, "w": col_w[c], "h": h, "spec": g})
    for nid, n in nodes.items():
        c = node_col[nid]
        w, h = size[nid]
        pos[nid][0] = col_x[c] + (col_w[c] - w) / 2
        model["nodes"].append({"id": nid, "x": pos[nid][0], "y": pos[nid][1], "w": w, "h": h, "spec": n})
        kind = NODE_KINDS[n.get("kind", "external")]
        if kind == "db":
            s.db(nid, pos[nid][0], pos[nid][1], w, h, n["title"], n.get("sub"))
        else:
            s.box(nid, pos[nid][0], pos[nid][1], w, h, n["title"], n.get("sub"), kind=kind,
                  rx="pill" if n.get("kind") in ("person", "topic") else 8, mono=n.get("mono", False))

    for i, e in enumerate(edges):
        a, b = e["from"], e["to"]
        kind = e.get("kind", "call")
        mk = {"call": "a", "weak": "m", "event": "e"}[kind]
        start = ' marker-start="url(#%s%s)"' % (s.p, mk) if e.get("both") else ""
        if i in vertical:
            cx = pos[a][0] + size[a][0] / 2
            down = pos[a][1] < pos[b][1]
            y1 = pos[a][1] + (size[a][1] if down else 0)
            y2 = pos[b][1] + (-2.5 if down else size[b][1] + 2.5)
            s.add('<path class="%s" d="M%g,%g V%g"%s marker-end="url(#%s%s)"/>' % (EDGE_KINDS[kind], cx, y1, y2, start, s.p, mk))
            if e.get("label"):
                s.text(cx + 8, (y1 + y2) / 2 + 4, e["label"], "tpe" if kind == "event" else "tp")
            model["edges"].append({"spec": e, "pts": [(cx, y1), (cx, y2)], "label_run": 0})
            continue
        ss, ds = sides[i]
        xs = pos[a][0] + (size[a][0] if ss == "r" else 0)
        xd = pos[b][0] + (size[b][0] if ds == "r" else 0)
        xd += 2.5 if ds == "r" else -2.5
        lane_x = lambda key: gut_x[legs[key][0]] + 18 + lane_of[key] * LANE
        if (i, "b") in legs:
            x1, x2 = lane_x((i, "a")), lane_x((i, "b"))
            pts = [(xs, ys[i]), (x1, ys[i]), (x1, ch_y[i]), (x2, ch_y[i]), (x2, yd[i]), (xd, yd[i])]
            run_from = x2
        elif (i, "a") in legs:
            x1 = lane_x((i, "a"))
            pts = [(xs, ys[i]), (x1, ys[i]), (x1, yd[i]), (xd, yd[i])]
            run_from = x1
        else:
            pts = [(xs, ys[i]), (xd, yd[i])]
            run_from = xs
        kind = e.get("kind", "call")
        mk = {"call": "a", "weak": "m", "event": "e"}[kind]
        start = ' marker-start="url(#%s%s)"' % (s.p, mk) if e.get("both") else ""
        s.add('<path class="%s" d="%s"%s marker-end="url(#%s%s)"/>' % (EDGE_KINDS[kind], _rounded(pts), start, s.p, mk))
        if e.get("label"):
            s.text((run_from + xd) / 2, yd[i] - 7, e["label"], "tpe" if kind == "event" else "tp", "c")
        model["edges"].append({"spec": e, "pts": pts, "label_run": len(pts) - 2})

    lx = MARGIN
    for k in used_nodes:
        cls = NODE_KINDS[k]
        css = {"core": "n-core", "n": "n", "n2": "n2", "open": "n-open", "evt": "n-evt", "acc": "n-acc",
               "db": "n-db"}[cls]
        s.add('<rect class="%s" x="%g" y="%g" width="24" height="14" rx="4"/>' % (css, lx, legend_y - 11))
        s.text(lx + 32, legend_y, LEGEND_NODE[k], "tp")
        lx += 32 + len(LEGEND_NODE[k]) * LABEL_PX + 22
    for k in used_edges:
        cls = EDGE_KINDS[k]
        mk = {"call": "a", "weak": "m", "event": "e"}[k]
        s.add('<path class="%s" d="M%g,%g H%g" marker-end="url(#%s%s)"/>' % (cls, lx, legend_y - 4, lx + 28, s.p, mk))
        s.text(lx + 38, legend_y, LEGEND_EDGE[k], "tp")
        lx += 38 + len(LEGEND_EDGE[k]) * LABEL_PX + 22
    if lx > s.w:
        s.w = lx
    model.update(width=s.w, height=height, legend_y=legend_y, used_nodes=used_nodes, used_edges=used_edges)
    return s, model


def build_sequence(fig, number=1):
    validate(fig)
    parts = [(p["id"], p["title"], p.get("sub"), {"external": "n", "core": "core", "accent": "acc",
                                                   "event": "evt", "unverified": "open"}.get(p.get("kind", "external"), "n"))
             for p in fig["participants"]]
    msgs = []
    for m in fig["messages"]:
        if m[0] in ("alt", "else", "note"):
            msgs.append((m[0], m[1]))
        elif m[0] == "end":
            msgs.append(("end",))
        else:
            msgs.append((m[0], m[1], m[2], {"call": "e", "weak": "mut", "event": "evt"}.get(m[3] if len(m) > 3 else "call", "e")))
    return seq("f%s" % number, parts, msgs, fig.get("alt") or fig.get("title", ""))


def build_svg(fig, number=1):
    return (build_sequence if fig.get("type") == "sequence" else build_architecture)(fig, number)


# ------------------------------------------------------------------ command line
def main(argv=None):
    from diagram_render import render_png
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        raise SystemExit("usage: python diagrams.py <spec.json|yaml> [--theme slate|midnight|paper] [--lang en] [--strict] [--describe]")
    spec_path = argv[0]
    theme = argv[argv.index("--theme") + 1] if "--theme" in argv else None
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else None
    spec = load_spec(spec_path)
    out_dir = os.path.join(os.path.dirname(os.path.abspath(spec_path)), spec.get("out", "."))
    figs = spec.get("figures") if isinstance(spec, dict) else None
    if not figs:
        raise SystemExit("spec needs a non-empty 'figures' list")
    for fig in figs:
        validate(fig)  # fail on all specs before launching a browser
    import diagram_text
    digests = [diagram_text.spec_hash(f) for f in figs]  # before layout mutates the figures
    for number, fig in enumerate(figs, 1):
        png = os.path.join(out_dir, "%d-%s.png" % (number, fig["id"]))
        subtitle = fig.get("subtitle") or LEVELS.get(fig.get("level"), "")
        render_png(build_svg(fig, number), png, number, fig["title"], subtitle, fig.get("caption", ""),
                   lang=lang or spec.get("lang", "en"), theme=theme or fig.get("theme") or spec.get("theme", "slate"))
        print("wrote", png)
        if "--describe" in argv:
            md = png[:-4] + ".md"
            with open(md, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(diagram_text.describe(fig, number, os.path.basename(spec_path), digests[number - 1]))
            print("wrote", md)
    import diagram_grid
    if "--strict" in argv and diagram_grid.WARNINGS:
        raise SystemExit("strict mode: %d layout warning(s)" % len(diagram_grid.WARNINGS))


if __name__ == "__main__":
    main()
