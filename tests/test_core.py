import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.catalog import load_catalog
from agent.core import trim_to_budget, validate_cart


def test_validate_cart_within_budget():
    products = load_catalog()
    cheap = sorted(products, key=lambda p: p.price)[:2]
    items = [{"product_id": p.product_id, "quantity": 1} for p in cheap]
    budget = sum(p.price for p in cheap) + 1.0

    is_valid, total, priced_items, errors = validate_cart(items, budget, products)

    assert is_valid
    assert len(priced_items) == 2
    assert errors == []
    assert total == round(sum(p.price for p in cheap), 2)


def test_validate_cart_over_budget_flagged():
    products = load_catalog()
    priciest = sorted(products, key=lambda p: -p.price)[:3]
    items = [{"product_id": p.product_id, "quantity": 1} for p in priciest]
    budget = 1.00  # deliberately too low

    is_valid, total, priced_items, errors = validate_cart(items, budget, products)

    assert not is_valid
    assert any("exceeds" in e for e in errors)


def test_validate_cart_drops_unknown_product_id():
    products = load_catalog()
    items = [{"product_id": 999999, "quantity": 1}]

    is_valid, total, priced_items, errors = validate_cart(items, None, products)

    assert priced_items == []
    assert any("Unknown product_id" in e for e in errors)


def test_trim_to_budget_fits():
    products = load_catalog()
    items = [{"product_id": p.product_id, "quantity": 1} for p in products[:5]]
    _, _, priced_items, _ = validate_cart(items, None, products)

    trimmed = trim_to_budget(priced_items, budget=2.00)
    total = sum(i["line_total"] for i in trimmed)

    assert total <= 2.00 + 0.01
