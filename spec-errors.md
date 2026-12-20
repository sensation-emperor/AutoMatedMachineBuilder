# Spec — Errors (`spec-errors.md`)

> Failure behavior of `AutoMatedMachineBuilder` across backend, LLM, and UI layers. Pattern: functional error paths exist, but they are **coarse** (500-with-`str(e)` everywhere) and mostly untested.

## 1. Backend failure inventory

| Trigger | Layer | Current behavior | Severity |
| --- | --- | --- | --- |
| Unknown skill name | FastAPI `/api/skill/execute` | 404 `"Skill 'X' not found"` ✅ | Low |
| LLM provider not running | `/api/design` (use_llm), `/api/chat` | 503 `"LLM provider (X) not available"` ✅ | Low |
| Unsupported export format | `/api/design/export` | 400 `"Unsupported export format: fmt"` ✅ | Low |
| Pydantic validation (missing required body field) | any POST | 422 auto (FastAPI) ✅ / Flask manual | Low |
| Any other exception | any route | **500 with raw `str(e)`** — internal messages leak; no error codes/taxonomy; client can't distinguish bug vs input | Medium |
| Flask routes | app.py | `jsonify({'success': False, 'error': str(e)}), 500` — same coarseness | Medium |
| Skills execution failure | `/api/skill/execute` | `{success, error}` from `SkillResult.error_message`; 500 fallback | Low–Medium |
| Global state uninitialized (no design yet) | `/api/design/export`, `/api/manufacturing/simulate` | export: 404 `"No design available"` (Flask) / simulate: 500 or implicit `plan_manufacturing`; FastAPI simulate auto-plans ✅ | Low |

## 2. LLM-layer failures

| Case | Behavior | Notes |
| --- | --- | --- |
| Ollama/LM Studio unreachable | `is_available()` → False (2s timeouts, no raise) | ✅ intentional graceful degrade |
| Generation connection error | `ConnectionError("Cannot connect to <provider>")` | Rendered into 500 `str(e)` via route wrapper |
| Generation HTTP error / malformed JSON | `RuntimeError("… failed: {e}")` | Coarse; no structured context |
| Empty model list | `[]` returned; UI shows empty | ✅ |

## 3. Agent-layer failures

`WorkflowStep.status` (pending/running/completed/**failed**) exists; `WorkflowExecution.to_dict()` exposes step results/errors to callers — **but no route surfaces agent execution state**; failures surface as generic 500s.

## 4. UI errors

`useChat`/`useLLMProviders` (2 KB each — thin): errors from fetch land in component state (toast/console patterns unverified without a UI run). Flask GUI shows `success:false` JSON in the inline JS. No global error boundary, no retry, no offline notice — [spec-ux.md](spec-ux.md).

## 5. Logging & observability

- `logging` module is **not configured** in either backend (no `basicConfig`); uvicorn/werkzeug defaults only.
- No structured logs, no correlation IDs, no request logs of LLM calls.
- 500 `str(e)` responses are the de-facto "logging" — bad practice, leaks internals.

## 6. Desired error contract (roadmap #11)

1. Consistent JSON: `{"error": {"code": "SKILL_NOT_FOUND", "message": "…", "detail": …}}` with codes per class (validation/not-found/provider-unavailable/internal).
2. Never leak raw exception text; log server-side with traceback.
3. Agent executions exposed with step statuses via a `/api/workflow/{id}` surface (proposed).
4. FastAPI: register global exception handlers (400/404/422/500) instead of per-route try/except.

## 7. Tests to add

- 404 for unknown skill; 503 for unavailable provider (mock `is_available`); 400 for bad export format; 422 for missing fields; 500 shape contract (no `str(e)` leak).

## Related
- Route/API details: [spec-backend.md](spec-backend.md) · Agent engine: [spec-engine.md](spec-engine.md) · CI: [spec-ci.md](spec-ci.md)