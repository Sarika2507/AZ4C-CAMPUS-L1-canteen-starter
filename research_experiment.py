
"""Compare forecasting methods on the final seven days of sales data."""

from datetime import timedelta
from collections import defaultdict
from math import floor

from canteen.analysis import load_menu, load_orders, clean
from canteen.forecast import mae


def build_daily_sales(orders, start_date, end_date, items):
    """Create daily quantities, including zero-sales days."""
    daily = defaultdict(lambda: defaultdict(int))

    for order in orders:
        day = order["ts"].date()
        if start_date <= day <= end_date:
            daily[day][order["item"]] += order["qty"]

    result = {}
    day = start_date

    while day <= end_date:
        result[day] = {
            item: daily[day][item] for item in items
        }
        day += timedelta(days=1)

    return result


def round_quantity(value):
    """Round to the nearest whole number."""
    return max(0, floor(value + 0.5))


def compare_methods():
    menu = load_menu("data/menu.csv")
    raw_orders = load_orders("data/orders.csv")
    orders = clean(raw_orders, menu)

    if not orders:
        print("No clean orders available.")
        return

    items = sorted({order["item"] for order in orders})

    first_date = min(order["ts"].date() for order in orders)
    last_date = max(order["ts"].date() for order in orders)

    validation_start = last_date - timedelta(days=6)
    training_end = validation_start - timedelta(days=1)

    if (training_end - first_date).days < 13:
        print("Not enough historical data for comparison.")
        return

    training = build_daily_sales(
        orders, first_date, training_end, items
    )

    actual = build_daily_sales(
        orders, validation_start, last_date, items
    )

    predictions = {
        "Same-weekday average": {},
        "Moving 7-day average": {},
        "Last-week baseline": {}
    }

    # Calculate the moving average using the final 7 training days.
    moving_average = {}

    for item in items:
        recent_values = [
            training[training_end - timedelta(days=i)][item]
            for i in range(7)
        ]
        moving_average[item] = round_quantity(
            sum(recent_values) / 7
        )

    for offset in range(7):
        future_date = validation_start + timedelta(days=offset)
        weekday = future_date.weekday()

        for method in predictions:
            predictions[method][future_date] = {}

        for item in items:
            same_weekday_values = [
                values[item]
                for day, values in training.items()
                if day.weekday() == weekday
            ]

            same_weekday_prediction = (
                sum(same_weekday_values) / len(same_weekday_values)
                if same_weekday_values else 0
            )

            previous_week_date = future_date - timedelta(days=7)
            baseline = training[previous_week_date][item]

            predictions["Same-weekday average"][future_date][item] = (
                round_quantity(same_weekday_prediction)
            )

            predictions["Moving 7-day average"][future_date][item] = (
                moving_average[item]
            )

            predictions["Last-week baseline"][future_date][item] = baseline

    actual_for_mae = {
        day.isoformat(): values for day, values in actual.items()
    }

    print("\nVALIDATION PERIOD")
    print(validation_start, "to", last_date)

    print("\nFORECAST ACCURACY (MAE)")
    scores = {}

    for method, forecast_data in predictions.items():
        forecast_for_mae = {
            day.isoformat(): values
            for day, values in forecast_data.items()
        }

        score = mae(forecast_for_mae, actual_for_mae)
        scores[method] = score
        print(f"{method}: {score:.3f}")

    print("\nBEST METHOD:")
    print(min(scores, key=scores.get))


if __name__ == "__main__":
    compare_methods()
