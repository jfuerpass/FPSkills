# FPSkills — architecture

Last verified: 2026-12-07 · Evidence: repository contents, `git remote`, `~/.copilot/skills` listing.

| Page | Content |
|---|---|
| [context.md](context.md) | Purpose, actors, system context (Fig. 1) |
| [components.md](components.md) | The six skills, their relations (Fig. 2) and the diagram pipeline (Fig. 3) |
| [quality.md](quality.md) | Quality scenarios and current status |
| [risks.md](risks.md) | Risks and debt |
| [../adr/README.md](../adr/README.md) | Decisions (ADR-0001 to 0005) |
| [../design/2026-12-07-fpskills-design-note.md](../design/2026-12-07-fpskills-design-note.md) | Design note |
| [../reviews/2026-12-07-architecture-review.md](../reviews/2026-12-07-architecture-review.md) | Review |

Figures are rebuilt with:

```
python skills/architecture-diagrams/scripts/diagram_spec.py docs/architecture/figures/figures.json
python skills/architecture-drawio/scripts/diagram_drawio.py docs/architecture/figures/figures.json
```

The first command writes the PNGs, the second the editable `.drawio` files next to them.
