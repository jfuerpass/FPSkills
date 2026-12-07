# Contributing

Thank you for helping to improve FPSkills.

## Issues

Describe what you asked your agent, which skill it used, what you expected and what happened. For diagram problems, attach a small spec that reproduces them. Remove confidential names and details first: issues are public.

## Pull requests

1. Open an issue first for larger changes or new skills.
2. Keep skills technology- and organisation-agnostic ([ADR-0003](docs/adr/0003-skills-are-technology-and-organisation-agnostic.md)).
3. One skill per concern. Keep `SKILL.md` short and move long lists to `references/` ([ADR-0002](docs/adr/0002-one-skill-per-concern-with-progressive-disclosure.md)).
4. The folder name equals the `name` in the frontmatter. The `description` says what the skill does and when to use it.
5. For script changes, add a test and run:

```bash
pip install pillow
python -m unittest discover tests
```
