
"""Part A: clean the canteen's orders and answer the manager's questions."""

from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict

PAYMENTS = ("cash", "upi", "card")


def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}."""
    with open(path, newline="", encoding="utf-8") as f:
        return {
            r["item"]: {
                "category": r["category"],
                "price": float(r["price"])
            }
            for r in csv.DictReader(f)
        }


def load_orders(path: str | Path) -> list[dict]:
    """Read every raw order from the CSV as a dictionary of strings."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """Remove duplicates and invalid rows and standardize valid orders."""

    cleaned_orders = []
    seen_order_ids = set()

    # Create a lookup that ignores extra spaces and capitalization.
    menu_lookup = {
        " ".join(item.split()).casefold(): item
        for item in menu
    }

    for row in rows:
        order_id = row.get("order_id", "").strip()

        # Keep only the first occurrence of an order ID.
        if not order_id or order_id in seen_order_ids:
            continue

        seen_order_ids.add(order_id)

        # Read either of the two supported date formats.
        timestamp = row.get("timestamp", "").strip()

        try:
            try:
                ts = datetime.strptime(timestamp, "%Y-%m-%d %H:%M")
            except ValueError:
                ts = datetime.strptime(timestamp, "%d/%m/%Y %H:%M")
        except ValueError:
            continue

        # Quantity must be a positive whole number.
        try:
            qty_text = row.get("qty", "").strip()
            qty = int(qty_text)
            if qty <= 0:
                continue
        except (ValueError, TypeError):
            continue

        # Match the item name with the official menu.
        raw_item = " ".join(row.get("item", "").split())
        item = menu_lookup.get(raw_item.casefold())

        if item is None:
            continue

        # Standardize the payment method.
        payment = row.get("payment", "").strip().lower()

        if payment not in PAYMENTS:
            continue

        # Use the official menu price, not the raw CSV price.
        price = float(menu[item]["price"])

        cleaned_orders.append({
            "order_id": order_id,
            "ts": ts,
            "student_id": row.get("student_id", "").strip(),
            "item": item,
            "qty": qty,
            "payment": payment,
            "price": price
        })

    return cleaned_orders


def total_revenue(orders: list[dict]) -> float:
    """Calculate total revenue rounded to two decimal places."""
    revenue = sum(
        order["qty"] * order["price"]
        for order in orders
    )
    return round(revenue, 2)


def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    """Return the most sold items, with alphabetical tie-breaking."""
    quantities = Counter()

    for order in orders:
        quantities[order["item"]] += order["qty"]

    return sorted(
        quantities.items(),
        key=lambda item: (-item[1], item[0])
    )[:n]


def busiest_hour(orders: list[dict]) -> int:
    """Find the hour with the highest number of orders."""
    hourly_orders = Counter(
        order["ts"].hour
        for order in orders
    )

    if not hourly_orders:
        return 0

    return min(
        hourly_orders,
        key=lambda hour: (-hourly_orders[hour], hour)
    )


def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    """Calculate revenue for each day in date order."""
    daily_revenue = defaultdict(float)

    for order in orders:
        day = order["ts"].strftime("%Y-%m-%d")
        daily_revenue[day] += order["qty"] * order["price"]

    return {
        day: round(daily_revenue[day], 2)
        for day in sorted(daily_revenue)
    }
