# AGENTS.md

Guidance for AI coding agents working in this repository.

## What this repo is

An **Agent Skill** that teaches coding assistants how to implement Auth0
authentication that follows Auth0's documented SDK usage and passes this
repo's behavioral evals. It ships as a single Claude Code / Cursor / Copilot
plugin (`auth0`) containing **one** consolidated skill at
`plugins/auth0/skills/auth0/`: a `SKILL.md` that points to Auth0 docs and each SDK's own
guidance, plus a few on-demand reference files. The
deliverable is the skill itself.

## Repository layout

```
plugins/auth0/skills/auth0/
├── SKILL.md            # Required: pointers, gates, checks, gotchas (only file allowed in skill root)
├── references/         # Docs and SDK lookup, ACUL, audit, CLI, and fallback copies
├── scripts/            # Optional: executable helpers
└── assets/             # Optional: static resources (templates, data)

evals/                  # Repo-root eval harness (NOT inside the skill dir):
├── activation/         #   activation evals — does the SKILL.md `description` fire on the
│                       #   right prompts and stay quiet on the wrong ones? The only layer
│                       #   that tests frontmatter; run it after any description edit.
└── behavioral/         #   behavioral evals — run-evals.mjs drives a live agent via the
                        #   claude CLI + execa. Kept out of the skill dir on purpose so
                        #   this dev-only harness isn't in per-skill security-scan scope.
```

Key top-level docs:

- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — **authoritative** rules for adding or
  editing Auth0 guidance: what goes in `SKILL.md` and the validation gate. Read this before changing the skill. Frontmatter requirements
  are below.
- [`PLUGIN.md`](./PLUGIN.md) — plugin/marketplace architecture.
- [`README.md`](./README.md) — user-facing install and skill catalog.
- [`docs/architecture.md`](./docs/architecture.md) — why one skill, and how
  it points an agent to the right sources.
- [`docs/openai-plugin.md`](./docs/openai-plugin.md) — OpenAI/Codex plugin
  packaging, pre-submission testing, and public submission.

## Before you change a skill

1. Read [`CONTRIBUTING.md`](./CONTRIBUTING.md). The conventions there are
   enforced and not optional.
2. `SKILL.md` holds only pointers, gates, checks, and gotchas. Feature and SDK
   knowledge belongs in Auth0 docs or the SDK's own repo, not here. See
   CONTRIBUTING.md → "Adding a Capability to the Unified Skill".

## Required SKILL.md frontmatter

These fields are **enforced by the linter** — a skill missing any of them fails
CI:

- `name`, `description`
- `license` (use `Apache-2.0` to match the repository `LICENSE` unless a
  specific package requires otherwise)
- `metadata.author` in `Name <email>` format
- `metadata.openclaw.emoji` and `metadata.openclaw.homepage`

The `requires`, `os`, and `install` fields under `metadata.openclaw` are
[ClawHub](https://clawhub.ai) metadata used when a skill is installed via
`npx clawhub install`. If a skill's workflow invokes `auth0` CLI commands,
declare `requires.bins: [auth0]` (and the matching `install` block) so ClawHub
can prompt the user to install the CLI. The frontmatter of
`plugins/auth0/skills/auth0/SKILL.md` is a working example of all three fields.

## Validating your changes

This repo uses [skillsaw](https://github.com/stbenjam/skillsaw) for validation;
the same check runs in CI (`.github/workflows/skillsaw.yml`) and must pass
before merge. Run it locally first:

```bash
uvx skillsaw --strict
```

Rules live in [`.skillsaw.yaml`](./.skillsaw.yaml) and
[`.skillsaw/rules.py`](./.skillsaw/rules.py).

## Conventions for agents

- When you add a skill, also document it in the plugin `README.md`
  (`plugins/auth0/README.md`); the linter enforces this.
- Keep documentation single-sourced. `CONTRIBUTING.md` is the source of truth
  for contribution rules — link to it instead of restating its details.

## Writing skill descriptions

The `description` field is the only signal an agent uses to decide whether to
load a skill. A poor description means the skill never triggers (or triggers
when it shouldn't). Follow the
[agentskills.io guide](https://agentskills.io/skill-creation/optimizing-descriptions)
and these rules when writing or reviewing a `description`:

**Do:**
- Start with imperative phrasing: `Use when...` or `Use this skill when...`
- Describe **user intent** (what they're trying to achieve), not skill mechanics
- Call out indirect trigger cases: `even if the user doesn't mention "Auth0" explicitly`
- Cover the full scope — framework name, SDK, and related concepts
- Stay under **1024 characters** (hard limit enforced by the spec)

**Don't:**
- Open with `This skill...` or `Handles...` or a noun phrase
- List keywords or comma-separated trigger words (`Triggers on: login, token, JWT`)
- Use `Also handles:` patterns
- Write a description that only triggers when the user names the skill directly

**Before/after example:**

```yaml
# Bad — describes mechanics, passive phrasing, keyword dump
description: >
  Auth0 Express.js integration. Handles login, logout, token validation.
  Triggers on: express, node, jwt, auth0-express.

# Good — user intent, imperative, scope hints
description: >
  Use when adding Auth0 authentication to an Express.js app — login/logout
  flows, session management, and protecting API routes with JWT validation.
  Use even if the user says "add auth to my Node API" without mentioning Auth0.
```

When in doubt, ask: *"Would an agent reading only this description know exactly
when to reach for this skill — and when not to?"*

**Don't answer that from intuition — measure it.** After editing a
`description`, run the activation evals, which score the old and new wording
over the same matrix of prompts and report exactly which cases regressed:

```bash
cd evals/activation && npm install
node run-activation-evals.mjs              # compares git:HEAD against your working tree
node run-activation-evals.mjs --real --only <flagged-ids>   # confirm on the real activation path
```

This is the only eval layer that reads frontmatter — `evals/behavioral/`
stays green no matter how badly a description is
broken. See [`evals/activation/README.md`](./evals/activation/README.md), and add
cases there when you add a trigger the matrix doesn't cover.
