# FPSkills — design note

> Date: 2026-12-07 · Produced with `architecture-design` · Status: draft for review by Hannes

## 1. Context

A personal, **global** collection of agent skills (Copilot CLI) that is reused across all repositories. First content: five architecture skills. Users: Hannes and the agents he runs. The repository is the product; there is no running service.

**Constraints (verified):** a skill is a folder with `SKILL.md` (frontmatter `name`, `description`) plus optional `scripts/`, `references/`, `assets/`; Copilot CLI loads skills from `~/.copilot/skills`; Windows host; Python + Pillow + Chrome/Edge for the diagram skill.

## 2. Quality scenarios

| # | Attribute | Scenario | Measure | Status |
|---|---|---|---|---|
| S1 | Discoverability | A user asks "review this architecture" → the agent selects `architecture-review` (not a similar installed skill) | selected in ≥ 9 of 10 phrasing variants | **unmeasured** |
| S2 | Modifiability | An edit to a skill becomes effective in the next Copilot session without a copy step | 0 manual steps | **not met** (junctions created 2026-12-07; "met" once verified in a new session) |
| S3 | Context economy | Loading one skill costs little context; detail is loaded only when needed | `SKILL.md` ≤ ~100 lines / ~6 KB, details in `references/` | met (69–94 lines, 4.3–6.2 KB) |
| S4 | Reproducibility | Figures rebuild with one command | `python skills/architecture-diagrams/scripts/diagram_spec.py docs/architecture/figures/figures.json` | met (ran 2026-12-07) |
| S5 | Portability | Skills contain no organisation- or project-specific rules | grep for org/project names finds nothing in `skills/` | to be verified by a check |
| S6 | Integrity | A broken skill (bad frontmatter, dead link) is detected before use | automated validation in CI/pre-commit | **not met** (no validation exists) |

## 3. Hard decisions (costly to reverse)

| Decision | Options | Chosen | ADR |
|---|---|---|---|
| Source of truth and distribution | copy per machine · directory junction to the repo · plugin/submodule install | junction (proposed) | 0001 |
| Granularity and structure | one big architecture skill · one skill per concern with `references/` | per concern, progressive disclosure | 0002 |
| Scope of content | organisation-specific guidelines · technology- and organisation-agnostic | agnostic; organisation rules stay in each target repo's AGENTS.md | 0003 |

## 4. Structure

See [context](../architecture/context.md) and [components](../architecture/components.md). Five skills; `design`, `review`, `docs` are "think and judge", `adr` and `diagrams` are "capture and show".

## 5. Risks and experiments

| Risk | Experiment |
|---|---|
| Trigger overlap with installed skills picks the wrong one (S1) | run 10 phrasings per skill, record the selected skill; adjust descriptions |
| Skills are untested on a code-heavy target repo | apply `architecture-review` to a real repo (e.g. `_ragPoc`) and compare findings with reality |
| Broken skill goes unnoticed (S6) | write the validation script (see fitness functions) |

## 6. Fitness functions (proposed)

1. `validate-skills` script: every `skills/*/SKILL.md` has frontmatter with `name` equal to the folder name and a `description` ≤ 600 chars; every relative link and referenced file exists; no forbidden organisation terms (S5).
2. `LinkType` check that `~/.copilot/skills/<name>` is a junction to this repo (S2).
3. Figure build runs without error (S4).

## 7. Open questions

- Remote (GitHub/Azure DevOps) and visibility of the repository?
- Retire the overlapping installed skills (`create-architectural-decision-record`) once the new ones are proven?
