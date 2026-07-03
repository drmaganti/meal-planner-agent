"""
Budget-Constrained Shopping Agent — Streamlit demo.

A conversational agent that builds a grocery cart under a hard budget,
asking clarifying questions when needed and explaining its trade-offs
in plain language.
"""

import re

import streamlit as st

from agent.core import run_turn

st.set_page_config(page_title="Budget Shopping Agent", page_icon="🛒", layout="centered")

st.title("🛒 Budget Shopping Agent")
st.caption(
    "Tell me what you're shopping for and your budget — I'll build a cart "
    "and explain the trade-offs I make along the way."
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "budget" not in st.session_state:
    st.session_state.budget = None
if "last_cart" not in st.session_state:
    st.session_state.last_cart = None


def extract_budget(text: str):
    """Very light heuristic to pick up a stated budget like '$40' or '40 dollars'."""
    match = re.search(r"\$?\s?(\d+(?:\.\d{1,2})?)\s?(?:dollars|bucks|usd)?", text)
    if match and ("$" in text or "budget" in text.lower() or "dollar" in text.lower() or "buck" in text.lower()):
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def render_cart(cart: dict):
    st.subheader("Proposed cart")
    for item in cart["items"]:
        st.markdown(
            f"- **{item['product_name']}** ({item['department']} · {item['aisle']}) "
            f"— {item['quantity']} × ${item['unit_price']:.2f} = **${item['line_total']:.2f}**"
        )
    budget = cart.get("budget")
    remaining = (budget - cart["total"]) if budget else None
    cols = st.columns(3 if budget else 1)
    cols[0].metric("Cart total", f"${cart['total']:.2f}")
    if budget:
        cols[1].metric("Budget", f"${budget:.2f}")
        cols[2].metric("Remaining", f"${remaining:.2f}")
    if cart.get("rationale"):
        st.info(cart["rationale"])
    if cart.get("errors"):
        for e in cart["errors"]:
            st.warning(e)


# Render existing history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("cart"):
            render_cart(msg["cart"])
        else:
            st.markdown(msg["content"])

user_input = st.chat_input("e.g. \"Dinner for 4 tonight, around $40, nothing with shellfish\"")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    detected_budget = extract_budget(user_input)
    if detected_budget:
        st.session_state.budget = detected_budget

    history_for_agent = [
        {"role": m["role"], "content": m["content"] if not m.get("cart") else m["content"]}
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        with st.spinner("Thinking through the options..."):
            result = run_turn(history_for_agent, budget=st.session_state.budget)

        if result["type"] == "question":
            st.markdown(result["text"])
            st.session_state.messages.append({"role": "assistant", "content": result["text"]})

        elif result["type"] == "cart":
            render_cart(result)
            st.session_state.last_cart = result
            summary = f"Proposed a cart totaling ${result['total']:.2f}."
            st.session_state.messages.append({"role": "assistant", "content": summary, "cart": result})

        else:
            st.markdown(result["text"])
            st.session_state.messages.append({"role": "assistant", "content": result["text"]})

with st.sidebar:
    st.header("About this demo")
    st.markdown(
        "This is a case-study proof of concept for a **budget-constrained "
        "grocery shopping agent**. The catalog is a synthetic dataset built "
        "to mirror the schema of Instacart's real, publicly released "
        "[Market Basket dataset](https://www.kaggle.com/datasets/yasserh/instacart-online-grocery-basket-analysis-dataset)."
    )
    st.markdown(
        "**Design pattern:** the model proposes a cart and explains its "
        "reasoning; a deterministic validator checks pricing and budget "
        "compliance before anything is shown — the model never has the "
        "final word on the math."
    )
    if st.session_state.budget:
        st.metric("Current budget", f"${st.session_state.budget:.2f}")
    if st.button("Reset conversation"):
        st.session_state.messages = []
        st.session_state.budget = None
        st.session_state.last_cart = None
        st.rerun()
