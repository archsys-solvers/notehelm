# NoteHelm

[![Status: In Progress](https://img.shields.io/badge/status-in%20progress-b45309?style=flat-square)](#progress)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square)](https://www.python.org/)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-2055c5?style=flat-square)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569?style=flat-square)](LICENSE)

A small CLI for keeping a local Obsidian vault clean, checked, and easy to use with coding agents like Claude Code, Codex, Cursor, and Gemini.

Your notes stay plain Markdown in Git on your own machine. No database, no background service, and no third-party Python dependencies.

## What it does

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

## Try it

Install locally with `uv` (recommended on macOS and Linux):

```bash
git clone https://github.com/archsys-solvers/notehelm.git
cd notehelm
uv tool install -e .
```

Or inside a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
```

Or run straight from source without installing:

```bash
PYTHONPATH=src python3 -m notehelm --help
```

Common commands:

```bash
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
```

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

## Progress

NoteHelm is still in progress and built one small piece at a time.

- [x] Core CLI (`init`, `capture`, `search`, `context`, `doctor`, `progress`)
- [x] Safe Git backup (`notehelm backup`)
- [ ] Agent rules and skill sync (`notehelm agents sync`, `notehelm skill install`) *(next)*
- [ ] Local MCP server (`notehelm mcp`)
- [ ] Local web view (`notehelm serve`)
- [ ] PyPI, npm, and Homebrew packages

## License

MIT. See [LICENSE](LICENSE).
