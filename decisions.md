# Decisions (`decisions.md`)

> Architecture/decision records for `AutoMatedMachineBuilder`. Status: ✅ Accepted · ⏳ Pending · 🔬 Proposed. Append-only.

## ADR-001 — Backend consolidation (which server survives)
- **Status:** ⏳ Pending (roadmap #1)
- **Context:** Two backends exist: FastAPI `src/api_server.py` (README-documented, consumed by the Electron UI) and Flask `app.py` (self-contained GUI). Both bind `0.0.0.0:5000`; the Flask one runs `debug=True`.
- **Options:** (a) FastAPI-only, retire `app.py`; (b) Flask-only, port the FastAPI endpoints; (c) both, on different ports with a documented split.
- **Recommendation:** (a) — README already directs to FastAPI; Flask's debug-mode GUI duplicates surfaces.
- **Consequences:** resolves the port conflict, halves the CORS/bind surface; the Flask GUI's offline-single-file charm is lost (acceptable).

## ADR-002 — Local-LLM default; OpenAI-compatible opt-in
- **Status:** ✅ Accepted
- **Context:** `LLMManager` defaults to Ollama/LM Studio (localhost); an `openai_compatible` provider exists with cloud default.
- **Decision:** Local-first stays the default; any cloud provider use is explicit user selection.
- **Consequences:** Privacy-neutral by default; the egress path is documented ([privacy-policy.md](privacy-policy.md) §2) and flagged in the UI via ProviderSelector.

## ADR-003 — Typed skill parameters as the execution contract
- **Status:** ✅ Accepted
- **Context:** Skills execute with `SkillParameter` (type/required/default/min/max/choices) validated by the registry.
- **Decision:** Keep typed parameters as the single boundary between LLM output and procedural execution.
- **Consequences:** Structured tool-use (prompt-injection surface bounded for numeric/choice params); string params (filenames) need the A4 fix ([security.md](security.md) A4).

## ADR-004 — Deterministic-by-default design path
- **Status:** ✅ Accepted
- **Context:** `/api/design` runs procedural (deterministic) unless `use_llm` + prompt.
- **Decision:** Keep the deterministic path primary; LLM path opt-in.
- **Consequences:** Testable/reproducible designs without an LLM; unseeded LLM path remains non-deterministic (roadmap #13 proposes seeding).

## ADR-005 — Global singletons accepted for single-user prototype
- **Status:** ✅ Accepted (with ⏳ revisit)
- **Context:** Module-level `builder`/`skill_registry`/`builders`/`llm_manager`.
- **Decision:** Accept for single-user local use.
- **Consequences:** Race conditions if ever multi-user; per-request state is roadmap #10.

## ADR-006 — Repository licensing (pending)
- **Status:** ⏳ Pending (roadmap #12)
- **Context:** No root LICENSE; `ui/package.json` declares MIT for the UI package only; substantial AI-generated code.
- **Options:** MIT (recommended), Apache-2.0, or keep all-rights-reserved pending provenance review.
- **Decision needed:** choose; record provenance assumptions (AI-gen) in the decision.

## ADR-007 — CI truthfulness (pins + split jobs) proposed
- **Status:** 🔬 Proposed (roadmap Phase 1)
- **Context:** CI installs only pytest (no requirements.txt), is flaky on same head, and has no UI checks.
- **Decision (proposed):** requirements.txt + pinned Python; backend-test and ui-check jobs; mock network probes.
- **Consequences:** Same-commit determinism; Dependabot npm bumps become meaningful.

## Decision index

| ADR | Topic | Status |
| --- | --- | --- |
| 001 | Backend consolidation | ⏳ |
| 002 | Local-LLM default | ✅ |
| 003 | Typed skill params | ✅ |
| 004 | Deterministic default path | ✅ |
| 005 | Global singletons | ✅ (⏳ revisit) |
| 006 | Root licensing | ⏳ |
| 007 | CI truthfulness | 🔬 |

## How to use
- Phase 0 of [roadmap.md](roadmap.md) blocks on ADR-001 (backend) and ADR-006 (license).

## Related
- [roadmap.md](roadmap.md) · [plan.md](plan.md) · [research-log.md](research-log.md)