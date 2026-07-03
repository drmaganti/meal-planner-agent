"""
Generates data/recipes.csv — a small synthetic recipe database.

Ingredient names are matched against data/catalog.csv by product_name
(case-insensitive substring match) at shopping-list-build time. A few
ingredients (salt, pepper, olive oil, water) are marked as
"pantry_staple" and assumed to usually be on hand — they're excluded
from shopping lists by default since they're rarely the reason someone
needs to shop.
"""

import csv

RECIPES = [
    {
        "name": "Weeknight Chicken Stir-Fry",
        "cuisine": "asian",
        "dietary_tags": [],
        "servings_base": 4,
        "prep_minutes": 25,
        "ingredients": [
            ("Boneless Chicken Breast", 1.0, "lb"),
            ("Broccoli Crown", 1, "each"),
            ("Bell Pepper", 2, "each"),
            ("Garlic", 3, "clove"),
            ("Long Grain White Rice", 1.5, "cup"),
            ("Vegetable Oil", 2, "tbsp", "pantry_staple"),
        ],
    },
    {
        "name": "Spaghetti Marinara",
        "cuisine": "italian",
        "dietary_tags": ["vegetarian"],
        "servings_base": 4,
        "prep_minutes": 20,
        "ingredients": [
            ("Spaghetti", 1, "16oz box"),
            ("Marinara Pasta Sauce", 1, "24oz jar"),
            ("Parmesan Cheese Grated", 0.25, "cup"),
            ("Fresh Basil", 1, "bunch"),
            ("Garlic", 2, "clove"),
        ],
    },
    {
        "name": "Black Bean Tacos",
        "cuisine": "mexican",
        "dietary_tags": ["vegetarian", "vegan"],
        "servings_base": 4,
        "prep_minutes": 20,
        "ingredients": [
            ("Black Beans", 2, "15oz can"),
            ("Flour Tortillas", 1, "10ct pack"),
            ("Roma Tomatoes", 2, "each"),
            ("Yellow Onion", 1, "each"),
            ("Fresh Cilantro", 1, "bunch"),
            ("Limes", 2, "each"),
            ("Taco Seasoning", 1, "packet"),
        ],
    },
    {
        "name": "Chicken Fajita Bowl",
        "cuisine": "mexican",
        "dietary_tags": ["gluten_free"],
        "servings_base": 4,
        "prep_minutes": 30,
        "ingredients": [
            ("Boneless Chicken Breast", 1.25, "lb"),
            ("Bell Pepper", 2, "each"),
            ("Yellow Onion", 1, "each"),
            ("Long Grain White Rice", 1, "cup"),
            ("Taco Seasoning", 1, "packet"),
            ("Limes", 1, "each"),
        ],
    },
    {
        "name": "Salmon with Roasted Vegetables",
        "cuisine": "mediterranean",
        "dietary_tags": ["gluten_free", "dairy_free"],
        "servings_base": 4,
        "prep_minutes": 35,
        "ingredients": [
            ("Atlantic Salmon Fillet", 1.25, "lb"),
            ("Zucchini", 2, "each"),
            ("Roma Tomatoes", 3, "each"),
            ("Olive Oil", 3, "tbsp", "pantry_staple"),
            ("Lemons", 1, "each"),
            ("Fresh Parsley", 1, "bunch"),
        ],
    },
    {
        "name": "Chickpea & Spinach Curry",
        "cuisine": "indian",
        "dietary_tags": ["vegetarian", "vegan", "gluten_free"],
        "servings_base": 4,
        "prep_minutes": 30,
        "ingredients": [
            ("Chickpeas", 2, "15oz can"),
            ("Organic Baby Spinach", 1, "5oz bag"),
            ("Yellow Onion", 1, "each"),
            ("Garlic", 3, "clove"),
            ("Diced Tomatoes", 1, "14.5oz can"),
            ("Long Grain White Rice", 1.5, "cup"),
        ],
    },
    {
        "name": "Beef & Broccoli",
        "cuisine": "asian",
        "dietary_tags": ["dairy_free"],
        "servings_base": 4,
        "prep_minutes": 30,
        "ingredients": [
            ("Ground Beef 80/20", 1, "lb"),
            ("Broccoli Crown", 2, "each"),
            ("Garlic", 2, "clove"),
            ("Long Grain White Rice", 1.5, "cup"),
            ("Vegetable Oil", 2, "tbsp", "pantry_staple"),
        ],
    },
    {
        "name": "Margherita-Style Pasta",
        "cuisine": "italian",
        "dietary_tags": ["vegetarian"],
        "servings_base": 4,
        "prep_minutes": 20,
        "ingredients": [
            ("Penne Pasta", 1, "16oz box"),
            ("Diced Tomatoes", 2, "14.5oz can"),
            ("Mozzarella Cheese Ball", 1, "8oz"),
            ("Fresh Basil", 1, "bunch"),
            ("Garlic", 2, "clove"),
        ],
    },
    {
        "name": "Turkey Taco Skillet",
        "cuisine": "mexican",
        "dietary_tags": ["gluten_free"],
        "servings_base": 4,
        "prep_minutes": 25,
        "ingredients": [
            ("Ground Turkey", 1, "lb"),
            ("Black Beans", 1, "15oz can"),
            ("Corn", 1, "15oz can"),
            ("Taco Seasoning", 1, "packet"),
            ("Shredded Mexican Cheese Blend", 0.5, "cup"),
        ],
    },
    {
        "name": "Shrimp & Vegetable Skewers",
        "cuisine": "mediterranean",
        "dietary_tags": ["gluten_free", "dairy_free"],
        "servings_base": 4,
        "prep_minutes": 25,
        "ingredients": [
            ("Large Shrimp Peeled", 1, "lb"),
            ("Zucchini", 2, "each"),
            ("Bell Pepper", 2, "each"),
            ("Olive Oil", 2, "tbsp", "pantry_staple"),
            ("Lemons", 1, "each"),
        ],
    },
    {
        "name": "Vegetable Fried Rice",
        "cuisine": "asian",
        "dietary_tags": ["vegetarian", "vegan", "dairy_free"],
        "servings_base": 4,
        "prep_minutes": 20,
        "ingredients": [
            ("Long Grain White Rice", 2, "cup"),
            ("Frozen Mixed Vegetables", 1, "16oz bag"),
            ("Large Grade A Eggs", 2, "each"),
            ("Garlic", 2, "clove"),
            ("Vegetable Oil", 2, "tbsp", "pantry_staple"),
        ],
    },
    {
        "name": "Pork Chops with Roasted Potatoes",
        "cuisine": "american",
        "dietary_tags": ["gluten_free", "dairy_free"],
        "servings_base": 4,
        "prep_minutes": 40,
        "ingredients": [
            ("Pork Chops", 1.25, "lb"),
            ("Russet Potato", 1.5, "lb"),
            ("Yellow Onion", 1, "each"),
            ("Olive Oil", 2, "tbsp", "pantry_staple"),
            ("Fresh Parsley", 1, "bunch"),
        ],
    },
    {
        "name": "Classic BLT",
        "cuisine": "american",
        "dietary_tags": [],
        "servings_base": 4,
        "prep_minutes": 15,
        "ingredients": [
            ("Bacon", 1, "12oz pack"),
            ("White Sandwich Bread", 1, "loaf"),
            ("Roma Tomatoes", 2, "each"),
            ("Organic Baby Spinach", 1, "5oz bag"),
        ],
    },
    {
        "name": "Greek Yogurt Parfait",
        "cuisine": "mediterranean",
        "dietary_tags": ["vegetarian", "gluten_free"],
        "servings_base": 4,
        "prep_minutes": 10,
        "ingredients": [
            ("Plain Greek Yogurt", 1, "32oz tub"),
            ("Blueberries", 1, "6oz"),
            ("Strawberries", 1, "16oz"),
            ("Mixed Nuts", 0.5, "cup"),
        ],
    },
    {
        "name": "Veggie Scramble",
        "cuisine": "american",
        "dietary_tags": ["vegetarian", "gluten_free"],
        "servings_base": 4,
        "prep_minutes": 15,
        "ingredients": [
            ("Large Grade A Eggs", 8, "each"),
            ("Bell Pepper", 1, "each"),
            ("Yellow Onion", 1, "each"),
            ("Shredded Mexican Cheese Blend", 0.5, "cup"),
            ("Organic Baby Spinach", 1, "5oz bag"),
        ],
    },
    {
        "name": "Butter Chicken (Weeknight Version)",
        "cuisine": "indian",
        "dietary_tags": ["gluten_free"],
        "servings_base": 4,
        "prep_minutes": 35,
        "ingredients": [
            ("Chicken Thighs", 1.25, "lb"),
            ("Diced Tomatoes", 1, "14.5oz can"),
            ("Salted Butter", 2, "tbsp"),
            ("Yellow Onion", 1, "each"),
            ("Garlic", 3, "clove"),
            ("Long Grain White Rice", 1.5, "cup"),
        ],
    },
    {
        "name": "Caprese Zucchini Boats",
        "cuisine": "italian",
        "dietary_tags": ["vegetarian", "gluten_free"],
        "servings_base": 4,
        "prep_minutes": 25,
        "ingredients": [
            ("Zucchini", 4, "each"),
            ("Roma Tomatoes", 3, "each"),
            ("Mozzarella Cheese Ball", 1, "8oz"),
            ("Fresh Basil", 1, "bunch"),
            ("Olive Oil", 2, "tbsp", "pantry_staple"),
        ],
    },
    {
        "name": "Sheet-Pan Sausage & Peppers",
        "cuisine": "american",
        "dietary_tags": ["dairy_free"],
        "servings_base": 4,
        "prep_minutes": 30,
        "ingredients": [
            ("Bell Pepper", 3, "each"),
            ("Yellow Onion", 1, "each"),
            ("Russet Potato", 1, "lb"),
            ("Olive Oil", 2, "tbsp", "pantry_staple"),
        ],
    },
]


def main():
    with open("data/recipes.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "recipe_id", "name", "cuisine", "dietary_tags", "servings_base",
            "prep_minutes", "ingredients_json",
        ])
        import json
        for i, r in enumerate(RECIPES, start=1):
            ingredients = [
                {
                    "name": ing[0],
                    "quantity": ing[1],
                    "unit": ing[2],
                    "pantry_staple": len(ing) > 3 and ing[3] == "pantry_staple",
                }
                for ing in r["ingredients"]
            ]
            writer.writerow([
                i, r["name"], r["cuisine"], ",".join(r["dietary_tags"]),
                r["servings_base"], r["prep_minutes"], json.dumps(ingredients),
            ])
    print(f"Wrote {len(RECIPES)} recipes to data/recipes.csv")


if __name__ == "__main__":
    main()
