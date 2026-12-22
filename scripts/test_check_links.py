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


def test_fenced_blocks_are_skipped_and_anchors_follow_github_slugs(tmp_path):
    md = tmp_path / "a.md"
    md.write_text("# Title\n```\n# not a heading\nhttps://x.dev/a\n```\n## Step 1: Do `it`\n## Step 1: Do `it`\n")
    assert [n for n, _ in c.prose(md)] == [1, 6, 7]
    assert c.anchors(md) == {"title", "step-1-do-it", "step-1-do-it-1"}


def test_fence_closes_only_on_a_matching_fence(tmp_path):
    md = tmp_path / "a.md"
    md.write_text("````\n```\n[x](gone.md)\n```\n````\n[y](here.md)\n")
    assert [n for n, _ in c.prose(md)] == [6]


def test_slugs_ignore_emphasis_and_never_collide(tmp_path):
    md = tmp_path / "a.md"
    md.write_text("## _Setup_\n# A\n# A-1\n# A\n## snake_case [link](u)\n")
    assert c.anchors(md) == {"setup", "a", "a-1", "a-2", "snake_case-link"}


def test_relative_destinations_without_extension_are_found():
    assert c.REL.findall("[a](missing) [b](dir/x.md#hello%20world) [c](</scripts/x.py>)") == ["missing", "dir/x.md#hello%20world", "/scripts/x.py"]
    assert c.REL.findall('[t](guide.md "Title")') == ["guide.md"]


def test_links_outside_the_repo_and_in_double_backticks(tmp_path, monkeypatch, capsys):
    (tmp_path / "plugins" / "auth0").mkdir(parents=True)
    (tmp_path / "plugins" / "auth0" / "a.md").write_text("   ## Top\n``[x](gone.md)`` [y](#top) [z](../../../../etc/hosts)\n")
    monkeypatch.setattr(c, "ROOT", tmp_path / "plugins" / "auth0")
    assert c.main() == 1
    assert capsys.readouterr().out.splitlines()[1:] == ["error: plugins/auth0/a.md:2: missing file ../../../../etc/hosts"]


def test_query_string_on_a_relative_link_is_not_part_of_the_path(tmp_path, monkeypatch):
    (tmp_path / "plugins" / "auth0").mkdir(parents=True)
    (tmp_path / "plugins" / "auth0" / "a.md").write_text("[g](b.md?plain=1#top)\n")
    (tmp_path / "plugins" / "auth0" / "b.md").write_text("# Top\n")
    monkeypatch.setattr(c, "ROOT", tmp_path / "plugins" / "auth0")
    assert c.main() == 0


def test_encoded_question_mark_is_part_of_the_filename(tmp_path, monkeypatch):
    (tmp_path / "plugins" / "auth0").mkdir(parents=True)
    (tmp_path / "plugins" / "auth0" / "a.md").write_text("[g](guide%3Fv.md)\n")
    (tmp_path / "plugins" / "auth0" / "guide?v.md").write_text("# G\n")
    monkeypatch.setattr(c, "ROOT", tmp_path / "plugins" / "auth0")
    assert c.main() == 0
