import subprocess
from pathlib import Path

from ai_tools.common import git


def test_repo_root_in_initialized_repo(tmp_path: Path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    root = git.repo_root(tmp_path)
    assert root is not None
    assert root.resolve() == tmp_path.resolve()


def test_repo_root_none_when_git_missing(tmp_path: Path, monkeypatch):
    def boom(*args, **kwargs):
        raise FileNotFoundError("git not found")

    monkeypatch.setattr(subprocess, "run", boom)
    assert git.repo_root(tmp_path) is None
