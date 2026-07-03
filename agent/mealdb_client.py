"""
Thin client for TheMealDB (https://www.themealdb.com/api.php).

Free, no signup, test key "1" baked into the URL path per their docs.
Attribution required per their terms — see README.

Endpoints used:
  filter.php?a={area}      -> list of {idMeal, strMeal} for a cuisine
  filter.php?c={category}  -> list of {idMeal, strMeal} for a category
                               (used for Vegetarian / Vegan tagging)
  lookup.php?i={id}        -> full meal detail: strIngredient1-20,
                               strMeasure1-20, strArea, strCategory,
                               strInstructions, etc.

This module only talks to the network when called directly (or via
data/fetch_recipes_from_mealdb.py) — it is NOT invoked by the app or by
CI, since it depends on a live third-party service and shouldn't be a
runtime dependency of the deployed app.
"""

import time

import requests

BASE_URL = "https://www.themealdb.com/api/json/v1/1"
REQUEST_DELAY_SECONDS = 0.3  # be a polite citizen of a free public API


def filter_by_area(area: str) -> list[dict]:
    resp = requests.get(f"{BASE_URL}/filter.php", params={"a": area}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data.get("meals") or []


def filter_by_category(category: str) -> list[dict]:
    resp = requests.get(f"{BASE_URL}/filter.php", params={"c": category}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data.get("meals") or []


def lookup_meal(meal_id: str) -> dict | None:
    resp = requests.get(f"{BASE_URL}/lookup.php", params={"i": meal_id}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    meals = data.get("meals")
    if not meals or meals == "Invalid ID":
        return None
    time.sleep(REQUEST_DELAY_SECONDS)
    return meals[0]


def extract_ingredients(meal: dict) -> list[tuple[str, str]]:
    """Returns [(ingredient_name, measure_string), ...] from a lookup.php
    meal record, skipping empty slots. TheMealDB stores up to 20 numbered
    ingredient/measure field pairs."""
    pairs = []
    for i in range(1, 21):
        name = (meal.get(f"strIngredient{i}") or "").strip()
        measure = (meal.get(f"strMeasure{i}") or "").strip()
        if name:
            pairs.append((name, measure))
    return pairs
