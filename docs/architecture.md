# Architecture: the unified `auth0` skill

## Why one skill
- A skill's `description` is always in the agent's context. ~45 skills meant ~45
  competing descriptions and ambiguous activation. One skill = one description.
- `SKILL.md` holds only pointers, gates, checks, and gotchas. Feature and SDK
  knowledge lives in Auth0 docs and each SDK's own repo (`AGENTS.md`,
  `skills/`, `docs/`), so it stays current with the SDK version and isn't
  copied here.

## Structure
`plugins/auth0/skills/auth0/`
- `SKILL.md` — the whole flow.
- `references/tooling-auth0-docs/` — how to search and read the Auth0 docs,
  used every time the agent needs them.
- `references/tooling-sdk-docs/` — how to read the installed SDK's own
  guidance, from the package or the repo at the release tag.
- `references/` — otherwise the docs with no Auth0 docs page yet (ACUL, tenant
  audit, CLI), and older bundled copies of SDK and feature guidance that the
  agent falls back to when the docs and SDK sources give nothing.
- `assets/` — templates (e.g. ACUL screen templates).
- `scripts/validate-skill.sh` — local gate: description length and the
  `SKILL.md` line limit.

## Flow
1. **Plan** — read the project, work out the goal, print the plan.
2. **Find the SDK** — the installed Auth0 SDK, or the framework's quickstart in
   the Auth0 docs when none is installed. Unclear web app vs API, or a request
   that disagrees with the project, means ask.
3. **Read the sources** — the SDK's `AGENTS.md` and skills first (they match its
   version), then its README, examples, and migration guide at the release tag,
   then the Auth0 docs, searched and read through the docs reference.
4. **Change the tenant** — show the command, get an explicit yes, re-fetch.
5. **Write code** — a few gotchas, each citing where an agent got it wrong.
6. **Verify** and 7. **Report**.

To add or extend a capability, see
[CONTRIBUTING.md](../CONTRIBUTING.md#adding-a-capability-to-the-unified-skill).
