"""
Tests the MealDB fetch/normalize pipeline against mocked API responses
(realistic TheMealDB JSON shapes) rather than the live API — keeps CI
and local test runs from depending on a third-party service, while
still exercising the real parsing and normalization logic.
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from data.fetch_recipes_from_mealdb import fetch_and_normalize, infer_dietary_tags

# Realistic fixture shaped exactly like TheMealDB's real API responses.
FIXTURE_FILTER_ITALIAN = [
    {"strMeal": "Test Margherita Pizza", "idMeal": "90001"},
]
FIXTURE_MEAL_90001 = {
    "idMeal": "90001",
    "strMeal": "Test Margherita Pizza",
    "strArea": "Italian",
    "strCategory": "Vegetarian",
    "strIngredient1": "Flour", "strMeasure1": "2 cups",
    "strIngredient2": "Mozzarella Cheese Ball", "strMeasure2": "1 jar",
    "strIngredient3": "Fresh Basil", "strMeasure3": "1 bunch",
    "strIngredient4": "Roma Tomatoes", "strMeasure4": "3",
    "strIngredient5": "", "strMeasure5": "",
}


def test_infer_dietary_tags_meat_disqualifies_vegetarian():
    tags = infer_dietary_tags(["Chicken Breast", "Rice", "Garlic"])
    assert "vegetarian" not in tags
    assert "vegan" not in tags


def test_infer_dietary_tags_plant_only_is_vegan():
    tags = infer_dietary_tags(["Chickpeas", "Rice", "Garlic", "Onion"])
    assert "vegetarian" in tags
    assert "vegan" in tags


def test_infer_dietary_tags_dairy_disqualifies_vegan_not_vegetarian():
    tags = infer_dietary_tags(["Cheese", "Tomato", "Basil"])
    assert "vegetarian" in tags
    assert "vegan" not in tags
    assert "dairy_free" not in tags


def test_fetch_and_normalize_produces_valid_recipes_csv(monkeypatch):
    def fake_filter_by_area(area):
        return FIXTURE_FILTER_ITALIAN if area == "Italian" else []

    def fake_lookup_meal(meal_id):
        return FIXTURE_MEAL_90001 if meal_id == "90001" else None

    monkeypatch.setattr("data.fetch_recipes_from_mealdb.filter_by_area", fake_filter_by_area)
    monkeypatch.setattr("data.fetch_recipes_from_mealdb.lookup_meal", fake_lookup_meal)

    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, "recipes.csv")
        cache_dir = os.path.join(tmpdir, "cache")

        rows = fetch_and_normalize(output_path=output_path, cache_dir=cache_dir)

        assert any(r["name"] == "Test Margherita Pizza" for r in rows)
        pizza = next(r for r in rows if r["name"] == "Test Margherita Pizza")
        assert pizza["cuisine"] == "italian"

        ingredients = json.loads(pizza["ingredients_json"])
        assert len(ingredients) == 4  # empty 5th slot correctly skipped

        # "1 jar" should parse to (1.0, "jar"), not get mangled.
        mozzarella = next(i for i in ingredients if "Mozzarella" in i["name"])
        assert mozzarella["quantity"] == 1.0
        assert mozzarella["unit"] == "jar"

        # Caching: second call should hit the cache file, not fake_lookup_meal again.
        assert os.path.exists(os.path.join(cache_dir, "90001.json"))
        assert os.path.exists(output_path)
