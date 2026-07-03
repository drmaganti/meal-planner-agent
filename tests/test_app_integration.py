"""
End-to-end integration test of app.py using Streamlit's AppTest harness.
This runs the real app (real session state, real button clicks) without
a browser — catches breakage that unit tests on individual functions
wouldn't (e.g. a stage transition referencing the wrong session key).

Runs entirely in demo mode — no API key, no network, no cost.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(__file__), "..", "app.py")


def test_full_flow_chat_to_order_placed():
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=15)
    assert not at.exception

    at.chat_input[0].set_value(
        "5 days, 4 people, vegetarian, love italian and mexican, no shellfish"
    ).run(timeout=15)
    assert not at.exception
    assert at.session_state["stage"] == "plan_review"
    assert len(at.session_state["current_plan"]["days"]) == 5

    build_btn = next(b for b in at.button if "Looks good" in b.label)
    build_btn.click().run(timeout=15)
    assert not at.exception
    assert at.session_state["stage"] == "shopping_list"
    assert at.session_state["shopping_list_result"]["estimated_total"] > 0

    review_btn = next(b for b in at.button if "Review" in b.label)
    review_btn.click().run(timeout=15)
    assert not at.exception
    assert at.session_state["stage"] == "confirmed"

    place_btn = next(b for b in at.button if "Place order" in b.label)
    place_btn.click().run(timeout=15)
    assert not at.exception
    assert any("Order placed" in s.value for s in at.success)


def test_start_over_resets_state():
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=15)
    at.chat_input[0].set_value("5 days, 4 people").run(timeout=15)

    reset_btn = next(b for b in at.button if "Start over" in b.label)
    reset_btn.click().run(timeout=15)

    assert not at.exception
    assert at.session_state["stage"] == "planning"
    assert at.session_state["messages"] == []
