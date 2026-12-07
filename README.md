# FPSkills

Personal collection of global, technology- and organisation-agnostic agent skills for Copilot CLI. Current set: six architecture skills.

![Skill map](docs/architecture/figures/2-skill-map.png)

## Skills

| Skill | Use it to | Details |
|---|---|---|
| `architecture-design` | turn requirements into a justified decision: drivers, quality scenarios, options and trade-offs, fitness functions | `references/` |
| `architecture-review` | review an architecture from evidence in code and config, with severity-rated findings | report template |
| `architecture-adr` | write, index, supersede and audit architecture decision records (MADR-style) | template, lifecycle |
| `architecture-docs` | structure lean, verifiable architecture docs (C4 + arc42 mapping) and keep them in sync with code | page template |
| `architecture-diagrams` | create PNG diagrams from a declarative spec with automatic layout (C4 context, container, component, deployment, sequence; 3 themes) | `scripts/`, `examples/` |
| `architecture-drawio` | export the same spec as editable draw.io files for EA tools such as LeanIX, with shape data (`props`) | `scripts/` |

Typical flow: design → ADR → docs with figures (diagrams, or drawio for tools) → review. Each skill is useful alone.

## Quick start: figures

```powershell
python skills\architecture-diagrams\scripts\diagram_spec.py docs\architecture\figures\figures.json --theme midnight
python skills\architecture-drawio\scripts\diagram_drawio.py docs\architecture\figures\figures.json
```

Spec format and rules: `skills/architecture-diagrams/SKILL.md`; a complete example: `skills/architecture-diagrams/examples/shop.json`.

## Tests

```powershell
python -m unittest discover tests
```

## Layout

```
skills/
└── <skill-name>/
    ├── SKILL.md        # frontmatter (name, description) + instructions
    ├── scripts/        # optional helpers
    ├── references/     # optional detail docs loaded on demand
    ├── assets/         # optional static files
    └── examples/       # optional runnable examples
docs/
├── architecture/       # context, components, quality, risks, figures (PNG + drawio + spec)
├── adr/                # decisions 0001-0005
├── design/             # design note
└── reviews/            # architecture review of this repo
```

## Install

Link each skill into the Copilot skills folder so the repo stays the single source of truth (ADR-0001). `architecture-drawio` needs `architecture-diagrams` next to it, so link both.

```powershell
$repo = "<path-to-clone>\FPSkills\skills"
Get-ChildItem $repo -Directory | ForEach-Object {
  New-Item -ItemType Junction -Path "$HOME\.copilot\skills\$($_.Name)" -Target $_.FullName
}
```

Skills are loaded at session start; restart the session after linking.

## Documentation

Start at [docs/architecture/README.md](docs/architecture/README.md).
