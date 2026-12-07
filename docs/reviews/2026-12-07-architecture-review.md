# Architecture review — FPSkills

- Date: 2026-12-07 · Scope: whole repository · Skill: `architecture-review`
- Evidence: file listing, size/frontmatter measurements, grep for organisation terms and paths, repository status. Nothing was executed against target repos; trigger precision was not measured.
- This is a point-in-time snapshot; the status column notes what was resolved since.

## Verdict
Content structure is sound and portable. At review time the operational foundations were missing (version control, linking, validation). Skill validation is still open.

## Findings

| Id | Severity | Finding | Evidence | Recommendation |
|---|---|---|---|---|
| F1 (resolved) | High | No commit, no remote: all work existed only on one disk | repository status at review time | Committed and published |
| F2 | Medium | Other installed skills may overlap in topic with these; routing unmeasured | skill descriptions | Trigger test with ~10 phrasings; then differentiate the descriptions |
| F3 (resolved) | Medium | An installed copy of a skill was not linked; two versions could drift | design note S2; ADR-0001 | Link the skills; `link-skills` script still open |
| F4 | Medium | No automated validation of skills (frontmatter, links, size, forbidden terms) | no validation script or CI | Add `validate-skills` script as fitness function |
| F5 (resolved) | Low | `example_build.py` imports from the hardcoded installed path | `example_build.py:9` | Import relative to the script |
| F6 | Low | Diagram CSS uses web fonts; offline rendering falls back | observed during build, requires internet | Document the fallback or bundle fonts |
| F7 (resolved) | Low | IDE and cache folders were not ignored consistently | repository status | Added to `.gitignore` |
| F8 | Info | Skills carry no org-specific rules | grep: no matches | Keep (ADR-0003) |

## Strengths
- Each skill is within the context budget (≤ 94 lines, ≤ 6.2 KB).
- Clear separation of concerns; the figures are reproducible from one script.
- Decisions and quality scenarios are recorded and traceable.

## Not reviewed
Content quality of the skills as judged by use on real target repositories; trigger precision.
