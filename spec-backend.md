# Spec — Backend (`spec-backend.md`)

> Server-side surfaces of `AutoMatedMachineBuilder`: the FastAPI API, the Flask web GUI, their conflict, state model, and hardening gaps. Traced to source.

## 1. Two backends — the defining architectural fact

| | FastAPI (`src/api_server.py`) | Flask (`app.py`) |
| --- | --- | --- |
| Entry | `python -m src.api_server` | `python app.py` |
| Purpose | README-documented API consumed by Electron UI | Self-contained web GUI (706 lines, inline HTML/JS) |
| Routes | 8 endpoints (below) | `/`, `/api/design`, `/api/skill/execute`, `/api/skills`, `/api/chat`, `/api/llm/status`, `/api/design/export`, provider mgmt, design flow |
| Server | `uvicorn.run(app, host="0.0.0.0", port=5000)` | `app.run(host='0.0.0.0', port=5000, debug=True)` |
| CORS | `allow_origins=["*"]`, `allow_credentials=True`, all methods/headers | `CORS(app)` (flask-cors default = `*`) |
| State | module-level `builder`, `skill_registry` | module-level `builders` dict, `llm_manager` |

**Port conflict:** both bind `0.0.0.0:5000`. Running both is a bind error; the README only documents FastAPI, leaving `app.py` as an undocumented alternative whose `debug=True` exposes the Werkzeug debugger. Roadmap #1/#3/#4 ([roadmap.md](roadmap.md)).

## 2. FastAPI endpoints (exact)

| Method | Path | Request | Response |
| --- | --- | --- | --- |
| GET | `/` | — | health: `{status, service, version}` |
| POST | `/api/design` | `DesignRequest{design_type, parameters?, use_llm, llm_provider, llm_model, prompt?}` | `{success, design, source: llm\|procedural}`; 503 if provider unavailable; 500 on error |
| POST | `/api/skill/execute` | `{skill_name, parameters}` | `{success, result, error?}`; 404 unknown skill; 500 on error |
| GET | `/api/skills?category=` | — | `{skills:[{name,description,category,parameters[]}]}` |
| POST | `/api/chat` | `{message, context?, provider?, model?}` | `{success, response, model}`; 503 provider unavailable |
| GET | `/api/llm/status?provider=` | — | `{available, provider, models[], base_url}` (never 500 — returns error object) |
| GET | `/api/design/export/{json\|bom}` | — | `{success, data}`; 400 unsupported format |
| POST | `/api/manufacturing/simulate` (body: `batch_size` default 100) | — | `{success, simulation}` |

Pydantic models: `DesignRequest`, `SkillExecutionRequest`, `ChatRequest` (unknown keys ignored, missing required → 422 automatically).

## 3. State & concurrency

- FastAPI: module-level `builder` + `skill_registry` — **not request-scoped**. Concurrent design requests race (shared mutable `MachineBuilder`).
- Flask: `builders` dict keyed by name (`'default'`), same race.
- Single-user local prototype assumption: fine today; must change for multi-user ([roadmap.md](roadmap.md) #10).

## 4. Error handling

- FastAPI: each route `try/except Exception → HTTPException(500, detail=str(e))` — leaks internal message text to clients; no error-code taxonomy; missing `HTTPException` for validation beyond Pydantic 422s. `/api/llm/status` deliberately returns 200 with `error` field.
- Flask: `jsonify({'success':False, 'error': str(e)}), 500`.
- Neither logs structured errors with correlation IDs ([spec-errors.md](spec-errors.md)).

## 5. Security-relevant configuration (see [security.md](security.md) for full treatment)

- `0.0.0.0` binds + `debug=True` (Flask).
- CORS `*` + `allow_credentials=True` — browsers reject the combo; broad origin policy on a localhost JSON API.
- No auth on any endpoint — anything reachable can run skills/designs/LLM calls and (via export skills) write files.

## 6. Integration contract with the UI

`ui/src/hooks/useLLMProviders.ts` + `useChat.ts` call the FastAPI base (default `http://localhost:5000`); ProviderSelector shows statuses; SkillPanel renders the typed parameter UI from `/api/skills`. Electron context isolation (`preload.ts`) present. **Verified gap:** no explicit backend-URL configuration surfaced; CORS credentials mismatch may affect requests from `app://` origins — needs a UI run to confirm ([roadmap.md](roadmap.md) #14).

## Related
- Data: [spec-data.md](spec-data.md) · Engine: [spec-engine.md](spec-engine.md) · CI: [spec-ci.md](spec-ci.md) · Errors: [spec-errors.md](spec-errors.md)