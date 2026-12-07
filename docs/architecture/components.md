# Components

Last verified: 2026-12-07 · Evidence: `skills/*/SKILL.md` (size and frontmatter measured), `scripts/` listing.

## Skills

![Skill map](figures/2-skill-map.png)

| Skill | Responsibility | SKILL.md | Extras |
|---|---|---|---|
| architecture-design | drivers, quality scenarios, options, decision | 69 lines, 6.1 KB | `references/` (quality attributes, trade-offs) |
| architecture-review | evidence-based review with severity-rated findings | 94 lines, 5.0 KB | none |
| architecture-adr | ADR template, lifecycle, audit | 89 lines, 4.2 KB | none |
| architecture-docs | C4 + arc42 structure for `docs/architecture` | 89 lines, 5.0 KB | none |
| architecture-diagrams | declarative spec → auto-layout PNG (C4 levels, sequence), 3 themes | 105 lines, 6.7 KB | `scripts/` (~765 lines Python), `assets/` (CSS), `examples/` |
| architecture-drawio | same spec → editable draw.io with shape data for EA tools | 50 lines, 3.9 KB | `scripts/` (Python); needs sibling `architecture-diagrams` |

Only the two diagram skills contain executable code. PNG needs Python, Pillow and Chrome/Edge (headless); the draw.io export needs only Python.

## Diagram pipeline

![Diagram pipeline](figures/3-diagram-engine.png)

| Part | Location | Responsibility |
|---|---|---|
| Spec loader and validation | `diagram_spec.py` | JSON/YAML in, all spec errors reported at once |
| Layout engine | `diagram_spec.py` (`layout_architecture`) | columns from edge direction, ordering, ports, gutter lanes; returns SVG and a geometry model |
| PNG renderer | `diagram_svg.py`, `diagram_render.py` | SVG primitives, page chrome, headless browser screenshot, theme selection |
| Themes | `assets/diagram.css` | `slate` (light), `midnight` (dark), `paper` (print), shared with the draw.io exporter |
| draw.io exporter | `architecture-drawio/scripts/diagram_drawio.py` | geometry model → mxGraph XML, shape data from `props` |

Decisions: [ADR-0004](../adr/0004-diagrams-from-a-declarative-spec-with-automatic-layout.md), [ADR-0005](../adr/0005-drawio-export-shares-the-diagram-engine.md).

## Constraint when linking

`architecture-drawio` imports the engine from the sibling folder `skills/architecture-diagrams`. Both must sit under the same parent (true for the repository and for junctions of both skills into `~/.copilot/skills`).
