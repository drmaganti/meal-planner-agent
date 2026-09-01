# Security and Privacy

## Secrets

Never commit:

- `ANTHROPIC_API_KEY`;
- commerce/retailer API secrets;
- private tokens or passwords;
- user account credentials.

Use environment variables/secret managers. Keep `.env` untracked and `.env.example` sanitized.

## Pantry/preferences data

The current pantry is local single-user JSON and is intentionally gitignored. Do not commit real household pantry/preferences simply to make demos reproducible.

If the app becomes multi-user, pantry, dietary preferences, household data, and saved plans should be stored per authenticated user/household with documented retention/deletion controls.

## Dietary safety

Inferred dietary tags are not certified allergen data. Security/safety messaging must not imply that keyword-based exclusion guarantees a recipe is safe for allergies, intolerances, or medical diets.

For high-risk dietary use, require a better verified data source and explicit product safety review.

## Model/tool boundary

Treat model output as untrusted until validated against known recipe/tool data.

- recipe IDs should come from retrieved records;
- do not let model text directly change shopping-list arithmetic;
- bound tool loops/calls to avoid cost/runaway behavior;
- do not put unnecessary personal data into model prompts.

## Checkout/external actions

No external purchase should occur without clear user review/confirmation. Partner credentials stay server-side. Never expose privileged commerce tokens in a Streamlit/browser client.

## Third-party data

Review licensing/terms for recipe and commerce sources before public/commercial use. Attribution requirements are part of release compliance.

## Logging

Do not log:

- API keys;
- full private pantry/preferences unnecessarily;
- payment credentials;
- model prompts containing sensitive personal data unless explicitly needed for debugging and protected appropriately.

## Dependency and deployment hygiene

- review Python dependency advisories;
- pin/upgrade deliberately;
- keep public demo deployments in zero-cost/demo mode unless live-model spend is intentionally enabled;
- use HTTPS and protected deployment secrets;
- maintain a rollback path.

## Incident response

For exposed keys or household data:

1. rotate/revoke credentials;
2. disable the affected integration/path;
3. determine exposure scope;
4. fix the boundary and add a regression control;
5. remove sensitive material from current source/history where required;
6. document remediation.
