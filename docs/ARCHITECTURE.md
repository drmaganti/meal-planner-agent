# Architecture — Meal Planner & Shopping List Agent

## System overview

The product intentionally splits probabilistic reasoning from deterministic commerce math.

```text
Streamlit UI
   ↓
meal-planning conversation
   ↓
LLM agent OR zero-cost demo agent
   ↓
search_recipes tool loop
   ↓
reviewable meal plan
   ↓
deterministic shopping_list builder
   ├── aggregate recipe ingredients
   ├── subtract pantry
   ├── apply package-yield logic
   └── price against catalog
   ↓
review / simulated order handoff
```

## Main boundaries

### Agent layer

`agent/meal_planner.py` owns the live tool-use loop. The model may search recipe data repeatedly before proposing a plan or asking for clarification.

The agent should not fabricate recipe IDs or ingredient facts outside returned tool data.

### Demo/fallback layer

`agent/demo_meal_planner.py` provides a deterministic zero-cost version of the interaction contract. This is useful for public demos, tests, and development without model spend.

Keep the live and demo outputs/contracts close enough that UI/business logic does not fork unnecessarily.

### Recipe/data layer

`agent/recipes.py` and related data files provide searchable recipe records. TheMealDB import is a manual data-preparation path rather than a runtime dependency.

Data transformations should preserve provenance/limitations such as inferred dietary tags and heuristic measurements.

### Pantry

`agent/pantry.py` persists a single-user local pantry file. It is intentionally simple and should not be mistaken for a multi-user datastore.

If accounts are added, move pantry state behind authenticated per-user storage rather than sharing a server-local JSON file.

### Shopping-list math

`agent/shopping_list.py` owns ingredient aggregation, pantry diff, purchase quantities, and price totals.

This logic should remain deterministic, isolated, and strongly tested. It is a bad candidate for LLM replacement.

### UI

`app.py` orchestrates product stages and review/confirmation. `app_budget_cart.py` remains an earlier PoC and should not become a second production path without an explicit reason.

## Safety/reliability boundaries

### Dietary constraints

Recipe dietary tags may be inferred heuristically. The application must not claim certified allergen safety. User-visible warnings should remain explicit if the product is used beyond a demo.

### Checkout

The current order step is simulated. A real commerce integration should hand the user to an approved retailer/partner checkout flow and retain an explicit user confirmation boundary.

### Pricing

Synthetic catalog prices are development/demo data. Do not represent them as live retailer price or availability.

## Testing strategy

Highest-value deterministic tests:

- pantry exclusion;
- cross-recipe ingredient aggregation;
- serving scaling;
- package-yield conversions;
- unmatched ingredients retained rather than silently dropped;
- totals/reproducibility;
- measure-parser edge cases;
- demo-agent constraint handling.

Agent evaluation should be separate from unit tests. Use fixed conversation/recipe fixtures and score constraint satisfaction, tool-use efficiency, recipe grounding, and plan diversity.

## CI/data integrity

The current CI regenerates/checks data and runs deterministic tests. Keep generated-data drift intentional and reviewable.

Manual third-party refresh scripts should not run unpredictably in application startup/CI unless the product explicitly needs live runtime dependence.

## External integrations

### Anthropic

Private model keys remain server/local environment configuration. Public demo mode should remain functional without a key.

### TheMealDB

Treat as external recipe data with attribution and changing availability/schema risk. Cache/transform data through the repository's own schema.

### Future commerce partner

Put partner/API-specific mapping behind an adapter so shopping-list domain logic does not depend on one retailer.

## Production evolution

If multi-user/productized:

- authenticated user/household data store;
- encrypted/private pantry/preferences;
- production recipe/catalog sources with licensing reviewed;
- real product/price/availability integration;
- audit/user confirmation for external order handoff;
- structured monitoring and cost telemetry;
- model/eval versioning.

## Architecture decision rule

Keep model-driven behavior where ambiguity/adaptation is valuable; keep correctness-sensitive calculations and irreversible actions deterministic and reviewable.
