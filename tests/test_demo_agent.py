import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.demo_agent import run_demo_turn


def test_asks_for_budget_when_missing():
    result = run_demo_turn([{"role": "user", "content": "Help me plan groceries"}])
    assert result["type"] == "question"
    assert "budget" in result["text"].lower()


def test_proposes_cart_within_budget():
    history = [{"role": "user", "content": "Dinner for 4 tonight, around $30"}]
    result = run_demo_turn(history, budget=30.0)
    assert result["type"] == "cart"
    assert result["total"] <= 30.0
    assert len(result["items"]) > 0


def test_respects_exclusions():
    history = [{"role": "user", "content": "Dinner for 4, $50, nothing with shellfish"}]
    result = run_demo_turn(history, budget=50.0)
    names = [i["product_name"].lower() for i in result["items"]]
    assert not any("shrimp" in n or "salmon" in n for n in names)


def test_cart_does_not_wildly_exceed_item_count():
    # Regression guard: a bug in the fill heuristic once produced 20+ items
    # for a modest budget by grabbing every cheap item in the catalog.
    history = [{"role": "user", "content": "Dinner for 4 tonight, around $30"}]
    result = run_demo_turn(history, budget=30.0)
    assert len(result["items"]) <= 15
