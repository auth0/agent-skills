# Auth0 docs

How to read pages on `auth0.com/docs`. The caller says which page to read.

## Read a page

Read a quickstart from its `.mdx` source with the docs tools below: the `.md`
export (`https://auth0.com/docs/quickstart/spa/react.md`) drops code inside some
components, such as the React quickstart's login and logout snippets. For other
pages, add `.md` to the docs URL to read it as Markdown. If that fails, returns
only headings (the libraries page does), or the page is empty, use the docs
tools.

## The docs tools

`query_docs_filesystem_auth0_docs` (argument `command`) runs read-only `cat` and
`grep` over the docs source, which lives under `/docs` as `.mdx`:

```text
cat /docs/libraries.mdx
grep -A14 '"name": "React"' /docs/libraries.mdx
```

A quickstart link such as `/docs/quickstart/backend/fastify` or
`/docs/quickstart/spa/react/interactive` is a page. Drop any `/interactive`,
then `cat` the link with `.mdx` added (`/docs/quickstart/backend/fastify.mdx`).
If that file is missing, try `<link>/index.mdx`; the docs use both layouts.

A tool result is cut at about 30,000 characters and ends with
`... (output truncated)`. Many quickstarts are longer. When you see that line,
read the rest in line ranges, such as `sed -n '1,600p'` then `sed -n '601,1200p'`
on the same file, until a range comes back without it. (`tail -c +N` doesn't
skip ahead.)

If the Auth0 docs MCP server is connected to your agent, call the tools
directly. Otherwise call them over HTTP, with no login:

```bash
curl -s https://auth0.com/docs/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d @- <<'EOF' | sed -e 's/^data: //' -e '/^event:/d'
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"<tool>","arguments":{"<argument>":"<value>"}}}
EOF
```

The result is in `result.content[0].text`. If the docs can't be read at all,
say so in your report and ask the developer. Don't fill gaps from memory.

If you only need to find a page, `auth0 docs search "<query>" --json-compact`
(Auth0 CLI with the `docs` command) lists matching pages and URLs. It returns
snippets, not whole pages, so read the page with the tools above.
