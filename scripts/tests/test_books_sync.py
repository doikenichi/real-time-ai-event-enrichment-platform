"""Private book library sync (openspec change sync-private-book-library).

Real rclone, with a local folder standing in for the cloud remote.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILL = ".agents/skills/book-library/SKILL.md"
BOOK = "docs/books/DDIA/ddia.pdf"

pytestmark = pytest.mark.skipif(shutil.which("rclone") is None, reason="needs rclone")


def write(path: Path, text: str = "x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def checkout(path: Path) -> Path:
    (path / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "books-sync", path / "scripts" / "books-sync")
    return path


def sync(repo: Path, *args: str, remote: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "BOOKS_REMOTE": remote, "RCLONE_CONFIG": os.devnull}
    return subprocess.run(
        ["bash", str(repo / "scripts" / "books-sync"), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def files(folder: Path) -> set[str]:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}


@pytest.fixture
def library(tmp_path: Path) -> Path:
    repo = checkout(tmp_path / "laptop")
    write(repo / BOOK)
    write(repo / "docs/books/DDIA/ddia.html")
    write(repo / "docs/books/README.md")
    write(repo / "docs/books/.venv/lib/report.html")
    write(repo / SKILL)
    write(repo / ".agents/skills/book-library/scripts/__pycache__/books.pyc")
    return repo


def test_push_uploads_only_the_books_and_the_skill(
    library: Path, tmp_path: Path
) -> None:
    cloud = tmp_path / "cloud"
    result = sync(library, "push", remote=str(cloud))
    assert result.returncode == 0, result.stderr
    assert files(cloud) == {
        "books/DDIA/ddia.pdf",
        "books/DDIA/ddia.html",
        "book-library/SKILL.md",
    }


def test_pull_restores_the_library_on_a_new_machine(
    library: Path, tmp_path: Path
) -> None:
    cloud = str(tmp_path / "cloud")
    sync(library, "push", remote=cloud)
    desktop = checkout(tmp_path / "desktop")
    result = sync(desktop, "pull", remote=cloud)
    assert result.returncode == 0, result.stderr
    assert (desktop / BOOK).is_file()
    assert (desktop / ".claude/skills/book-library/SKILL.md").is_file()
    assert (desktop / ".claude/skills/book-library").is_symlink()


def test_sync_never_deletes_files(library: Path, tmp_path: Path) -> None:
    cloud = tmp_path / "cloud"
    write(cloud / "books/Other/other.pdf")
    sync(library, "push", remote=str(cloud))
    assert (cloud / "books/Other/other.pdf").is_file()


def test_pull_keeps_newer_local_work(library: Path, tmp_path: Path) -> None:
    cloud = str(tmp_path / "cloud")
    sync(library, "push", remote=cloud)
    write(library / SKILL, "edited locally")
    later = (library / SKILL).stat().st_mtime + 60
    os.utime(library / SKILL, (later, later))
    result = sync(library, "pull", remote=cloud)
    assert result.returncode == 0, result.stderr
    assert (library / SKILL).read_text() == "edited locally"


def test_setup_continues_when_storage_is_not_configured(tmp_path: Path) -> None:
    repo = checkout(tmp_path / "new")
    result = sync(repo, "pull", "--if-configured", remote="books:lab-library")
    assert result.returncode == 0, result.stderr
    assert "rclone config" in result.stdout
    assert not (repo / "docs").exists()
    assert sync(repo, "pull", remote="books:lab-library").returncode != 0


@pytest.mark.parametrize(
    "path",
    [BOOK, "docs/books/DDIA/ddia.html", SKILL, ".claude/skills/book-library"],
)
def test_synced_files_stay_out_of_git(path: str) -> None:
    result = subprocess.run(
        ["git", "-c", f"safe.directory={ROOT}", "check-ignore", "-q", path],
        cwd=ROOT,
        check=False,
    )
    assert result.returncode == 0
