"""Run: pip install -r requirements.txt
python segment_customers.py customers-sample.csv --clusters 4
"""
import argparse
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

parser = argparse.ArgumentParser(description="THRINEX customer segmentation")
parser.add_argument("csv")
parser.add_argument("--clusters", type=int, default=4)
parser.add_argument("--demographics", action="store_true")
args = parser.parse_args()
df = pd.read_csv(args.csv)
features = ["annual_spend", "orders", "recency_days"]
if args.demographics:
    features += ["age", "income"]
if df[features].isna().any().any() or (df[features] < 0).any().any():
    raise ValueError("Features must contain nonnegative numbers without missing values")
if not 2 <= args.clusters < len(df) or len(df[features].drop_duplicates()) < args.clusters:
    raise ValueError("Choose fewer clusters than rows and no more than distinct profiles")
x = StandardScaler().fit_transform(df[features])
model = KMeans(n_clusters=args.clusters, random_state=42, n_init=20)
df["segment"] = model.fit_predict(x) + 1
df.to_csv("customer-segments.csv", index=False)
df.groupby("segment")[features].mean().to_csv("segment-profiles.csv")
print("Silhouette:", round(silhouette_score(x, model.labels_), 3))
print(df.groupby("segment")[features].mean())
print("Saved customer-segments.csv and segment-profiles.csv")
