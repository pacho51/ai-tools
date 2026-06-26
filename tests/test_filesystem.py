from pathlib import Path

from ai_tools.common import filesystem
from ai_tools.common.ignore import IgnoreMatcher


def test_relpath_is_posix(tmp_path: Path):
    f = tmp_path / "a" / "b.txt"
    f.parent.mkdir()
    f.write_text("x", encoding="utf-8")
    assert filesystem.relpath(f, tmp_path) == "a/b.txt"


def test_is_binary_detects_null_byte(tmp_path: Path):
    b = tmp_path / "bin"
    b.write_bytes(b"\x00\x01\x02")
    assert filesystem.is_binary(b) is True


def test_is_binary_false_for_text(tmp_path: Path):
    t = tmp_path / "t.txt"
    t.write_text("hello world\n", encoding="utf-8")
    assert filesystem.is_binary(t) is False


def test_read_text_roundtrip(tmp_path: Path):
    t = tmp_path / "t.txt"
    t.write_text("héllo\n", encoding="utf-8")
    assert filesystem.read_text(t) == "héllo\n"


def test_walk_is_sorted_and_prunes(tmp_path: Path):
    (tmp_path / "a.py").write_text("1", encoding="utf-8")
    (tmp_path / "z.py").write_text("1", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.txt").write_text("1", encoding="utf-8")
    ignored = tmp_path / "skip"
    ignored.mkdir()
    (ignored / "secret.txt").write_text("1", encoding="utf-8")

    matcher = IgnoreMatcher(["skip/"])
    rels = sorted(
        filesystem.relpath(p, tmp_path) for p in filesystem.walk(tmp_path, matcher)
    )
    assert rels == ["a.py", "sub/b.txt", "z.py"]
