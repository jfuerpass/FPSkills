---
name: architecture-diagrams
description: Create clean, consistent architecture diagrams as PNG for Markdown docs from a small declarative spec (JSON/YAML) with automatic layout. Supports C4 context, container, component and deployment views, plus sequence diagrams, in three themes (light, dark, print). Use when asked for architecture graphics, context or container diagrams, component overviews, or to replace hand-drawn or Mermaid figures in docs/architecture of any repo. Complements mermaid-diagrams (Mermaid for quick inline sketches, this skill for polished, committed figures).
---

# Architecture diagrams

Write a spec, run one command, get cropped PNGs. No coordinates: the layout is derived from the edges.

```
python <skill>/scripts/diagram_spec.py docs/architecture/figures/figures.json [--theme slate|midnight|paper] [--lang en]
```

Requirements: Python 3.10+, Pillow, Chrome or Edge (override with `DIAGRAM_BROWSER`). Web fonts need internet; offline falls back to system fonts. YAML specs additionally need PyYAML; JSON needs nothing. The browser call has a 90 s timeout per figure (`DIAGRAM_TIMEOUT` to change); on timeout the browser and its child processes are killed and an error is raised instead of hanging. Tests: `python scripts/test_examples.py`, `test_render.py`, `test_check_figures.py` (run from `scripts/`).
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
7. **Keep the figure in sync** (below) every time the architecture changes.

## Keeping figures in sync and readable by agents

The spec (`*.json`) is the single source of truth; PNG, `.drawio` and the text twin are generated outputs. Never edit outputs by hand.

- **Text twin:** run with `--describe` to also write `<n>-<id>.md` per figure (groups, elements table, relations as text, plus a `spec-hash`). Agents and screen readers cannot read a PNG, so link or embed the twin (or reference it from the page) and give every image meaningful alt text.
- **Sync check:** `python scripts/check_figures.py <spec>` fails (exit 1) when a PNG, `.drawio` or twin is missing or when the spec changed after the last render (hash mismatch). Run it before every commit and in CI; the fix is to regenerate.
- **Change = figure change:** an architecture change (new/removed component, dependency, interface, data store, deployment target, pipeline stage, decision) is not done until the affected spec entries, regenerated outputs, the Markdown that embeds them and the ADR index agree. Find affected figures by searching the specs for the changed ids/names.
- **Analyse the source first, every time.** Before changing a spec (new figure or update), read the code/config/pipelines that the change touches and diff them against the spec: which nodes/edges are added, removed, renamed or re-wired? Never edit a spec from memory or from the old picture.
- **Source anchors:** give nodes (and groups) a `"source"` (path, glob or list, relative to the repo root; optional `"root"` in the spec) pointing at the code/config that proves them, e.g. `"source": ["backend-d/app", "docker-compose.yml"]`. `check_figures.py` fails when an anchor no longer exists (renamed or deleted code), and the text twin lists the anchors. Nodes that exist only as concepts or external systems need no anchor; planned items get none and are marked `unverified`.
- **Facts only:** a figure shows what is verified in code/config/ADRs; mark planned items dashed/`unverified` and name the ADR in the caption.
- Put the update trigger into the repo's `AGENTS.md`/`CONTRIBUTING` (template in `architecture-docs` → "Update triggers").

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
| node `kind` (column layout) | `core` (the system), `external` (default), `internal`, `unverified` (dashed), `event`, `accent`, `db`, `person` |
| node optional | `sub` (second line), `mono` (code-like names), `group`, `column` (pin 0-based column), `props` (key/value shape data, used by the draw.io export, see `architecture-drawio`) |
| edge `kind` | `call` (default), `weak` (dotted: unverified/weak), `event` (blue dashed) |
| edge optional | `label`, `both` (arrows at both ends) |
| group `kind` | `system` (accent), `boundary` (solid), `zone` (dotted) |
| figure optional | `subtitle` (default derives from `level`), `alt` (default derives from edges), `theme`, `columns` (empty string = no header) |

Sequence: `"type": "sequence"`, `participants` (`id`, `title`, `sub`, `kind`), `messages` as `["from", "to", "text", "call|weak|event"]`, plus `["alt", "cond"]`, `["else", "cond"]`, `["end"]`, `["note", "text"]`. A complete example is in `examples/shop.json`.

## Grid layout: flows, landscapes, nested containers

For top-down flows, application landscapes and figures where you decide the placement, set `"layout": "grid"` on the figure. You give cells instead of pixels; groups fit around their members; edges are routed automatically around boxes (ports spread per side, labels placed on free segments). Examples: `examples/flow-grid.json` (top-down pipeline with topics, cloud and on-premise zones, note, legend) and `examples/landscape-grid.json` (capability containers, nested boundary, component, stamp).

| Field | Meaning |
|---|---|
| figure `grid` | `{"col": 240, "row": 100, "gap": 40}` cell size in px (defaults shown) |
| node placement | `col`, `row` (fractions allowed), optional `colspan`/`rowspan`; or absolute `x`, `y`; optional `w`, `h` (auto from text otherwise) |
| node `kind` (added) | `service` (blue), `topic` (orange ellipse: topic/queue), `infra` (green), `note` (left-aligned sticky), `stamp` (large outlined text), `label` (plain text, no box); plus all kinds from above |
| node `shape` | `rect`, `pill`, `ellipse`, `cylinder`, `component`, `document`, `parallelogram`, `person` (defaults follow the kind) |
| node overrides | `fill`, `stroke`, `text` (hex colours), `opacity` (0-1), `dashed`; use sparingly, prefer kinds |
| group `kind` (added) | `container` (header bar; `tone`: `ink`/`ok`/`accent`/`service`/`topic`/`event`), `cloud` (dashed, label top right), `onprem` (dashed grey) |
| group nesting | `"parent": "<group id>"`; geometry optional (`col`, `row`, `colspan`, `rowspan`) for empty groups |
| edge | `from`/`to` may be node **or group** ids; `from_side`/`to_side` (`l r t b`), `label` (`\n` for lines), `kind`, `both`, `arrow: "none"`, `color`, `dash` (`solid`/`dashed`/`dotted`) |
| `legend` | omit for automatic; `"none"`; or `{"col": 3, "row": 4, "items": [{"kind": "topic", "label": "Topic"}, {"edge": "weak", "label": "Cache"}]}` (list instead of dict puts it at the bottom) |

Rules: run with `--strict` to fail (exit ≠ 0) on layout warnings; colours must be `#hex`, `rgb()` or a name; groups must not form parent cycles. Leave about one empty cell between nodes that have edges between them (routes need a free lane); keep boxes of one group together and do not let groups overlap (the engine prints warnings for overlapping nodes/groups); use real labels on edges only where they carry information (protocol, trigger). Wide canvases are rendered at their natural width so text stays readable. Keep this generic: the kinds describe roles (service, topic, infra, external), not any company-specific product palette; map organisation specifics through `fill`/`stroke` overrides or the theme variables in `assets/diagram.css`.

## Layout model (column layout, default)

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
