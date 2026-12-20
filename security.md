# Security (`security.md`)

> Threat review of `AutoMatedMachineBuilder`. A local-first engineering tool whose main risks are its **network posture** (0.0.0.0 binds, debug mode, CORS), **LLM-mediated side effects** (skill/export execution), and **supply chain** (unpinned, AI-generated codebase). A `SECURITY.md` exists with disclosure guidance — good — but the code-level posture has gaps.

## 1. Findings (ranked)

### A1 — `0.0.0.0` binds + `debug=True` (Flask entry) — Critical if exposed
- **Where:** `src/api_server.py` `uvicorn.run(app, host="0.0.0.0", port=5000)`; `app.py` `app.run(host='0.0.0.0', port=5000, debug=True)`.
- **Impact:** On any network, anyone can reach the API; the Flask entry additionally exposes the **Werkzeug interactive debugger** (arbitrary Python execution host RCE; CVE-2026-40035 class, [research-log.md](research-log.md) VideoGenerator round). Unauthenticated skill/design/LLM endpoints compound this.
- **Fix:** bind `127.0.0.1` by default (env override); `debug=False`; choose one backend. (roadmap #1/#3)

### A2 — CORS `allow_origins=["*"]` + `allow_credentials=True` — Medium
- **Where:** `src/api_server.py`; Flask `CORS(app)` defaults to `*` too.
- **Impact:** Browsers reject credentialed cross-origin requests when the origin is `*` (spec violation — the setting silently misconfigures), and a wildcard policy on a JSON API means any website could issue requests to the local server (CSRF-style use of skills). Electron's `app://` origin is a *different* origin — which is why CORS was broadened, but the correct scope is `app://`, `http://localhost:*`.
- **Fix:** scope origins; drop `allow_credentials` unless needed with explicit origins. (roadmap #4)

### A3 — No authentication on any endpoint — Medium (local-only mitigates)
- All 8 FastAPI routes + all Flask routes are open. Anyone who can reach the port can run designs, execute skills (with export writes), and make LLM calls. Localhost-only is the mitigation; A1 removes it.

### A4 — Skill exports write files from LLM-influenced data — Medium
- `export_stl`/`export_json` write outputs; skill parameters come from the agent, which parses LLM text. A crafted prompt could steer parameters to write outside the intended directory (path traversal via parameter values if not sanitized). Parameter **types** are validated, but path *values* are not allow-listed.
- **Fix:** constrain export paths to a configured output dir; sanitize filenames; treat LLM output as untrusted input (it is). (roadmap #15–16)

### A5 — Supply chain (unpinned, AI-generated, pyc junk) — Medium
- No `requirements.txt`; `ui/package-lock.json` exists but no `npm ci` in CI; codebase largely AI-generated (UI author `qwen.ai[bot]`); committed `__pycache__/*.pyc` bytecode from unknown sources.
- **Fix:** pin everything; lockfile CI (`npm ci`); remove committed pyc; review AI-generated code with the same rigor as third-party code.

### A6 — `openai_compatible` provider = cloud egress — Medium (privacy)
- Default `https://api.openai.com/v1`; using it sends prompts/designs to a third party. It is opt-in (provider selection), but the UI must make the active provider obvious (ProviderSelector exists) and docs must state the egress (done in [privacy-policy.md](privacy-policy.md)).

### A7 — LLM prompt injection — Low–Medium
- The agent turns user text + LLM output into skill calls; skill **parameters** are typed (min/max/choices) but string parameters (e.g. export filenames, custom prompts) are unbounded. Same fix class as A4: validate/enumerate string params, sandbox file writes.

### A8 — Unstructured error leakage — Low
- `HTTPException(500, detail=str(e))` reflects internal exception text to clients (paths, versions, traceback fragments). ([spec-errors.md](spec-errors.md))

## 2. Strengths worth keeping

- `SECURITY.md` with private-disclosure guidance (GitHub advisories) ✅
- Local-LLM default (no egress unless OpenAI-compatible selected) ✅
- Typed skill parameters (validated bounds/choices) — a genuine injection boundary ✅
- Dependency bot (dependabot.yml) configured for pip + npm ✅
- `.gitignore` covers `__pycache__/` (the committed pyc predates it) ✅

## 3. Posture summary

| Scenario | Posture |
| --- | --- |
| localhost-only, single backend, debug off | Acceptable prototype |
| Any network exposure | **Unacceptable** until A1/A2/A3 fixed |
| Multi-user / hosted | Requires auth + per-request state (out of scope, [plan.md](plan.md) §3) |
| Cloud LLM provider | Requires explicit user consent + egress notice (A6) |

## 4. Prioritized actions (roadmap Phase 0)

1. One backend; `127.0.0.1`; debug off (A1).
2. CORS scope (A2).
3. Pins + lockfile CI + remove pyc (A5).
4. Export path allow-list + LLM-output-as-untrusted (A4/A7).
5. Structured errors, no `str(e)` reflection (A8).
6. Provider egress consent UI (A6).

## 5. Reporting

Per `SECURITY.md`: report via **GitHub Security Advisories** (private), not public issues, including repro steps.

## Related
- Backend config: [spec-backend.md](spec-backend.md) · Privacy: [privacy-policy.md](privacy-policy.md) · CI: [spec-ci.md](spec-ci.md)