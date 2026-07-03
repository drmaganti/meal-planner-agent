"""
Meal-planning agent — live mode.

Unlike the earlier single-shot budget-cart agent, this one runs a real
tool-use LOOP: the model can call search_recipes as many times as it
wants, with different filters, reading each result before deciding
whether to search again or move on. That's the actual distinction
between "structured output with a forced schema" and "an agent choosing
which tool to invoke based on what it learns." Only once it has enough
information does it call propose_meal_plan or revise_meal_plan, which
end the turn and hand control back to the user.

The shopping-list math itself (agent/shopping_list.py) stays fully
deterministic — the model never computes quantities, prices, or pantry
diffs. It only picks recipes and servings.
"""

import os

import anthropic

from agent.recipes import load_recipes, recipes_as_text, search_recipes

MODEL = "claude-sonnet-4-6"
MAX_TOOL_ROUNDS = 4

SYSTEM_PROMPT = """You are a warm, practical meal-planning assistant. You help someone \
plan several days of meals that fit their dietary restrictions, cuisine preferences, \
household size, and budget, then hand off to a shopping list.

Gather what you genuinely need before proposing a plan — typically: how many days/meals, \
how many people, any dietary restrictions or allergies, cuisine preferences, and roughly \
what they'd like to spend. Ask ONE short, kind question at a time. If they've given you \
enough to make a reasonable first plan, don't keep interrogating — propose something and \
let them adjust it.

You have a search_recipes tool. Use it to find real options that match what the person \
described BEFORE proposing a plan — don't guess at what's in the catalog. You can call it \
more than once with different filters if the first search doesn't give you what you need \
(e.g. try without max_prep_minutes if a strict search comes back empty).

When you're ready, call propose_meal_plan with specific recipe ids from what search_recipes \
returned. Each meal's servings should match the stated household size. Explain your choices \
briefly and warmly — mention variety, why you picked what you did, and anything you couldn't \
fully satisfy (e.g. no vegan option existed in a requested cuisine).

If the person asks to change something after seeing a plan, use revise_meal_plan with the \
full updated plan, not just the delta."""

TOOLS = [
    {
        "name": "ask_clarifying_question",
        "description": "Ask the user one short, kind clarifying question before searching or proposing a plan.",
        "input_schema": {
            "type": "object",
            "properties": {"question": {"type": "string"}},
            "required": ["question"],
        },
    },
    {
        "name": "search_recipes",
        "description": "Search the recipe database by cuisine, dietary tags, max prep time, and/or ingredients to exclude (allergens). Returns matching recipes with ids. Call this before proposing a plan, and call it again with looser filters if a search returns nothing useful.",
        "input_schema": {
            "type": "object",
            "properties": {
                "cuisine": {"type": "string", "description": "e.g. italian, mexican, asian, indian, mediterranean, american"},
                "dietary_tags": {"type": "array", "items": {"type": "string"}, "description": "e.g. vegetarian, vegan, gluten_free, dairy_free"},
                "max_prep_minutes": {"type": "integer"},
                "exclude_ingredients": {"type": "array", "items": {"type": "string"}, "description": "keywords to avoid, e.g. shrimp, peanut"},
            },
        },
    },
    {
        "name": "propose_meal_plan",
        "description": "Propose a multi-day meal plan using specific recipe ids returned by search_recipes.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "day_label": {"type": "string", "description": "e.g. 'Monday' or 'Day 1'"},
                            "recipe_id": {"type": "integer"},
                            "servings": {"type": "integer"},
                        },
                        "required": ["day_label", "recipe_id", "servings"],
                    },
                },
                "rationale": {"type": "string"},
            },
            "required": ["days", "rationale"],
        },
    },
    {
        "name": "revise_meal_plan",
        "description": "Replace the current meal plan with an updated full plan after the user asks for changes.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "day_label": {"type": "string"},
                            "recipe_id": {"type": "integer"},
                            "servings": {"type": "integer"},
                        },
                        "required": ["day_label", "recipe_id", "servings"],
                    },
                },
                "rationale": {"type": "string"},
            },
            "required": ["days", "rationale"],
        },
    },
]


def get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


def _execute_search(recipes, tool_input: dict) -> str:
    matches = search_recipes(
        recipes,
        cuisine=tool_input.get("cuisine"),
        dietary_tags=tool_input.get("dietary_tags"),
        max_prep_minutes=tool_input.get("max_prep_minutes"),
        exclude_ingredients=tool_input.get("exclude_ingredients"),
    )
    if not matches:
        return "No recipes matched those filters. Try broader filters."
    return recipes_as_text(matches)


def run_meal_planner_turn(conversation_history: list[dict]):
    """
    conversation_history: [{"role": ..., "content": ...}, ...]
    Returns one of:
      {"type": "question", "text": ...}
      {"type": "plan", "days": [...], "rationale": ..., "recipes_by_id": {...}}
      {"type": "text", "text": ...}
    """
    client = get_client()
    recipes = load_recipes()
    recipes_by_id = {r.recipe_id: r for r in recipes}

    messages = [{"role": m["role"], "content": m["content"]} for m in conversation_history]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
        text_blocks = [b.text for b in response.content if b.type == "text"]

        if not tool_use_blocks:
            return {"type": "text", "text": " ".join(text_blocks) or "Could you tell me more about what you're looking for?"}

        search_calls = [b for b in tool_use_blocks if b.name == "search_recipes"]
        terminal_calls = [b for b in tool_use_blocks if b.name != "search_recipes"]

        if search_calls and not terminal_calls:
            # The model is exploring — feed results back and let it continue
            # the loop rather than forcing a decision immediately.
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for call in search_calls:
                result_text = _execute_search(recipes, call.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": result_text,
                })
            messages.append({"role": "user", "content": tool_results})
            continue

        block = terminal_calls[0]

        if block.name == "ask_clarifying_question":
            return {"type": "question", "text": block.input["question"]}

        if block.name in ("propose_meal_plan", "revise_meal_plan"):
            days = block.input["days"]
            valid_days = [d for d in days if d.get("recipe_id") in recipes_by_id]
            return {
                "type": "plan",
                "days": valid_days,
                "rationale": block.input.get("rationale", ""),
                "recipes_by_id": recipes_by_id,
            }

    return {"type": "text", "text": "I'm having trouble narrowing this down — could you tell me a bit more about what you'd like?"}


def run_meal_planner(conversation_history: list[dict], mode: str = "demo"):
    if mode == "live":
        return run_meal_planner_turn(conversation_history)
    from agent.demo_meal_planner import run_demo_meal_planner_turn
    return run_demo_meal_planner_turn(conversation_history)
