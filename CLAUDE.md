# CLAUDE.md — AI Assistant Guide for MakeAnythingEasy

## Repository Overview

This is the **GitHub profile README repository** for the [@MakeAnythingEasy](https://github.com/MakeAnythingEasy) GitHub account.

GitHub treats a repository named `<username>/<username>` as special: its `README.md` is automatically displayed on the owner's public GitHub profile page. This repository serves that purpose and contains no application source code, build system, or tests.

**Repository focus areas:** AI, Automation, and LLM (Large Language Models)

---

## Repository Structure

```
MakeAnythingEasy/
├── README.md      # GitHub profile README (displayed on the public profile page)
└── CLAUDE.md      # This file — guidance for AI assistants
```

There are no source directories, build configs, test suites, or CI/CD pipelines. All meaningful content lives in `README.md`.

---

## Development Workflow

### Branching Convention

- **Main branch:** `main` (remote default)
- **AI/Claude feature branches:** `claude/<description>-<session-id>` (e.g. `claude/add-claude-documentation-4w2go`)
- All Claude-driven changes must be developed on a `claude/...` branch and pushed via `git push -u origin <branch-name>`.

### Making Changes

Since this is a profile README repository, "development" means editing Markdown content:

1. Edit `README.md` to update profile information, add sections, or improve formatting.
2. Commit with a clear message describing what changed and why.
3. Push to the designated `claude/...` branch.
4. Open a pull request targeting `main` if a human review step is needed.

### Commit Message Style

- Use imperative present tense: `Add`, `Update`, `Fix`, `Remove`
- Keep the subject line under 72 characters
- Examples:
  - `Update README with current project interests`
  - `Add links to featured repositories in profile`
  - `Fix broken contact information`

---

## Key Conventions

### Markdown Style (README.md)

- Use GitHub-Flavored Markdown (GFM).
- Emoji are acceptable and common in profile READMEs (e.g. `👋`, `🌱`).
- Keep lines readable; avoid excessively long lines.
- HTML comments (`<!-- ... -->`) are used for notes that should not appear in the rendered output — preserve them.

### Content Guidelines

- The profile README is public-facing. Keep content professional and welcoming.
- Focus on: interests, current learning goals, collaboration interests, and contact info.
- Avoid including personal/private information.

---

## Git Operations

| Task | Command |
|------|---------|
| Push to feature branch | `git push -u origin claude/<branch-name>` |
| Fetch latest from remote | `git fetch origin main` |
| Check status | `git status` |

> **Note:** Pushes to branches not prefixed with `claude/` may be rejected. Always confirm the target branch before pushing.

---

## No Build / Test / Lint Steps

This repository has **no**:
- Package manager (`npm`, `pip`, `cargo`, etc.)
- Build system or compilation step
- Automated test suite
- Linter or formatter configuration
- CI/CD pipeline

There is nothing to install or run. Changes are validated visually by previewing the rendered Markdown on GitHub.

---

## Quick Reference

| Item | Value |
|------|-------|
| Repo type | GitHub profile README |
| Primary file | `README.md` |
| Language | Markdown |
| Default branch | `main` |
| Claude branch prefix | `claude/` |
| Tests | None |
| Build | None |
