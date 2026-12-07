---
name: architecture-diagrams
description: Create clean, consistent architecture diagrams as PNG for Markdown docs from a small declarative spec (JSON/YAML) with automatic layout. Supports C4 context, container, component and deployment views, plus sequence diagrams, in three themes (light, dark, print). Use when asked for architecture graphics, context or container diagrams, component overviews, or to replace hand-drawn or Mermaid figures in docs/architecture of any repo. Complements mermaid-diagrams (Mermaid for quick inline sketches, this skill for polished, committed figures).
---

# Architecture diagrams

Write a spec, run one command, get cropped PNGs. No coordinates: the layout is derived from the edges.

```
python <skill>/scripts/diagram_spec.py docs/architecture/figures/figures.json [--theme slate|midnight|paper] [--lang en]
```

Requirements: Python 3, Pillow, Chrome or Edge (override with `DIAGRAM_BROWSER`). Web fonts need internet; offline falls back to system fonts. YAML specs additionally need PyYAML; JSON needs nothing.
Output: `<out>/<n>-<id>.png` next to the spec (`"out"` in the spec is relative to it).

## Workflow

1. **Collect facts first** (see table below). Draw only what is verified; mark everything else `unverified`.
2. **Choose the C4 level**, one idea per figure:
   | `level` | Shows | Typical nodes |
   |---|---|---|
   | `context` | the system among people and other systems | person, core, external |
   | `container` | deployable/runnable parts and data stores | internal, db, event |
   | `component` | parts inside one container | internal, core |
   | `deployment` | where containers run | group per environment/zone |
   For flows over time use `"type": "sequence"`.
3. **Write the spec** next to the docs (e.g. `docs/architecture/figures/figures.json`), commit spec and PNGs.
4. **Render, then look at every PNG** with the view tool. Fix the spec (not coordinates), re-render.
5. **Link** the PNGs from the architecture pages; state the dashed-means-unverified rule in the caption.
6. Add a one-line "Regenerate" command to the README of the figures.

## Spec format

```json
{
  "out": ".", "theme": "slate",
  "figures": [{
    "id": "context", "level": "context", "title": "System context", "caption": "One sentence of insight.",
    "columns": ["People", "System", "Counterparts"],
    "groups": [{"id": "sys", "label": "Orders platform", "kind": "system"}],
    "nodes": [
      {"id": "cust", "title": "Customer", "sub": "browser", "kind": "person"},
      {"id": "api", "title": "Orders API", "sub": "REST", "kind": "core", "group": "sys"},
      {"id": "db", "title": "Orders DB", "kind": "db"}
    ],
    "edges": [
      {"from": "cust", "to": "api", "label": "orders"},
      {"from": "api", "to": "db", "label": "SQL", "both": true}
    ]
  }]
}
```

| Field | Values |
|---|---|
| node `kind` | `core` (the system), `external` (default), `internal`, `unverified` (dashed), `event`, `accent`, `db`, `person` |
| node optional | `sub` (second line), `mono` (code-like names), `group`, `column` (pin 0-based column), `props` (key/value shape data, used by the draw.io export, see `architecture-drawio`) |
| edge `kind` | `call` (default), `weak` (dotted: unverified/weak), `event` (blue dashed) |
| edge optional | `label`, `both` (arrows at both ends) |
| group `kind` | `system` (accent), `boundary` (solid), `zone` (dotted) |
| figure optional | `subtitle` (default derives from `level`), `alt` (default derives from edges), `theme`, `columns` (empty string = no header) |

Sequence: `"type": "sequence"`, `participants` (`id`, `title`, `sub`, `kind`), `messages` as `["from", "to", "text", "call|weak|event"]`, plus `["alt", "cond"]`, `["else", "cond"]`, `["end"]`, `["note", "text"]`. A complete example is in `examples/shop.json`.

## Layout model (what the engine does, what you control)

- Columns come from edge direction (left to right); sources are pulled next to their consumers. Pin with `column` only when needed.
- **A group is one column** and nodes inside it are stacked. Nodes of a group are ordered producers-first; neighbours connected by an edge get a short vertical arrow.
- Edges are orthogonal, routed only through the gutters between columns (never across boxes); edges skipping columns run through a channel above the figure.
- Model against clutter: keep the flow one-directional. An edge against the flow direction (e.g. consumer inside a group fed from a later column) is drawn but crowds the gutter; re-model by moving the node into its own column or splitting the figure.
- Aim for at most ~12 nodes and ~14 edges per figure; split by C4 level or by concern otherwise. Titles short, details in `sub`.

## Visual language

| Element | Meaning |
|---|---|
| dark filled box | the system under description |
| white box | external system; person is rounded |
| grey box | internal part |
| dashed box | unverified or planned |
| blue box / blue dashed edge | events, messaging |
| solid edge | call; dotted: weak or unverified; double arrow: bidirectional |

A legend for the used kinds is added automatically. Themes: `slate` (light, default), `midnight` (dark), `paper` (greyscale for print).

## Deriving facts from code

Do this in step 1; every box and edge must trace to evidence. Keep a short fact list (element · evidence path) before writing the spec. Look for the concept, whatever the technology:

| Figure | Evidence |
|---|---|
| Containers / components | build manifests and project references, package/module boundaries, folder structure, architecture tests |
| Interfaces | route/endpoint definitions, API descriptions (OpenAPI, protobuf, WSDL), generated clients |
| Callers and dependencies | client configuration and base URLs, gateway/ingress routes, service discovery, import graphs |
| Data | schema/migration files, ORM mappings, data-model docs |
| Deployment | CI/CD pipelines, IaC (Terraform, Bicep, Helm, compose), environment configs |
| Events | producers/consumers, topic/queue names in configuration, event catalogues |
| Decisions | ADR index; reference the ADR number in the caption |

Use code search and read the files. If evidence is missing, use `unverified` and say so in the caption. A figure whose evidence changed is stale: re-check before regenerating.

## Low-level API (rarely needed)

`scripts/diagram_svg.py` provides `Svg` (`box`, `db`, `zone`, `edge`, `line`, `text`) and the templates `arch()`, `process()`, `seq()`; `scripts/diagram_render.py` provides `render_png(svg, path, number, title, subtitle, caption, lang, theme)`. Use it for flow diagrams (`process()`) or special layouts the spec cannot express; hand-placed coordinates are then your responsibility.
