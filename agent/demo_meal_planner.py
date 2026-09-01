"""
Zero-cost demo meal planner. Same ask-then-propose contract as
agent/meal_planner.py's live mode, implemented in plain Python.
"""

import re

from agent.recipes import load_recipes, search_recipes

DIETARY_KEYWORDS = {
    "vegetarian": "vegetarian", "vegan": "vegan",
    "gluten free": "gluten_free", "gluten-free": "gluten_free",
    "dairy free": "dairy_free", "dairy-free": "dairy_free",
}
CUISINE_KEYWORDS = ["italian", "mexican", "asian", "indian", "mediterranean", "american"]
EXCLUDE_KEYWORDS = {
    "shellfish": ["shrimp", "salmon"], "seafood": ["shrimp", "salmon"],
    "peanut": ["peanut"], "nut": ["nuts"], "pork": ["pork", "bacon"],
    "beef": ["beef"], "meat": ["chicken", "beef", "pork", "turkey", "bacon"],
}

DAYS_RE = re.compile(r"\b(\d+)\s*(day|days|night|nights)\b")
PEOPLE_RE = re.compile(r"\b(\d+)\s*(people|person|of us)\b")


def _extract_days(text: str):
    match = DAYS_RE.search(text.lower())
    if match:
        return int(match.group(1))
    if "week" in text.lower():
        return 7
    return None


def _extract_people(text: str):
    match = PEOPLE_RE.search(text.lower())
    return int(match.group(1)) if match else None


def _extract_dietary_tags(text: str) -> list[str]:
    lowered = text.lower()
    return [tag for kw, tag in DIETARY_KEYWORDS.items() if kw in lowered]


def _extract_cuisines(text: str) -> list[str]:
    lowered = text.lower()
    return [c for c in CUISINE_KEYWORDS if c in lowered]


def _extract_exclusions(text: str) -> list[str]:
    lowered = text.lower()
    excluded = []
    for trigger, words in EXCLUDE_KEYWORDS.items():
        if trigger in lowered:
            excluded.extend(words)
    return excluded


def run_demo_meal_planner_turn(conversation_history: list[dict]):
    all_text = " ".join(m["content"] for m in conversation_history if m["role"] == "user")

    days = _extract_days(all_text)
    people = _extract_people(all_text)
    already_asked_days = any(
        m["role"] == "assistant" and "how many days" in m["content"].lower()
        for m in conversation_history
    )
    already_asked_people = any(
        m["role"] == "assistant" and "how many people" in m["content"].lower()
        for m in conversation_history
    )

    if days is None and not already_asked_days:
        return {"type": "question", "text": "How many days would you like meals planned for?"}
    days = days or 5

    if people is None and not already_asked_people:
        return {"type": "question", "text": "Got it — and how many people are you cooking for?"}
    people = people or 2

    dietary_tags = _extract_dietary_tags(all_text)
    cuisines = _extract_cuisines(all_text)
    exclusions = _extract_exclusions(all_text)

    recipes = load_recipes()
    candidates = search_recipes(
        recipes,
        dietary_tags=dietary_tags or None,
        exclude_ingredients=exclusions or None,
    )
    if not candidates:
        # Loosen dietary filter if it eliminated everything, rather than
        # silently returning nothing.
        candidates = search_recipes(recipes, exclude_ingredients=exclusions or None)

    if cuisines:
        preferred = [r for r in candidates if r.cuisine in cuisines]
        others = [r for r in candidates if r.cuisine not in cuisines]
    else:
        preferred, others = candidates, []

    pool = preferred + others
    if not pool:
        return {
            "type": "text",
            "text": "I couldn't find recipes matching all of those restrictions together — "
                    "could you loosen one of them?",
        }

    plan_days = []
    used_recently = []
    for i in range(days):
        # Rotate through the pool avoiding immediate repeats where possible.
        available = [r for r in pool if r.recipe_id not in used_recently[-3:]] or pool
        recipe = available[i % len(available)]
        plan_days.append({
            "day_label": f"Day {i + 1}",
            "recipe_id": recipe.recipe_id,
            "servings": people,
        })
        used_recently.append(recipe.recipe_id)

    cuisine_phrase = "your preferred cuisines" if cuisines else "a mix of cuisines"
    rationale_parts = [
        f"Here's a {days}-day plan for {people} people, drawing from {cuisine_phrase} for variety."
    ]
    if dietary_tags:
        rationale_parts.append(f"Kept everything {', '.join(dietary_tags)}.")
    if exclusions:
        rationale_parts.append(f"Avoided anything matching: {', '.join(sorted(set(exclusions)))}.")
    rationale_parts.append(
        "(Zero-cost demo mode — recipes picked by rule-based rotation, not live "
        "reasoning. Switch to live mode to see the agent search and reason over options.)"
    )

    return {
        "type": "plan",
        "days": plan_days,
        "rationale": " ".join(rationale_parts),
        "recipes_by_id": {r.recipe_id: r for r in recipes},
    }
