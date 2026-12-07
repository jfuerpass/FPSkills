# Architecture review — FPSkills

- Date: 2026-12-07 · Scope: whole repository · Skill: `architecture-review`
- Evidence: file listing, size/frontmatter measurements, grep for org terms and paths, `git status`/`git remote`, `~/.copilot/skills` listing. Nothing was executed against target repos; trigger precision was not measured.

## Verdict
Content structure is sound and portable. Operational foundations are missing: nothing is committed, the repo is not linked to the runtime location, and nothing validates the skills.

## Findings

| Id | Severity | Finding | Evidence | Recommendation |
|---|---|---|---|---|
| F1 (resolved) | High | No commit, no remote: all work exists only as untracked files on one disk | `git status`: "No commits yet on main"; `git remote -v` empty | Committed and pushed to `jfuerpass/FPSkills` on 2026-12-07 |
| F2 | Medium | Installed `create-architectural-decision-record`, `breakdown-epic-arch`, `cloud-design-patterns` and `mermaid-diagrams` overlap in topic with new skills; routing unmeasured | descriptions in `~/.copilot/skills` | Trigger test with ~10 phrasings; then differentiate or retire the old ones |
| F3 (resolved) | Medium | Runtime copy of `architecture-diagrams` is not linked; two versions can drift | design note S2; ADR-0001 | Junctions created 2026-12-07; `link-skills` script still open |
| F4 | Medium | No automated validation (frontmatter, links, size, forbidden terms) | no test/CI files found | Add `validate-skills` script as fitness function |
| F5 (resolved) | Low | `example_build.py` imports from the hardcoded installed path | `example_build.py:9` | Import relative to the script |
| F6 | Low | Diagram CSS uses web fonts; offline rendering falls back | observed during build, requires internet | Document the fallback or bundle fonts |
| F7 | Low | `.vs/` and `__pycache__/` not ignored consistently (`.vs/` shows as untracked) | `git status` | Add `.vs/` to `.gitignore` |
| F8 | Info | Skills carry no org-specific rules | grep: no matches | Keep (ADR-0003) |

## Strengths
- Each skill is within the context budget (≤ 94 lines, ≤ 6.2 KB).
- Clear separation of concerns; the figures are reproducible from one script.
- Decisions and quality scenarios are recorded and traceable.

## Not reviewed
Content quality of the skills as judged by use on real target repositories; trigger precision.
