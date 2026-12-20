# Research Log (`research-log.md`)

> Evidence trail for `AutoMatedMachineBuilder`. Part A = primary-source audit (remote, via GitHub API; no clone). Part B = web research. Part C = conclusions applied; Part D = limits.

## Part A — Primary-source audit

### A.1 Repository shape
- Public (`sensation-emperor/AutoMatedMachineBuilder`), default branch `main`, created 2026-08-17; pushed 2026-12-18.
- Languages: Python 347 KB, TypeScript 48 KB, HTML/CSS small.
- ~70 tracked files: `src/` package (api_server, builder 37 KB, components, llm_client, manufacturing, materials, skills/ incl. a 150 KB `__init__.py` and agent/llm_client), `app.py` (706-line Flask GUI), `examples/` (6), `tests/` (4 modules), `ui/` (Electron Forge + Vite + React + MUI; package-lock.json 424 KB), `.github/` (ci.yml, dependabot.yml, issue template), CONTRIBUTING.md, SECURITY.md, README.md, `.gitignore`.
- 20+ commits; heavy PR-based development 2026-09-10 (PRs #2–#8), grooming 2026-12-18 (PR #9 + CI/dependabot/security/contributing).

### A.2 Verified code facts
- **Dual backend, same port:** `app.py` ends `app.run(host='0.0.0.0', port=5000, debug=True)`; `src/api_server.py` ends `uvicorn.run(app, host="0.0.0.0", port=5000)` → bind conflict.
- **CORS:** FastAPI `allow_origins=["*"]` + `allow_credentials=True`; Flask `CORS(app)` → `*`.
- **LLM clients:** `src/llm_client.py` (LM Studio `/v1/chat/completions`, Ollama `/api/chat`; availability probes with 2 s timeouts; `create_llm_manager` auto-selects); `src/skills/llm_client.py` adds `LLMProvider.OPENAI_COMPATIBLE` default `https://api.openai.com/v1`.
- **Skills:** `SkillCategory` (8 categories), `SkillParameter` (type/required/default/min/max/choices), `SkillDefinition`, `SkillResult`; `execute_skill`/`list_skills`/`get_skill`; README's skill list (box/cylinder/sphere/extrude; lattice grid-hex-gyroid, involute gear, helical spring; joint/pattern/topology_optimize/generative_design; export_stl/json) confirmed present.
- **Builder:** phased pipeline (requirements→conceptual→preliminary→detailed→manufacturing→validation), requirement priority validation, decision records, assemblies aggregation, `generate_bom`/`export_design`.
- **Materials:** validated dataclass + 5 common materials + suitability predicates (aerospace/automotive/electronics/structural).
- **Manufacturing:** `ManufacturingProcess`/`ProductionLine`/`Workstation`/`COMMON_PROCESSES`/`create_drone_production_line`.
- **UI:** MUI 9, axios, framer-motion, recharts; `ProviderSelector`/`SkillPanel`/`useChat`/`useLLMProviders`/preload.ts (context isolation); `package.json` author `qwen.ai[bot]`.
- **Tests:** `test_builder.py`, `test_cnc_concept.py`, `test_llm_client.py` (no-server guards), `test_skills.py`; `tests/__pycache__` includes `pytest-9.1.1` artifacts.
- **CI (ci.yml):** ubuntu-latest, Python 3.11, `pip install pytest`, requirements install **guarded by file existence** (no requirements.txt → skipped), `pytest`.

### A.3 CI run evidence (fetched 2026-12-20)
- Same-head flakiness: `301c306` → runs 50292126467 ✅, 50292124600 ✅, 50292120823 ❌, 50292104024 ❌; `2be8ea9` → 50292084224 ✅, 50292083652 ❌; `9040e82` → 8× ✅.
- Dependabot npm PRs (6 runs, effad443/b4476a5/c1aa10f/0dfd106/fb5950e/0947c0f) → all ❌.
- Log fetch failed under this token setup (API 415 on zip accept override) → exact failure text unverified; hypotheses listed in [spec-ci.md](spec-ci.md) §3 as unverified.

## Part B — Web research (1 round; 2 searches timed out)

- **FastAPI best practices (Auth0, 2026)** — https://auth0.com/blog/fastapi-best-practices/ — production-ready patterns (structure, dependency injection, error handling).
- **FastAPI setup guide 2025 (dev.to/Zestminds)** — https://dev.to/zestminds_technologies_c1/fastapi-setup-guide-for-2025-requirements-structure-deployment-1gd — minimal structure avoiding "tutorial traps".
- **FastAPI best-practices repo (zhanymkanov)** — https://github.com/zhanymkanov/fastapi-best-practices — scalable project structure.
- **Ollama API doc — chat** — https://docs.ollama.com/api/chat — `/api/chat` streaming chat completions, `stream:false` for one-shot; local base `http://localhost:11434`; matches the client code.
- **Ollama API introduction** — https://docs.ollama.com/api/introduction — local inference guidance.
- **Electron Forge — Vite template** — https://www.electronforge.io/templates/vite — Forge + Vite structure matching `ui/` layout (forge.config.ts + vite.*.config.ts).
- **Electron Forge — React + TypeScript guide** — https://www.electronforge.io/guides/framework-integration/react-with-typescript — React integration pattern.
- **CORS wildcard+credentials**: covered in the PaymentDataAnalysis round (https://enable-cors.org/server_flask.html — never bare CORS; whitelist origins) and the browser spec's prohibition of `*` with credentials — applied in [security.md](security.md) A2.

## Part C — Conclusions applied

1. README's *capability* claims are largely accurate (verified feature list); its *run* story is incomplete (dual backend, no pins).
2. CI exists but isn't truthful: no real install, flaky results, no UI checks.
3. The dual-backend design is the root of the port/security confusion — roadmap #1 makes it a decision.
4. AI-generation provenance (UI author bot) and committed bytecode are real hygiene/trust findings for a public repo.
5. The `openai_compatible` path is the only cloud egress; documented in privacy/terms.

## Part D — Limits

- Remote-first: no runtime execution of the Python/UI (would need deps + LLM provider); UI behavior claims are source-inferred.
- CI failure text unobtainable via the logs endpoint under current token; flakiness is verified, root cause hypotheses are labeled unverified.
- Skill math (involute gear, gyroid lattice) not numerically re-verified; presence verified, correctness not.

## Related
- Findings land in: [spec-backend.md](spec-backend.md), [spec-ci.md](spec-ci.md), [security.md](security.md), [plan.md](plan.md), [roadmap.md](roadmap.md)