# Meal Planner & Shopping List Agent

A conversational agent that plans meals around your dietary restrictions
and cuisine preferences, checks what you already have in your pantry,
and builds a priced shopping list for what's missing — with a
review-before-you-commit step before anything is "ordered."

This started as a narrower budget-constrained shopping cart PoC
(`app_budget_cart.py`, still included) and grew into the fuller product:
plan → pantry diff → shopping list → review → order.

## How it works

```
Chat: dietary restrictions, cuisines, days, household size
   │
   ▼
Meal-planning agent (agent/meal_planner.py)
   │  - calls search_recipes on its own, possibly more than once,
   │    with different filters, before deciding what to propose
   │  - proposes a plan referencing real recipe ids
   ▼
Plan review (you can ask for changes — loops back to the agent)
   │
   ▼
Deterministic shopping list builder (agent/shopping_list.py)
   │  - aggregates ingredients across all planned meals
   │  - subtracts what's already in your pantry
   │  - prices what's left against the product catalog
   ▼
Review & confirm (mock order — see "On Instacart" below)
```

### This is a real agentic loop, not a single structured-output call

An earlier version of this project (the cart-only PoC) used Claude's
tool-use purely to force a JSON schema — one call, pick between two
branches. That's not meaningfully agentic; it's a classifier wearing a
tool-use costume.

`agent/meal_planner.py` is different: the model has a `search_recipes`
tool it can call **zero, one, or several times**, with filters it
chooses, reading real results back before deciding whether to search
again or propose a plan. The loop in `run_meal_planner_turn` keeps
feeding tool results back to the model until it either asks a
clarifying question or commits to a plan — genuine multi-step tool use
driven by what the model learns, not a pre-scripted sequence.

The math stays deterministic on purpose. The model picks *which*
recipes and *how many servings*; a plain Python function
(`agent/shopping_list.py`) does the aggregation, pantry-diffing, and
pricing arithmetic — same "model proposes, code disposes" pattern as
the earlier cart validator, extended to a bigger surface.

## Zero-cost by default

Same design as the earlier PoC: `agent/demo_meal_planner.py` implements
the identical ask-then-propose contract in plain rule-based Python, no
API calls. The Streamlit sidebar mode toggle only enables live mode
when `ANTHROPIC_API_KEY` is present — don't set that key on a public
deployment and the app is mechanically incapable of generating a bill.

## Pantry

Pantry contents persist to `data/pantry.json` (gitignored — it's your
personal data, not committed). This is a deliberate scope choice for a
personal single-user tool: no accounts, no database, just a local file.
Add/remove items from the sidebar; anything listed is skipped when
building the shopping list.

## On Instacart (and why there's no real checkout yet)

Instacart has a genuine **public Developer Platform API** — any
developer can sign up, and it matches an ingredient list to real
products at nearby retailers, handing back a link where the shopper
finishes checkout in the Instacart app. It does **not** let a
third-party app complete checkout on someone's behalf — Instacart, not
this app, is where the order is actually placed.

Production API access takes **30-40 days** to approve, so this build
skips it for now. The "review & place order" screen is clearly labeled
as a simulation. The shopping list's shape (product name, quantity,
department/aisle) is already close to what the Instacart IDP endpoint
expects, so wiring in the real link later should be a contained change
to `app.py`'s confirm stage, not a redesign.

Uber was considered and dropped — there's no public Uber API for
placing a consumer Uber Eats order programmatically; Uber's public APIs
(Uber Direct) are for merchants dispatching deliveries, not for a
personal app to check out on your behalf.

## Data

- `data/catalog.csv` — synthetic product catalog (see `generate_catalog.py`), mirrors Instacart's real Market Basket dataset schema
- `data/recipes.csv` — synthetic recipe database (see `generate_recipes.py`), 18 recipes across 6 cuisines with dietary tags and ingredients matched to the catalog
- `data/pantry.json` — your personal pantry (gitignored, created on first use)

## Running locally

```bash
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY for live mode
export $(cat .env | xargs)
streamlit run app.py                # meal planner (primary app)
streamlit run app_budget_cart.py    # earlier budget-cart PoC
```

## Running tests

```bash
pip install pytest
pytest tests/ -v
```

17 tests, all deterministic — covering the shopping-list math (pantry
exclusion, aggregation across recipes, package-yield-aware purchase
quantities, total correctness) and the demo agents' rule-based
conversational logic. Live-mode LLM behavior isn't unit-tested, same
reasoning as before: it's evaluated qualitatively, not asserted on.

## Project structure

```
agent/
  catalog.py               # product catalog loader
  recipes.py                # recipe loader + search_recipes (used as a real tool)
  pantry.py                  # local JSON pantry persistence
  shopping_list.py            # deterministic aggregation/pricing/pantry-diff
  meal_planner.py             # live agent: real multi-turn tool-use loop
  demo_meal_planner.py        # zero-cost rule-based equivalent
  core.py / demo_agent.py     # earlier budget-cart PoC (still present, still works)
data/
  generate_catalog.py, catalog.csv
  generate_recipes.py, recipes.csv
  pantry.json                # gitignored, created on first use
tests/
app.py                      # primary app: meal planner + shopping list
app_budget_cart.py           # earlier budget-cart PoC app
.github/workflows/ci.yml     # lint, regenerate-and-diff data, run tests
```

## Known limitations (good interview material, not hidden)

- **Instacart checkout is mocked.** Real API access is pending approval; see above.
- **Package-yield heuristic is approximate.** Converting "3 cloves garlic" into "buy 1 package" uses a flat lookup table (`PACKAGE_YIELD` in `shopping_list.py`), not real per-product package-size metadata. Documented explicitly as a simplification.
- **Demo-mode recipe rotation is a simple heuristic**, not true variety-optimization — it can occasionally repeat cuisines back-to-back.
- **Synthetic catalog and recipes.** Prices and the product set are illustrative, not live inventory from Farm Boy or Loblaw specifically.
- **No accounts or multi-user support.** Pantry is a single local file — correct scope for personal use, would need a real datastore for a multi-user product.

## Case study notes (PULSE)

**Problem.** Meal planning under real constraints (dietary needs,
cuisine variety, a household size, what's already in the kitchen) is a
multi-step planning problem, not a single lookup — and most tools treat
"what should I cook" and "what do I need to buy" as disconnected steps.

**Users.** People who want to plan several days of meals at once and
shop efficiently against what they already have, rather than
re-deciding dinner and re-shopping from scratch every day.

**Limitations.** See above — mocked checkout, heuristic package-yield
math, synthetic catalog/recipes, no multi-user support.

**Solution design.** A genuine multi-turn tool-use loop for the parts
that benefit from model judgment (which recipes fit the constraints),
paired with fully deterministic code for the parts where correctness
matters and shouldn't depend on model arithmetic (aggregation, pantry
diffing, pricing, purchase-quantity rounding).

**Evaluation.** Would ideally A/B the live agent's recipe selection
against the rule-based rotation for perceived variety and dietary-fit
accuracy, and once real Instacart access lands, track shopping-list →
completed-order conversion as the actual product metric.
