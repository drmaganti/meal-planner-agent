"""
Fetches real recipes from TheMealDB and writes data/recipes.csv in the
exact same schema the hand-authored version used — so nothing
downstream (agent/recipes.py, the shopping list builder, the agent
tools) needs to change.

NOT run by the app or by CI — this is a manual/periodic data-refresh
script, because it depends on a live third-party API. Run it locally
when you want to refresh the recipe set:

    pip install requests
    python data/fetch_recipes_from_mealdb.py

Raw API responses are cached to data/mealdb_cache/ so re-runs don't
re-hit the API for meals already fetched, and so the source data is
inspectable/reproducible.
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.catalog import load_catalog  # noqa: E402
from agent.mealdb_client import extract_ingredients, filter_by_area, lookup_meal  # noqa: E402
from agent.measure_parser import parse_measure  # noqa: E402
from agent.recipes import match_ingredient_to_product  # noqa: E402

CACHE_DIR = os.path.join(os.path.dirname(__file__), "mealdb_cache")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "recipes.csv")
MAX_PER_CUISINE = 6  # keep the total recipe count manageable

# Our cuisine tags -> TheMealDB area names. "asian" and "mediterranean"
# aren't literal TheMealDB areas, so they're built from several areas.
CUISINE_TO_AREAS = {
    "italian": ["Italian"],
    "mexican": ["Mexican"],
    "asian": ["Chinese", "Japanese", "Thai", "Vietnamese"],
    "indian": ["Indian"],
    "mediterranean": ["Greek", "Moroccan"],
    "american": ["American"],
}

# Ingredient keywords that disqualify a dietary tag if present anywhere
# in the recipe's ingredient list. Heuristic, not a certified allergen
# check — documented as a limitation in the README.
DISQUALIFIES_VEGETARIAN = [
    "chicken", "beef", "pork", "turkey", "lamb", "bacon", "sausage",
    "fish", "shrimp", "prawn", "salmon", "tuna", "anchov", "gelatin",
]
DISQUALIFIES_VEGAN = DISQUALIFIES_VEGETARIAN + [
    "milk", "cheese", "butter", "cream", "yogurt", "yoghurt", "egg", "honey",
]
DISQUALIFIES_GLUTEN_FREE = ["flour", "bread", "pasta", "spaghetti", "noodle", "soy sauce", "breadcrumb"]
DISQUALIFIES_DAIRY_FREE = ["milk", "cheese", "butter", "cream", "yogurt", "yoghurt"]


def infer_dietary_tags(ingredient_names: list[str]) -> list[str]:
    joined = " ".join(ingredient_names).lower()
    tags = []
    if not any(kw in joined for kw in DISQUALIFIES_VEGETARIAN):
        tags.append("vegetarian")
        if not any(kw in joined for kw in DISQUALIFIES_VEGAN):
            tags.append("vegan")
    if not any(kw in joined for kw in DISQUALIFIES_GLUTEN_FREE):
        tags.append("gluten_free")
    if not any(kw in joined for kw in DISQUALIFIES_DAIRY_FREE):
        tags.append("dairy_free")
    return tags


def fetch_and_normalize(output_path: str = OUTPUT_PATH, cache_dir: str = CACHE_DIR):
    rows = []
    recipe_id = 1
    seen_names = set()
    catalog = load_catalog()
    unmatched_report = []

    def cached_lookup(meal_id: str):
        os.makedirs(cache_dir, exist_ok=True)
        cache_path = os.path.join(cache_dir, f"{meal_id}.json")
        if os.path.exists(cache_path):
            with open(cache_path) as f:
                return json.load(f)
        meal = lookup_meal(meal_id)
        if meal:
            with open(cache_path, "w") as f:
                json.dump(meal, f)
        return meal

    for cuisine, areas in CUISINE_TO_AREAS.items():
        collected = 0
        for area in areas:
            if collected >= MAX_PER_CUISINE:
                break
            for entry in filter_by_area(area):
                if collected >= MAX_PER_CUISINE:
                    break
                name = entry["strMeal"]
                if name in seen_names:
                    continue
                meal = cached_lookup(entry["idMeal"])
                if not meal:
                    continue

                raw_ingredients = extract_ingredients(meal)
                if len(raw_ingredients) < 3:
                    continue  # skip sparse/incomplete entries

                ingredients = []
                names_for_tagging = []
                for ing_name, measure in raw_ingredients:
                    quantity, unit = parse_measure(measure)
                    ingredients.append({
                        "name": ing_name,
                        "quantity": quantity,
                        "unit": unit,
                        "pantry_staple": ing_name.lower() in {"salt", "pepper", "water", "olive oil", "vegetable oil"},
                    })
                    names_for_tagging.append(ing_name)
                    if match_ingredient_to_product(ing_name, catalog) is None:
                        unmatched_report.append((name, ing_name))

                rows.append({
                    "recipe_id": recipe_id,
                    "name": name,
                    "cuisine": cuisine,
                    "dietary_tags": ",".join(infer_dietary_tags(names_for_tagging)),
                    "servings_base": 4,  # not provided by TheMealDB — documented assumption
                    "prep_minutes": 30,   # not provided by TheMealDB — documented assumption
                    "ingredients_json": json.dumps(ingredients),
                })
                seen_names.add(name)
                recipe_id += 1
                collected += 1

    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "recipe_id", "name", "cuisine", "dietary_tags", "servings_base",
            "prep_minutes", "ingredients_json",
        ])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} recipes to {output_path}")
    if unmatched_report:
        print(f"\n{len(unmatched_report)} ingredient mentions didn't match the catalog "
              f"(they'll show as 'unmatched' in shopping lists, not silently dropped):")
        for recipe_name, ing_name in unmatched_report[:30]:
            print(f"  {recipe_name}: {ing_name}")
        if len(unmatched_report) > 30:
            print(f"  ... and {len(unmatched_report) - 30} more")

    return rows


if __name__ == "__main__":
    fetch_and_normalize()
