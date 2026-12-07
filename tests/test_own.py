
"""Additional tests for edge cases in Parts A and D."""

from datetime import datetime

from canteen.analysis import (
    clean,
    total_revenue,
    top_items,
    busiest_hour,
    revenue_by_day,
)

from canteen.forecast import forecast, cooking_plan


MENU = {
    "Samosa": {"category": "Snacks", "price": 15.0},
    "Masala Chai": {"category": "Drinks", "price": 12.0},
}


def make_order(order_id, item="Samosa", qty=2, hour=12):
    return {
        "order_id": order_id,
        "ts": datetime(2026, 8, 14, hour, 0),
        "student_id": "S001",
        "item": item,
        "qty": qty,
        "payment": "upi",
        "price": MENU[item]["price"],
    }


def test_clean_rejects_invalid_payment():
    row = {
        "order_id": "ORD1",
        "timestamp": "2026-08-14 12:00",
        "student_id": "S001",
        "item": "Samosa",
        "qty": "2",
        "payment": "cheque",
    }

    assert clean([row], MENU) == []


def test_empty_orders_return_zero_or_empty_results():
    assert total_revenue([]) == 0
    assert top_items([]) == []
    assert busiest_hour([]) == 0
    assert revenue_by_day([]) == {}


def test_top_items_handles_ties_alphabetically():
    orders = [
        make_order("ORD1", "Samosa", 2),
        make_order("ORD2", "Masala Chai", 2),
    ]

    assert top_items(orders, 2) == [
        ("Masala Chai", 2),
        ("Samosa", 2),
    ]


def test_forecast_returns_empty_for_no_orders():
    assert forecast([], days=7) == {}


def test_forecast_returns_empty_for_non_positive_days():
    orders = [make_order("ORD1")]

    assert forecast(orders, days=0) == {}
    assert forecast(orders, days=-2) == {}


def test_cooking_plan_returns_empty_for_empty_forecast():
    assert cooking_plan({}) == []
