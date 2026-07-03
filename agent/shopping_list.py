"""
Builds a priced, pantry-aware shopping list from a meal plan.

Deliberately deterministic (no LLM) — same "model proposes, code
disposes" pattern as the budget cart validator. The model picks recipes;
plain Python does the arithmetic of scaling servings, aggregating
duplicate ingredients across meals, subtracting what's already in the
pantry, and pricing the rest against the catalog.
"""

from collections import defaultdict
from math import ceil

from agent.catalog import load_catalog
from agent.pantry import has_ingredient
from agent.recipes import Recipe, match_ingredient_to_product

# Rough "how many recipe-units come in one purchased package" table.
# This is a heuristic, not real unit conversion — it exists because a
# recipe says "3 cloves garlic" but the catalog sells garlic as one
# 3-count package, and without this, the naive approach buys one whole
# package per clove needed. Documented as a known limitation: a real
# version would use per-product package-size metadata instead of a
# flat lookup by unit name.
PACKAGE_YIELD = {
    "clove": 3,
    "cup": 4,
    "tbsp": 16,
    "tsp": 48,
}

# Units where the recipe quantity IS essentially the purchase count
# (a can, a bunch, a loaf, "each" item) — no conversion needed.
DIRECT_UNITS = {
    "each", "lb", "can", "15oz can", "14.5oz can", "jar", "box",
    "16oz box", "24oz jar", "bag", "16oz bag", "pack", "12oz pack",
    "bunch", "packet", "loaf", "dozen", "8oz", "6oz", "5oz bag",
    "32oz tub", "10ct pack",
}


def _units_to_buy(quantity_needed: float, unit: str) -> int:
    if unit in PACKAGE_YIELD:
        return max(1, ceil(quantity_needed / PACKAGE_YIELD[unit]))
    # Default: treat the recipe quantity as approximately the purchase
    # count (reasonable for cans, "each" items, bunches, packs).
    return max(1, ceil(quantity_needed))


def build_shopping_list(
    meal_plan: list[dict],
    recipes_by_id: dict[int, Recipe],
    pantry_items: list[str],
):
    """
    meal_plan: [{"recipe_id": int, "servings": int}, ...]
    Returns: {
        "shopping_list": [ {product_name, department, aisle, total_quantity,
                             unit, estimated_price, from_recipes: [...] } ],
        "already_have": [ingredient names skipped because pantry covers them],
        "unmatched": [ingredient names with no catalog match, still listed
                       unpriced so nothing silently disappears],
        "estimated_total": float,
        "recipes_used": [recipe names],
    }
    """
    products = load_catalog()
    aggregated: dict[str, dict] = defaultdict(lambda: {
        "quantity": 0.0, "unit": None, "from_recipes": [], "pantry_staple": False,
    })

    recipe_names = []
    for entry in meal_plan:
        recipe = recipes_by_id.get(entry["recipe_id"])
        if recipe is None:
            continue
        recipe_names.append(recipe.name)
        scale = entry.get("servings", recipe.servings_base) / recipe.servings_base
        for ing in recipe.ingredients:
            key = ing.name.lower()
            agg = aggregated[key]
            agg["display_name"] = ing.name
            agg["quantity"] += ing.quantity * scale
            agg["unit"] = agg["unit"] or ing.unit
            agg["pantry_staple"] = agg["pantry_staple"] or ing.pantry_staple
            if recipe.name not in agg["from_recipes"]:
                agg["from_recipes"].append(recipe.name)

    shopping_list = []
    already_have = []
    unmatched = []
    total = 0.0

    for key, agg in aggregated.items():
        name = agg["display_name"]

        if agg["pantry_staple"]:
            already_have.append(f"{name} (pantry staple, assumed on hand)")
            continue

        if has_ingredient(name, pantry_items):
            already_have.append(name)
            continue

        product = match_ingredient_to_product(name, products)
        if product is None:
            unmatched.append(name)
            continue

        # Package-yield-aware purchase count (see PACKAGE_YIELD above) —
        # avoids buying one whole bag of rice per cup needed.
        units_to_buy = _units_to_buy(agg["quantity"], agg["unit"])
        line_price = round(product.price * units_to_buy, 2)
        total += line_price

        shopping_list.append({
            "product_name": product.product_name,
            "department": product.department,
            "aisle": product.aisle,
            "quantity_needed": round(agg["quantity"], 2),
            "unit": agg["unit"],
            "units_to_buy": units_to_buy,
            "unit_price": product.price,
            "estimated_price": line_price,
            "from_recipes": agg["from_recipes"],
        })

    shopping_list.sort(key=lambda x: (x["department"], x["aisle"]))

    return {
        "shopping_list": shopping_list,
        "already_have": sorted(already_have),
        "unmatched": sorted(unmatched),
        "estimated_total": round(total, 2),
        "recipes_used": recipe_names,
    }
