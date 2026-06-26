from ai_tools.common.markdown import (
    FileEntry,
    language_for,
    render_document,
    render_tree,
)


def test_language_for_known_and_unknown():
    assert language_for("a/b.py") == "python"
    assert language_for("Dockerfile") == "dockerfile"
    assert language_for(".gitignore") == ""
    assert language_for("data.unknownext") == ""


def test_render_tree_structure():
    tree = render_tree(["a/b.py", "a/c.py", "d.py"])
    assert "a" in tree
    assert "b.py" in tree
    assert "d.py" in tree
    assert "├──" in tree or "└──" in tree


def test_render_document_includes_sections():
    entries = [
        FileEntry("a.py", "print('hi')\n"),
        FileEntry("img.png", None, note="binary file, 10 bytes"),
    ]
    doc = render_document("proj", entries)
    assert doc.startswith("# proj")
    assert "## Tree" in doc
    assert "## a.py" in doc
    assert "```python" in doc
    assert "## img.png" in doc
    assert "binary file, 10 bytes" in doc


def test_render_document_no_tree():
    doc = render_document("proj", [FileEntry("a.py", "x=1\n")], include_tree=False)
    assert "## Tree" not in doc


def test_fence_escapes_backticks_in_content():
    entries = [FileEntry("readme.md", "see ```code``` block\n")]
    doc = render_document("proj", entries)
    assert "````" in doc  # fence longer than the embedded triple backticks
