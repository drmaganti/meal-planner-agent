"""Loads data/recipes.csv and matches ingredients to the product catalog."""

import csv
import json
import os
from dataclasses import dataclass, field

from agent.catalog import Product, load_catalog

RECIPES_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "recipes.csv")


@dataclass
class Ingredient:
    name: str
    quantity: float
    unit: str
    pantry_staple: bool = False


@dataclass
class Recipe:
    recipe_id: int
    name: str
    cuisine: str
    dietary_tags: list[str]
    servings_base: int
    prep_minutes: int
    ingredients: list[Ingredient] = field(default_factory=list)


def load_recipes(path: str = RECIPES_PATH) -> list[Recipe]:
    recipes = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ingredients = [
                Ingredient(**ing) for ing in json.loads(row["ingredients_json"])
            ]
            recipes.append(Recipe(
                recipe_id=int(row["recipe_id"]),
                name=row["name"],
                cuisine=row["cuisine"],
                dietary_tags=[t for t in row["dietary_tags"].split(",") if t],
                servings_base=int(row["servings_base"]),
                prep_minutes=int(row["prep_minutes"]),
                ingredients=ingredients,
            ))
    return recipes


def search_recipes(
    recipes: list[Recipe],
    cuisine: str | None = None,
    dietary_tags: list[str] | None = None,
    max_prep_minutes: int | None = None,
    exclude_ingredients: list[str] | None = None,
) -> list[Recipe]:
    """Filter recipes by cuisine, required dietary tags, prep time, and
    excluded ingredient keywords (e.g. allergens)."""
    results = recipes
    if cuisine:
        results = [r for r in results if r.cuisine.lower() == cuisine.lower()]
    if dietary_tags:
        wanted = {t.lower() for t in dietary_tags}
        results = [r for r in results if wanted.issubset({t.lower() for t in r.dietary_tags})]
    if max_prep_minutes:
        results = [r for r in results if r.prep_minutes <= max_prep_minutes]
    if exclude_ingredients:
        excl = [e.lower() for e in exclude_ingredients]
        results = [
            r for r in results
            if not any(e in ing.name.lower() for ing in r.ingredients for e in excl)
        ]
    return results


def recipes_as_text(recipes: list[Recipe]) -> str:
    lines = []
    for r in recipes:
        tags = ",".join(r.dietary_tags) or "none"
        lines.append(
            f"id={r.recipe_id} | {r.name} | cuisine={r.cuisine} | "
            f"tags={tags} | {r.prep_minutes}min | serves {r.servings_base}"
        )
    return "\n".join(lines)


def match_ingredient_to_product(ingredient_name: str, products: list[Product]) -> Product | None:
    """Best-effort case-insensitive match of a recipe ingredient name to a
    catalog product. Exact match first, then substring match either way."""
    name_lower = ingredient_name.lower()
    for p in products:
        if p.product_name.lower() == name_lower:
            return p
    for p in products:
        if name_lower in p.product_name.lower() or p.product_name.lower() in name_lower:
            return p
    return None


if __name__ == "__main__":
    recipes = load_recipes()
    products = load_catalog()
    unmatched = []
    for r in recipes:
        for ing in r.ingredients:
            if ing.pantry_staple:
                continue
            if match_ingredient_to_product(ing.name, products) is None:
                unmatched.append((r.name, ing.name))
    if unmatched:
        print("Unmatched ingredients (won't be priced in shopping lists):")
        for recipe_name, ing_name in unmatched:
            print(f"  {recipe_name}: {ing_name}")
    else:
        print(f"All ingredients across {len(recipes)} recipes matched the catalog.")
