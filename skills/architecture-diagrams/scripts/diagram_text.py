"""Text twin of a figure: Markdown that carries the same facts as the picture.

Agents and screen readers cannot read a PNG. `diagram_spec.py --describe` writes
`<n>-<id>.md` next to each PNG, generated from the same spec, so the text can never
disagree with the figure.
"""


import hashlib
import json


def spec_hash(fig):
    return hashlib.sha256(json.dumps(fig, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _label(by_id, key):
    n = by_id.get(key)
    return "%s (`%s`)" % (n["title"], key) if n else "`%s`" % key


def describe(fig, number, source, digest):
    out = ["<!-- spec-hash: %s -->" % digest, "# Fig. %d: %s" % (number, fig["title"]), ""]
    if fig.get("subtitle"):
        out += ["*%s*" % fig["subtitle"], ""]
    out += ["Generated from `%s` (figure `%s`). Do not edit; change the spec and regenerate." % (source, fig["id"]), ""]
    if fig.get("caption"):
        out += [fig["caption"], ""]
    if fig.get("type") == "sequence":
        by_id = {p["id"]: p for p in fig["participants"]}
        out += ["## Participants", ""]
        out += ["- %s%s" % (_label(by_id, p["id"]), ": " + p["sub"] if p.get("sub") else "") for p in fig["participants"]]
        out += ["", "## Messages (in order)", ""]
        step = 0
        for m in fig["messages"]:
            if m[0] in ("alt", "else", "note"):
                out.append("- *%s %s*" % (m[0], m[1]))
            elif m[0] != "end":
                step += 1
                out.append("%d. %s -> %s: %s" % (step, _label(by_id, m[0]), _label(by_id, m[1]), m[2]))
        return "\n".join(out) + "\n"
    nodes = fig.get("nodes", [])
    by_id = {n["id"]: n for n in nodes}
    groups = {g["id"]: g for g in fig.get("groups", [])}
    if groups:
        out += ["## Groups", ""]
        for g in groups.values():
            parent = " (inside `%s`)" % g["parent"] if g.get("parent") else ""
            out.append("- `%s`: %s%s" % (g["id"], g.get("label", g["id"]), parent))
        out.append("")
    out += ["## Elements", "", "| Id | Title | Detail | Kind | Group | Source |", "|---|---|---|---|---|---|"]
    for n in nodes:
        sub = (n.get("sub") or "").replace("\n", "; ").replace("|", "/")
        src = n.get("source") or ""
        src = ", ".join("`%s`" % s for s in ([src] if isinstance(src, str) and src else src))
        out.append("| `%s` | %s | %s | %s | %s | %s |" % (n["id"], n["title"], sub, n.get("kind", ""), n.get("group", ""), src))
    out += ["", "## Relations", ""]
    for e in fig.get("edges", []):
        kind = e.get("kind")
        out.append("- %s -> %s%s%s" % (_label(by_id, e["from"]), _label(by_id, e["to"]),
                                       ": " + e["label"] if e.get("label") else "",
                                       " [%s]" % kind if kind and kind != "call" else ""))
    return "\n".join(out) + "\n"
