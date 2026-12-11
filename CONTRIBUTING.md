# Contributing to ParadeDB Agent Skills

## Updating the skill

Update [SKILL.md](SKILL.md) when changing the skill's guidance. Add or update
prompts in [EXAMPLES.md](EXAMPLES.md) when the change affects how people use
the skill. Check any documentation paths or SQL examples you change against
the [ParadeDB documentation](https://www.paradedb.com/docs/start/introduction).

Before opening a pull request, check that the release archive builds and
contains the expected files:

```bash
python3 scripts/package-skill.py
unzip -t paradedb.zip
```

## Publishing a release

After merging changes, push a version tag such as `v0.1.0`. The release workflow
publishes `paradedb.zip` with the skill, examples, and helper script.

Once the release is available, update the [website's Agent Skills discovery
index](https://github.com/paradedb/website/blob/main/public/.well-known/agent-skills/index.json)
with the new tag and the published archive's SHA-256 digest. The website also
uses that tag to serve the Markdown and companion files at its skill URLs.
