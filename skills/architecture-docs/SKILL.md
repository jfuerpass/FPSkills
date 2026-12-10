---
name: architecture-docs
description: Structure and write lean, verifiable architecture documentation for any repository — C4 views (context, container, component), runtime/sequence views, data model, deployment, cross-cutting concepts, quality scenarios, risks and a glossary, mapped to arc42 — plus rules for keeping docs in sync with code. Technology-agnostic. Use when creating or restructuring docs/architecture, onboarding documentation, or after architecture changes. Pairs with architecture-adr (decisions), architecture-diagrams (figures) and architecture-design/review (content).
---

# Architecture documentation

Write the **minimum a newcomer needs to understand, change and operate the system**. Verified facts, current, linked to code.

## Principles

1. **Audience first:** newcomer developer, operator/support, reviewer. Each page says who it is for.
2. **Facts with evidence:** every claim traceable to a file, config or ADR. Unknown → "Open point", never a guess.
3. **Views, not volume:** one idea per page/figure; link instead of repeat.
4. **Docs live with the code** and change in the same commit/PR as the change they describe.
5. **Decisions in ADRs, structure in views, rules in AGENTS.md/README.** Do not mix.
6. **Delete or mark stale docs** ("ersetzt durch / superseded by …") instead of leaving them wrong.

## Standard layout (create only pages that have verified content)

```
README.md                    what, why, how to run/test, where to read next
docs/
├── architecture/
│   ├── README.md            table of contents + reading order
│   ├── context.md           C4 L1 — system, users, neighbouring systems
│   ├── container.md         C4 L2 — deployable/runtime units, data stores, protocols
│   ├── components.md        C4 L3 — modules and responsibilities inside a container (per important container)
│   ├── runtime-<flow>.md    sequence of a key flow (one flow per page)
│   ├── data-model.md        entities/schema, ownership, conventions, migration rules
│   ├── deployment.md        environments, hosting, pipelines, config/secrets, rollback
│   ├── concepts.md          cross-cutting: security, error handling, logging/observability, configuration, i18n …
│   ├── quality.md           quality scenarios + how they are verified (fitness functions)
│   ├── risks.md             known risks, tech debt, open points (owner, next step)
│   ├── glossary.md          domain and technical terms
│   ├── interfaces/          one page per consumer or external system (provided/consumed contracts)
│   └── figures/             PNG + spec file (reproducible) (see architecture-diagrams)
└── adr/                     decision records (see architecture-adr)
```

arc42 mapping: 1 goals → README · 2 constraints → concepts/quality · 3 context → context.md · 4 solution strategy → ADRs + design note · 5 building blocks → container/components · 6 runtime → runtime-*.md · 7 deployment → deployment.md · 8 concepts → concepts.md · 9 decisions → adr/ · 10 quality → quality.md · 11 risks → risks.md · 12 glossary → glossary.md.

## Page template

```markdown
# <Title>
> Audience: … · Last verified: YYYY-MM-DD against <commit/tag>

**Purpose** (2 lines)

![alt text](figures/<name>.png)  <!-- every figure has alt text + caption -->

## Facts
| Element | Responsibility | Evidence |
|---|---|---|
| … | … | `path/to/file`, ADR-0007 |

## Notes / constraints

## Open points
- … (owner, next step)
```

## Workflow

1. **Inventory:** what docs exist, which are stale (compare with code).
2. **Gather facts from code/config** (see `architecture-diagrams` → "Deriving facts from code").
3. **Write top-down:** context → container → components → runtime flows → data → deployment → concepts.
4. **Figures:** one per view via `architecture-diagrams`; link from the page.
5. **Cross-link:** pages ↔ ADRs ↔ code paths. Add the table of contents.
6. **Verify:** open every link, check each fact against its evidence, check figures match the text.
7. **Maintain:** add the doc-update triggers to the repo's contributor guide (below).

## Update triggers (put in AGENTS.md / CONTRIBUTING)

| Change | Update |
|---|---|
| new module / boundary / dependency | components.md, container.md, figures |
| new or changed interface/contract | interfaces/, runtime flows |
| schema change | data-model.md (+ ADR if it embodies a decision) |
| pipeline / infra / environment | deployment.md |
| architectural decision | ADR + affected views |
| new cross-cutting rule | concepts.md |
| any row above | the figure spec, then regenerate PNG/.drawio/text twin and run `check_figures.py` (`architecture-diagrams` → "Keeping figures in sync") |

### Snippet for AGENTS.md / CONTRIBUTING

```markdown
## Architecture changes
An architecture change is complete only when, in the same change set:
0. the code/config of the change was read and compared with the figure specs (what is added, removed, renamed?),
1. the affected docs (`docs/architecture/*`) and ADR (+ index) are updated,
2. the figure spec (`<path>/figures.json`) is updated and outputs regenerated
   (`python <skill>/scripts/diagram_spec.py <spec> --strict --describe`, optional drawio export),
3. `python <skill>/scripts/check_figures.py <spec>` reports "figures in sync".
Read architecture from the text pages and the generated `<n>-<id>.md` twins, not from PNGs.
```

### Agent-readable documentation
- Text is primary: every figure has a text twin (generated), every page states facts with evidence and links to ADRs and code paths.
- One stable entry point (`docs/architecture/README.md`) that lists pages, figures (with twin links) and ADR index.
- Stable ids: use the same names for components in text, specs and code; do not rename without updating all three.
- Mark status explicitly (`implemented`, `planned`, `unverified`) so an agent does not treat a target picture as current state.

## Quality checks

- A newcomer can answer in 15 minutes: what does it do, what are its parts, how does it run, where are decisions.
- No page without evidence/last-verified; no broken links; no figure without alt text; no unmarked unverified claim.
- Documentation size is proportional: small repo → README + 3 pages is fine.
