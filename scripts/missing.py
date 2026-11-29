import sys
import pandas as pd

d = pd.read_parquet(sys.argv[1])
d["year"] = (d["time_end"] - pd.Timedelta(minutes=30)).dt.year
d = d[(d["year"] >= 1991) & (d["year"] <= 2025)]
v = ["FH", "FX", "T", "TD", "U", "SQ", "DR", "RH"]
m = d.groupby("STN")[v].apply(lambda x: x.isna().mean() * 100).round(2)
print("pct missing 1991-2025 per station")
print(m)
y = d.assign(any_miss=d[["FH", "T", "U", "DR", "RH"]].isna().any(axis=1)).groupby(["STN", "year"])["any_miss"].mean().mul(100).unstack(0).round(1)
print(y[y.max(axis=1) > 1].to_string())
m.to_csv(sys.argv[2])
y.to_csv(sys.argv[3])
