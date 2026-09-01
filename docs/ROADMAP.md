# Roadmap — Meal Planner & Shopping List Agent

## Now — strengthen the current prototype

### Agent evaluation

- add frozen conversation/recipe fixtures;
- measure dietary/preference constraint satisfaction;
- track unsupported recipe/ingredient claims;
- measure tool-call efficiency and repeated-search behavior;
- compare live agent against deterministic demo baseline.

### Data quality

- expand catalog coverage for real recipe ingredients;
- improve measure/unit parsing with explicit fixtures;
- track unmatched ingredients as a product/data-quality metric;
- preserve recipe-source attribution and provenance.

### UX safety

- keep inferred dietary-tag limitations visible;
- make simulated checkout unmistakable;
- ensure users review the plan and list before any external handoff.

## Next — real shopping handoff

If partner/API access is approved and terms support the use case:

- build a commerce adapter from the deterministic shopping list;
- map ingredients/products to real retailer catalog results;
- surface substitutions/unavailable items;
- show live price/availability freshness;
- hand off to partner checkout rather than attempting unauthorized autonomous purchase;
- preserve explicit user confirmation.

## Multi-user/productization milestone

Only if single-user value is demonstrated:

- accounts/households;
- per-user pantry/preferences;
- secure persistent datastore;
- onboarding for dietary/preferences;
- saved/reusable meal plans;
- privacy/retention controls;
- usage/cost telemetry.

## Recipe/catalog strategy

Evaluate production-quality sources on:

- coverage;
- dietary/allergen metadata quality;
- ingredient normalization;
- licensing/attribution;
- pricing/availability integration;
- API reliability/cost.

Do not build certified dietary/allergen claims from keyword inference alone.

## Agent improvements to evaluate

- better meal diversity constraints;
- explicit budget target;
- leftovers/reuse optimization;
- preparation-time constraints;
- household preference memory;
- explainable substitutions.

Add only after defining measurable acceptance criteria.

## Operational hardening

- model/provider timeouts/retries;
- cost and token telemetry;
- structured error logging;
- production secrets management;
- dependency/security scanning;
- partner API rate limits/fallback behavior;
- backup/recovery for user pantry/preferences if persisted remotely.

## Explicitly deferred

- autonomous checkout without user review;
- medical/allergen certification from inferred recipe text;
- LLM-based arithmetic/pricing calculations;
- pretending synthetic catalog data is live retailer inventory;
- complex multi-agent orchestration without evidence it improves planning quality.

## Release gates

### Credible research/demo release

- deterministic tests green;
- dietary/inference limitations visible;
- no real checkout claim;
- model key optional for demo mode;
- recipe/tool grounding eval baseline recorded.

### Product beta

- secure user persistence if accounts are added;
- production recipe/catalog licensing reviewed;
- real commerce handoff uses explicit confirmation;
- agent quality/cost monitoring established;
- privacy/security/runbook complete.
