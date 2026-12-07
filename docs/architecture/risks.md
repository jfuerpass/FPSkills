# Risks and debt

Last verified: 2026-12-07. Details and severities: [review](../reviews/2026-12-07-architecture-review.md).

| Id | Risk | Impact | Next step |
|---|---|---|---|
| R1 | ~~Repo has no commit and no remote~~ mitigated: pushed to GitHub (2026-12-07) | loss of work if the remote account is lost | keep the remote; consider a second backup |
| R2 | A junction dangles after a skill is deleted or the repo is moved | skill silently missing | `link-skills` script, fitness check (design note §6) |
| R3 | Overlapping installed skills compete in triggering | wrong skill chosen | measure, then retire or differentiate |
| R4 | No validation of skills | broken skill unnoticed | `validate-skills` script |
| R5 | Web fonts need internet | figures fall back to system fonts offline | documented fallback |
