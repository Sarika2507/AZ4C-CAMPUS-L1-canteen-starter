
"""Part D: forecast demand and create a cooking plan."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from math import floor


def forecast(orders: list[dict], days: int = 7) -> dict[str, dict[str, int]]:
    """Forecast item demand using historical same-weekday averages."""

    if days <= 0 or not orders:
        return {}

    # Find all items and the date range in the historical data.
    items = sorted({order["item"] for order in orders})
    first_date = min(order["ts"].date() for order in orders)
    last_date = max(order["ts"].date() for order in orders)

    # Store quantities by date and item.
    daily_sales = defaultdict(lambda: defaultdict(int))

    for order in orders:
        date = order["ts"].date()
        daily_sales[date][order["item"]] += order["qty"]

    # Include dates with no orders as zero-sales days.
    weekday_sales = defaultdict(list)

    current_date = first_date

    while current_date <= last_date:
        for item in items:
            quantity = daily_sales[current_date][item]
            weekday_sales[(current_date.weekday(), item)].append(quantity)

        current_date += timedelta(days=1)

    # Predict demand for the upcoming days.
    predictions = {}

    for offset in range(1, days + 1):
        future_date = last_date + timedelta(days=offset)
        date_key = future_date.strftime("%Y-%m-%d")

        predictions[date_key] = {}

        for item in items:
            historical_values = weekday_sales[
                (future_date.weekday(), item)
            ]

            average = (
                sum(historical_values) / len(historical_values)
                if historical_values else 0
            )

            # Round to the nearest whole number.
            predictions[date_key][item] = max(
                0, floor(average + 0.5)
            )

    return predictions


def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
    """Create an item-wise cooking plan for the predicted period."""

    if not fc:
        return []

    dates = sorted(fc)
    items = sorted({
        item
        for daily_forecast in fc.values()
        for item in daily_forecast
    })

    plan = []

    for item in items:
        total = sum(
            fc[date].get(item, 0)
            for date in dates
        )

        # Find the day with the highest predicted demand.
        busiest_day = max(
            dates,
            key=lambda date: (fc[date].get(item, 0), -dates.index(date))
        )

        highest_quantity = fc[busiest_day].get(item, 0)

        weekday = datetime.strptime(
    busiest_day, "%Y-%m-%d"
).strftime("%a")

        plan.append(
            f"{item}: cook {total} over the next {len(dates)} days, "
            f"most on {weekday} {busiest_day} ({highest_quantity})"
        )

    return plan


def mae(
    fc: dict[str, dict[str, int]],
    actual: dict[str, dict[str, int]]
) -> float:
    """Calculate Mean Absolute Error."""
    errors = [
        abs(fc.get(date, {}).get(item, 0) - quantity)
        for date in actual
        for item, quantity in actual[date].items()
    ]

    return sum(errors) / len(errors) if errors else 0.0



if __name__ == "__main__":
    from canteen.analysis import load_menu, load_orders, clean

    menu = load_menu("data/menu.csv")
    raw_orders = load_orders("data/orders.csv")
    orders = clean(raw_orders, menu)

    predictions = forecast(orders, days=7)

    print("\nNEXT 7 DAYS FORECAST")
    for date, items in predictions.items():
        print(f"\n{date}")
        for item, quantity in sorted(items.items()):
            print(f"  {item}: {quantity}")

    print("\nCOOKING PLAN")
    for instruction in cooking_plan(predictions):
        print("-", instruction)
