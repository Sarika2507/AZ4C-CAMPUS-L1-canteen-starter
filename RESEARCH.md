
# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

The dataset contains the period from 2026-07-09 to 2026-09-16 of canteen orders. After cleaning, 4,715 valid orders remained from 5,353 raw records.

The total revenue from the cleaned orders was ₹316,046.

The three most popular items by quantity sold were:
- Lemon Soda: 904
- Chole Bhature: 842
- Bread Pakora: 829

These results show that demand is concentrated among a few popular menu items. The same-weekday forecasting method was tested to account for recurring weekday demand patterns.

## 2. The methods I compared

I hid my last 7 days (from **2026-09-10 to 2026-09-16**), forecast them from the weeks before, and measured the error with `mae()`.

| Method | How it works, in one line | MAE on the hidden week |
| --- | --- | ---: |
| Simple guess: last week's same day | Uses the quantity sold on the same weekday in the previous week | 5.122 |
| Same-weekday average | Uses the historical average sales for that weekday | **4.357** |
| Moving 7-day average | Uses the average sales from the final 7 training days | 4.918 |

## 3. What I chose and why

I selected the **Same-weekday average** method because it achieved the lowest MAE of 4.357 among the three methods.

It is also easy to explain to the canteen manager: to estimate Monday's demand, the system looks at previous Mondays and calculates their average sales.

This method can capture recurring weekday patterns and is simple to understand and implement.

## 4. One number that shows it works

The same-weekday average reduced the MAE by approximately **14.9%** compared with the simple last-week baseline.

This indicates that using the average demand for the same weekday performed better than relying only on the previous week's sales.

## 5. What I would try next

With more time and data, I would try:
- Considering holidays and examination weeks because student attendance may change.
- Including weather conditions that may affect food and beverage demand.
- Using more historical data to improve predictions.
- Comparing additional forecasting methods and testing them on different time periods.
