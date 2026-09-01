# Contributing

## Local quality

Follow `README.md` for setup. Before merging:

```bash
pytest tests/ -v
```

Run the primary Streamlit flow when changing UI/orchestration and regenerate/check data when changing recipe/catalog generation.

## Core engineering rules

- Keep shopping-list arithmetic deterministic and tested.
- Keep model/tool behavior separate from pricing/pantry math.
- Do not silently drop unmatched ingredients.
- Preserve explicit review before external action/checkout.
- Do not represent inferred dietary tags as certified allergen facts.
- Keep real pantry and API credentials out of Git.
- Keep the zero-cost demo path functional unless a deliberate product decision changes it.

## Agent changes

For prompts, tools, loop behavior, or model-provider changes:

- test representative constraint combinations;
- verify recipe IDs/claims are grounded in tool results;
- inspect unnecessary/repeated tool calls;
- check clarification behavior;
- record quality/cost/latency trade-offs for material changes.

Do not use ordinary unit-test exact strings as the primary live-agent quality strategy; use structured eval fixtures/criteria.

## Deterministic domain changes

Changes to ingredient aggregation, servings, package yield, pricing, pantry subtraction, or unit parsing require deterministic tests, including edge cases.

## Data changes

Document provenance and generation method. Do not manually edit generated datasets in ways that cannot be reproduced.

For third-party data, preserve required attribution and review licensing before commercialization.

## Pull-request checklist

- [ ] Deterministic tests pass.
- [ ] Agent/tool claims remain grounded.
- [ ] Dietary limitations are not overstated.
- [ ] Unmatched ingredients remain visible.
- [ ] No real pantry data or secrets are committed.
- [ ] Checkout remains review/confirmation based.
- [ ] Third-party licensing/attribution implications are understood.
- [ ] Relevant product/architecture/roadmap docs are updated.

## Review priority

1. dietary/user safety and secrets;
2. deterministic shopping-list correctness;
3. tool/data grounding;
4. agent quality/cost;
5. data provenance;
6. product usability;
7. presentation.
