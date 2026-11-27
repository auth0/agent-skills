# Auth0 docs

How to find and read pages on `auth0.com/docs`. Use it whenever the task needs
facts from the docs: which SDK fits a framework, a quickstart, a feature's
tenant setup, an error.

## Order for every lookup

1. **The page as Markdown.** Add `.md` to the docs URL, e.g.
   `https://auth0.com/docs/quickstart/spa/react.md`.
2. **The docs API.** The Auth0 docs MCP server (below): read the page source
   with the filesystem tool, or search.
3. **Mintlify site search** (below).
4. **The copy bundled with this skill** (below).

Move to the next step when one returns an error, a 404, or a page without what
you need. Say in your report which step the answer came from if it wasn't the
first.

## Supported SDKs and frameworks

1. Read `https://auth0.com/docs/libraries.md`. When it lists the SDKs, each
   has its GitHub repo, sample app and quickstart. It may have only section
   headings, with no `github.com` links; then go to step 2.
2. Read the same list from the page source with the docs API. This is the
   whole call:

   ```bash
   curl -s https://auth0.com/docs/mcp \
     -H 'content-type: application/json' \
     -H 'accept: application/json, text/event-stream' \
     -d @- <<'EOF' | sed -n 's/^data: //p'
   {"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"query_docs_filesystem_auth0_docs","arguments":{"command":"grep -E '\"(name|subtext|label|url)\"' /docs/libraries.mdx"}}}
   EOF
   ```

   The text in `result.content[0].text` reads:

   ```text
       "name": "React",
       "subtext": "auth0-react",
         "label": "GitHub",
         "url": "https://github.com/auth0/auth0-react"
         "label": "Quickstart",
         "url": "/docs/quickstart/spa/react/interactive"
   ```

   `name` is the framework and `subtext` the SDK repo. Each `label` names the
   `url` under it.

One SDK can appear under several frameworks (React Native and Expo, the .NET
entries), so count repos, not rows, when you say how many SDKs there are.

## A framework's quickstart

1. For a framework you know, read the quickstart directly:
   `https://auth0.com/docs/quickstart/<spa|webapp|backend|native>/<name>.md`
   (e.g. `/docs/quickstart/native/android.md`). Otherwise take the link from
   the SDK list above.
2. If that 404s, list the quickstarts with the filesystem tool and read the
   right one as `.md`:

   ```text
   query_docs_filesystem_auth0_docs: ls /docs/quickstart/native
   → android.mdx  ios-swift.mdx  react-native-expo.mdx  react-native.mdx ...
   ```

   The folders are `spa`, `webapp`, `backend` (APIs) and `native`.

The quickstart names the SDK package to install. When it differs from the SDK
list, the quickstart wins: the list shows `auth0-python` under Python, but the
Flask quickstart (`/docs/quickstart/webapp/python.md`) installs
`auth0-server-python`.

## A feature or an error

1. If you have the page's URL (from a link, the SDK's docs or an earlier
   result), read it as `.md`. A feature's main page can be an overview; follow
   its links to the how-to page for your task (e.g. enabling a factor).
2. Otherwise search with `search_auth0_docs` and read the best result as
   `.md`, not the search snippet.

Search well:

- Use one to three words that name the feature: `dpop`, `custom claims`,
  `token vault`. Longer queries drift to unrelated pages.
- Prefer guides over `/docs/api/` reference pages unless you are calling that
  API.
- Check the top few results, not only the first. For `react quickstart` the
  first hit is an ACUL page and the second is the React quickstart.
- There is no common-errors page yet, so error searches are weak. Search the
  feature the error comes from instead.

## The docs API

The Auth0 docs MCP server at `https://auth0.com/docs/mcp` needs no login:

| Tool | Argument | Use it to |
|---|---|---|
| `search_auth0_docs` | `query` | find pages by topic |
| `query_docs_filesystem_auth0_docs` | `command` | run read-only `ls`, `cat`, `grep`, `head` over the docs source |

If the server is connected to your agent, call the tools directly. Otherwise
call them over HTTP:

```bash
curl -s https://auth0.com/docs/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_auth0_docs","arguments":{"query":"dpop"}}}'
```

For the filesystem tool, set `"name":"query_docs_filesystem_auth0_docs"` and
`"arguments":{"command":"ls /docs/quickstart/native"}`. The response is a
server-sent event; the result is the JSON on the `data:` line. When the command
has quotes, send the body through a quoted heredoc (`-d @- <<'EOF'`) as in
"Supported SDKs and frameworks" above, so the shell leaves it alone.

## Mintlify site search

The search behind the docs search box. It isn't a documented API, so use it
only when the docs API fails:

```bash
curl -s https://leaves.mintlify.com/api/search/auth0 \
  -H 'content-type: application/json' \
  -d '{"query":"dpop","filters":{"language":"en"}}'
```

Each result's `page` is a docs path; read it as `https://auth0.com/<page>.md`.

## The bundled copy

`references/framework-<name>/index.md` for an SDK,
`references/feature-<name>/index.md` for a feature, and
`references/pattern-<name>/index.md` for security, tokens, errors and rate
limits. List `references/` to find the name. These copies can be older than
the docs, so say in your report that you used one.

If none of the steps has it, say what you looked for. Don't fill the gap from
memory.
