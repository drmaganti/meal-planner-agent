"""
Generates data/catalog.csv — a synthetic grocery product catalog.

Schema mirrors Instacart's real, publicly released Market Basket dataset
(product_id, product_name, aisle_id, aisle, department_id, department),
with a synthesized `price` and `unit` column added, since the real
Kaggle dataset does not include pricing.

Why synthetic: the real Kaggle files aren't reachable from this build
environment. Swap this file's output for the real dataset by downloading
it from https://www.kaggle.com/datasets/yasserh/instacart-online-grocery-basket-analysis-dataset
and mapping product_name/aisle/department the same way.
"""

import csv
import random

random.seed(42)

# (department, [(aisle, [(product_name, low_price, high_price, unit), ...])])
CATALOG = {
    "produce": [
        ("fresh fruits", [
            ("Bananas (bunch)", 0.99, 1.59, "bunch"),
            ("Organic Bananas (bunch)", 1.49, 2.29, "bunch"),
            ("Gala Apples", 0.89, 1.29, "lb"),
            ("Avocado", 0.99, 1.79, "each"),
            ("Strawberries", 3.49, 5.49, "16oz"),
            ("Blueberries", 3.99, 5.99, "6oz"),
            ("Navel Oranges", 0.79, 1.19, "lb"),
            ("Limes", 0.33, 0.59, "each"),
            ("Lemons", 0.59, 0.89, "each"),
        ]),
        ("fresh vegetables", [
            ("Organic Baby Spinach", 2.99, 4.29, "5oz"),
            ("Broccoli Crown", 1.79, 2.49, "each"),
            ("Roma Tomatoes", 1.29, 1.89, "lb"),
            ("Yellow Onion", 0.99, 1.49, "lb"),
            ("Garlic", 0.69, 0.99, "3ct"),
            ("Carrots", 1.19, 1.79, "1lb bag"),
            ("Bell Pepper", 0.99, 1.49, "each"),
            ("Russet Potato", 4.29, 5.99, "5lb bag"),
            ("Zucchini", 1.09, 1.59, "each"),
            ("Cucumber", 0.79, 1.19, "each"),
        ]),
        ("herbs", [
            ("Fresh Basil", 2.49, 3.29, "bunch"),
            ("Fresh Cilantro", 0.99, 1.49, "bunch"),
            ("Fresh Parsley", 0.99, 1.49, "bunch"),
        ]),
    ],
    "dairy eggs": [
        ("milk", [
            ("Whole Milk", 3.79, 4.79, "gallon"),
            ("2% Milk", 3.79, 4.79, "gallon"),
            ("Organic Whole Milk", 5.49, 6.99, "half gallon"),
        ]),
        ("eggs", [
            ("Large Grade A Eggs", 3.29, 4.99, "dozen"),
            ("Organic Free Range Eggs", 5.49, 6.99, "dozen"),
        ]),
        ("cheese", [
            ("Shredded Mexican Cheese Blend", 3.49, 4.49, "8oz"),
            ("Sliced Cheddar Cheese", 3.99, 4.99, "8oz"),
            ("Parmesan Cheese Grated", 4.29, 5.99, "5oz"),
            ("Mozzarella Cheese Ball", 3.99, 5.49, "8oz"),
        ]),
        ("yogurt", [
            ("Plain Greek Yogurt", 4.49, 5.99, "32oz"),
            ("Vanilla Yogurt Cups", 4.99, 5.99, "6ct"),
        ]),
        ("butter", [
            ("Salted Butter", 3.99, 5.49, "1lb"),
        ]),
    ],
    "meat seafood": [
        ("poultry", [
            ("Boneless Chicken Breast", 5.99, 8.99, "lb"),
            ("Chicken Thighs", 3.99, 5.99, "lb"),
            ("Ground Turkey", 4.99, 6.99, "lb"),
        ]),
        ("beef", [
            ("Ground Beef 80/20", 5.49, 7.99, "lb"),
            ("Beef Sirloin Steak", 8.99, 12.99, "lb"),
        ]),
        ("seafood", [
            ("Atlantic Salmon Fillet", 9.99, 14.99, "lb"),
            ("Large Shrimp Peeled", 8.99, 12.99, "lb"),
        ]),
        ("pork", [
            ("Bacon", 5.99, 7.99, "12oz"),
            ("Pork Chops", 4.99, 6.99, "lb"),
        ]),
    ],
    "pantry": [
        ("pasta", [
            ("Spaghetti", 1.29, 1.99, "16oz"),
            ("Penne Pasta", 1.29, 1.99, "16oz"),
            ("Marinara Pasta Sauce", 2.79, 3.99, "24oz"),
        ]),
        ("rice grains", [
            ("Long Grain White Rice", 3.99, 5.99, "2lb"),
            ("Quinoa", 5.49, 7.49, "1lb"),
        ]),
        ("canned goods", [
            ("Black Beans", 0.99, 1.49, "15oz"),
            ("Diced Tomatoes", 0.99, 1.49, "14.5oz"),
            ("Chickpeas", 0.99, 1.49, "15oz"),
            ("Chicken Broth", 1.99, 2.99, "32oz"),
            ("Corn", 0.89, 1.39, "15oz"),
        ]),
        ("oils vinegars", [
            ("Olive Oil", 6.99, 9.99, "16.9oz"),
            ("Vegetable Oil", 3.99, 5.49, "48oz"),
        ]),
        ("baking", [
            ("All-Purpose Flour", 3.49, 4.99, "5lb"),
            ("Granulated Sugar", 3.29, 4.49, "4lb"),
        ]),
        ("spices seasonings", [
            ("Sea Salt", 2.49, 3.49, "26oz"),
            ("Black Pepper Ground", 3.99, 5.49, "3oz"),
            ("Taco Seasoning", 1.29, 1.79, "1oz"),
        ]),
    ],
    "bakery": [
        ("bread", [
            ("Whole Wheat Bread", 2.99, 3.99, "loaf"),
            ("White Sandwich Bread", 2.49, 3.49, "loaf"),
            ("Sourdough Bread", 3.99, 5.49, "loaf"),
        ]),
        ("tortillas flat bread", [
            ("Flour Tortillas", 2.99, 3.99, "10ct"),
        ]),
    ],
    "frozen": [
        ("frozen produce", [
            ("Frozen Mixed Vegetables", 1.99, 2.99, "16oz"),
            ("Frozen Broccoli Florets", 1.99, 2.99, "12oz"),
        ]),
        ("frozen meals", [
            ("Frozen Cheese Pizza", 4.99, 6.99, "each"),
        ]),
        ("ice cream", [
            ("Vanilla Ice Cream", 4.49, 5.99, "48oz"),
        ]),
    ],
    "beverages": [
        ("water seltzer sparkling water", [
            ("Sparkling Water 12pk", 4.99, 6.99, "12pk"),
            ("Spring Water 24pk", 3.99, 5.99, "24pk"),
        ]),
        ("coffee", [
            ("Ground Coffee Medium Roast", 7.99, 10.99, "12oz"),
        ]),
        ("juice nectars", [
            ("Orange Juice", 4.49, 5.99, "52oz"),
        ]),
    ],
    "snacks": [
        ("chips pretzels", [
            ("Tortilla Chips", 3.49, 4.49, "13oz"),
            ("Pretzels", 2.99, 3.99, "16oz"),
        ]),
        ("nuts seeds dried fruit", [
            ("Mixed Nuts", 6.99, 9.99, "10oz"),
            ("Almonds", 6.49, 8.99, "10oz"),
        ]),
        ("crackers", [
            ("Whole Wheat Crackers", 3.49, 4.49, "13.7oz"),
        ]),
    ],
}

UNIT_TAGS = {
    "produce": "fresh", "dairy eggs": "perishable", "meat seafood": "perishable",
    "pantry": "shelf-stable", "bakery": "perishable", "frozen": "frozen",
    "beverages": "shelf-stable", "snacks": "shelf-stable",
}


def build_rows():
    rows = []
    product_id = 1
    aisle_id = 1
    department_id = 1
    for department, aisles in CATALOG.items():
        for aisle, products in aisles:
            for name, lo, hi, unit in products:
                price = round(random.uniform(lo, hi), 2)
                rows.append({
                    "product_id": product_id,
                    "product_name": name,
                    "aisle_id": aisle_id,
                    "aisle": aisle,
                    "department_id": department_id,
                    "department": department,
                    "price": price,
                    "unit": unit,
                    "shelf_life": UNIT_TAGS[department],
                })
                product_id += 1
            aisle_id += 1
        department_id += 1
    return rows


def main():
    rows = build_rows()
    with open("data/catalog.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "product_id", "product_name", "aisle_id", "aisle",
            "department_id", "department", "price", "unit", "shelf_life",
        ])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} products to data/catalog.csv")


if __name__ == "__main__":
    main()
