# Spec — i18n (`spec-i18n.md`)

> Localization posture: English-only UI and content, with locale-sensitive code paths that are small but real (none critical). Proportionate to a single-team prototype.

## 1. String inventory

- **Electron UI:** all React component strings are hard-coded English (labels, buttons, titles, statuses, errors from the API are English).
- **Flask GUI:** English template strings + emoji decorations.
- **Backend:** API error/details strings in English (`str(e)` from Python exceptions).
- **Domain data:** material names, skill names/descriptions, category labels — all English.
- **LLM prompts:** English (`"Create a short tutorial script…"`-style templates come from agent prompt templates; `get_skill_prompt_template` is English).

## 2. Locale-sensitive behaviors

- **No** number/date formatting in the UIs beyond library defaults (MUI uses browser locale for localized text only).
- **Units:** engineering data is SI (kg/m³, GPa, MPa, USD) — locale-neutral but currency `USD` is hard-coded (`cost_per_kg` USD, material costs in USD); a ₹/€ user sees USD values.
- **RTL:** not considered; nothing LTR-specific beyond layout defaults.
- **Unicode:** emoji in Flask console output (cp1252 risk, [spec-ux.md](spec-ux.md)); UI files are UTF-8.

## 3. Recommendation

English-only is correct at this stage. If the project ever goes multi-lingual: (a) extract UI strings to MUI `i18n` catalogs; (b) add a unit-system toggle (SI-only today); (c) keep LLM prompts English (skill schemas are English) or add per-locale prompt templates. All deferred; decision required first ([decisions.md](decisions.md)).

## Related
- UI strings: [spec-ux.md](spec-ux.md) · Units in data: [spec-data.md](spec-data.md) · Prompt templates: [spec-engine.md](spec-engine.md) §6