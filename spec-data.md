# Spec — Data (`spec-data.md`)

> The data model of `AutoMatedMachineBuilder`: engineering-domain objects, LLM/provider config, skills metadata, and the (lack of) persistence. No user data is collected; this is domain data + configuration.

## 1. Domain model

| Object | Module | Key fields |
| --- | --- | --- |
| `Material` | `src/materials.py` | name, material_type (enum), density kg/m³, Young's modulus GPa, tensile/yield strength MPa, thermal/electrical conductivity, cost_per_kg USD, suppliers[], properties{} — validated > 0 |
| `COMMON_MATERIALS` | same | Al 6061, Steel 1045, CFRP, Ti-6Al-4V, ABS |
| `Component` / `Assembly` / `Connection` / `Geometry` / `ManufacturingMethod` | `src/components.py` | component types, geometry (dimensions), assembly tree, mass/cost aggregation |
| `MachineDesign` | `src/builder.py` | name, description, requirements[], assemblies[], decisions[], phase, status, metadata |
| `DesignRequirement` | same | id, category, description, priority 1–5 (validated), verified, properties |
| `DesignDecision` | same | id, description, alternatives[], rationale, impact, timestamp |
| `ManufacturingProcess` / `ProductionLine` / `Workstation` | `src/manufacturing.py` | process types, automation level, common processes, drone line preset |
| `SkillDefinition` / `SkillParameter` / `SkillResult` | `src/skills/__init__.py` | name/category/description/returns/examples/tags; typed params (type/required/default/min/max/choices); success/data/message/warnings/errors |

## 2. LLM provider configuration

| Provider | Default base | Default model | Notes |
| --- | --- | --- | --- |
| Ollama | `http://localhost:11434` | `llama3.2` | probes `/api/tags`, chats `/api/chat` |
| LM Studio | `http://localhost:1234` | none | probes `/v1/models`, chats `/v1/chat/completions` |
| OpenAI-compatible | `https://api.openai.com/v1` | none | **cloud egress if enabled** — see [privacy-policy.md](privacy-policy.md) |

`LLMManager.settings` holds per-provider enabled/base_url/model/temperature(0.7)/max_tokens(2000); status API merges settings + live probes.

## 3. Persistence

**None anywhere in the repo.** No database, no files written except skill exports (`export_stl`/`export_json` outputs) and — empirically — nothing else. Design state lives in module-level singletons and dies with the process ([spec-backend.md](spec-backend.md) §3). BOM/export JSON is returned in responses, not stored.

## 4. Data flows

```
natural language → Agent → SkillRegistry (typed params) → Geometry/data dicts
LLM provider config → /api/llm/status → UI ProviderSelector
design pipeline → /api/design → {components[], assemblies[], concept}
→ /api/manufacturing/simulate → throughput/bottlenecks
→ /api/design/export/{json|bom}
```

## 5. Privacy classification

- **No personal data** collected, stored, or transmitted by the app itself.
- **LLM egress:** default providers are localhost (Ollama/LM Studio) — offline-by-default. The `openai_compatible` provider (base_url default openai.com) sends prompts + generated designs **to the configured cloud endpoint** when selected. Documentation must say so; UI should show which provider is active (it does — ProviderSelector status).
- No telemetry, no analytics, no cookies (desktop/local app; Flask GUI uses no sessions).

## 6. Data-quality notes

- Material properties are engineering constants with validated positivity — reasonable prototype quality; values are library-grade but not certified for manufacturing use.
- Skills return plain dicts (no typed geometry schema beyond dicts) — validation happens at parameter level, not output level.
- No units envelope beyond field names; consumers must trust `Material` field conventions (density kg/m³ etc.).

## Related
- Engine: [spec-engine.md](spec-engine.md) · API: [spec-backend.md](spec-backend.md) · Privacy: [privacy-policy.md](privacy-policy.md)