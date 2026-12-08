"""Dev container setup (openspec change persist-devcontainer-python)."""

import os
import re
import subprocess
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".devcontainer" / "git-identity.sh"
HOME = PurePosixPath("/home/vscode")


def run_identity(
    tmp_path: Path, *, logged_in: bool, existing: str | None = None
) -> tuple[str, str]:
    """Run the script in an empty repo with a fake `gh`; return (email, output)."""
    fake = tmp_path / "bin" / "gh"
    fake.parent.mkdir()
    fake.write_text(
        "#!/bin/sh\n"
        + ("" if logged_in else "exit 1\n")
        + 'case "$*" in\n'
        + "  *noreply*) echo '1+octo@users.noreply.github.com' ;;\n"
        + "  *login*) echo 'Octo Cat' ;;\n"
        + "esac\n"
    )
    fake.chmod(0o755)
    env = {
        "PATH": f"{fake.parent}:{os.environ['PATH']}",
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    if existing:
        subprocess.run(
            ["git", "config", "user.email", existing], cwd=repo, env=env, check=True
        )
        subprocess.run(
            ["git", "config", "user.name", "Me"], cwd=repo, env=env, check=True
        )
    out = subprocess.run(
        ["bash", str(SCRIPT)],
        cwd=repo,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    email = subprocess.run(
        ["git", "config", "--local", "user.email"],
        cwd=repo,
        env=env,
        check=False,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return email, out


def test_the_identity_is_set_from_the_github_login(tmp_path: Path) -> None:
    email, _ = run_identity(tmp_path, logged_in=True)
    assert email == "1+octo@users.noreply.github.com"


def test_an_existing_identity_is_kept(tmp_path: Path) -> None:
    email, _ = run_identity(tmp_path, logged_in=True, existing="me@example.com")
    assert email == "me@example.com"


def test_no_github_login_yet(tmp_path: Path) -> None:
    email, out = run_identity(tmp_path, logged_in=False)
    assert email == ""
    assert "gh auth login" in out


def mount_targets() -> list[PurePosixPath]:
    config = (ROOT / ".devcontainer" / "devcontainer.json").read_text()
    return [
        PurePosixPath(t) for t in re.findall(r"target=([^,\"]+),type=volume", config)
    ]


@pytest.mark.parametrize(
    "script",
    [
        *sorted((ROOT / ".devcontainer").glob("*.sh")),
        ROOT / "scripts/lab",
        ROOT / "scripts/books-sync",
    ],
    ids=lambda p: p.name,
)
def test_devcontainer_script_uses_lf_line_endings(script: Path) -> None:
    assert b"\r" not in script.read_bytes()


@pytest.mark.parametrize("target", mount_targets(), ids=str)
def test_mounted_volumes_are_writable_by_the_developer(target: PurePosixPath) -> None:
    script = (ROOT / ".devcontainer" / "post-create.sh").read_text()
    chowned = " ".join(
        line for line in script.splitlines() if line.startswith("sudo chown")
    )
    owned = {HOME / word[2:] for word in chowned.split() if word.startswith("~/")}
    needed = [
        target,
        *(p for p in target.parents if p.is_relative_to(HOME) and p != HOME),
    ]
    assert [p for p in needed if p not in owned] == []


def test_container_starts_with_a_mounted_checkout(tmp_path: Path) -> None:
    workspace = tmp_path / "mounted workspace"
    workspace.mkdir()
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    config = (ROOT / ".devcontainer/devcontainer.json").read_text()
    startup = re.search(r'"postStartCommand": "bash (.+?)"', config)
    assert startup is not None
    trust_script = ROOT / startup[1]
    assert trust_script.name in (ROOT / ".devcontainer/post-create.sh").read_text()

    for _ in range(2):
        subprocess.run(["bash", trust_script], cwd=workspace, env=env, check=True)

    entries = subprocess.check_output(
        ["git", "config", "--global", "--get-all", "safe.directory"],
        env=env,
        text=True,
    )
    assert entries.splitlines() == [str(workspace.resolve())]
