import sys
import json

o = sys.argv[1]
L = lambda f: json.load(open(f"{o}/{f}"))
c330 = L("core_330_1996_2025.json")
c330r = L("core_330_2015_2025.json")
c215 = L("core_215_2015_2025.json")
c210 = L("core_210_1996_2015.json")
rb = L("robust.json")
ex = L("extra.json")
se = L("sensitivity.json")
sg = L("segments.json")
out = {}
for k in ["standaard", "buggy"]:
    out[k] = {
        "annual_2015": {**{x: v for x, v in c215[k]["annual"].items()}, "Den Haag kust": c330r[k]["annual"]["Den Haag"]},
        "monthly_2015": {**c215[k]["monthly"], "Den Haag kust": c330r[k]["monthly"]["Den Haag"]},
        "annual_1996": c330[k]["annual"],
        "shap_vs": c215[k]["shapley_annual"],
        "shap_hvh": c330[k]["shapley_annual"],
        "fail_vs": c215[k]["fail_share"],
        "fail_hvh": c330[k]["fail_share"],
        "seasons_vs": c215[k]["seasons"],
        "seasons_hvh": c330r[k]["seasons"],
        "rank": {"hvh_1996": c330[k]["rank_dh"], "hvh_2015": c330r[k]["rank_dh"], "vs_2015": c215[k]["rank_dh"], "vk_1996_2015": c210[k]["rank_dh"]},
    }
out["daylight"] = c215["standaard"]["daylight"]["Utrecht"]
out["proxy"] = rb["proxy"]
out["bootstrap"] = rb["bootstrap"]
out["climate"] = rb["climate"]
out["missing"] = rb["missing"]
out["mean_wind"] = rb["mean_wind"]
out["reputation"] = rb["reputation"]
out["practical"] = rb["practical"]
out["extra"] = ex
out["sens"] = se
out["segments"] = sg
out["coast"] = L("coast.json")
CO = ["Den Haag", "Vlissingen", "Den Helder"]
IN = ["Rotterdam", "Utrecht", "Amsterdam", "Eindhoven", "Maastricht", "Groningen"]
rep15 = rb["reputation"]["2015-2025"]
fw = dict(c215["standaard"]["fail_share"])
fw["Den Haag"] = c330r["standaard"]["fail_share"]["Den Haag"]
ann = dict(c215["standaard"]["annual"])
ann["Den Haag"] = c330r["standaard"]["annual"]["Den Haag"]
mean = lambda d, ks: sum(d[k] for k in ks) / len(ks)
out["gradient"] = {
    "zon": [mean(rep15["zonuren"], CO), rep15["zonuren"]["Voorschoten"], mean(rep15["zonuren"], IN)],
    "wind": [mean({k: fw[k]["wind"] for k in CO}, CO), fw["Voorschoten"]["wind"], mean({k: fw[k]["wind"] for k in IN}, IN)],
    "uren": [mean(ann, CO), ann["Voorschoten"], mean(ann, IN)],
}
json.dump(out, open(f"{o}/report_data.json", "w"), ensure_ascii=False)
print(out["gradient"])
print(len(json.dumps(out)))
p = rb["practical"]
for key in ["buggy Voorschoten", "buggy Den Haag", "standaard Den Haag"]:
    print(key)
    for m in range(1, 13):
        row = p[key][str(m)] if str(m) in p[key] else p[key][m]
        best = sorted(row.items(), key=lambda x: -x[1])[:3]
        print(m, best)
for key in ["window2h buggy Voorschoten", "window2h buggy Den Haag", "window2h standaard Den Haag", "window2h standaard Voorschoten"]:
    print(key, p[key])
print(c215["buggy"]["monthly"]["Voorschoten"], c330r["buggy"]["monthly"]["Den Haag"])
print(rb["climate"]["fail_share"]["Den Haag 1996-2010"], rb["climate"]["fail_share"]["Den Haag 2011-2025"])
