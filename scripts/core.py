import sys
import json
import itertools
import math
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, climatology, annual_by_year, DEFAULT, BUGGY, MAIN, SHORT

P, Y0, Y1 = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
MAIN = [P] + [s for s in MAIN if s != 330]
d = prepare(sys.argv[1], MAIN, Y0, Y1)
out = {}
SEAS = {"winter": [12, 1, 2], "lente": [3, 4, 5], "zomer": [6, 7, 8], "herfst": [9, 10, 11]}


def summarise(cfg):
    day, ro, to, wo, valid = flags(d, cfg)
    g = monthly_hours(d, ro & to & wo, day, valid)
    clim = climatology(g)
    ann = annual_by_year(g).groupby(level="STN").agg(["mean", "std", "count"])
    res = {"monthly": {SHORT[s]: [round(x, 1) for x in clim.loc[s]] for s in clim.index}}
    res["annual"] = {SHORT[s]: round(ann.loc[s, "mean"], 0) for s in ann.index}
    res["annual_sd"] = {SHORT[s]: round(ann.loc[s, "std"], 0) for s in ann.index}
    res["years"] = {SHORT[s]: int(ann.loc[s, "count"]) for s in ann.index}
    r = ann["mean"].rank(ascending=False).astype(int)
    res["rank_dh"] = int(r.loc[P])
    res["seasons"] = {k: {SHORT[s]: round(clim.loc[s, v].sum(), 0) for s in clim.index} for k, v in SEAS.items()}
    res["season_rank_dh"] = {k: int(pd.Series(res["seasons"][k]).rank(ascending=False)[SHORT[P]]) for k in SEAS}
    res["month_rank_dh"] = [int(clim[m].rank(ascending=False).loc[P]) for m in range(1, 13)]
    dg = monthly_hours(d, np.ones(len(d), bool), day, valid)
    res["daylight"] = {SHORT[s]: [round(x, 0) for x in climatology(dg).loc[s]] for s in clim.index}
    fr = pd.DataFrame({"STN": d["STN"], "dv": day & valid, "rain": ~ro & day & valid, "temp": ~to & day & valid, "wind": ~wo & day & valid}).groupby("STN").sum()
    res["fail_share"] = {SHORT[s]: {k: round(100 * fr.loc[s, k] / fr.loc[s, "dv"], 1) for k in ["rain", "temp", "wind"]} for s in fr.index}
    return res, day, ro, to, wo, valid


for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    res, day, ro, to, wo, valid = summarise(cfg)
    crit = {"rain": ro, "temp": to, "wind": wo}
    v = {}
    for k in range(4):
        for S in itertools.combinations(crit, k):
            ok = np.ones(len(d), bool)
            for c in S:
                ok &= crit[c]
            g = monthly_hours(d, ok, day, valid)
            clim = climatology(g)
            v[frozenset(S)] = clim
    names = list(crit)
    shap = {}
    shap_m = {}
    for s in MAIN:
        if s == P:
            continue
        diff = {S: (v[S].loc[P] - v[S].loc[s]) for S in v}
        phi = {}
        for i in names:
            tot = 0
            others = [n for n in names if n != i]
            for k in range(len(others) + 1):
                for S in itertools.combinations(others, k):
                    w = math.factorial(k) * math.factorial(len(names) - k - 1) / math.factorial(len(names))
                    tot = tot + w * (diff[frozenset(S) | {i}] - diff[frozenset(S)])
            phi[i] = tot
        phi["daglicht"] = diff[frozenset()]
        shap[SHORT[s]] = {k: round(float(x.sum()), 0) for k, x in phi.items()}
        shap[SHORT[s]]["totaal"] = round(float(diff[frozenset(names)].sum()), 0)
        shap_m[SHORT[s]] = {k: [round(float(y), 1) for y in x] for k, x in phi.items()}
    res["shapley_annual"] = shap
    res["shapley_monthly"] = shap_m
    out[name] = res

json.dump(out, open(sys.argv[2] + f"/core_{P}_{Y0}_{Y1}.json", "w"), indent=1, ensure_ascii=False)
for name in out:
    print(name, "rank DH", out[name]["rank_dh"], "season ranks", out[name]["season_rank_dh"], "month ranks", out[name]["month_rank_dh"])
    print(pd.Series(out[name]["annual"]).sort_values(ascending=False).to_string())
    print(pd.DataFrame(out[name]["fail_share"]).T.to_string())
    print(pd.DataFrame(out[name]["shapley_annual"]).T.to_string())
