from pathlib import Path

from typer.testing import CliRunner

from ai_tools.repo2md import app

runner = CliRunner()


def _make_repo(tmp_path: Path) -> Path:
    (tmp_path / "a.py").write_text("print('hi')\n", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.txt").write_text("hello\n", encoding="utf-8")
    (tmp_path / "img.bin").write_bytes(b"\x00\x01\x02")
    # Pattern and filename are chosen so neither leaks into the rendered
    # .gitignore section (the pattern "*.secret" never contains "data.secret").
    (tmp_path / ".gitignore").write_text("*.secret\n", encoding="utf-8")
    (tmp_path / "data.secret").write_text("TOPSECRET\n", encoding="utf-8")
    return tmp_path


def test_basic_render(tmp_path: Path):
    repo = _make_repo(tmp_path)
    result = runner.invoke(app, [str(repo)])
    assert result.exit_code == 0
    assert "## a.py" in result.output
    assert "## sub/b.txt" in result.output
    assert "```python" in result.output
    # binary listed but content not dumped
    assert "## img.bin" in result.output
    assert "binary file" in result.output
    # gitignored file excluded entirely (name and content absent)
    assert "data.secret" not in result.output
    assert "TOPSECRET" not in result.output


def test_no_tree(tmp_path: Path):
    repo = _make_repo(tmp_path)
    result = runner.invoke(app, [str(repo), "--no-tree"])
    assert result.exit_code == 0
    assert "## Tree" not in result.output


def test_output_file(tmp_path: Path):
    repo = _make_repo(tmp_path)
    out = tmp_path / "out.md"
    result = runner.invoke(app, [str(repo), "-o", str(out)])
    assert result.exit_code == 0
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# ")
    assert "## a.py" in text


def test_not_a_directory(tmp_path: Path):
    missing = tmp_path / "nope"
    result = runner.invoke(app, [str(missing)])
    assert result.exit_code == 2
    assert "Error" in result.output


def test_max_bytes_skips_large(tmp_path: Path):
    big = tmp_path / "big.py"
    big.write_text("x = 1\n" * 1000, encoding="utf-8")
    result = runner.invoke(app, [str(tmp_path), "--max-bytes", "10"])
    assert result.exit_code == 0
    assert "## big.py" in result.output
    assert "exceeds --max-bytes" in result.output
