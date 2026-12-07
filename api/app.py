
"""Part C: a small API over cleaned canteen data.

Run with:
    python -m uvicorn api.app:app --reload

Then open:
    http://127.0.0.1:8000/docs
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException

from canteen.analysis import (
    busiest_hour,
    clean,
    load_menu,
    load_orders,
    top_items,
    total_revenue,
)

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="Canteen")


def orders() -> list[dict]:
    menu = load_menu(ROOT / "data" / "menu.csv")
    return clean(load_orders(ROOT / "data" / "orders.csv"), menu)


@app.get("/summary")
def summary() -> dict:
    """Return overall revenue, busiest hour and top 3 items."""
    cleaned_orders = orders()

    return {
        "total_revenue": total_revenue(cleaned_orders),
        "busiest_hour": busiest_hour(cleaned_orders),
        "top_items": [
            {"item": name, "qty": quantity}
            for name, quantity in top_items(cleaned_orders, 3)
        ],
    }


@app.get("/items/{name}")
def item(name: str) -> dict:
    """Return quantity and revenue for one menu item."""
    menu = load_menu(ROOT / "data" / "menu.csv")

    # Find the menu item without considering capital letters.
    matched_name = next(
        (item_name for item_name in menu if item_name.casefold() == name.casefold()),
        None,
    )

    if matched_name is None:
        raise HTTPException(status_code=404, detail="Menu item not found")

    cleaned_orders = orders()

    quantity = sum(
        order["qty"]
        for order in cleaned_orders
        if order["item"].casefold() == matched_name.casefold()
    )

    revenue = quantity * menu[matched_name]["price"]

    return {
        "item": matched_name,
        "qty": quantity,
        "revenue": round(revenue, 2),
    }
