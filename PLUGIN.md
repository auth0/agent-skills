# Agent Plugin Architecture

This repository provides one canonical Auth0 skill distributed through Claude Code, Cursor, OpenAI/Codex, Antigravity, Gemini CLI, and the portable Agent Plugins package format. The OpenAI package is also usable by ChatGPT desktop through the universal plugin directory.

## Architecture Overview

### Marketplace File

One `marketplace.json` at the root level lists the plugin:

```json
{
  "name": "auth0-agent-skills",
  "plugins": [
    {
      "name": "auth0",
      "source": "plugins/auth0",
      ...
    }
  ]
}
```

### One Plugin, One Skill

**Plugin: auth0** — a single unified `auth0` skill.

The plugin ships exactly one skill, `auth0`, built as a **router + reference
pool**:

- `SKILL.md` is a router. It detects intent → framework → tooling and then
  loads the 2–3 matching reference files. Routing is file-based and
  deterministic (it reads `package.json`, `composer.json`, `go.mod`,
  `*.csproj`, `pubspec.yaml`, etc.), not a model guess.
- `references/` is a pool of on-demand Markdown docs. Every reference is a
  directory `<stem>/` with an `index.md` — either the whole reference
  (index-only) or, once a reference grows large, a hub `index.md` +
  document-section leaves (leaf group):
  - `feature-*/` — a capability spanning frameworks (MFA, Organizations,
    custom domains, ACUL, branding, migration, DPoP).
  - `framework-*/` — one SDK/framework integration (React, Next.js, Vue,
    Nuxt, Angular, Express, Flask, FastAPI, Spring Boot, Go, Swift, Android,
    Flutter, Laravel, PHP, ASP.NET Core, React Native, Expo, Ionic, .NET MAUI,
    WinForms, WPF, and more).
  - `tooling-*/` — CLI / MCP / Terraform.
  - `pattern-*/` — cross-cutting guidance (security, token handling,
    multi-tenant, rate limiting, common errors).

One skill means one `description` competing for activation. Navigation is a
depth-3 tree: an index-only `index.md` or a leaf-group leaf links to nothing, and
the only second hop is a leaf-group's hub `index.md` dispatching to a leaf in its
own directory. See [`docs/architecture.md`](./docs/architecture.md) for the full
rationale, routing flow, and the CI-enforced reachability invariant.

---

## Directory Structure

```
auth0/agent-skills/
├── .agents/
│   └── plugins/
│       └── marketplace.json      # OpenAI/Codex repo marketplace
├── .claude-plugin/
│   └── marketplace.json          # Marketplace metadata
├── .cursor-plugin/
│   └── marketplace.json          # Cursor marketplace metadata
├── plugins/
│   └── auth0/                    # Single unified plugin
│       ├── plugin.json            # Agent Plugins v1 portable manifest
│       ├── .claude-plugin/
│       │   └── plugin.json       # Claude plugin config
│       ├── .cursor-plugin/
│       │   └── plugin.json       # Cursor plugin config
│       ├── .codex-plugin/
│       │   └── plugin.json       # Codex plugin config
│       ├── .antigravity-plugin/
│       │   └── plugin.json       # Antigravity plugin config
│       ├── mcp.json              # Hosted Auth0 MCP Server (Agent Plugins MCP schema; read by Codex)
│       ├── gemini-extension.json # Gemini CLI extension manifest
│       ├── README.md
│       └── skills/
│           └── auth0/                 # The single unified skill
│               ├── SKILL.md           # Router (intent → framework → tooling)
│               ├── references/        # feature-*/, framework-*/, tooling-*/,
│               │                      #   pattern-*/ — every <stem>/ has index.md
│               │                      #   (index-only or hub + leaves)
│               ├── assets/            # Templates (e.g. ACUL screens)
│               └── scripts/           # validate-skill.sh, reachability check
├── docs/
│   ├── architecture.md               # Why one skill + routing details
│   └── openai-plugin.md              # OpenAI/Codex packaging + submission
├── .gitignore
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── PLUGIN.md
└── README.md
```

---

## File Purposes

### .agents/plugins/marketplace.json

**Purpose**: OpenAI/Codex marketplace metadata for this repository.

Use it to install the plugin in ChatGPT desktop or Codex ahead of a public
listing. The entry tracks the published `main` snapshot, so it does not pick up
uncommitted local edits. Public listing requires submission and approval through
the OpenAI plugin submission portal.

### .claude-plugin/marketplace.json

**Purpose**: Master marketplace listing for the plugin

**Location**: `.claude-plugin/marketplace.json`

**Contains**:
- Repository metadata (name, version, author, license)
- Plugin configuration with source path
- Skills are auto-discovered from the `skills/` directory within the plugin

### plugins/auth0/plugin.json

**Purpose**: Portable [Agent Plugins](https://agent-plugins.org/) v1 manifest.

Agent Plugins clients discover `auth0` from `skills/auth0/SKILL.md`. The root
`plugins/auth0/mcp.json` (Agent Plugins MCP schema) declares the hosted Auth0 MCP
Server, `auth0-management`, as a `streamable-http` server at
`https://mcp.auth0.com/mcp/management`. Codex reads it and registers its client
with CIMD automatically. Because it is the portable file, any other Agent Plugins
client that supports it will also pick it up. The hosted server needs a client
that supports CIMD.

Cursor, Antigravity and Gemini CLI don't bundle the server yet, because their CIMD
support is unconfirmed or unavailable. The skill still uses Auth0 MCP tools on
those clients when the user has connected the server themselves, and otherwise
falls back to the Auth0 CLI.

### plugins/auth0/.claude-plugin/plugin.json

**Purpose**: Claude-specific plugin configuration.

**Contains**:
- Plugin name, display name, and version
- Plugin description
- `mcpServers`: the hosted Auth0 MCP Server
  (`https://mcp.auth0.com/mcp/management`, streamable HTTP). Claude Code
  registers it on install. On first use the user runs `/mcp`, selects the
  server, signs in, and picks a tenant; the tools are unavailable until then.
  It is declared inline here, not in a root `.mcp.json`, so other clients that
  auto-discover that file don't pick it up. See the
  [Auth0 MCP Server docs](https://auth0.com/docs/get-started/auth0-mcp-server)
  and the
  [tools reference](https://auth0.com/docs/get-started/auth0-mcp-server/auth0-mcp-tools-reference).
- Skills are auto-discovered from the `skills/` directory

### plugins/auth0/.antigravity-plugin/plugin.json

**Purpose**: Antigravity-specific plugin manifest, carrying the fields
Antigravity's plugin guide requires for a Marketplace listing: `name`,
`description` (120–160 characters), `displayName`, `version`, `author`, `logo`,
and up to three `suggestedPrompts`.

- `logo` points at `assets/antigravity-logo.png`: the official Auth0 shield
  logomark (black, RGB) on a white rounded tile, centred in a transparent
  512×512 canvas with about 10% padding, as the guide requires. The tile keeps
  the black mark legible on dark themes. The existing `assets/logo.png` is
  black on an opaque white square with no padding, which the guide's
  transparent-padding spec doesn't allow.
- `version` must match `plugins/auth0/plugin.json`. Antigravity needs every
  published update to bump it so installed clients detect the change.
- Skills are auto-discovered from `skills/`. All component paths resolve from
  the plugin root (`plugins/auth0/`), not from `.antigravity-plugin/`.

Both this file and the root `plugins/auth0/plugin.json` (the Agent Plugins
manifest) exist. With `agy` 1.0.9, `agy plugin validate` fails with
`missing plugin.json` if the root manifest is absent, and when both exist and
their `name` fields differ, the root manifest's name is the one installed. Keep
the root manifest in place. Do not copy the Antigravity-only fields into it:
the Agent Plugins schema it declares does not allow `displayName`, `logo`, or
`suggestedPrompts`. It has not been confirmed which file the Antigravity app
reads for Marketplace display fields, so check the plugin's detail page after
installing.

`agy plugin validate` and `install` treat the path you give them as the plugin
root, so run them on `plugins/auth0`, not on `.antigravity-plugin/`:

```bash
agy plugin validate plugins/auth0
```

### plugins/auth0/gemini-extension.json

**Purpose**: Gemini CLI extension manifest.

Gemini CLI requires `gemini-extension.json` at the extension root (unhidden,
unlike the other clients' dot-folder manifests), sitting alongside `skills/`.
`gemini extensions install <github-url>` expects the manifest at the target
repository's root, so it cannot install this plugin directly from this repo's
GitHub URL — install from a local clone instead:
`gemini extensions install ./plugins/auth0`.

---

## Installation Methods

### Claude marketplace (Recommended)

1. Open Claude Code
2. Navigate to **Settings > Plugins**
3. Search "Auth0"
4. Install "Auth0 Agent Skills"

### CLI Installation

```bash
# Install the auth0 skill
npx skills add auth0/agent-skills
```

### Manual Installation

```bash
git clone https://github.com/auth0/agent-skills.git
cd agent-skills

# Copy the auth0 skill
mkdir -p ~/.claude/skills
cp -r plugins/auth0/skills/auth0 ~/.claude/skills/
```

### OpenAI / Codex

Add `.agents/plugins/marketplace.json` to the ChatGPT desktop or Codex Plugins
UI to install Auth0 from the published `main` snapshot. Public distribution
requires submission through https://platform.openai.com/plugins and OpenAI
approval. See [`docs/openai-plugin.md`](docs/openai-plugin.md).

### Agent Plugins-compatible clients

Load `plugins/auth0` as a plugin directory using the client's install flow.
Agent Plugins defines the portable package format, not a universal install
command.

### Antigravity

```bash
agy plugin install plugins/auth0
```

### Gemini CLI

```bash
gemini extensions install ./plugins/auth0
```

---

## Use Cases

User installs "Auth0 Agent Skills" from the marketplace -> gets the plugin with
the single `auth0` skill. When the user asks to add or fix authentication, the
router detects their framework and loads the matching reference files — there is
no per-framework skill to pick.

---

## Publishing

### Update Version

Edit the relevant marketplace and plugin manifests. For OpenAI/Codex, update
`.agents/plugins/marketplace.json` and `plugins/auth0/.codex-plugin/plugin.json`.
For Agent Plugins, update `plugins/auth0/plugin.json`. For Antigravity, update
`plugins/auth0/.antigravity-plugin/plugin.json` (`version` must increment on
every published update). For Gemini CLI, update `plugins/auth0/gemini-extension.json`.

### Create Release

```bash
git add .
git commit -m "Release vX.Y.Z"
git tag vX.Y.Z
git push origin main --tags
```

---

## Support

- **GitHub Issues**: https://github.com/auth0/agent-skills/issues
- **Email**: support@auth0.com
- **Documentation**: README.md for usage, PLUGIN.md for architecture
