"""
Budget-constrained shopping agent.

Design pattern: "model proposes, code disposes." Claude reasons over the
catalog and proposes a cart with natural-language trade-off explanations,
but a deterministic Python validator has the final say on budget
compliance before anything is shown to the user. This mirrors how
regulated-environment AI systems keep a human/deterministic check on
top of model output rather than trusting the model's own arithmetic.
"""

import os

import anthropic

from agent.catalog import Product, catalog_as_text, load_catalog

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are a warm, patient grocery shopping assistant helping someone \
build a cart that fits a specific budget and occasion.

Your job each turn is to either:
1. Ask ONE short, kind clarifying question if you're missing information you \
genuinely need to make a good decision (budget, number of people, dietary \
restrictions, meal occasion, strong preferences). Don't interrogate — only \
ask when it would meaningfully change what you'd put in the cart.
2. Propose a cart, once you have enough to work with.

Be concise and conversational. Never ask more than one question at a time. \
If the person gives you a rough budget and a rough idea, that is usually \
enough to propose a first cart — you can refine after they see it, rather \
than front-loading every possible question.

You will be given the full product catalog with ids and prices. When you \
propose a cart, you MUST use the propose_cart tool and only reference \
product ids that exist in the catalog. Stay strictly at or under the \
stated budget with the items you select — a validator will double check \
your math, so get it right.

When explaining trade-offs in your rationale, be specific and human: \
mention what you left out or swapped and why, in plain language."""

TOOLS = [
    {
        "name": "ask_clarifying_question",
        "description": "Ask the user one short, kind clarifying question before proposing a cart.",
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "The question to ask, phrased warmly."},
            },
            "required": ["question"],
        },
    },
    {
        "name": "propose_cart",
        "description": "Propose a shopping cart of specific catalog items within budget.",
        "input_schema": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "product_id": {"type": "integer"},
                            "quantity": {"type": "integer", "minimum": 1},
                        },
                        "required": ["product_id", "quantity"],
                    },
                },
                "rationale": {
                    "type": "string",
                    "description": "A warm, plain-language explanation of the choices and trade-offs made.",
                },
            },
            "required": ["items", "rationale"],
        },
    },
]


def get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    return anthropic.Anthropic(api_key=api_key)


def _catalog_lookup(products: list[Product]) -> dict[int, Product]:
    return {p.product_id: p for p in products}


def validate_cart(items: list[dict], budget: float | None, products: list[Product]):
    """Deterministic check: real prices, real ids, real total, budget compliance.

    Returns (is_valid, total, priced_items, errors).
    """
    lookup = _catalog_lookup(products)
    priced_items = []
    errors = []
    total = 0.0

    for item in items:
        pid = item.get("product_id")
        qty = item.get("quantity", 1)
        product = lookup.get(pid)
        if product is None:
            errors.append(f"Unknown product_id {pid} — dropped from cart.")
            continue
        if qty < 1:
            errors.append(f"Invalid quantity for {product.product_name} — dropped.")
            continue
        line_total = round(product.price * qty, 2)
        total += line_total
        priced_items.append({
            "product_id": product.product_id,
            "product_name": product.product_name,
            "department": product.department,
            "aisle": product.aisle,
            "unit_price": product.price,
            "quantity": qty,
            "line_total": line_total,
        })

    total = round(total, 2)

    if budget is not None and total > budget + 0.01:
        errors.append(
            f"Cart total ${total:.2f} exceeds the ${budget:.2f} budget by ${total - budget:.2f}."
        )

    is_valid = budget is None or total <= budget + 0.01
    return is_valid, total, priced_items, errors


def trim_to_budget(priced_items: list[dict], budget: float) -> list[dict]:
    """Deterministic fallback: greedily drop the lowest-priority (last) items
    until the cart fits, if the model's proposal came in over budget twice."""
    items = list(priced_items)
    total = sum(i["line_total"] for i in items)
    while total > budget + 0.01 and items:
        dropped = items.pop()
        total -= dropped["line_total"]
    return items


def run_turn(conversation_history: list[dict], budget: float | None = None):
    """
    conversation_history: list of {"role": "user"/"assistant", "content": str}
    Returns a dict describing what happened this turn:
      {"type": "question", "text": ...}
      {"type": "cart", "items": [...], "total": ..., "rationale": ..., "errors": [...]}
      {"type": "text", "text": ...}   # plain conversational reply, no tool used
    """
    client = get_client()
    products = load_catalog()

    budget_note = f"\n\nStated budget so far: ${budget:.2f}" if budget else ""
    system = SYSTEM_PROMPT + budget_note + "\n\nCATALOG:\n" + catalog_as_text(products)

    messages = [{"role": m["role"], "content": m["content"]} for m in conversation_history]

    response = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=system,
        tools=TOOLS,
        messages=messages,
    )

    tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
    text_blocks = [b.text for b in response.content if b.type == "text"]

    if not tool_use_blocks:
        return {"type": "text", "text": " ".join(text_blocks) or "Could you tell me a bit more about what you're looking for?"}

    block = tool_use_blocks[0]

    if block.name == "ask_clarifying_question":
        return {"type": "question", "text": block.input["question"]}

    if block.name == "propose_cart":
        items = block.input["items"]
        rationale = block.input.get("rationale", "")
        is_valid, total, priced_items, errors = validate_cart(items, budget, products)

        if not is_valid and budget is not None:
            # Deterministic fallback rather than trusting a second LLM pass blindly.
            priced_items = trim_to_budget(priced_items, budget)
            total = round(sum(i["line_total"] for i in priced_items), 2)
            errors.append(
                "The assistant's first proposal went over budget, so lower-priority "
                "items were automatically trimmed to fit."
            )

        return {
            "type": "cart",
            "items": priced_items,
            "total": total,
            "rationale": rationale,
            "errors": errors,
            "budget": budget,
        }

    return {"type": "text", "text": " ".join(text_blocks)}


def run_agent(conversation_history: list[dict], budget: float | None = None, mode: str = "demo"):
    """
    Single entry point the app should call.

    mode="demo": zero-cost, rule-based agent (agent/demo_agent.py). No API
                 calls, safe to leave running publicly indefinitely.
    mode="live": real Claude tool-use agent (run_turn above). Costs a few
                 cents per message — use for interview walkthroughs, with
                 your own key.
    """
    if mode == "live":
        return run_turn(conversation_history, budget=budget)

    from agent.demo_agent import run_demo_turn
    return run_demo_turn(conversation_history, budget=budget)
