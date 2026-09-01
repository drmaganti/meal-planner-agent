# Meal Planner Agent Documentation Index

Use the root `README.md` for the detailed walkthrough, setup, data sources, tests, and current limitations.

## Product

- [`PRODUCT.md`](./PRODUCT.md) — user problem, jobs, product principles, success measures, risks
- [`ROADMAP.md`](./ROADMAP.md) — evaluation, data quality, commerce integration, productization priorities

## Engineering

- [`ARCHITECTURE.md`](./ARCHITECTURE.md) — agent/tool loop, deterministic shopping-list boundary, data and integration architecture
- [`../CONTRIBUTING.md`](../CONTRIBUTING.md) — agent/domain/data change standards
- [`../SECURITY.md`](../SECURITY.md) — API keys, pantry/privacy, dietary-safety and external-action controls

## Quality

- `../tests/` — deterministic shopping-list/demo-agent tests
- `../.github/workflows/ci.yml` — automated quality/data checks
- future agent-eval fixtures should live separately from deterministic unit tests

## Core ownership rule

The model owns adaptive recipe search/proposal. Deterministic code owns pantry subtraction, quantity/package math, pricing totals, validation, and the explicit review boundary before any external action.
