import sys
import os
import urllib.request

out = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
os.makedirs(out, exist_ok=True)
base = "https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens/uurgeg_{s}_{p}.zip"
for s in [330, 215, 210, 344, 260, 240, 370, 380, 280, 310, 235]:
    for p in ["1991-2000", "2001-2010", "2011-2020", "2021-2030"]:
        dest = os.path.join(out, f"uurgeg_{s}_{p}.zip")
        if os.path.exists(dest):
            continue
        try:
            urllib.request.urlretrieve(base.format(s=s, p=p), dest)
            print("ok", s, p)
        except Exception as e:
            print("missing", s, p, e)
