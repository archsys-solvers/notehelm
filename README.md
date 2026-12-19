<div align="center">
  <p align="center">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/logo-banner-dark.png">
      <source media="(prefers-color-scheme: light)" srcset="assets/logo-banner.png">
      <img src="assets/logo-banner.png" width="480" height="140" alt="NoteHelm: Local Obsidian + Git vault for any AI agent">
    </picture>
  </p>
  <p>A small CLI for keeping a local Obsidian + Git vault clean, checked, and ready to use as a second brain.</p>
  <p>
    <img src="https://img.shields.io/badge/status-in%20progress-d97706?style=flat-square" alt="Status: In Progress">
    <a href="https://github.com/archsys-solvers/notehelm/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/archsys-solvers/notehelm/ci.yml?branch=main&style=flat-square&label=ci&logo=githubactions&logoColor=white" alt="CI"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-1e56c5?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
    <a href="#requirements"><img src="https://img.shields.io/badge/dependencies-0-0f917b?style=flat-square" alt="Dependencies: 0"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0f172a?style=flat-square" alt="License: MIT"></a>
  </p>
  <p>
    <a href="#mcp"><img src="https://img.shields.io/badge/MCP-stdio%20server-0f917b?style=flat-square&logo=modelcontextprotocol&logoColor=white" alt="MCP server"></a>
    <a href="#requirements"><img src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-1e56c5?style=flat-square" alt="macOS, Linux, Windows"></a>
    <!-- swap these two for live npm/pypi version badges once the packages are published -->
    <a href="npm/"><img src="https://img.shields.io/badge/npm-coming%20soon-64748b?style=flat-square&logo=npm&logoColor=white" alt="npm: coming soon"></a>
    <a href="#install"><img src="https://img.shields.io/badge/pypi-coming%20soon-64748b?style=flat-square&logo=pypi&logoColor=white" alt="PyPI: coming soon"></a>
  </p>
  <p>
    <a href="#install">Install</a> ·
    <a href="#quick-start">Quick start</a> ·
    <a href="#mcp">MCP</a> ·
    <a href="#vault-layout">Vault layout</a> ·
    <a href="#requirements">Requirements</a>
  </p>
</div>

<p align="center">
  <img src="assets/notehelm-hero.svg" alt="NoteHelm overview: local Markdown vault connected to Obsidian, CLI safe backup, and local MCP server">
</p>

Your notes stay plain Markdown in Git on your own machine. No database, no background service, and zero third-party Python dependencies.

## Install

```bash
git clone https://github.com/archsys-solvers/notehelm.git
cd notehelm
uv tool install -e .
```

<details>
<summary>Other install options (venv or run from source)</summary>

```bash
# Python virtual environment
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .

# Run from source without installing
PYTHONPATH=src python3 -m notehelm --help
```

</details>

## Quick start

```bash
notehelm init ~/SecondBrain --project "GPU Cluster Lab"          # create a vault
notehelm --vault ~/SecondBrain status                            # health, git sync, and progress
notehelm --vault ~/SecondBrain capture "Check MTU 9000" --source "Lab"
notehelm --vault ~/SecondBrain context "GPU Cluster Lab"         # project brief for a new chat
notehelm --vault ~/SecondBrain backup                            # preview status, diff, and checks
notehelm --vault ~/SecondBrain backup --commit --push -m "update notes" "10 Projects/GPU Cluster Lab.md"
notehelm --vault ~/SecondBrain serve --open                      # open local web dashboard (read-only)
notehelm serve --demo --export _site                             # export static HTML demo
```

<p align="center">
  <img src="assets/notehelm-cli.png" alt="NoteHelm CLI help and live status dashboard">
</p>

## MCP

`notehelm mcp` runs a local stdio [MCP](https://modelcontextprotocol.io) server with your vault's `AGENTS.md` rules built in. Print the setup for your agent and paste it where it says:

```bash
notehelm --vault ~/SecondBrain mcp --print-config claude         # also: codex, cursor, gemini, antigravity, vscode, all
notehelm --vault ~/SecondBrain mcp --print-config codex --read-only
```

- **Read:** `vault_status`, `search_vault`, `get_project_context`, `list_projects`, `find_decision`, `read_note`, `check_vault_health`, `preview_backup`
- **Write:** `capture_inbox` (new notes only, refuses secrets) and `update_progress` (preview first, writes only with `apply=true`)
- **Safety:** cites `path:line` and source dates, hides `Access-local.md` and hidden folders, never commits or deletes over MCP, and `--read-only` disables writes.

## Vault layout

<details>
<summary>Show folder structure created by <code>notehelm init</code> (existing files are never overwritten)</summary>

```text
SecondBrain/
├── Start Here.md          # home page and project progress table
├── Organisation.md        # what goes where
├── AGENTS.md              # shared rules for coding agents
├── CLAUDE.md              # Claude Code entry point
├── GEMINI.md              # Gemini / Antigravity entry point
├── Access-local.md        # machine-local path (ignored by Git)
├── 00 Inbox/              # quick captures
├── 10 Projects/           # one hub per active project
├── 20 Learning/           # course and study notes
├── 30 Decisions/          # recorded choices with dates and reasons
├── 40 Runbooks/           # fixes and commands you repeat
├── 50 Sources/            # saved excerpts with origin and date
├── 90 Archive/            # finished work
└── Templates/             # project, decision, and source templates
```

</details>

## Requirements

Python 3.10+ (standard library only), macOS / Linux / Windows (`x86_64`, `arm64`, `riscv64`), plus a thin Node launcher in `npm/`.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
