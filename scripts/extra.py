import sys
import json
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, annual_by_year, DEFAULT, BUGGY, MAIN, SHORT

d = prepare(sys.argv[1], MAIN + [215])
out = {}
day = d["elev"].to_numpy() > 0
t = pd.DataFrame({"STN": d["STN"], "year": d["year"], "day": day, "wet_dur": d["rdur"] > 0, "wet_amt": d["rain"] >= 0.05, "valid": d["rdur"].notna() & d["rain"].notna()})
t = t[t["valid"]]
def shares(x):
    return pd.Series({"dag_nat_duur": x.loc[x["day"], "wet_dur"].mean() * 100, "nacht_nat_duur": x.loc[~x["day"], "wet_dur"].mean() * 100, "dag_nat_mm": x.loc[x["day"], "wet_amt"].mean() * 100, "nacht_nat_mm": x.loc[~x["day"], "wet_amt"].mean() * 100})
for per, (y0, y1) in {"1996-2025": (1996, 2025), "2015-2025": (2015, 2025), "1996-2021": (1996, 2021)}.items():
    s = t[(t["year"] >= y0) & (t["year"] <= y1)].groupby("STN").apply(shares).round(2)
    s.index = [SHORT[i] for i in s.index]
    out["rain_" + per] = s.to_dict("index")
    print(per); print(s.sort_values("dag_nat_duur").to_string())
dur_only = dict(DEFAULT, rain_mm=99.0, rain_dur_h=0.0)
day_, ro, to, wo, valid = flags(d, dur_only)
crit = {"alleen_regen_duur": ro, "alleen_regen_std": flags(d, DEFAULT)[1]}
for k, ok in crit.items():
    g = monthly_hours(d, ok, day_, valid)
    A = annual_by_year(g).unstack("STN")
    m1 = A.loc[1996:2025, MAIN].dropna().mean()
    m2 = A.loc[2015:2025, [215] + MAIN].dropna().mean()
    out[k] = {"1996-2025": {SHORT[s]: round(m1[s]) for s in MAIN}, "2015-2025": {SHORT[s]: round(m2[s]) for s in [215] + MAIN}}
    print(k, pd.Series(out[k]["1996-2025"]).sort_values(ascending=False).to_dict())
    print(k, "2015-2025", pd.Series(out[k]["2015-2025"]).sort_values(ascending=False).to_dict())
d["date"] = d["mid"].dt.date
daily = d.groupby(["STN", "date"]).agg(ns=("sun", "count"), sun=("sun", "sum"), year=("year", "first"))
daily = daily[daily["ns"] == 24]
py = daily.assign(g=daily["sun"] < 1).groupby(["STN", "year"]).agg(sun=("sun", "sum"), grey=("g", "sum"), n=("sun", "size"))
py = py[py["n"] >= 360]
for per, (y0, y1) in {"1996-2000": (1996, 2000), "2001-2025": (2001, 2025), "2015-2025": (2015, 2025)}.items():
    q = py[(py.index.get_level_values("year") >= y0) & (py.index.get_level_values("year") <= y1)].groupby(level="STN")[["sun", "grey"]].mean().round(0)
    q.index = [SHORT[i] for i in q.index]
    out["sun_" + per] = q.to_dict("index")
    print(per); print(q.sort_values("sun", ascending=False).T.to_string())
wq = d[day].groupby("STN")["ws"].quantile([0.5, 0.9]).unstack().round(1)
wq.index = [SHORT[i] for i in wq.index]
out["wind_quantiles_daylight"] = wq.to_dict("index")
print(wq.to_string())
json.dump(out, open(sys.argv[2] + "/extra.json", "w"), indent=1, ensure_ascii=False)
