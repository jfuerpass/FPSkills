"""Orthogonal edge routing on a 10 px grid (A* with turn, overlap, crossing and proximity penalties)."""
import heapq
import sys

G = 10                                    # routing grid; node positions are multiples of G
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]
SIDE_DIR = {"r": 0, "b": 1, "l": 2, "t": 3}
TURN, OVERLAP, CROSS, NEAR, HEADER = 6, 22, 3, 2, 14  # routing costs (HEADER: crossing a group title strip)
WARNINGS = []


def _warn(msg):
    WARNINGS.append(msg)
    print("warning: " + msg, file=sys.stderr)


def _snap(v):
    return int(round(v / G) * G)


# ------------------------------------------------------------------ ports and routing
def _auto_sides(a, b):
    xo, yo = a[0] < b[0] + b[2] and b[0] < a[0] + a[2], a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
    dx, dy = (b[0] + b[2] / 2) - (a[0] + a[2] / 2), (b[1] + b[3] / 2) - (a[1] + a[3] / 2)
    horizontal = (yo and not xo) or (not (xo and not yo) and abs(dx) > abs(dy))
    if horizontal:
        return ("r", "l") if dx >= 0 else ("l", "r")
    return ("b", "t") if dy >= 0 else ("t", "b")


def _port(r, side, off):
    x, y, w, h = r
    return {"l": (x, y + h / 2 + off), "r": (x + w, y + h / 2 + off),
            "t": (x + w / 2 + off, y), "b": (x + w / 2 + off, y + h)}[side]


class Router:
    def __init__(self, width, height, boxes, bands=()):
        self.nx, self.ny = width // G + 1, height // G + 1
        self.block = bytearray(self.nx * self.ny)
        self.near = bytearray(self.nx * self.ny)
        self.occ = {}
        for x, y, w, h in bands:
            for ix in range(max(0, x // G), min(self.nx, (x + w) // G + 1)):
                for iy in range(max(0, y // G), min(self.ny, (y + h) // G + 1)):
                    self.near[iy * self.nx + ix] = 2
        for x, y, w, h in boxes:
            for ix in range(max(0, x // G - 1), min(self.nx, (x + w) // G + 2)):
                for iy in range(max(0, y // G - 1), min(self.ny, (y + h) // G + 2)):
                    inside = x // G <= ix <= (x + w) // G and y // G <= iy <= (y + h) // G
                    if inside:
                        self.block[iy * self.nx + ix] = 1
                    elif self.near[iy * self.nx + ix] == 0:
                        self.near[iy * self.nx + ix] = 1

    def route(self, start, d0, goal, dg):
        """Cells from start stub to goal stub; leaves start straight along d0, arrives along dg."""
        nx, ny, block, near, occ = self.nx, self.ny, self.block, self.near, self.occ
        h = lambda c: abs(c[0] - goal[0]) + abs(c[1] - goal[1])
        heap, best, parent, tick = [(h(start), 0, 0, start, d0)], {(start, d0): 0}, {}, 0
        while heap and tick < 250000:
            _, _, g, c, d = heapq.heappop(heap)
            if g > best.get((c, d), 1e9):
                continue
            if c == goal and d == dg:
                cells, key = [], (c, d)
                while key in parent:
                    cells.append(key[0])
                    key = parent[key]
                cells.append(start)
                return cells[::-1]
            for nd in range(4):
                if nd == (d + 2) % 4 or (c == start and d == d0 and nd != d0 and (c, d) not in parent):
                    continue
                p = (c[0] + DIRS[nd][0], c[1] + DIRS[nd][1])
                if not (0 <= p[0] < nx and 0 <= p[1] < ny) or block[p[1] * nx + p[0]]:
                    continue
                nv = near[p[1] * nx + p[0]]
                cost = 1 + (TURN if nd != d else 0) + (HEADER if nv == 2 else (NEAR if nv else 0))
                used = occ.get(p)
                if used:
                    cost += OVERLAP if ("h" if nd % 2 == 0 else "v") in used else CROSS
                ng = g + cost
                if ng < best.get((p, nd), 1e9):
                    best[(p, nd)] = ng
                    parent[(p, nd)] = (c, d)
                    tick += 1
                    heapq.heappush(heap, (ng + h(p), tick, ng, p, nd))
        return None

    def mark(self, cells):
        for a, b in zip(cells, cells[1:]):
            o = "h" if a[1] == b[1] else "v"
            self.occ.setdefault(a, set()).add(o)
            self.occ.setdefault(b, set()).add(o)


def _simplify(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if p != out[-1]:
            out.append(p)
    i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
            del out[i]
        else:
            i += 1
    return out


def _route_edges(edges, rects, node_ids, width, height, extra=(), bands=()):
    boxes = [rects[i] for i in node_ids] + list(extra)
    router = Router(width, height, boxes, bands)
    sides = {}
    for i, e in enumerate(edges):
        auto = _auto_sides(rects[e["from"]], rects[e["to"]])
        sides[i] = (e.get("from_side") or auto[0], e.get("to_side") or auto[1])
    ports = {}
    for i, e in enumerate(edges):
        ports.setdefault((e["from"], sides[i][0]), []).append((i, e["to"]))
        ports.setdefault((e["to"], sides[i][1]), []).append((i, e["from"]))
    off = {}
    for (nid, side), items in ports.items():
        r = rects[nid]
        horiz = side in "lr"
        along = (lambda t: rects[t][1] + rects[t][3] / 2) if horiz else (lambda t: rects[t][0] + rects[t][2] / 2)
        items.sort(key=lambda it: (along(it[1]), it[0]))
        k, length = len(items), (r[3] if horiz else r[2])
        pitch = max(G, min(2 * G, _snap((length - 2 * G) / max(k - 1, 1))))
        for j, (i, _) in enumerate(items):
            off[(i, nid, side)] = _snap((j - (k - 1) / 2) * pitch)
    result = []
    order = sorted(range(len(edges)), key=lambda i: abs(rects[edges[i]["from"]][0] - rects[edges[i]["to"]][0]) +
                   abs(rects[edges[i]["from"]][1] - rects[edges[i]["to"]][1]))
    routed = {}
    for i in order:
        e = edges[i]
        sa, sb = sides[i]
        pa = _port(rects[e["from"]], sa, off[(i, e["from"], sa)])
        pb = _port(rects[e["to"]], sb, off[(i, e["to"], sb)])
        da, db = SIDE_DIR[sa], SIDE_DIR[sb]
        stub_a = (pa[0] + DIRS[da][0] * G, pa[1] + DIRS[da][1] * G)
        stub_b = (pb[0] + DIRS[db][0] * G, pb[1] + DIRS[db][1] * G)
        ca, cb = (int(stub_a[0] // G), int(stub_a[1] // G)), (int(stub_b[0] // G), int(stub_b[1] // G))
        cells = router.route(ca, da, cb, (db + 2) % 4)
        if cells:
            router.mark(cells)
            mid = [(c[0] * G, c[1] * G) for c in cells]
        else:
            _warn("no free route for edge %s -> %s, drawn directly" % (e["from"], e["to"]))
            mid = [stub_a, (stub_b[0], stub_a[1]), stub_b]
        end = (pb[0] - DIRS[db][0] * 2.5, pb[1] - DIRS[db][1] * 2.5)
        routed[i] = _simplify([pa] + mid + [end])
    return [routed[i] for i in range(len(edges))]
