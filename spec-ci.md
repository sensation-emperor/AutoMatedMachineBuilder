# Spec — CI (`spec-ci.md`)

> CI reality for `AutoMatedMachineBuilder`, backed by actual run data (fetched 2026-12-20). This is the most instructive CI story among the restored repos: **a workflow that exists but is not yet truthful.**

## 1. The workflow (`.github/workflows/ci.yml`)

```yaml
on: push/PR to main
jobs.test: ubuntu-latest
  setup-python: "3.11"
  Install: pip install pytest
           (pip install -r requirements.txt  ONLY if requirements.txt exists — IT DOES NOT)
  Run tests: pytest
```

Facts: Python **3.11** (README says 3.12+); **no dependencies installed** beyond pytest (no fastapi/uvicorn/requests — tests import `src.llm_client` → `requests`, and pip has `pytest` only); no UI checks at all.

## 2. Run evidence (workflow runs, 2026-12-18)

| Run | Head | Branch | Result |
| --- | --- | --- | --- |
| 50292126467 | `301c306` | main | ✅ success |
| 50292124600 | `301c306` | main | ✅ success |
| 50292120823 | `301c306` | main | ❌ failure |
| 50292104024 | `301c306` | main | ❌ failure |
| 50292084224 | `2be8ea9` | main | ✅ success |
| 50292083652 | `2be8ea9` | main | ❌ failure |
| 50291971464 … 50291919465 | `9040e82` | main | ✅ 8× success |
| 50292280220 … 50292342992 | various | dependabot/npm_and_yarn/ui/* | ❌ 6× failure |

**Headline:** CI is **flaky on `main`** — the *same commit* produced green and red runs (`301c306` → 2✅/2❌; `2be8ea9` → 1✅/1❌). All recent Dependabot npm PRs fail.

## 3. Why it's flaky (hypotheses, ranked by evidence)

1. **Tests with real network probes** — `test_llm_client.py` calls `is_available()` against `localhost:1234/11434` with 2s timeouts; `create_llm_manager()` probes both. If runner DNS/loopback timing varies → flaky assertions. Tests largely guard no-server behavior (should return False), but any 2s-boundary case flips.
2. **pytest version drift** — depends on PyPI state at run time; `pytest-9.1.1` artifacts are committed in `tests/__pycache__`, implying local runs used pytest 9.1.1 while CI installs "latest".
3. **Missing deps intermittency** — without `requirements.txt`, whether collection succeeds depends on what's installed; `requests` is a pytest dependency in some environments (pytest plugins), so imports may succeed sometimes and fail others.

The exact failure text is not retrievable via the log endpoint under this token setup (415 on zip), so the hypotheses are labeled **unverified**; the *flakiness itself is verified run data*.

## 4. What CI should become (roadmap #6–9)

1. `requirements.txt` + pinned Python version → install is deterministic.
2. Split jobs: `backend-test` (pytest) and `ui-check` (npm ci → eslint → tsc --noEmit) so npm bumps actually validate.
3. Mock/skip network probes in unit tests (deterministic); keep one optional integration job gated on available Ollama.
4. Badge + branch protection once stable.

## 5. Success criteria

- Same commit → same result (no flakes across 3 consecutive runs).
- Dependabot PRs green when the bump is sound.
- `pip install -r requirements.txt && pytest` reproduces CI locally.

## Related
- Tests: [spec-engine.md](spec-engine.md) §8 · Errors: [spec-errors.md](spec-errors.md) · Roadmap: [roadmap.md](roadmap.md) Phase 1