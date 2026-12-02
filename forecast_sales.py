"""Linear regression sales forecast with chronological holdout evaluation.

Run: python forecast_sales.py monthly-sales-sample.csv --horizon 6
"""
import argparse
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

parser = argparse.ArgumentParser()
parser.add_argument("csv")
parser.add_argument("--horizon", type=int, default=6)
args = parser.parse_args()
if not 1 <= args.horizon <= 24:
    raise ValueError("Horizon must be from 1 to 24 months")
raw = pd.read_csv(args.csv, parse_dates=["date"])
if not {"date", "revenue"}.issubset(raw.columns):
    raise ValueError("CSV requires date and revenue columns")
raw["revenue"] = pd.to_numeric(raw["revenue"], errors="coerce")
raw = raw.dropna(subset=["date", "revenue"])
raw = raw[raw["revenue"] >= 0].copy()
raw["month"] = raw["date"].dt.to_period("M")
monthly = raw.groupby("month")["revenue"].sum().sort_index()
if len(monthly) < 8:
    raise ValueError("Provide at least 8 months of valid history")
full = pd.period_range(monthly.index.min(), monthly.index.max(), freq="M")
monthly = monthly.reindex(full, fill_value=0)
holdout = min(max(3, int(len(monthly) * .2)), len(monthly) - 4)
cut = len(monthly) - holdout
x = np.arange(len(monthly)).reshape(-1, 1)
model = LinearRegression().fit(x[:cut], monthly.values[:cut])
test_prediction = np.maximum(0, model.predict(x[cut:]))
actual = monthly.values[cut:]
mae = mean_absolute_error(actual, test_prediction)
wape = np.abs(actual - test_prediction).sum() / actual.sum() * 100 if actual.sum() else np.nan
print(f"Holdout months: {monthly.index[cut]} to {monthly.index[-1]}")
print(f"MAE: ${mae:,.2f}")
print(f"WAPE: {wape:.1f}%")
all_model = LinearRegression().fit(x, monthly.values)
future_x = np.arange(len(monthly), len(monthly) + args.horizon).reshape(-1, 1)
forecast = np.maximum(0, all_model.predict(future_x))
future = pd.period_range(monthly.index[-1] + 1, periods=args.horizon, freq="M")
pd.DataFrame({"month": future.astype(str), "forecast_revenue": forecast,
              "low_estimate": np.maximum(0, forecast - 1.96 * mae),
              "high_estimate": forecast + 1.96 * mae}).to_csv("sales-forecast.csv", index=False)
print("Saved sales-forecast.csv")
