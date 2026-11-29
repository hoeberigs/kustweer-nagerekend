import sys
import json
import itertools
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, climatology, annual_by_year, DEFAULT, BUGGY, MAIN, SHORT

raw, outdir = sys.argv[1], sys.argv[2]
OTHERS = [s for s in MAIN if s != 330]
d = prepare(raw, MAIN + [215, 210])
out = {}


def annual_matrix(dd, cfg, missing="scale"):
    day, ro, to, wo, valid = flags(dd, cfg)
    g = monthly_hours(dd, ro & to & wo, day, valid, missing)
    return annual_by_year(g).unstack("STN")


def rank_of(series, target):
    return int(series.rank(ascending=False)[target])


def sub(dd, stations, y0, y1):
    return dd[dd["STN"].isin(stations) & (dd["year"] >= y0) & (dd["year"] <= y1)]


res = {}
for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    A = annual_matrix(d, cfg)
    r = {}
    for proxy, y0, y1 in [(330, 1996, 2025), (330, 1996, 2015), (210, 1996, 2015), (330, 2015, 2025), (215, 2015, 2025)]:
        a = A.loc[y0:y1, [proxy] + OTHERS].dropna()
        m = a.mean()
        r[f"{SHORT[proxy]} {y0}-{y1}"] = {"rank": rank_of(m, proxy), "hours": round(m[proxy]), "median_others": round(m[OTHERS].median()), "years": len(a), "best_other": SHORT[m[OTHERS].idxmax()], "worst_other": SHORT[m[OTHERS].idxmin()], "worst_other_hours": round(m[OTHERS].min())}
    nowind = dict(cfg, wind_max=None, gust_max=None)
    An = annual_matrix(d, nowind)
    for proxy, y0, y1 in [(330, 1996, 2025), (210, 1996, 2015), (215, 2015, 2025)]:
        a = An.loc[y0:y1, [proxy] + OTHERS].dropna()
        m = a.mean()
        r[f"zonder windcriterium {SHORT[proxy]} {y0}-{y1}"] = {"rank": rank_of(m, proxy), "hours": round(m[proxy]), "median_others": round(m[OTHERS].median()), "years": len(a)}
    res[name] = r
out["proxy"] = res

ws = d.groupby("STN")["ws"].mean().round(2)
ws_common = d[(d["year"] >= 2015) & (d["year"] <= 2015 + 1)].groupby("STN")["ws"].mean().round(2)
out["mean_wind"] = {SHORT[s]: float(ws[s]) for s in ws.index}
out["mean_wind_2015_2016"] = {SHORT[s]: float(ws_common[s]) for s in ws_common.index}

boot = {}
rng = np.random.default_rng(42)
for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    A = annual_matrix(d, cfg)
    for proxy, y0, y1 in [(330, 1996, 2025), (215, 2015, 2025), (210, 1996, 2015)]:
        a = A.loc[y0:y1, [proxy] + OTHERS].dropna()
        X = a.to_numpy()
        n = len(X)
        idx = rng.integers(0, n, size=(5000, n))
        means = X[idx].mean(axis=1)
        ranks = (-means).argsort(axis=1).argsort(axis=1)[:, 0] + 1
        diffs = means[:, :1] - means[:, 1:]
        ci = {SHORT[s]: [round(float(np.percentile(diffs[:, j], 2.5))), round(float(np.percentile(diffs[:, j], 97.5)))] for j, s in enumerate(OTHERS)}
        yearly_rank = pd.Series((-X).argsort(axis=1).argsort(axis=1)[:, 0] + 1).value_counts().sort_index()
        boot[f"{name} {SHORT[proxy]} {y0}-{y1}"] = {"rank_dist": {int(k): round(float((ranks == k).mean() * 100), 1) for k in range(1, 10) if (ranks == k).any()}, "diff_ci": ci, "years": n, "yearly_rank_counts": {int(k): int(v) for k, v in yearly_rank.items()}, "dh_year_min": round(float(X[:, 0].min())), "dh_year_max": round(float(X[:, 0].max()))}
out["bootstrap"] = boot

clim = {}
for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    A = annual_matrix(d, cfg)
    for y0, y1 in [(1996, 2010), (2011, 2025)]:
        a = A.loc[y0:y1, MAIN].dropna()
        m = a.mean()
        clim[f"{name} {y0}-{y1}"] = {"rank": rank_of(m, 330), "hours": {SHORT[s]: round(m[s]) for s in MAIN}}
    for crit in ["rain", "temp", "wind"]:
        pass
day, ro, to, wo, valid = flags(d, DEFAULT)
f = pd.DataFrame({"STN": d["STN"], "per": np.where(d["year"] <= 2010, "1996-2010", "2011-2025"), "dv": day & valid, "rain": ~ro & day & valid, "temp": ~to & day & valid, "wind": ~wo & day & valid})
f = f[f["STN"].isin(MAIN)].groupby(["STN", "per"]).sum()
fs = (f[["rain", "temp", "wind"]].div(f["dv"], axis=0) * 100).round(1)
clim["fail_share"] = {f"{SHORT[s]} {p}": fs.loc[(s, p)].to_dict() for s, p in fs.index}
out["climate"] = clim

miss = {}
mask_cols = ["rain", "rdur", "feels", "ws"]
dm = d[d["STN"].isin(MAIN)].copy()
allvalid = dm.assign(v=dm[mask_cols].notna().all(axis=1)).groupby("time_end")["v"].transform("all")
for name, cfg in [("standaard", DEFAULT)]:
    m1 = annual_matrix(dm, cfg, "scale").loc[1996:2025].mean()
    m2 = annual_matrix(dm, cfg, "zero").loc[1996:2025].mean()
    dc = dm[allvalid.to_numpy()]
    day, ro, to, wo, valid = flags(dc, cfg)
    g = monthly_hours(dc, ro & to & wo, day, valid, "zero")
    m3 = g["hours"].groupby(level=["STN", "year"]).sum().groupby(level="STN").mean()
    miss = {"opschalen": {SHORT[s]: round(m1[s]) for s in MAIN}, "ontbrekend_is_onbruikbaar": {SHORT[s]: round(m2[s]) for s in MAIN}, "gemeenschappelijk_masker": {SHORT[s]: round(m3[s]) for s in MAIN}, "share_hours_dropped_by_mask": round(float(1 - allvalid.mean()) * 100, 2)}
    miss["ranks"] = {k: rank_of(pd.Series(v), "Den Haag") for k, v in miss.items() if isinstance(v, dict)}
out["missing"] = miss

breaks = {}
dy = d[d["STN"].isin(MAIN + [215, 210])]
day, ro, to, wo, valid = flags(dy, DEFAULT)
yy = pd.DataFrame({"STN": dy["STN"], "year": dy["year"], "ws": np.where(day, dy["ws"], np.nan), "wfail": np.where(day & valid, ~wo, np.nan), "rfail": np.where(day & valid, ~ro, np.nan), "sun": dy["sun"]})
ann = yy.groupby(["STN", "year"]).agg(ws=("ws", "mean"), wfail=("wfail", "mean"), rfail=("rfail", "mean"), sun=("sun", "sum"))
for var in ["ws", "wfail", "rfail", "sun"]:
    M = ann[var].unstack("STN")
    ref = M[[s for s in MAIN if s != 330]].median(axis=1)
    bv = {}
    for s in MAIN + [215, 210]:
        x = (M[s] - ref).dropna()
        if len(x) < 8:
            continue
        best = None
        for k in range(3, len(x) - 3):
            a, b = x.iloc[:k], x.iloc[k:]
            t = abs(a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b) + 1e-12)
            if best is None or t > best[0]:
                best = (t, int(x.index[k]), float(b.mean() - a.mean()), float(x.std()))
        bv[SHORT[s]] = {"t": round(best[0], 1), "break_year": best[1], "shift": round(best[2], 4), "sd": round(best[3], 4)}
    breaks[var] = bv
out["breaks"] = breaks
out["annual_series"] = {var: {SHORT[s]: {int(y): round(float(v), 4) for y, v in ann[var].unstack("STN")[s].dropna().items()} for s in [330, 215, 210, 344, 260]} for var in ["ws", "wfail"]}

rep = {}
dd = d[d["STN"].isin(MAIN + [215])].copy()
dd["date"] = dd["mid"].dt.date
daily = dd.groupby(["STN", "date"]).agg(n=("rain", "count"), ns=("sun", "count"), rain=("rain", "sum"), rdur=("rdur", "sum"), sun=("sun", "sum"), year=("year", "first"), month=("month", "first"))
dr = daily[daily["n"] == 24]
dsun = daily[daily["ns"] == 24]
per_year = pd.DataFrame({
    "zonuren": dsun.groupby(["STN", "year"])["sun"].sum(),
    "grijze_dagen": dsun.assign(g=dsun["sun"] < 1).groupby(["STN", "year"])["g"].sum(),
    "regenuren": dr.groupby(["STN", "year"])["rdur"].sum(),
    "natte_dagen": dr.assign(w=dr["rain"] >= 1).groupby(["STN", "year"])["w"].sum(),
    "neerslag_mm": dr.groupby(["STN", "year"])["rain"].sum(),
})
cnt = dsun.groupby(["STN", "year"]).size()
per_year = per_year[cnt.reindex(per_year.index).fillna(0) >= 360]
for per, (y0, y1) in {"1996-2025": (1996, 2025), "2015-2025": (2015, 2025)}.items():
    py = per_year[(per_year.index.get_level_values("year") >= y0) & (per_year.index.get_level_values("year") <= y1)]
    m = py.groupby(level="STN").mean().round(0)
    rep[per] = {c: {SHORT[s]: float(m.loc[s, c]) for s in m.index} for c in m.columns}
monthly_grey = dsun.assign(g=dsun["sun"] < 1).groupby(["STN", "year", "month"])["g"].mean().groupby(level=["STN", "month"]).mean().unstack("month") * 100
rep["grey_share_by_month"] = {SHORT[s]: [round(float(x), 1) for x in monthly_grey.loc[s]] for s in monthly_grey.index}
monthly_sun = dsun.groupby(["STN", "year", "month"])["sun"].sum().groupby(level=["STN", "month"]).mean().unstack("month")
rep["sun_by_month"] = {SHORT[s]: [round(float(x), 0) for x in monthly_sun.loc[s]] for s in monthly_sun.index}
out["reputation"] = rep

prac = {}
for proxy in [330, 215]:
    dp = d[d["STN"] == proxy]
    if proxy == 215:
        dp = dp[dp["year"] >= 2015]
    for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
        day, ro, to, wo, valid = flags(dp, cfg)
        ok = ro & to & wo
        t = pd.DataFrame({"month": dp["month"], "h": dp["local_hour"], "day": day & valid, "ok": ok & day & valid})
        t = t[t["day"]]
        p = t.groupby(["month", "h"])["ok"].mean().unstack("h") * 100
        prac[f"{name} {SHORT[proxy]}"] = {int(m): {int(h): round(float(v), 0) for h, v in row.dropna().items()} for m, row in p.iterrows()}
        dp2 = dp.assign(ok=ok & day & valid, date=dp["mid"].dt.date)
        def run2(x):
            v = x.to_numpy()
            return bool(np.any(v[:-1] & v[1:])) if len(v) > 1 else False
        w = dp2.groupby(["date"]).agg(month=("month", "first"), win=("ok", run2))
        prac[f"window2h {name} {SHORT[proxy]}"] = {int(m): round(float(v) * 100, 0) for m, v in w.groupby("month")["win"].mean().items()}
out["practical"] = prac

json.dump(out, open(outdir + "/robust.json", "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps({k: out[k] for k in ["proxy", "mean_wind", "missing", "climate"]}, indent=1, ensure_ascii=False)[:6000])
