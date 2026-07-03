import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.demo_meal_planner import run_demo_meal_planner_turn


def test_asks_for_days_when_missing():
    result = run_demo_meal_planner_turn([{"role": "user", "content": "Help me plan meals"}])
    assert result["type"] == "question"
    assert "days" in result["text"].lower()


def test_asks_for_people_after_days_given():
    history = [{"role": "user", "content": "5 days"}]
    result = run_demo_meal_planner_turn(history)
    assert result["type"] == "question"
    assert "people" in result["text"].lower()


def test_proposes_plan_with_enough_info():
    history = [{"role": "user", "content": "5 days, 4 people, vegetarian"}]
    result = run_demo_meal_planner_turn(history)
    assert result["type"] == "plan"
    assert len(result["days"]) == 5
    for day in result["days"]:
        assert day["servings"] == 4
        recipe = result["recipes_by_id"][day["recipe_id"]]
        assert "vegetarian" in recipe.dietary_tags


def test_respects_exclusions_in_plan():
    history = [{"role": "user", "content": "3 days, 2 people, no shellfish"}]
    result = run_demo_meal_planner_turn(history)
    assert result["type"] == "plan"
    for day in result["days"]:
        recipe = result["recipes_by_id"][day["recipe_id"]]
        names = [i.name.lower() for i in recipe.ingredients]
        assert not any("shrimp" in n or "salmon" in n for n in names)
