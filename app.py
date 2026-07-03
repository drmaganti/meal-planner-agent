"""
Meal Planner + Shopping List Agent — Streamlit app.

Flow: chat to build a meal plan (dietary restrictions, cuisine, days,
household size) -> review the plan -> pantry-aware shopping list ->
review and confirm before "placing" the order.

Real Instacart checkout is not wired up yet (see README — the
Instacart Developer Platform API requires 30-40 days for production
access). The "place order" step is a clearly-labeled mock so the full
UX flow is demonstrable now, structured so swapping in a real
Instacart IDP link later is a small change, not a rewrite.
"""

import os

import streamlit as st

from agent.meal_planner import run_meal_planner
from agent.pantry import add_items, load_pantry, remove_items
from agent.shopping_list import build_shopping_list

st.set_page_config(page_title="Meal Planner", page_icon="🍽️", layout="centered")

st.markdown("""
<style>
.stage-pills { display: flex; gap: 8px; margin: 4px 0 20px; flex-wrap: wrap; }
.stage-pill {
    padding: 6px 14px; border-radius: 20px; font-size: 12.5px; font-weight: 600;
    border: 1px solid #E6E6E6; color: #808495; background: white;
}
.stage-pill.done { background: #FFECEC; color: #FF4B4B; border-color: #FFD3D3; }
.stage-pill.active { background: #FF4B4B; color: white; border-color: #FF4B4B; }
</style>
""", unsafe_allow_html=True)

st.title("🍽️ Meal Planner & Shopping List")
st.caption(
    "Tell me about your week — dietary restrictions, cuisines, how many people, "
    "how many days — and I'll build a plan and a shopping list from what's missing."
)

STAGES = ["planning", "plan_review", "shopping_list", "confirmed"]
STAGE_LABELS = {
    "planning": "1. Chat", "plan_review": "2. Plan review",
    "shopping_list": "3. Shopping list", "confirmed": "4. Confirm order",
}


def render_progress(current: str):
    current_idx = STAGES.index(current)
    pills = []
    for i, stage in enumerate(STAGES):
        cls = "active" if i == current_idx else ("done" if i < current_idx else "")
        pills.append(f'<span class="stage-pill {cls}">{STAGE_LABELS[stage]}</span>')
    st.markdown(f'<div class="stage-pills">{"".join(pills)}</div>', unsafe_allow_html=True)


# ---------- session state ----------
if "stage" not in st.session_state:
    st.session_state.stage = "planning"  # planning -> plan_review -> shopping_list -> confirmed
if "messages" not in st.session_state:
    st.session_state.messages = []
if "mode" not in st.session_state:
    st.session_state.mode = "demo"
if "current_plan" not in st.session_state:
    st.session_state.current_plan = None
if "shopping_list_result" not in st.session_state:
    st.session_state.shopping_list_result = None


def reset_all():
    st.session_state.stage = "planning"
    st.session_state.messages = []
    st.session_state.current_plan = None
    st.session_state.shopping_list_result = None


# ---------- sidebar: pantry + mode ----------
with st.sidebar:
    st.header("Pantry")
    st.caption("Items here are skipped when building your shopping list.")
    pantry_items = load_pantry()
    if pantry_items:
        st.write(", ".join(pantry_items))
    else:
        st.caption("Nothing saved yet.")

    new_item = st.text_input("Add item", placeholder="e.g. rice, olive oil")
    col1, col2 = st.columns(2)
    if col1.button("Add") and new_item.strip():
        add_items([new_item])
        st.rerun()
    if pantry_items:
        remove_choice = st.selectbox("Remove item", options=["-"] + pantry_items)
        if col2.button("Remove") and remove_choice != "-":
            remove_items([remove_choice])
            st.rerun()

    st.divider()
    st.subheader("Mode")
    key_present = bool(os.environ.get("ANTHROPIC_API_KEY"))
    mode_choice = st.radio(
        "Agent mode",
        options=["demo", "live"],
        index=0 if st.session_state.mode == "demo" else 1,
        format_func=lambda m: "Demo (zero cost, rule-based)" if m == "demo" else "Live (Claude API, small cost)",
        disabled=not key_present,
        help="Live mode runs a real multi-turn tool-use agent that searches "
             "the recipe database on its own before proposing a plan.",
    )
    if not key_present:
        st.caption("No ANTHROPIC_API_KEY detected — live mode disabled here.")
    st.session_state.mode = mode_choice

    st.divider()
    st.markdown(
        "**Note on ordering:** real Instacart checkout isn't wired up yet — "
        "production API access takes 30-40 days to approve. This demo ends "
        "at a reviewed, priced shopping list with a mock 'place order' step."
    )
    if st.button("Start over"):
        reset_all()
        st.rerun()


# ---------- stage: planning (chat) ----------
if st.session_state.stage == "planning":
    render_progress("planning")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input(
        "e.g. \"5 days, 4 people, vegetarian, love Italian and Mexican, no shellfish\""
    )

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = run_meal_planner(st.session_state.messages, mode=st.session_state.mode)

            if result["type"] == "question":
                st.markdown(result["text"])
                st.session_state.messages.append({"role": "assistant", "content": result["text"]})

            elif result["type"] == "plan":
                st.session_state.current_plan = result
                st.session_state.stage = "plan_review"
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Here's a plan — {result['rationale']}",
                })
                st.rerun()

            else:
                st.markdown(result["text"])
                st.session_state.messages.append({"role": "assistant", "content": result["text"]})


# ---------- stage: plan review ----------
elif st.session_state.stage == "plan_review":
    plan = st.session_state.current_plan
    render_progress("plan_review")
    st.subheader("Your meal plan")
    st.info(plan["rationale"])

    for day in plan["days"]:
        recipe = plan["recipes_by_id"][day["recipe_id"]]
        with st.container(border=True):
            st.markdown(f"**{day['day_label']}: {recipe.name}**")
            st.caption(
                f"{recipe.cuisine.title()} · {recipe.prep_minutes} min · "
                f"serves {day['servings']}"
                + (f" · {', '.join(recipe.dietary_tags)}" if recipe.dietary_tags else "")
            )

    col1, col2 = st.columns(2)
    if col1.button("✅ Looks good — build shopping list", use_container_width=True):
        pantry_items = load_pantry()
        result = build_shopping_list(
            [{"recipe_id": d["recipe_id"], "servings": d["servings"]} for d in plan["days"]],
            plan["recipes_by_id"],
            pantry_items,
        )
        st.session_state.shopping_list_result = result
        st.session_state.stage = "shopping_list"
        st.rerun()

    if col2.button("💬 I want changes — keep chatting", use_container_width=True):
        st.session_state.stage = "planning"
        st.rerun()


# ---------- stage: shopping list ----------
elif st.session_state.stage == "shopping_list":
    result = st.session_state.shopping_list_result
    render_progress("shopping_list")
    st.subheader("Shopping list")
    st.caption(f"Built from: {', '.join(result['recipes_used'])}")

    if result["shopping_list"]:
        by_department = {}
        for item in result["shopping_list"]:
            by_department.setdefault(item["department"], []).append(item)

        for dept, items in by_department.items():
            st.markdown(f"**{dept.title()}**")
            for item in items:
                st.markdown(
                    f"- {item['product_name']} — {item['units_to_buy']} × "
                    f"${item['unit_price']:.2f} = ${item['estimated_price']:.2f} "
                    f"<span style='color:gray;font-size:0.85em'>(needs {item['quantity_needed']} {item['unit']}, "
                    f"for {', '.join(item['from_recipes'])})</span>",
                    unsafe_allow_html=True,
                )
    else:
        st.success("Your pantry already covers everything for this plan!")

    if result["already_have"]:
        with st.expander(f"Already covered ({len(result['already_have'])} items)"):
            st.write(", ".join(result["already_have"]))

    if result["unmatched"]:
        st.warning(f"Couldn't price these against the catalog: {', '.join(result['unmatched'])}")

    st.metric("Estimated total", f"${result['estimated_total']:.2f}")

    col1, col2 = st.columns(2)
    if col1.button("⬅️ Back to plan", use_container_width=True):
        st.session_state.stage = "plan_review"
        st.rerun()
    if col2.button("🛒 Review & place order", use_container_width=True, type="primary"):
        st.session_state.stage = "confirmed"
        st.rerun()


# ---------- stage: confirm / mock order ----------
elif st.session_state.stage == "confirmed":
    result = st.session_state.shopping_list_result
    render_progress("confirmed")
    st.subheader("Review your order")
    st.caption("Last chance to check everything before placing the order.")

    for item in result["shopping_list"]:
        st.markdown(f"- {item['product_name']} × {item['units_to_buy']} — ${item['estimated_price']:.2f}")
    st.metric("Order total", f"${result['estimated_total']:.2f}")

    st.warning(
        "This is a mock checkout — real Instacart ordering isn't connected yet "
        "(pending API access). Clicking below simulates placing the order."
    )

    if st.button("✅ Place order", type="primary"):
        st.success(
            "Order placed! (Simulated — in the full version, this step would "
            "hand off to Instacart's IDP API with a real shoppable cart link.)"
        )
        st.balloons()

    if st.button("⬅️ Back to shopping list"):
        st.session_state.stage = "shopping_list"
        st.rerun()
