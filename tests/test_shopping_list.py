import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.recipes import load_recipes
from agent.shopping_list import build_shopping_list


def test_shopping_list_excludes_pantry_staples():
    recipes = load_recipes()
    by_id = {r.recipe_id: r for r in recipes}
    plan = [{"recipe_id": 1, "servings": 4}]  # Weeknight Chicken Stir-Fry uses vegetable oil (pantry staple)
    result = build_shopping_list(plan, by_id, pantry_items=[])
    names = [i["product_name"] for i in result["shopping_list"]]
    assert "Vegetable Oil" not in names
    assert any("pantry staple" in item for item in result["already_have"])


def test_shopping_list_skips_items_already_in_pantry():
    recipes = load_recipes()
    by_id = {r.recipe_id: r for r in recipes}
    plan = [{"recipe_id": 2, "servings": 4}]  # Spaghetti Marinara
    result = build_shopping_list(plan, by_id, pantry_items=["garlic"])
    names = [i["product_name"] for i in result["shopping_list"]]
    assert "Garlic" not in names
    assert "Garlic" in result["already_have"]


def test_shopping_list_aggregates_across_recipes():
    recipes = load_recipes()
    by_id = {r.recipe_id: r for r in recipes}
    # Both use garlic and rice — should appear once each, combined quantity.
    plan = [{"recipe_id": 1, "servings": 4}, {"recipe_id": 7, "servings": 4}]
    result = build_shopping_list(plan, by_id, pantry_items=[])
    garlic_entries = [i for i in result["shopping_list"] if i["product_name"] == "Garlic"]
    assert len(garlic_entries) == 1
    assert set(garlic_entries[0]["from_recipes"]) == {"Weeknight Chicken Stir-Fry", "Beef & Broccoli"}


def test_shopping_list_does_not_overbuy_by_recipe_unit():
    # Regression guard: recipe units (cups, cloves) must not be treated as
    # a 1:1 purchase count against catalog package units.
    recipes = load_recipes()
    by_id = {r.recipe_id: r for r in recipes}
    plan = [{"recipe_id": 6, "servings": 4}]  # Chickpea & Spinach Curry: 1.5 cups rice
    result = build_shopping_list(plan, by_id, pantry_items=[])
    rice = next(i for i in result["shopping_list"] if i["product_name"] == "Long Grain White Rice")
    assert rice["units_to_buy"] == 1


def test_shopping_list_total_is_sum_of_line_items():
    recipes = load_recipes()
    by_id = {r.recipe_id: r for r in recipes}
    plan = [{"recipe_id": 3, "servings": 4}]  # Black Bean Tacos
    result = build_shopping_list(plan, by_id, pantry_items=[])
    expected = round(sum(i["estimated_price"] for i in result["shopping_list"]), 2)
    assert result["estimated_total"] == expected
