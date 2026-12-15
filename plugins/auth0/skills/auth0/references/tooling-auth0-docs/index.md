# Auth0 docs

How to read pages on `auth0.com/docs`. The caller says which page to read.

## Read a page

Add `.md` to a docs URL to read the page as Markdown, e.g.
`https://auth0.com/docs/quickstart/spa/react.md`. If that fails, returns only
headings (the libraries page does), or the page is empty, read its source with
the docs tools below.

## The docs tools

`search_auth0_docs` (argument `query`) finds pages by topic.
`query_docs_filesystem_auth0_docs` (argument `command`) runs read-only `ls`,
`cat`, `grep` and `head` over the docs source, which lives under `/docs` as
`.mdx`:

```text
cat /docs/libraries.mdx
grep -n '"name"' /docs/libraries.mdx
grep -A14 '"name": "React"' /docs/libraries.mdx
ls /docs/quickstart/spa
```

A relative link such as `/docs/quickstart/spa/react/interactive` is the page
`https://auth0.com/docs/quickstart/spa/react.md`: prefix `https://auth0.com`,
drop `/interactive`, add `.md`. The quickstart folders are `spa`, `webapp`,
`backend` and `native`.

If the Auth0 docs MCP server is connected to your agent, call the tools
directly. Otherwise call them over HTTP, with no login:

```bash
curl -s https://auth0.com/docs/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d @- <<'EOF' | sed -n 's/^data: //p'
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"<tool>","arguments":{"<argument>":"<value>"}}}
EOF
```

The result is in `result.content[0].text`. If the docs can't be read at all,
say so in your report and ask the developer. Don't fill gaps from memory.
