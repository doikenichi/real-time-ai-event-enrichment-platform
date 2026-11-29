"""Regression check for the Day 001 dashboard setup entry point."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_setup_runs_from_outside_a_workspace_that_git_rejects(tmp_path: Path) -> None:
    workspace = tmp_path / "mounted workspace"
    challenge = Path("challenges/day-001")
    shutil.copytree(ROOT / challenge, workspace / challenge)

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text(
        "#!/bin/sh\necho 'fatal: detected dubious ownership' >&2\nexit 128\n"
    )
    git.chmod(0o755)
    pnpm = bin_dir / "pnpm"
    pnpm.write_text(
        '#!/bin/sh\nif [ "$1" = create ]; then mkdir -p web/dashboard; fi\n'
    )
    pnpm.chmod(0o755)

    result = subprocess.run(
        ["bash", str(workspace / challenge / "setup-b.sh")],
        cwd=tmp_path,
        env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert (workspace / "pnpm-workspace.yaml").is_file()
    assert (workspace / "web/dashboard/__tests__/service-status.test.tsx").is_file()
