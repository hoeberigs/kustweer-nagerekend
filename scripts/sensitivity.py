import sys
import json
import itertools
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, annual_by_year, DEFAULT, MAIN, SHORT

raw, outdir = sys.argv[1], sys.argv[2]
OTHERS = [s for s in MAIN if s != 330]
d = prepare(raw, MAIN + [215])
grid = {
    "t_min": [0.0, 3.0, 5.0, 8.0, 10.0],
    "t_max": [25.0, 28.0, 32.0],
    "wind_max": [5.5, 8.0, 10.8, None],
    "rain": [("droog", 0.0, 0.0), ("verwaarloosbaar", 0.05, 0.1), ("licht", 0.5, 0.5)],
    "use_feels": [True, False],
    "sun_elev": [0.0, -6.0],
}
rows = []
for tmin, tmax, wmax, rain, feels, se in itertools.product(*grid.values()):
    cfg = dict(DEFAULT, t_min=tmin, t_max=tmax, wind_max=wmax, rain_mm=rain[1], rain_dur_h=rain[2], use_feels=feels, sun_elev=se)
    day, ro, to, wo, valid = flags(d, cfg)
    g = monthly_hours(d, ro & to & wo, day, valid)
    A = annual_by_year(g).unstack("STN")
    m1 = A.loc[1996:2025, MAIN].dropna().mean()
    m2 = A.loc[2015:2025, [215] + OTHERS].dropna().mean()
    r1 = int(m1.rank(ascending=False)[330])
    r2 = int(m2.rank(ascending=False)[215])
    rows.append(dict(t_min=tmin, t_max=tmax, wind_max=wmax if wmax is not None else "geen", rain=rain[0], use_feels=feels, sun_elev=se, rank_hvh=r1, rank_vs=r2, hours_hvh=round(m1[330]), hours_vs=round(m2[215]), median_others=round(m1[OTHERS].median()), best=SHORT[m1.idxmax()]))
df = pd.DataFrame(rows)
df.to_csv(outdir + "/sensitivity_grid.csv", index=False)
summ = {"n": len(df), "rank_hvh_dist": df["rank_hvh"].value_counts().sort_index().to_dict(), "rank_vs_dist": df["rank_vs"].value_counts().sort_index().to_dict()}
for p in ["t_min", "t_max", "wind_max", "rain", "use_feels", "sun_elev"]:
    summ["by_" + p] = {str(k): {"hvh_mean_rank": round(v["rank_hvh"].mean(), 2), "hvh_last_pct": round((v["rank_hvh"] == 9).mean() * 100), "vs_mean_rank": round(v["rank_vs"].mean(), 2), "vs_last_pct": round((v["rank_vs"] == 9).mean() * 100)} for k, v in df.groupby(p)}
summ["best_rank_hvh"] = df.sort_values("rank_hvh").head(5).to_dict("records")
summ["best_rank_vs"] = df.sort_values("rank_vs").head(5).to_dict("records")
json.dump(summ, open(outdir + "/sensitivity.json", "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(summ, indent=1, ensure_ascii=False, default=str)[:5000])
