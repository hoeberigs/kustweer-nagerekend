import numpy as np
import pandas as pd

STATIONS = {
    330: ("Den Haag (Hoek van Holland)", 4.122, 51.992),
    215: ("Voorschoten", 4.437, 52.141),
    210: ("Valkenburg", 4.430, 52.171),
    344: ("Rotterdam", 4.447, 51.962),
    260: ("Utrecht (De Bilt)", 5.180, 52.100),
    240: ("Amsterdam (Schiphol)", 4.790, 52.318),
    370: ("Eindhoven", 5.377, 51.451),
    380: ("Maastricht", 5.762, 50.906),
    280: ("Groningen (Eelde)", 6.585, 53.125),
    310: ("Vlissingen", 3.596, 51.442),
    235: ("Den Helder (De Kooy)", 4.781, 52.928),
}
MAIN = [330, 344, 260, 240, 370, 380, 280, 310, 235]
SHORT = {330: "Den Haag", 215: "Voorschoten", 210: "Valkenburg", 344: "Rotterdam", 260: "Utrecht", 240: "Amsterdam", 370: "Eindhoven", 380: "Maastricht", 280: "Groningen", 310: "Vlissingen", 235: "Den Helder"}

DEFAULT = dict(sun_elev=0.0, rain_mm=0.05, rain_dur_h=0.1, next_hour_dry=False, t_min=5.0, t_max=28.0, use_feels=True, wind_max=8.0, gust_max=None)
BUGGY = dict(sun_elev=0.0, rain_mm=0.0, rain_dur_h=0.0, next_hour_dry=True, t_min=8.0, t_max=25.0, use_feels=True, wind_max=5.5, gust_max=12.0)


def solar_elevation(t_utc, lon, lat):
    doy = t_utc.dt.dayofyear.to_numpy()
    hr = (t_utc.dt.hour + t_utc.dt.minute / 60.0).to_numpy()
    g = 2 * np.pi / 365.0 * (doy - 1 + (hr - 12) / 24.0)
    eot = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    decl = 0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g) - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g)
    tst = hr * 60 + eot + 4 * lon
    ha = np.radians(tst / 4.0 - 180.0)
    la = np.radians(lat)
    cz = np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(ha)
    return np.degrees(np.arcsin(np.clip(cz, -1, 1)))


def prepare(path, stations, y0=1996, y1=2025):
    d = pd.read_parquet(path)
    d = d[d["STN"].isin(stations)].copy()
    d["mid"] = d["time_end"] - pd.Timedelta(minutes=30)
    d["year"] = d["mid"].dt.year
    d = d[(d["year"] >= y0) & (d["year"] <= y1)]
    d = d.sort_values(["STN", "time_end"]).reset_index(drop=True)
    d["month"] = d["mid"].dt.month
    d["elev"] = np.nan
    for s in d["STN"].unique():
        m = d["STN"] == s
        _, lon, lat = STATIONS[s]
        d.loc[m, "elev"] = solar_elevation(d.loc[m, "mid"], lon, lat)
    d["ws"] = d["FH"] / 10.0
    d["gust"] = d["FX"] / 10.0
    d["ta"] = d["T"] / 10.0
    d["rain"] = np.where(d["RH"] == -1, 0.02, d["RH"] / 10.0)
    d["rdur"] = d["DR"] / 10.0
    d["sun"] = np.where(d["SQ"] == -1, 0.02, d["SQ"] / 10.0)
    e = d["U"] / 100.0 * 6.105 * np.exp(17.27 * d["ta"] / (237.7 + d["ta"]))
    d["feels"] = d["ta"] + 0.33 * e - 0.70 * d["ws"] - 4.0
    nxt = d.groupby("STN")["rain"].shift(-1)
    nxtd = d.groupby("STN")["rdur"].shift(-1)
    d["rain_next"] = nxt
    d["rdur_next"] = nxtd
    local = d["mid"].dt.tz_localize("UTC").dt.tz_convert("Europe/Amsterdam")
    d["local_hour"] = local.dt.hour
    return d


def flags(d, cfg):
    day = d["elev"].to_numpy() > cfg["sun_elev"]
    r, rd = d["rain"].to_numpy(), d["rdur"].to_numpy()
    if cfg["rain_mm"] <= 0:
        rain_ok = (r == 0) & (rd <= cfg["rain_dur_h"])
    else:
        rain_ok = (r < cfg["rain_mm"]) & (rd <= cfg["rain_dur_h"])
    rain_valid = ~(np.isnan(r) | np.isnan(rd))
    if cfg["next_hour_dry"]:
        rn, rdn = d["rain_next"].to_numpy(), d["rdur_next"].to_numpy()
        rain_ok = rain_ok & (np.nan_to_num(rn, nan=0) == 0) & (np.nan_to_num(rdn, nan=0) == 0)
        rain_valid = rain_valid & ~(np.isnan(rn) | np.isnan(rdn))
    tv = d["feels"].to_numpy() if cfg["use_feels"] else d["ta"].to_numpy()
    temp_ok = (tv >= cfg["t_min"]) & (tv <= cfg["t_max"])
    temp_valid = ~np.isnan(tv)
    ws = d["ws"].to_numpy()
    wind_ok = np.ones(len(d), bool) if cfg["wind_max"] is None else ws < cfg["wind_max"]
    wind_valid = ~np.isnan(ws)
    if cfg["gust_max"] is not None:
        g = d["gust"].to_numpy()
        wind_ok = wind_ok & (g < cfg["gust_max"])
        wind_valid = wind_valid & ~np.isnan(g)
    valid = rain_valid & temp_valid & wind_valid
    return day, rain_ok, temp_ok, wind_ok, valid


def monthly_hours(d, ok, day, valid, missing="scale"):
    f = pd.DataFrame({"STN": d["STN"].to_numpy(), "year": d["year"].to_numpy(), "month": d["month"].to_numpy(), "day": day, "dv": day & valid, "u": ok & day & valid})
    g = f.groupby(["STN", "year", "month"]).agg(day=("day", "sum"), dv=("dv", "sum"), u=("u", "sum"))
    if missing == "scale":
        g["hours"] = np.where(g["dv"] > 0, g["u"] / g["dv"].where(g["dv"] > 0) * g["day"], np.nan)
    else:
        g["hours"] = g["u"].astype(float)
    g.loc[g["dv"] < 0.8 * g["day"], "hours"] = np.nan
    return g


def climatology(g):
    m = g["hours"].groupby(level=["STN", "month"]).mean().unstack("month")
    return m


def annual_by_year(g):
    a = g["hours"].unstack("month")
    a = a.dropna(thresh=12)
    return a.sum(axis=1)


def usable(d, cfg, missing="scale"):
    day, ro, to, wo, valid = flags(d, cfg)
    ok = ro & to & wo
    return monthly_hours(d, ok, day, valid, missing)
