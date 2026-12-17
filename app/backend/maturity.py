import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
SYN = ROOT / "data" / "synthetic"
REAL = ROOT / "data" / "real"
MODEL_PATH = ROOT / "models" / "maturity.joblib"

CLASSES = ["Not ready", "Approaching", "Ready", "Over-mature"]
v_list = ["Co 86032", "CoM 0265", "Co 0238", "CoVSI 9805"]
b_ok = 18.0
b_mid = 16.0
old_a = 450


def label(b, a):
    if b >= b_ok and a >= old_a:
        return "Over-mature"
    if b >= b_ok:
        return "Ready"
    if b >= b_mid:
        return "Approaching"
    return "Not ready"


def load_brix():
    df = pd.read_csv(SYN / "brix_readings.csv", parse_dates=["date"])
    res = []
    for i in range(len(df)):
        res.append(label(df["brix"].iloc[i], df["crop_age_days"].iloc[i]))
    df["maturity"] = res
    return df


def get_rain():
    f = REAL / "weather_openmeteo.csv"
    if not f.exists():
        return None
    w = pd.read_csv(f)
    dc = None
    rc = None
    for c in w.columns:
        if "date" in c.lower() or "time" in c.lower():
            if dc is None:
                dc = c
        if "precip" in c.lower() or "rain" in c.lower():
            if rc is None:
                rc = c
    if rc is None or dc is None:
        return None
    w = w.rename(columns={dc: "date", rc: "rain_mm"})[["date", "rain_mm"]]
    w["date"] = pd.to_datetime(w.date).dt.normalize()
    w = w.groupby("date").rain_mm.sum().asfreq("D", fill_value=0)
    return w.rolling(30, min_periods=1).sum().rename("rain_last30_real")


def get_s2():
    f = REAL / "s2_indices.csv"
    if not f.exists():
        return None
    s = pd.read_csv(f)
    s.columns = [c.lower() for c in s.columns]
    if "ndvi" not in s.columns or "date" not in s.columns:
        return None
    s["date"] = pd.to_datetime(s.date).dt.normalize()
    cs = ["date", "ndvi"]
    if "ndre" in s.columns:
        cs.append("ndre")
    return s[cs].groupby("date").mean().sort_index()


def add_features(df):
    out = df.copy()
    w = get_rain()
    if w is not None:
        r = out.date.dt.normalize().map(w)
        out["rain_last30_mm"] = r.fillna(out.rain_last30_mm)
    s = get_s2()
    if s is not None:
        s = s.reset_index()
        out["date"] = out.date.astype("datetime64[ns]")
        s["date"] = s.date.astype("datetime64[ns]")
        out = pd.merge_asof(out.sort_values("date"), s, on="date", direction="backward", tolerance=pd.Timedelta(days=20)).sort_index()
    out["month"] = out.date.dt.month
    for v in v_list:
        out["var_" + v] = (out.variety == v).astype(int)
    return out


def feature_columns(df):
    cs = ["crop_age_days", "rain_last30_mm", "month"]
    for v in v_list:
        cs.append("var_" + v)
    for c in ("ndvi", "ndre"):
        if c in df.columns and df[c].notna().any():
            cs.append(c)
    return cs


def days_to_ready(df):
    out = pd.Series(np.nan, index=df.index)
    for _, g in df.sort_values("date").groupby("plot_id"):
        r = g[g.brix >= b_ok]
        if r.empty:
            continue
        d0 = r.date.iloc[0]
        out[g.index] = (d0 - g.date).dt.days.clip(lower=0)
    return out
