# How to develop on any machine (dev container)

The whole toolchain (Python 3.15 with uv, Node.js 26 LTS with nvm and pnpm, Docker, GitHub CLI, rclone, OpenSpec, Claude Code and Codex) lives in a **dev container** defined in `.devcontainer/`. Each machine needs only three things.

## On each machine, once
1. **git**
2. **Docker**: Docker Desktop (macOS, Windows with WSL 2) or Docker Engine (Linux). Give it at least 4 CPUs and 8 GB of memory.
3. **An editor that opens dev containers.** Pick one:
   - **VS Code** with the *Dev Containers* extension (recommended)
   - a **JetBrains** IDE (built-in dev container support)
   - **DevPod** (open source, client-only, works with any editor over SSH)

## Start working
```bash
git clone https://github.com/doikenichi/real-time-ai-event-enrichment-platform.git
code real-time-ai-event-enrichment-platform   # then: "Reopen in Container"
```
The first build takes a few minutes; later starts take seconds. When it finishes, sign in once per machine:
```bash
gh auth login
claude          # Claude subscription login
codex login     # Sign in with ChatGPT (or: codex login --device-auth)
```
Then set the git identity for the repository (also done on each attach, if it is missing):
```bash
bash .devcontainer/git-identity.sh
```
It writes your name and GitHub noreply address to `.git/config`, which stays with the project folder.

Logins (GitHub, Claude Code, Codex, rclone), uv-managed Python, the uv cache and the pnpm store live in Docker volumes on that machine, so they survive rebuilds.

## Switching machines
Commit and push on one machine, pull on the other. That's all: the container definition is in git, so both machines get the same tools and versions.

**Your `.env`** (git-ignored) is the one thing that doesn't travel. Keep its values in a password manager, and copy them from `.env.example`.

## Your books (private, never in git)
The books in `docs/books/` (`*.pdf`, `*.html`) and the `book-library` skill are git-ignored. `scripts/books-sync` copies them through your own cloud storage with [rclone](https://rclone.org). Keep that folder private and unshared.

**Once per machine**, create an rclone remote named `books`:
```bash
rclone config   # n (new remote) → name: books → pick your storage → follow the browser sign-in
```
**First time, on the machine that has the books:**
```bash
scripts/books-sync push
```
**On any other machine:**
```bash
scripts/books-sync pull
```
A rebuilt container pulls by itself once `books` is configured. Run `push` after adding a book or editing the skill.

- Files are only copied, never deleted, and a newer file at the destination is kept. To remove a book, delete it on each machine and in the cloud folder.
- The files go to `lab-library` on the remote. Set `BOOKS_REMOTE` to use another remote or folder.
- The login is stored in a Docker volume on that machine. Never commit `rclone.conf`.

## No machine at all: GitHub Codespaces
The same `.devcontainer/` opens in a browser through GitHub Codespaces. Personal accounts include 120 core hours and 15 GB of storage a month, which is about 30 hours on the 4-core machine this stack needs. Stop the codespace when you finish, and delete old ones to save storage.

## How it's built
- **Base image:** `mcr.microsoft.com/devcontainers/base:resolute` (Ubuntu 26.04 LTS), plus uv copied from Astral's official image (`.devcontainer/Dockerfile`).
- **Features** (official ones only): Node.js 26 LTS (through nvm) with pnpm, Docker-in-Docker, GitHub CLI.
- **Playwright (ADR-0014):** once `tests/e2e` exists, `post-create.sh` runs `.devcontainer/playwright-browsers.sh`, which installs Chromium and its Linux packages at the Playwright version in the lockfile. The browser is kept in a volume. The container gets 1 GB of shared memory, because Chromium crashes with Docker's 64 MB default. `playwright show-report` opens on the forwarded port 9323.
- **Editor extensions** for both languages: Ruff and mypy for Python; TypeScript 7's native language service (VS Code's built-in TypeScript is still 6.x), Oxc, Vitest and Playwright for TypeScript; Cucumber for Gherkin (go to step definition in `tests/e2e/steps/`); REST Client for exploring APIs from `.http` files. Node.js debugging is built into VS Code.
- **Runtime versions live in the standard pin files,** so every tool agrees on them:
  - `.python-version` → uv inside the container; pyenv or mise if you ever work on a host without the container
  - `.nvmrc` → nvm inside the container; nvm, fnm or mise on a host
  - Why uv instead of pyenv: uv installs prebuilt Python builds in seconds and reads the same `.python-version` file, while pyenv compiles Python from source. Install pyenv only on a host where you won't use the container.
- **Upgrading a runtime** is a one-line PR: change `.nvmrc` (and the node feature version) or `.python-version`, rebuild the container, and let CI prove it.
- **Docker-in-Docker,** not docker-outside-of-docker: Testcontainers, Compose bind mounts and kind clusters behave the same on every host, at the cost of a separate image cache inside the container (kept in a volume).
- **`post-create.sh`:** installs Python from `.python-version` and syncs the workspace's `.venv` against that runtime before setting up the other tools. The editor waits for setup to finish before loading the workspace.
- Versions are pinned. Updating them is a PR, like any other change. See ADR-0011.

## Troubleshooting
| Symptom | Fix |
|---|---|
| Ruff reports `ENOENT` for `.venv/bin/python` in an older container | Run **Dev Containers: Rebuild Container** to add the Python volume and repair the workspace environment |
| Git reports `detected dubious ownership` in the dev container | Rebuild the container to load the startup hook. For the current session, run `bash .devcontainer/trust-workspace.sh` from the checkout root inside the container. |
| `git commit` says `Author identity unknown` | Run `gh auth login`, then `bash .devcontainer/git-identity.sh` |
| Docker commands fail inside the container | Rebuild the container; check Docker Desktop is running with enough memory |
| `codex login` callback doesn't return | Use `codex login --device-auth` |
| Playwright says the browser is missing (`Executable doesn't exist`) | Run `bash .devcontainer/playwright-browsers.sh`; it installs the browser for the Playwright version in the lockfile |
| Chromium crashes in the middle of a test | Rebuild the container so it gets the 1 GB shared memory setting (`runArgs`) |
| Disk filling up | `docker volume ls`, then remove old `dind-*`, cache or store volumes |
