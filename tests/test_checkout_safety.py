import subprocess

import pytest

from vulnminer.cli import main
from vulnminer.gitdiff import changed_files, verify_checkout


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], stderr=subprocess.PIPE).decode().strip()


def test_diff_requires_clean_matching_checkout(tmp_path):
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    git(tmp_path, "config", "user.name", "Test")
    source = tmp_path / "app.py"
    source.write_text("print('first')\n")
    git(tmp_path, "add", "app.py")
    git(tmp_path, "commit", "-m", "first")
    first = git(tmp_path, "rev-parse", "HEAD")
    source.write_text("print('second')\n")
    git(tmp_path, "commit", "-am", "second")
    second = git(tmp_path, "rev-parse", "HEAD")
    verify_checkout(tmp_path, second)
    with pytest.raises(ValueError, match="checkout"):
        verify_checkout(tmp_path, first)
    source.write_text("print('uncommitted')\n")
    with pytest.raises(ValueError, match="cambios"):
        verify_checkout(tmp_path, second)
    git(tmp_path, "checkout", "--", "app.py")
    (tmp_path / "new.py").write_text("print('untracked')\n")
    with pytest.raises(ValueError, match="seguimiento"):
        verify_checkout(tmp_path, second)


def test_diff_rejects_option_like_references(tmp_path):
    with pytest.raises(ValueError, match="Referencias"):
        changed_files(tmp_path, "--help", "HEAD")


def test_init_invalid_arguments_do_not_write_files(tmp_path):
    assert main(["init", str(tmp_path), "--tool-repository", "owner/repo"]) == 2
    assert not (tmp_path / ".vulnminer.yml").exists()
