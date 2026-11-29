import sys
import json
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, monthly_hours, annual_by_year, DEFAULT, BUGGY, MAIN, SHORT

d = prepare(sys.argv[1], MAIN)
segs = {"1996-2007 oude pieropstelling": (1996, 2007), "2008-2012 nieuwe pier": (2008, 2012), "2013-2017 Splitsingsdam": (2013, 2017), "2019-2025 terug op pier": (2019, 2025), "1999-2025 na verplaatsing Rotterdam": (1999, 2025), "2015-2025 na verplaatsing Schiphol": (2015, 2025), "2010-2025 na verplaatsing De Bilt/Eelde/Beek/De Kooy": (2010, 2025)}
out = {}
for name, cfg in [("standaard", DEFAULT), ("buggy", BUGGY)]:
    day, ro, to, wo, valid = flags(d, cfg)
    A = annual_by_year(monthly_hours(d, ro & to & wo, day, valid)).unstack("STN")
    ws = d[day].groupby(["STN", "year"])["ws"].mean().unstack("STN")
    for k, (a, b) in segs.items():
        m = A.loc[a:b, MAIN].dropna().mean()
        out[f"{name} | {k}"] = {"rank": int(m.rank(ascending=False)[330]), "hours_dh": round(m[330]), "median_others": round(m.drop(330).median()), "ws_dh": round(float(ws.loc[a:b, 330].mean()), 2), "ws_next_windiest": round(float(ws.loc[a:b].drop(columns=330).mean().max()), 2)}
df = pd.DataFrame(out).T
print(df.to_string())
json.dump(out, open(sys.argv[2] + "/segments.json", "w"), indent=1, ensure_ascii=False)
