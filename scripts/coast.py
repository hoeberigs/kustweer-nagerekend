import sys
import json
import itertools
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, annual_by_year, DEFAULT, BUGGY, MAIN, SHORT

COAST = [330, 310, 235]
INLAND = [344, 260, 240, 370, 380, 280]
d = prepare(sys.argv[1], MAIN + [215])
out = {}
rng = np.random.default_rng(7)


def group_stats(Y, label):
    Y = Y.dropna()
    c, i = Y[COAST].mean(axis=1), Y[INLAND].mean(axis=1)
    diff = c - i
    idx = rng.integers(0, len(Y), size=(5000, len(Y)))
    bm = diff.to_numpy()[idx].mean(axis=1)
    sep = int(((Y[COAST].max(axis=1) < Y[INLAND].min(axis=1)) | (Y[COAST].min(axis=1) > Y[INLAND].max(axis=1))).sum())
    return {"coast_mean": round(float(c.mean()), 1), "inland_mean": round(float(i.mean()), 1), "diff": round(float(diff.mean()), 1), "ci": [round(float(np.percentile(bm, 2.5)), 1), round(float(np.percentile(bm, 97.5)), 1)], "years": len(Y), "years_same_sign": int((np.sign(diff) == np.sign(diff.mean())).sum()), "years_fully_separated": sep}


for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    day, ro, to, wo, valid = flags(d, cfg)
    A = annual_by_year(monthly_hours(d, ro & to & wo, day, valid)).unstack("STN").loc[1996:2025]
    out["usable_" + name] = group_stats(A[COAST + INLAND], name)
    for k, ok in [("rain", ro), ("temp", to), ("wind", wo)]:
        f = pd.DataFrame({"STN": d["STN"], "dv": day & valid, "fail": ~ok & day & valid}).groupby("STN").sum()
        sh = f["fail"] / f["dv"] * 100
        out[f"fail_{name}_{k}"] = {"coast": round(float(sh[COAST].mean()), 1), "inland": round(float(sh[INLAND].mean()), 1), "per_station": {SHORT[s]: round(float(sh[s]), 1) for s in COAST + INLAND + [215]}}
d["date"] = d["mid"].dt.date
daily = d.groupby(["STN", "date"]).agg(ns=("sun", "count"), sun=("sun", "sum"), year=("year", "first"))
daily = daily[daily["ns"] == 24]
py = daily.assign(g=daily["sun"] < 1).groupby(["STN", "year"]).agg(sun=("sun", "sum"), grey=("g", "sum"), n=("sun", "size"))
py = py[py["n"] >= 360]
out["sun"] = group_stats(py["sun"].unstack("STN")[COAST + INLAND], "sun")
out["grey"] = group_stats(py["grey"].unstack("STN")[COAST + INLAND], "grey")
day = d["elev"].to_numpy() > 0
ws = pd.DataFrame({"STN": d["STN"], "year": d["year"], "ws": np.where(day, d["ws"], np.nan)}).groupby(["STN", "year"])["ws"].mean().unstack("STN")
out["wind"] = group_stats(ws[COAST + INLAND], "wind")
t = pd.DataFrame({"STN": d["STN"], "year": d["year"], "day": day, "wet": (d["rdur"] > 0).astype(float).where(d["rdur"].notna())})
wd = t[t["day"]].groupby(["STN", "year"])["wet"].mean().unstack("STN") * 100
wn = t[~t["day"]].groupby(["STN", "year"])["wet"].mean().unstack("STN") * 100
out["wet_day"] = group_stats(wd[COAST + INLAND], "wd")
out["wet_night"] = group_stats(wn[COAST + INLAND], "wn")
out["wet_day_station"] = {SHORT[s]: round(float(wd[s].loc[1996:2025].mean()), 2) for s in COAST + INLAND}
out["wet_night_station"] = {SHORT[s]: round(float(wn[s].loc[1996:2025].mean()), 2) for s in COAST + INLAND}
out["wind_station"] = {SHORT[s]: round(float(ws[s].mean()), 2) for s in COAST + INLAND + [215]}
grid = {"t_min": [0.0, 3.0, 5.0, 8.0, 10.0], "t_max": [25.0, 28.0, 32.0], "wind_max": [5.5, 8.0, 10.8, None], "rain": [(0.0, 0.0), (0.05, 0.1), (0.5, 0.5)], "use_feels": [True, False], "sun_elev": [0.0, -6.0]}
res = []
for tmin, tmax, wmax, rain, feels, se in itertools.product(*grid.values()):
    cfg = dict(DEFAULT, t_min=tmin, t_max=tmax, wind_max=wmax, rain_mm=rain[0], rain_dur_h=rain[1], use_feels=feels, sun_elev=se)
    day_, ro, to, wo, valid = flags(d, cfg)
    A = annual_by_year(monthly_hours(d, ro & to & wo, day_, valid)).unstack("STN").loc[1996:2025].dropna()
    res.append({"wind": "geen" if wmax is None else wmax, "diff": float(A[COAST].mean(axis=1).mean() - A[INLAND].mean(axis=1).mean())})
g = pd.DataFrame(res)
out["grid"] = {"n": len(g), "coast_lower": int((g["diff"] < 0).sum()), "by_wind": {str(k): {"coast_lower": int((v["diff"] < 0).sum()), "n": len(v), "mean_diff": round(float(v["diff"].mean()))} for k, v in g.groupby("wind")}}
json.dump(out, open(sys.argv[2] + "/coast.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
