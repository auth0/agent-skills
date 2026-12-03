# Contributing

We appreciate feedback and contribution to this repo! Before you get started, please see [Auth0's general contribution guidelines](https://github.com/auth0/open-source-template/blob/master/GENERAL-CONTRIBUTING.md).

## How to Contribute

### Add or edit Auth0 guidance

This repository ships one consolidated `auth0` skill. **Do not add a separate
skill directory** under `plugins/auth0/skills/`. Add a row to
`plugins/auth0/skills/auth0/SKILL.md` instead.
See [Architecture](./docs/architecture.md) for the model.

The detailed, authoritative requirements are in [Adding a Capability to the
Unified Skill](#adding-a-capability-to-the-unified-skill) below. Contributors
working without Claude Code should follow that section directly.

### Editing the unified skill

1. Fork the repository and make your change in `plugins/auth0/skills/auth0/`.
2. Follow the rules below: pointers, gates, checks, and gotchas only.
3. Ensure examples are correct and test them where practical.
4. Update `plugins/auth0/README.md` when the change adds visible coverage.
5. Run the validation commands before opening a pull request.

### Code style

- Use TypeScript for examples where applicable.
- Include comments that clarify non-obvious logic.
- Follow Auth0 coding conventions.
- Test code examples before submitting.

## Adding a Capability to the Unified Skill

All Auth0 guidance ships in the single `auth0` skill
(`plugins/auth0/skills/auth0/`). See [docs/architecture.md](./docs/architecture.md)
for why.

`SKILL.md` holds only pointers, gates, checks, and gotchas. Feature and SDK
knowledge belongs in Auth0 docs or the SDK's own repo (`AGENTS.md`, `skills/`,
`docs/`), not here.

- **New SDK or feature:** nothing to add here. The agent finds it in the Auth0
  docs through `references/tooling-auth0-docs/index.md`, so publish the
  quickstart or feature page there.
- **New gotcha:** add it to Step 5 and cite where an agent got it wrong (an eval
  case, a review, or a PR).

### Validate
```bash
uvx skillsaw --strict
bash plugins/auth0/skills/auth0/scripts/validate-skill.sh
```

## Local Development

### Validating Skills

This repository uses [skillsaw](https://github.com/stbenjam/skillsaw) to enforce frontmatter and structure conventions. The same check runs in CI (`.github/workflows/skillsaw.yml`) and **must pass before a PR can merge**, so run it locally first:

```bash
# Validate the whole repository in strict mode (matches CI)
uvx skillsaw --strict
```

Rules are configured in [`.skillsaw.yaml`](./.skillsaw.yaml), with repository-specific custom rules in [`.skillsaw/rules.py`](./.skillsaw/rules.py).

### Testing with AI Assistants

Test your skills work correctly with AI assistants:

1. Install the plugin/skill locally:

   ```bash
   # Install entire plugin
   npx skills add ./plugins/auth0

   # Or copy the unified skill to Claude's local skills directory
   mkdir -p ~/.claude/skills
   cp -r ./plugins/auth0/skills/auth0 ~/.claude/skills/
   ```

2. Ask an AI assistant to use the skill
3. Verify the generated code is correct

## Pull Request Process

1. Ensure your changes follow the contribution guidelines
2. Update documentation as needed
3. Add your changes to CHANGELOG.md (if applicable)
4. Request review from maintainers
5. Address any feedback

## Code of Conduct

Please follow [Auth0's Code of Conduct](https://github.com/auth0/open-source-template/blob/master/CODE-OF-CONDUCT.md).

## Questions?

If you have questions about contributing, please [open an issue](https://github.com/auth0/agent-skills/issues/new) with the "question" label.
