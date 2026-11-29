import sys
import json
import numpy as np
import pandas as pd
sys.path.insert(0, sys.argv[3])
from usable import prepare, flags, DEFAULT

d = prepare(sys.argv[1], [330, 260])
day, ro, to, wo, valid = flags(d, DEFAULT)
local = d["mid"].dt.tz_localize("UTC").dt.tz_convert("Europe/Amsterdam")
doy = local.dt.dayofyear.to_numpy()
leap = local.dt.is_leap_year.to_numpy()
doy = np.where(leap & (doy > 59), doy - 1, doy)
doy = np.clip(doy, 1, 365)
f = pd.DataFrame({
    "STN": d["STN"].to_numpy(), "doy": doy, "h": local.dt.hour.to_numpy(),
    "day": day.astype(float),
    "usable": np.where(valid, (ro & to & wo & day).astype(float), np.nan),
    "sun": np.where(d["sun"].notna(), (d["sun"] >= 0.5).astype(float), np.nan),
    "wet": np.where(d["rdur"].notna(), (d["rdur"] > 0).astype(float), np.nan),
    "wind": np.where(d["ws"].notna(), (d["ws"] >= 8.0).astype(float), np.nan),
})
out = {}
for s, name in [(330, "hvh"), (260, "bilt")]:
    g = f[f["STN"] == s].groupby(["doy", "h"]).mean(numeric_only=True)
    out[name] = {}
    for layer in ["day", "usable", "sun", "wet", "wind"]:
        M = g[layer].unstack("h").reindex(index=range(1, 366), columns=range(24)).to_numpy()
        K = 5
        P = np.concatenate([M[-K:], M, M[:K]])
        S = np.array([np.nanmean(P[i:i + 2 * K + 1], axis=0) for i in range(365)])
        q = np.clip(np.round(np.nan_to_num(S) * 35), 0, 35).astype(int)
        out[name][layer] = "".join(np.base_repr(v, 36).lower() for v in q.T.flatten())
    print(name, {k: round(float(np.nanmean(g[k])), 3) for k in ["day", "usable", "sun", "wet", "wind"]})
json.dump(out, open(sys.argv[2], "w"))
print(len(json.dumps(out)))
