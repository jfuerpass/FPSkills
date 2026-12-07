# FPSkills

**Agent skills that help architects create better architecture documentation.**

Six skills for AI coding agents such as Claude Code and GitHub Copilot CLI. They cover the path from a design question to a decision record, a documented view, a clean diagram and a review. They are technology- and organisation-agnostic.

Developed by Johannes Fuerpass, [Fuerpass Consulting](https://fuerpass-consulting.com).

![Container diagram generated from a JSON spec](docs/images/example-containers.png)

<sub>Generated from [`examples/shop.json`](skills/architecture-diagrams/examples/shop.json). The spec contains no coordinates.</sub>

## Contents

- [Why FPSkills](#why-fpskills)
- [Skills](#skills)
- [Install](#install)
- [Use it](#use-it)
- [Diagrams without an agent](#diagrams-without-an-agent)
- [Repository layout](#repository-layout)
- [Work with Fuerpass Consulting](#work-with-fuerpass-consulting)
- [Contributing](#contributing)
- [Author and license](#author-and-license)

## Why FPSkills

Architecture documentation often goes stale, mixes facts with guesses, or loses the reason behind a decision. The skills instruct your agent to work differently:

- **Evidence first.** Claims and diagram elements trace back to code, configuration or decision records. What is not verified is marked as such.
- **Decisions stay visible.** Options, trade-offs and consequences are recorded as ADRs.
- **Lean and structured.** Views follow C4 and map to arc42. You create only the pages that have content.
- **Diagrams as code.** One small spec renders to PNG for Markdown and to editable draw.io files.

An agent can still be wrong. Review what it writes, as you would a colleague's draft.

## Skills

| Skill | Use it to |
|---|---|
| [`architecture-design`](skills/architecture-design/SKILL.md) | turn requirements into a justified decision: drivers, quality scenarios, options, trade-offs, fitness functions |
| [`architecture-adr`](skills/architecture-adr/SKILL.md) | write, index, supersede and audit architecture decision records (MADR-style) |
| [`architecture-docs`](skills/architecture-docs/SKILL.md) | structure verifiable architecture documentation (C4 + arc42) and keep it in sync with code |
| [`architecture-diagrams`](skills/architecture-diagrams/SKILL.md) | create C4 context, container, component, deployment and sequence diagrams as PNG, in three themes |
| [`architecture-drawio`](skills/architecture-drawio/SKILL.md) | export the same spec as editable draw.io files, with shape data for enterprise architecture tools |
| [`architecture-review`](skills/architecture-review/SKILL.md) | review an architecture from the evidence, with severity-rated findings |

Each skill is useful on its own. A typical flow:

```
design → adr → docs + diagrams / drawio → review
```

## Install

Clone the repository, then link the skills into your agent's personal skills folder. Linking keeps them up to date with `git pull`.

```bash
git clone https://github.com/jfuerpass/FPSkills.git
cd FPSkills
```

| Agent | Personal skills folder | Project skills folder |
|---|---|---|
| Claude Code | `~/.claude/skills` | `.claude/skills` |
| GitHub Copilot CLI | `~/.copilot/skills` | `.github/skills` |

**Windows (PowerShell)**

```powershell
$target = "$HOME\.claude\skills"      # Copilot CLI: "$HOME\.copilot\skills"
New-Item -ItemType Directory -Force $target | Out-Null
Get-ChildItem .\skills -Directory | ForEach-Object {
  New-Item -ItemType Junction -Path "$target\$($_.Name)" -Target $_.FullName
}
```

**macOS / Linux**

```bash
target=~/.claude/skills               # Copilot CLI: ~/.copilot/skills
mkdir -p "$target"
for s in "$PWD"/skills/*/; do ln -s "${s%/}" "$target/$(basename "$s")"; done
```

Then start a new agent session. If you copy instead of link, keep `architecture-diagrams` and `architecture-drawio` side by side: the draw.io export uses the diagram engine.

## Use it

Ask your agent in plain language, in the repository you want to work on:

- "How should we structure the new order processing? Compare the options."
- "Write an ADR for our choice of asynchronous messaging."
- "Create architecture documentation for this repository."
- "Draw a C4 container diagram from the code and mark what you could not verify."
- "Export that diagram to draw.io."
- "Review this architecture and rate the findings."

## Diagrams without an agent

The diagram scripts also work on their own.

**Requirements**

| Output | Needs |
|---|---|
| PNG | Python 3.8+, [Pillow](https://pypi.org/project/pillow/), Chrome or Edge. Web fonts need internet access, otherwise system fonts are used. |
| draw.io | Python 3.8+ only |

PNG rendering is developed on Windows. On other systems, set `DIAGRAM_BROWSER` to your browser executable if it is not found.

```bash
pip install pillow
python skills/architecture-diagrams/scripts/diagram_spec.py skills/architecture-diagrams/examples/shop.json
python skills/architecture-drawio/scripts/diagram_drawio.py skills/architecture-diagrams/examples/shop.json
```

The results are written to `skills/architecture-diagrams/examples/out/`. Add `--theme slate|midnight|paper` to change the look.

A minimal spec:

```json
{
  "figures": [{
    "id": "context", "level": "context", "title": "System context",
    "nodes": [
      {"id": "customer", "title": "Customer", "kind": "person"},
      {"id": "api", "title": "Orders API", "kind": "core"},
      {"id": "db", "title": "Orders DB", "kind": "db"}
    ],
    "edges": [
      {"from": "customer", "to": "api", "label": "orders"},
      {"from": "api", "to": "db", "label": "SQL", "both": true}
    ]
  }]
}
```

The full format is described in [`architecture-diagrams`](skills/architecture-diagrams/SKILL.md). Sequence diagrams come from the same spec file:

![Sequence diagram of a login](docs/images/example-sequence.png)

Importing draw.io files into enterprise architecture tools differs by tool and version. Try it in a test workspace first.

## Repository layout

```
skills/<name>/SKILL.md   instructions, with optional scripts/, references/, assets/, examples/
tests/                   regression tests for the diagram scripts
docs/                    this repository documented with its own skills
```

[`docs/`](docs/architecture/README.md) is a worked example: [architecture views](docs/architecture/README.md), [decision records](docs/adr/README.md), a [design note](docs/design/2026-12-07-fpskills-design-note.md) and a [review](docs/reviews/2026-12-07-architecture-review.md).

## Work with Fuerpass Consulting

FPSkills comes from my consulting work with enterprise teams. I help organisations document and decide architecture with evidence, introduce AI coding agents with clear rules, and modernise legacy systems step by step.

- Rolling out AI coding agents in a team: [AI coding enablement: governance, rules and TDD](https://fuerpass-consulting.at/en/insights/ai-coding-enablement-governance-tdd/)
- More articles: [Insights](https://fuerpass-consulting.at/en/insights/)
- Get in touch: [fuerpass-consulting.com](https://fuerpass-consulting.com)

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Author and license

**Johannes Fuerpass**, [Fuerpass Consulting](https://fuerpass-consulting.com)

Released under the [MIT License](LICENSE).
