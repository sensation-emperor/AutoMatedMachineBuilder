# Roadmap — `AutoMatedMachineBuilder`

> Sequenced improvements, mapped to [plan.md](plan.md). Priority: make the repo *honest and reproducible* before adding features — the current state has real code but a broken install/CI story.

## Phase 0 — Decide the backend story (do first; decisions required)

| # | Item | Plan ref | Notes |
| --- | --- | --- | --- |
| 1 | **Pick one backend.** Keep FastAPI `src/api_server.py` as primary (README already points there) and either retire `app.py` (Flask) or move it to a different port + debug-off as a legacy dev tool | R2/R3 | Two servers on 5000 cannot coexist; current docs recommend FastAPI — make that official (ADR-001) |
| 2 | **Add `requirements.txt`** (fastapi, uvicorn, requests, pydantic, flask, flask-cors, pytest, pinned) + `.python-version` | R18 | CI becomes reproducible; README's `pip install …` becomes a single command |
| 3 | **Fix network binds** — default `127.0.0.1` (env override), `debug=False` | R24 | `0.0.0.0` + debug = network RCE exposure ([security.md](security.md) A1) |
| 4 | **Fix CORS** — either drop `allow_credentials` (wildcard + credentials is invalid) or scope origins to `app://`, `http://localhost:*` | R23 | Browsers reject the current combo for credentialed requests; wildcard is broader than needed |
| 5 | **Remove committed `__pycache__/`** and prune examples/test output | R21 | Stale junk; `.gitignore` already lists it |

## Phase 1 — Make CI truthful

| # | Item | Notes |
| --- | --- | --- |
| 6 | **CI installs from `requirements.txt`** and pins Python 3.12 (README) or explicitly documents 3.11 | [spec-ci.md](spec-ci.md); current runs test only pytest-env |
| 7 | **Stabilize flaky tests** — same commit `301c306` ran green and red; investigate (likely LLM-client network probes with 2s timeouts, or pytest version drift) and mock network calls in tests | R16 |
| 8 | **Dependabot npm bumps must pass CI** — add a UI lint/typecheck job (`eslint`, `tsc --noEmit`) so `npm` PRs are meaningful | Current npm PRs red |
| 9 | **Add a badge** to README once green | — |

## Phase 2 — Correctness & UX

| # | Item | Notes |
| --- | --- | --- |
| 10 | **Per-request state** — replace module-level `builder`/`skill_registry`/`builders` singletons with request-scoped instances (or document single-user) | Multi-user safety ([spec-backend.md](spec-backend.md)) |
| 11 | **Structured error handling** — FastAPI `HTTPException` with consistent JSON error shapes; today wide `except → 500 str(e)` | [spec-errors.md](spec-errors.md) |
| 12 | **Root LICENSE** (MIT recommended) + note UI package already MIT | R19 |
| 13 | **Seeded LLM generation** for reproducible demos | R22 |
| 14 | **Electron ↔ backend wiring** — verify UI target URL/CORS in `vite.main.config.ts`; document or fix | R15 |

## Phase 3 — Further hardening (optional)

| # | Item |
| --- | --- |
| 15 | Prompt-injection guardrails for the agent (skill parameters validated — already typed; add allow-list for filesystem/export paths) |
| 16 | Skill execution sandboxing (exports write files — constrain `export_stl`/`export_json` paths) |
| 17 | Streaming LLM responses for chat UX |
| 18 | Packaging: Forge `make` targets documented; CI artifact on tag |

## Explicitly deferred (needs scope decision)

- Cloud deployment/SaaS, multi-user accounts, real CAD/CAM drivers, mobile, physical machine control.

## Dependency view

```
Phase 0 (backend decision + pins + secure binds) ──► Phase 1 (truthful CI) ──► Phase 2 (state/errors/license)
        └────────────────────────────────────────────┘                └──► Phase 3 (hardening)
```

Phases 0–1 are prerequisites for anyone else to run this project successfully.

## Related
- [plan.md](plan.md) · [decisions.md](decisions.md) · [spec-ci.md](spec-ci.md) · [spec-backend.md](spec-backend.md)