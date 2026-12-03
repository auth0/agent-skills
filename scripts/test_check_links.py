import check_links as c


def test_placeholders_and_trailing_punctuation_are_dropped():
    text = "see https://auth0.com/docs/mcp, https://example.com/x, https://{domain}/a and https://github.com/auth0/auth0-react."
    assert c.find_urls(text) == ["https://github.com/auth0/auth0-react"]


def test_docs_page_tries_md_then_page():
    assert c.targets("https://auth0.com/docs/quickstart/spa/react") == [
        "https://auth0.com/docs/quickstart/spa/react.md",
        "https://auth0.com/docs/quickstart/spa/react",
    ]
    assert c.targets("https://auth0.com/docs/libraries.md") == ["https://auth0.com/docs/libraries.md"]
    assert c.targets("https://github.com/auth0/auth0-react") == ["https://github.com/auth0/auth0-react"]


def test_relative_link_pattern_ignores_code_that_looks_like_a_link():
    assert c.REL.findall("[a](references/x/index.md#top) and r.Context(ctx) and [b](url)") == [("references/x/index.md", "top")]


def test_fenced_blocks_are_skipped_and_anchors_follow_github_slugs(tmp_path):
    md = tmp_path / "a.md"
    md.write_text("# Title\n```\n# not a heading\nhttps://x.dev/a\n```\n## Step 1: Do `it`\n## Step 1: Do `it`\n")
    assert [n for n, _ in c.prose(md)] == [1, 6, 7]
    assert c.anchors(md) == {"title", "step-1-do-it", "step-1-do-it-1"}
