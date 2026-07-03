"""
Pantry inventory, persisted to a local JSON file.

Assumption: since this is a personal single-user tool (not a multi-user
product), pantry contents persist across sessions in a local JSON file
rather than requiring the user to re-list what they have every time.
This can be swapped for a proper per-user store later without touching
the calling code — the interface is just get/set on a list of names.
"""

import json
import os

PANTRY_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "pantry.json")


def load_pantry(path: str = PANTRY_PATH) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return json.load(f)


def save_pantry(items: list[str], path: str = PANTRY_PATH) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(sorted(set(items)), f, indent=2)


def add_items(items: list[str], path: str = PANTRY_PATH) -> list[str]:
    current = set(load_pantry(path))
    current.update(i.strip() for i in items if i.strip())
    save_pantry(list(current), path)
    return sorted(current)


def remove_items(items: list[str], path: str = PANTRY_PATH) -> list[str]:
    current = set(load_pantry(path))
    to_remove = {i.strip().lower() for i in items}
    current = {i for i in current if i.lower() not in to_remove}
    save_pantry(list(current), path)
    return sorted(current)


def has_ingredient(ingredient_name: str, pantry_items: list[str]) -> bool:
    """Loose match: pantry item name appears in or matches the ingredient name."""
    name_lower = ingredient_name.lower()
    for item in pantry_items:
        item_lower = item.lower()
        if item_lower == name_lower or item_lower in name_lower or name_lower in item_lower:
            return True
    return False
