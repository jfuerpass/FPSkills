---
name: architecture-drawio
description: Create editable draw.io (diagrams.net) architecture diagrams in the same design and theme as the architecture-diagrams PNGs, from the same declarative spec with automatic layout. Use for enterprise-architecture tools and landscapes (LeanIX, Ardoq, Bizzdesign, Confluence/draw.io, any tool that imports .drawio), application landscapes, C4 context/container/component/deployment views and sequences that stakeholders must be able to edit afterwards. Carries optional shape data (type, external id) for mapping to fact sheets or catalogue entries.
---

# Architecture diagrams as draw.io

Same spec, same layout engine, same colours as `architecture-diagrams` (sibling skill, required at `../architecture-diagrams`). The output is an editable `.drawio` file: real shapes and connectors, so people can restyle, move and link them in draw.io or an EA tool.

```
python <skill>/scripts/diagram_drawio.py docs/architecture/figures/figures.json [--theme slate|midnight|paper] [--font Helvetica] [--out DIR]
```

Output: `<n>-<id>.drawio` next to the spec. No browser or extra packages needed. Optional visual check with the draw.io desktop CLI: `drawio -x -f png -s 1.5 -b 10 -o out.png file.drawio`.

## When to use which skill

| Need | Skill |
|---|---|
| Polished, committed PNG for Markdown docs | `architecture-diagrams` |
| Editable diagram for an EA tool, workshop, Confluence or further manual refinement | `architecture-drawio` |
| Both from one source | one spec, run both commands |

## Workflow

1. Write or reuse the figure spec (format, kinds, C4 levels, evidence rules: see `architecture-diagrams/SKILL.md`). One spec feeds both outputs; do not fork it.
2. For EA tools add **shape data** per node so shapes can be mapped to catalogue entries:
   ```json
   {"id": "crm", "title": "CRM", "kind": "internal",
    "props": {"type": "Application", "externalId": "APP-1042", "lifecycle": "active", "owner": "Sales IT"}}
   ```
   Keys become draw.io shape data (right click → *Edit Data*). `elementKind` and `specId` are always added. Use your tool's own vocabulary for `type`; do not invent ids, leave `props` out when unknown.
3. Generate, then **open or render the result and look at it** (see CLI check above). Fix the spec, not the file.
4. Import into the target tool (see below). Re-generate from the spec when the architecture changes; manual edits in the `.drawio` are lost on regeneration, so edit the spec or treat the file as a one-way hand-off.

## What is preserved from the PNG design

Same themes (read from `diagram.css`), node kinds, group kinds, edge kinds, legend, column headers, caption and routing (connectors follow the computed gutter lanes with rounded corners, attached to the shapes). Differences: the default font is `Helvetica` for portability (the PNG uses web fonts; pass `--font "IBM Plex Sans"` if installed), and dragging a shape does not re-route the connector's waypoints.

## EA tool hand-off (LeanIX and similar)

- LeanIX diagrams and several other tools are draw.io based and can import `.drawio` files as a plain diagram. Linking shapes to fact sheets/catalogue entries is done inside the tool; `props` carry the keys you need for that mapping (and for scripted import via the tool's API, if you use one).
- Verify the import in a test workspace before relying on it: import behaviour, supported shape styles and linking differ by tool and version, and this skill does not call any tool API.
- Keep the spec as the source of truth in the repo; the tool holds the governed catalogue.

## Grid layout figures

Specs with `"layout": "grid"` (see `architecture-diagrams/SKILL.md`, section *Grid layout*) are exported too: nested containers, cloud/on-premise zones, topics (ellipse), cylinders, components, documents, persons, notes, stamps, custom edge colours and the legend become native draw.io shapes. Connectors reference containers as well as nodes. The export was checked as well-formed XML; open it in draw.io once to confirm the look, as no draw.io renderer is bundled.

## Limits

- Same layout rules as the PNG engine: a group is one column, model the flow left to right, at most ~12 nodes per figure.
- Connectors keep their computed waypoints; after manual layout changes use draw.io's own *Arrange → Waypoints* if you want them re-routed.
- Sequence diagrams are exported with lifelines and frames (`alt`/`else`) but without numbered markers; numbers are part of the message label.
