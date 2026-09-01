# Product Definition — Meal Planner & Shopping List Agent

## Product statement

The Meal Planner Agent helps a household turn dietary constraints, cuisine preferences, household size, and pantry state into a reviewable meal plan and a priced shopping list.

The core product contract is:

```text
constraints/preferences
      ↓
agent searches recipes
      ↓
reviewable meal plan
      ↓
deterministic pantry diff + shopping-list math
      ↓
review
      ↓
mock/partner checkout handoff
```

The agent chooses *what to propose*; deterministic code owns quantities, pantry subtraction, package math, and pricing.

## Primary user

A household meal planner who wants less repetitive planning work while retaining control over:

- dietary restrictions;
- cuisine preferences;
- number of days/meals;
- household size;
- pantry contents;
- final shopping list and spend.

## Jobs to be done

1. **Tell you my constraints once.** Avoid manually searching recipes one by one.
2. **Give me a coherent plan.** Choose meals that fit the request and actual recipe data.
3. **Let me revise before committing.** A user should be able to reject or change the plan.
4. **Use what I already have.** Pantry items should reduce the shopping list.
5. **Make quantities understandable.** Aggregate ingredients across meals and convert them into purchasable quantities transparently.
6. **Review before purchase.** Never silently place an order from an AI-generated plan.

## Product principles

### Human approval before external action

Meal planning can be agentic; purchasing should remain explicitly reviewed and confirmed.

### Deterministic math

Ingredient aggregation, pantry subtraction, package quantities, and totals belong in ordinary code rather than probabilistic model output.

### Tool use must add value

The model may call recipe search repeatedly based on returned results. Agentic behavior is justified when the model needs information before deciding, not simply to force structured JSON.

### Constraints are safety-relevant

Dietary tags inferred from recipe text are not certified allergen information. The product must not imply medical/allergen guarantees it cannot support.

### Clear simulation boundaries

Mock checkout, synthetic catalog data, inferred tags, and heuristic measure parsing should be visibly labeled rather than presented as production integrations.

## Current scope

- conversational meal-planning loop;
- real recipe search/tool use;
- plan review/refinement;
- local pantry persistence;
- deterministic shopping-list builder;
- synthetic product pricing/catalog;
- real-recipe import pipeline from TheMealDB;
- zero-cost deterministic demo mode;
- simulated final order step;
- earlier budget-cart PoC retained for comparison/history.

## Success measures

### User value

- time from request to accepted meal plan;
- plan acceptance versus refinement rate;
- shopping-list completion rate;
- pantry items correctly excluded;
- unmatched-ingredient rate;
- user-rated plan relevance/variety;
- review-to-checkout-handoff completion if a real partner integration is added.

### Agent quality

- dietary/preference constraint satisfaction;
- recipe IDs actually exist in retrieved data;
- unnecessary/redundant tool-call rate;
- plan diversity/repetition rate;
- clarifying-question appropriateness.

### Deterministic quality

- shopping-list arithmetic test pass rate;
- unmatched/unit-parse rate;
- package-yield error rate;
- total-price reproducibility.

## Non-goals

- certified allergen/medical dietary advice;
- autonomous checkout without user review;
- pretending synthetic prices are live retailer inventory;
- using an LLM for arithmetic that deterministic code can do correctly;
- multi-user household/account infrastructure before single-user value is proven.

## Key risks

- inferred dietary tags can miss allergens or ambiguous ingredients;
- recipe measure parsing is heuristic;
- synthetic catalog prices can create false expectations;
- pantry data is local and single-user;
- model behavior can vary across calls/model versions;
- third-party recipe/commerce APIs can change terms or availability.

## Product decision rule

Use AI for search, choice, adaptation, and conversation. Use deterministic software for arithmetic, validation, persistence rules, and irreversible actions.
