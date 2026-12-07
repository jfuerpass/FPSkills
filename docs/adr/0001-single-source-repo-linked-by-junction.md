# ADR-0001: Keep skills in one Git repo and link them into `~/.copilot/skills`

- Status: Accepted
- Date: 2026-12-07
- Deciders: Hannes
- Related: ADR-0002, [design note](../design/2026-12-07-fpskills-design-note.md)

## Context and problem
Skills must be reusable in every repository and improve over time. Copilot CLI reads skills from `~/.copilot/skills`. Today `architecture-diagrams` exists there as a plain folder, and a copy now also lives in this repo, so two versions can drift.

## Decision drivers
- S2: an edit is effective without a copy step
- Versioned history and review of skill changes
- Works on Windows without admin rights
- Low maintenance

## Considered options
1. Copy files into `~/.copilot/skills` after each change
2. Directory junction `~/.copilot/skills/<name>` → `FPSkills/skills/<name>`
3. Install as plugin/submodule from a remote

## Decision
Option 2: the repo is the single source of truth; each skill is exposed through a directory junction.

## Consequences
- Good: one version, instant effect, history in Git.
- Bad: junction must be created per skill and per machine; moving the repo breaks links; a skill deleted from the repo leaves a dangling junction.
- Follow-up: provide a small `link-skills` script; replace the plain folder `architecture-diagrams` in `~/.copilot/skills` by a junction.

## Pros and cons of the options
### 1. Copy
- + trivial, no links - drift guaranteed, manual step
### 2. Junction
- + no drift, no admin needed - per-machine setup
### 3. Plugin/submodule
- + distributable to other machines/people - needs a remote and packaging; slower edit loop

## Confirmation
Fitness function: every skill under `~/.copilot/skills` that exists in the repo has `LinkType = Junction` with the repo as target. Revisit when a second machine or person needs the skills (then evaluate option 3).

## Open points
- Remote location of the repo: `github.com/jfuerpass/FPSkills` (resolved 2026-12-07).
