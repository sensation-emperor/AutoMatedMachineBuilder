# Changelog — `AutoMatedMachineBuilder`

> Keep a Changelog format. Dates are commit dates. "Unreleased" = this documentation restoration; earlier sections reflect the actual commit history (PR-based development, heavy in 2026-09).

## [Unreleased] — Documentation restoration + verification (2026-12)

### Added
- Full **22-file documentation system** (README corrected, plan, roadmap, 11 specs, security/privacy/terms, research-log, glossary, decisions, commits, play-listing, changelog).
- **Verification records:** CI run data (flaky main, failing Dependabot npm runs), dual-backend port conflict (`app.py` and `src/api_server.py` both `0.0.0.0:5000`), committed `__pycache__` inventory, UI `package.json` author (`qwen.ai[bot]`).

### Changed
- **README** — preserved the (accurate) architecture/capabilities; added the corrected quickstart (pick ONE backend), verified-gaps table, docs index, and license note. Core claims (skills list, endpoints, dual-LLM support) survived verification; the *install/run experience* claims needed correction (no requirements.txt; port conflict).

### Notes
- No source code modified — documentation only.
- CI: added 2026-12-18 (`301c306`); runs on `main` mixed green/red; last 5 Dependabot npm runs red (evidence in [spec-ci.md](spec-ci.md)).

---

## [2026-12-18] — Release grooming (#9)

### Changed
- `docs: upgrade README.md for portfolio showcase (#9)` — showcase README.
- Added: `CONTRIBUTING.md`, `SECURITY.md`, issue template (`bug_report.yml`), `dependabot.yml`, CI workflow (`ci.yml`).

## [2026-09-10] — Skills system expansion (#4–#8)

### Added
- **PR #8/what's new** — "Add more skills to the framework" + "comprehensive geometry, procedural, assembly, optimization and validation skills" (`e2458cb`, `34b1137`).
- **PR #7** — "Implement comprehensive skill system and enhance API with proper parameter handling" (`5d3dfb8`).
- Earlier: **PR #5** — Electron UI with Ollama/LM Studio integration (`e1d4d89`); **PR #4** — comprehensive skills system (`eae76ac`); **PR #3** — LM Studio/Ollama integration with GUI + agentic workflows (`9cf9594`).

## [2026-09-10] — Initial implementation (#2)

- **PR #2 / `a80430d`** — "Complete implementation of AutoMated Machine Builder with full LLM integration."

## History summary

| Date | Theme |
| --- | --- |
| 2026-09-10 | Initial implementation → skills → agentic workflows → Electron UI (PRs #2–#8) |
| 2026-12-18 | Grooming: README showcase, CI, dependabot, security/contributing docs (PR #9) |
| 2026-12 | *(this)* 22-file documentation system |

Commit-level detail: [commits.md](commits.md). Forward plan: [roadmap.md](roadmap.md).