from pathlib import Path

from ai_tools.common.ignore import DEFAULT_IGNORES, IgnoreMatcher, build_matcher


def test_comments_and_blanks_are_skipped():
    m = IgnoreMatcher(["", "  ", "# a comment", "*.log"])
    assert m.match("debug.log") is True
    assert m.match("notes.txt") is False


def test_basename_pattern_matches_at_any_depth():
    m = IgnoreMatcher(["*.pyc"])
    assert m.match("a/b/c.pyc") is True
    assert m.match("c.py") is False


def test_directory_only_pattern():
    m = IgnoreMatcher(["build/"])
    assert m.match("build", is_dir=True) is True
    assert m.match("build", is_dir=False) is False


def test_anchored_pattern():
    m = IgnoreMatcher(["/foo"])
    assert m.match("foo") is True
    assert m.match("sub/foo") is False


def test_negation_reincludes():
    m = IgnoreMatcher(["*.log", "!keep.log"])
    assert m.match("debug.log") is True
    assert m.match("keep.log") is False


def test_double_star():
    m = IgnoreMatcher(["src/**/*.py"])
    assert m.match("src/a/b/c.py") is True
    assert m.match("src/c.py") is True
    assert m.match("lib/c.py") is False


def test_question_mark():
    m = IgnoreMatcher(["a?.txt"])
    assert m.match("ab.txt") is True
    assert m.match("abc.txt") is False


def test_defaults_present():
    assert "__pycache__/" in DEFAULT_IGNORES
    assert ".git/" in DEFAULT_IGNORES


def test_build_matcher_reads_files(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (tmp_path / ".aiignore").write_text("secret.txt\n", encoding="utf-8")
    m = build_matcher(tmp_path)
    assert m.match("x.log") is True
    assert m.match("secret.txt") is True
    assert m.match("a/__pycache__", is_dir=True) is True  # from defaults
    assert m.match("keep.py") is False
