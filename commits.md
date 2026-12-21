# Commits (`commits.md`)

> History of `AutoMatedMachineBuilder`, grounded in commit data (authors, PRs, themes). Use with [changelog.md](changelog.md) (what changed) and [roadmap.md](roadmap.md) (what's next).

## Headline

Development was **PR-driven and concentrated on 2026-09-10** (PRs #2–#8: full implementation → skills → agentic workflows → Electron UI), followed by **release grooming on 2026-12-18** (PR #9: showcase README + CI + dependabot + security/contributing docs). The repo went from empty to feature-complete in under one active day of PR history — consistent with AI-assisted generation (UI `package.json` author is `qwen.ai[bot]`).

## PR & commit timeline (from the visible history)

| Commit | Date | Theme |
| --- | --- | --- |
| `425d71f` | 2026-09-10 | Merge PR #2 (initial full implementation) |
| `9cf9594` | 2026-09-10 | "Add LM Studio and Ollama integration with GUI and agentic workflows" |
| `1d966b1` | 2026-09-10 | Merge PR #3 |
| `eae76ac` | 2026-09-10 | "Implement comprehensive skills system for LLM-driven machine design" |
| `3379d22` | 2026-09-10 | Merge PR #4 |
| `e1d4d89` | 2026-09-10 | "Initialize Electron-based UI with Ollama/LM Studio Integration" |
| `c3ccea5` | 2026-09-10 | Merge PR #5 |
| `a80430d` | 2026-09-10 | "Complete implementation of AutoMated Machine Builder with full LLM integration" |
| `575bd27` | 2026-09-10 | Merge PR #6 |
| `5d3dfb8` | 2026-09-10 | "Implement comprehensive skill system and enhance API with proper parameter handling" |
| `bb0a771` | 2026-09-10 | Merge PR #7 |
| `e2458cb` / `34b1137` | 2026-09-10 | "Add comprehensive geometry, procedural, assembly, optimization and validation skills" / "Add more skills" |
| `0d3e3b1` | 2026-09-10 | Merge PR #8 |
| `9040e82` | 2026-12-18 | "docs: upgrade README.md for portfolio showcase (#9)" |
| `c46b33c`, `ae614fb`, `68e8206`, `2be8ea9`, `301c306` | 2026-12-18 | CONTRIBUTING.md, SECURITY.md, issue template, dependabot.yml, CI workflow |

## 2026-12-20 — documentation restoration commits (this set)

The 22-file documentation system landed on 2026-12-20 in one batch (`740d1e4` → `be82d55`, all "docs: … (documentation system)"): README update, plan, roadmap, changelog, play-listing, spec-start/data/ux/delivery/visual/errors/i18n/backend/ci/engine, security, privacy-policy, terms-of-service, research-log, glossary, decisions, commits. These commits are documentation-only; code has remained frozen since 2026-09-10 (see Observations #3).

Full commit list (newest first, API-verified 2026-12-21): see the repository's commit log — the newest commit is the one adding this file.

## What the 2026-12-18 commits didn't fix (verified)

- The CI workflow added that day is the one with the flaky runs (same-head green+red) and the conditional-install quirk ([spec-ci.md](spec-ci.md)).
- `__pycache__` artifacts were committed *before* `.gitignore` covered them; no cleanup commit exists.
- No LICENSE was added despite `docs: upgrade README … (#9)` noting its absence.

## Observations for maintainers

1. **Concentrated history = little bisectability.** Everything landed within hours on 2026-09-10; debugging starts from the merged snapshots.
2. **AI-generation provenance is in the metadata** (`qwen.ai[bot]` author, generated-style commit messages) — keep a review trail; provenance matters for the pending license decision (ADR-006).
3. **Docs commits mask code state** — the 2026-12-18 commits are all docs/infra; the code has been frozen since 2026-09-10.
4. **CI/Dependabot were bolted on in one day** and haven't stabilized — treat [spec-ci.md](spec-ci.md) as the current truth, not the workflow file alone.

## Related
- What changed: [changelog.md](changelog.md) · Why it looks this way: [decisions.md](decisions.md)
- CI evidence: [spec-ci.md](spec-ci.md) · Verification: [research-log.md](research-log.md)