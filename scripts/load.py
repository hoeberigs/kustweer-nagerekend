import sys
import glob
import os
import io
import pandas as pd

ext_dir, out_path = sys.argv[1], sys.argv[2]
cols = ["STN", "YYYYMMDD", "HH", "DD", "FH", "FF", "FX", "T", "T10N", "TD", "SQ", "Q", "DR", "RH", "P", "VV", "N", "U", "WW", "IX", "M", "R", "S", "O", "Y"]
keep = ["STN", "YYYYMMDD", "HH", "FH", "FX", "T", "TD", "SQ", "Q", "DR", "RH", "U", "N"]
frames = []
for f in sorted(glob.glob(os.path.join(ext_dir, "uurgeg_*.txt"))):
    with open(f, encoding="latin-1") as fh:
        rows = [ln for ln in fh if ln.lstrip()[:1].isdigit()]
    df = pd.read_csv(io.StringIO("".join(rows)), header=None, names=cols, skipinitialspace=True, low_memory=False)
    if df.empty:
        continue
    df = df[keep].apply(pd.to_numeric, errors="coerce")
    frames.append(df)
d = pd.concat(frames, ignore_index=True)
d = d.drop_duplicates(["STN", "YYYYMMDD", "HH"])
date = pd.to_datetime(d["YYYYMMDD"].astype(int).astype(str), format="%Y%m%d")
d["time_end"] = date + pd.to_timedelta(d["HH"], unit="h")
d["STN"] = d["STN"].astype(int)
d = d.drop(columns=["YYYYMMDD", "HH"])
d.to_parquet(out_path, index=False)
print(d.shape, d["time_end"].min(), d["time_end"].max())
print(d.groupby("STN")["time_end"].agg(["min", "max", "count"]))
