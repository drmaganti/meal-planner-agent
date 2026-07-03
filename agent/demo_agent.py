"""
Zero-cost demo agent.

Mirrors the same conversational contract as agent.core.run_turn
(ask a clarifying question, then propose_cart) but uses no LLM calls at
all — pure Python heuristics over the catalog. This is what runs by
default on the public-facing deployment so the portfolio link never
generates API spend, no matter how many people click it.

Swap to the real agent (agent/core.py) by setting ANTHROPIC_API_KEY and
switching the mode toggle in the sidebar — costs a few cents per message,
under your control, for live interview demos.
"""

import re

from agent.catalog import load_catalog

EXCLUDE_KEYWORDS = {
    "shellfish": ["shrimp", "salmon"],
    "seafood": ["shrimp", "salmon"],
    "meat": ["chicken", "beef", "pork", "turkey", "bacon"],
    "vegetarian": ["chicken", "beef", "pork", "turkey", "bacon", "salmon", "shrimp"],
    "vegan": ["chicken", "beef", "pork", "turkey", "bacon", "salmon", "shrimp",
              "milk", "cheese", "yogurt", "butter", "eggs"],
    "dairy": ["milk", "cheese", "yogurt", "butter"],
    "gluten": ["bread", "pasta", "tortilla", "crackers", "spaghetti", "penne"],
}

BUDGET_RE = re.compile(r"\$?\s?(\d+(?:\.\d{1,2})?)")


def _extract_budget(text: str):
    if "$" not in text and "budget" not in text.lower() and "dollar" not in text.lower() and "buck" not in text.lower():
        return None
    match = BUDGET_RE.search(text)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def _extract_exclusions(all_text: str) -> set[str]:
    excluded = set()
    lowered = all_text.lower()
    for trigger, words in EXCLUDE_KEYWORDS.items():
        if trigger in lowered:
            excluded.update(words)
    return excluded


def _mentions_occasion_or_people(all_text: str) -> bool:
    lowered = all_text.lower()
    people_signal = bool(re.search(r"\b(\d+)\s*(people|person|of us)\b", lowered))
    occasion_words = ["dinner", "breakfast", "lunch", "meal", "snack", "party", "tonight", "week"]
    occasion_signal = any(w in lowered for w in occasion_words)
    return people_signal or occasion_signal


def run_demo_turn(conversation_history: list[dict], budget: float | None = None):
    """Same return contract as agent.core.run_turn, zero API calls."""
    all_text = " ".join(m["content"] for m in conversation_history if m["role"] == "user")

    detected_budget = budget or _extract_budget(all_text)
    already_asked_occasion = any(
        m["role"] == "assistant" and "many people" in m["content"].lower()
        for m in conversation_history
    )

    if detected_budget is None:
        return {"type": "question", "text": "Happy to help! What's your budget for this shop?"}

    if not _mentions_occasion_or_people(all_text) and not already_asked_occasion:
        return {
            "type": "question",
            "text": "Got it — and what are you making, and for how many people, "
                    "so I can size the cart right?",
        }

    return _build_demo_cart(all_text, detected_budget)


def _build_demo_cart(all_text: str, budget: float):
    products = load_catalog()
    excluded_words = _extract_exclusions(all_text)

    candidates = [
        p for p in products
        if not any(w in p.product_name.lower() for w in excluded_words)
    ]

    # Simple meal-completeness heuristic: try to cover protein, veg, carb,
    # then fill remaining budget with the best-value remaining items.
    buckets = {
        "protein": [p for p in candidates if p.department == "meat seafood" or p.aisle == "eggs"],
        "veg": [p for p in candidates if p.aisle in ("fresh vegetables", "frozen produce")],
        "carb": [p for p in candidates if p.aisle in ("pasta", "rice grains", "bread")],
    }
    for bucket in buckets.values():
        bucket.sort(key=lambda p: p.price)

    chosen = []
    total = 0.0
    dropped_categories = []
    used_aisles = set()

    for label, bucket in buckets.items():
        if not bucket:
            continue
        pick = bucket[0]
        if total + pick.price <= budget:
            chosen.append(pick)
            total += pick.price
            used_aisles.add(pick.aisle)
        else:
            dropped_categories.append(label)

    # Fill remaining budget with a SMALL number of complementary items,
    # preferring aisles not already represented so the cart doesn't turn
    # into "five kinds of cheap produce."
    remaining = sorted(
        [p for p in candidates if p not in chosen],
        key=lambda p: (p.aisle in used_aisles, p.price),
    )
    max_extras = 8
    extras_added = 0
    for p in remaining:
        if extras_added >= max_extras or total >= budget * 0.95:
            break
        if total + p.price <= budget:
            chosen.append(p)
            total += p.price
            used_aisles.add(p.aisle)
            extras_added += 1

    priced_items = [{
        "product_id": p.product_id,
        "product_name": p.product_name,
        "department": p.department,
        "aisle": p.aisle,
        "unit_price": p.price,
        "quantity": 1,
        "line_total": p.price,
    } for p in chosen]

    total = round(sum(i["line_total"] for i in priced_items), 2)

    rationale_parts = [
        f"Here's a cart covering the basics for about ${total:.2f} of your ${budget:.2f} budget."
    ]
    if excluded_words:
        rationale_parts.append(
            f"I kept it clear of anything matching: {', '.join(sorted(excluded_words))}."
        )
    if dropped_categories:
        rationale_parts.append(
            f"Couldn't fit a dedicated {', '.join(dropped_categories)} pick and stay in budget, "
            "so I prioritized the categories that fit."
        )
    rationale_parts.append(
        "(Running in zero-cost demo mode — this cart comes from rule-based logic, not a live "
        "Claude call. Switch to live mode in the sidebar to see the LLM reasoning version.)"
    )

    return {
        "type": "cart",
        "items": priced_items,
        "total": total,
        "rationale": " ".join(rationale_parts),
        "errors": [],
        "budget": budget,
    }
