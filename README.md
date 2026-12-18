<div align="center">
  <img src="assets/notehelm-avatar.svg" width="112" height="112" alt="NoteHelm">
  <h1>NoteHelm</h1>
  <p>A small CLI for keeping a local Obsidian + Git vault clean, checked, and ready to use as a second brain.</p>
  <p>
    <img src="https://img.shields.io/badge/status-in%20progress-d97706?style=flat-square" alt="Status: In Progress">
    <a href="https://github.com/archsys-solvers/notehelm/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/archsys-solvers/notehelm/ci.yml?branch=main&style=flat-square&label=ci&logo=githubactions&logoColor=white" alt="CI"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-1e56c5?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
    <a href="#requirements"><img src="https://img.shields.io/badge/dependencies-0-0f917b?style=flat-square" alt="Dependencies: 0"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0f172a?style=flat-square" alt="License: MIT"></a>
  </p>
  <p>
    <a href="#use-it-from-your-ai-agent-mcp"><img src="https://img.shields.io/badge/MCP-stdio%20server-0f917b?style=flat-square&logo=modelcontextprotocol&logoColor=white" alt="MCP server"></a>
    <a href="#use-it-from-your-ai-agent-mcp"><img src="https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Gemini-0f172a?style=flat-square" alt="Works with Claude Code, Codex, Cursor, Gemini"></a>
    <a href="#requirements"><img src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-1e56c5?style=flat-square" alt="macOS, Linux, Windows"></a>
    <!-- swap these two for live npm/pypi version badges once the packages are published -->
    <a href="npm/"><img src="https://img.shields.io/badge/npm-coming%20soon-64748b?style=flat-square&logo=npm&logoColor=white" alt="npm: coming soon"></a>
    <a href="#install"><img src="https://img.shields.io/badge/pypi-coming%20soon-64748b?style=flat-square&logo=pypi&logoColor=white" alt="PyPI: coming soon"></a>
  </p>
  <p>
    <a href="#commands">Commands</a> ·
    <a href="#install">Install</a> ·
    <a href="#examples">Examples</a> ·
    <a href="#use-it-from-your-ai-agent-mcp">MCP</a> ·
    <a href="#vault-layout">Vault layout</a> ·
    <a href="#requirements">Requirements</a>
  </p>
</div>

---

Your notes stay plain Markdown in Git on your own machine. No database, no background service, and no third-party Python dependencies. Built to work cleanly with Claude Code, Codex, Cursor, Antigravity, and Gemini CLI.

## Commands

- **`notehelm status`**  
  One-screen dashboard: vault health, git sync, inbox count, agent files, and progress bars for every project.
- **`notehelm init [path]`**  
  Set up a vault with folders, templates, `.gitignore`, and agent files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`).
- **`notehelm capture "text"`**  
  Save a quick note in `00 Inbox` with date and source, without overwriting existing files.
- **`notehelm search "query"`**  
  Search titles and text, printing file paths and line numbers.
- **`notehelm context "project"`**  
  Bundle a project page and its linked notes into one brief for a new chat.
- **`notehelm doctor`**  
  Catch broken links, leaked keys, missing `.gitignore` rules, and non-private GitHub remotes.
- **`notehelm progress`**  
  Read checklists in `10 Projects/` and update the summary in `Start Here.md`.
- **`notehelm backup [paths...]`**  
  Run `doctor`, preview `git status` and diff, commit and push only approved files, and verify local and remote commits match.
- **`notehelm agents sync`**  
  Keep `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and `.cursor/rules/second-brain.mdc` synced without overwriting custom edits unless `--force` is passed.
- **`notehelm skill install`**  
  Install a machine-local `second-brain` skill into `~/.agents`, `~/.claude`, and `~/.codex` without putting local paths into Git.
- **`notehelm mcp`**  
  Run a local MCP server so Claude Code, Codex, Cursor, Gemini CLI, Antigravity, and VS Code can search and read your vault with its rules built in.

## Install

Install locally with `uv` (recommended on macOS and Linux):

```bash
git clone https://github.com/archsys-solvers/notehelm.git
cd notehelm
uv tool install -e .
```

<details>
<summary>Other install options (venv or run from source)</summary>

Inside a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
```

Or run straight from source without installing:

```bash
PYTHONPATH=src python3 -m notehelm --help
```

</details>

## Examples

```bash
# See everything at a glance
notehelm --vault ~/SecondBrain status

# Create a new vault
notehelm init ~/SecondBrain --project "GPU Cluster Lab"

# Save a quick note in 00 Inbox
notehelm capture "Check MTU 9000 on VLAN 60" --source "Lab notes"

# Check links, secrets, and .gitignore rules
notehelm --vault ~/SecondBrain doctor

# Show progress across all projects in 10 Projects/
notehelm --vault ~/SecondBrain progress

# Print a project brief with its linked decisions
notehelm --vault ~/SecondBrain context "GPU Cluster Lab"

# Preview status, diff, and checks before backing up
notehelm --vault ~/SecondBrain backup

# Commit and push approved files (never force-pushes)
notehelm --vault ~/SecondBrain backup --commit --push -m "update notes" "10 Projects/GPU Cluster Lab.md"

# Sync vault agent files (AGENTS.md, CLAUDE.md, GEMINI.md, Cursor rules)
notehelm --vault ~/SecondBrain agents sync --check

# Install machine-local second-brain skill across ~/.agents, ~/.claude, ~/.codex
notehelm --vault ~/SecondBrain skill install --dry-run
```

## Use it from your AI agent (MCP)

`notehelm mcp` is a small local [MCP](https://modelcontextprotocol.io) server. It runs on stdio, needs no extra packages, and never opens a network port.

Print the setup for your agent and paste it where it says:

```bash
notehelm --vault ~/SecondBrain mcp --print-config claude       # also: codex, cursor, gemini, antigravity, vscode, all
notehelm --vault ~/SecondBrain mcp --print-config codex --read-only
```

What your agent can do:

- **Read:** `vault_status`, `search_vault`, `get_project_context`, `list_projects`, `find_decision`, `read_note`, `check_vault_health`, `preview_backup`
- **Write:** `capture_inbox` (new notes only, refuses anything that looks like a secret) and `update_progress` (preview first, writes only with `apply=true`)

Built-in safety:

- Your vault's `AGENTS.md` is sent to the agent as its instructions when it connects.
- Answers come with `path:line` citations and source dates.
- `Access-local.md`, `.env`, keys, and hidden folders are never shared.
- No commits, pushes, moves, or deletes over MCP. Backups stay in your hands with `notehelm backup`.
- `--read-only` hides both write tools.

## Vault layout

`notehelm init` creates a small folder layout that stays easy to browse in Obsidian:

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

Existing files are never overwritten if you run `init` again.

## Requirements

- Python 3.10 or newer (standard library only)
- Works on macOS, Linux, and Windows (`x86_64`, `arm64`, `riscv64`)
- Includes a thin Node launcher in `npm/` for `npx` packaging

Run tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
