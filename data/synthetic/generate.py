import json, random, math, datetime as dt
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
random.seed(42)
t0 = dt.date(2026, 12, 17)
vs = ["Gokak", "Ghataprabha", "Konnur", "Mamadapur", "Kaujalagi", "Arabhavi", "Mudalagi", "Kallolli"]
vr = {"Co 86032": (300, 22.0), "CoM 0265": (330, 21.5), "Co 0238": (280, 21.0), "CoVSI 9805": (310, 22.5)}
lo = (74.70, 75.20)
la = (15.98, 16.35)


def brx(ag, v, rn=0.0):
    md, mx = vr[v]
    b = 8 + (mx - 8) / (1 + math.exp(-(ag - md) / 35))
    if ag > md + 150:
        b -= (ag - md - 150) * 0.02
    b -= min(rn, 200) * 0.01
    return max(b, 7.0)


pl = []
for i in range(1000):
    v = random.choice(list(vr))
    ag = int(rng.integers(200, 480))
    ar = round(float(rng.uniform(0.4, 4.0)), 2)
    pl.append(dict(
        plot_id=f"P-{i+1:03d}", farmer_id=f"F{i+1:03d}", village=random.choice(vs),
        lat=round(float(rng.uniform(*la)), 5), lon=round(float(rng.uniform(*lo)), 5),
        variety=v, planting_date=str(t0 - dt.timedelta(days=ag)), area_acres=ar,
        expected_tonnes=round(ar * float(rng.normal(40, 6)), 1),
    ))
pdf = pd.DataFrame(pl)

rows = []
for p in pl:
    pd0 = dt.date.fromisoformat(p["planting_date"])
    for k in range(int(rng.integers(3, 7))):
        d = t0 - dt.timedelta(days=int(rng.integers(0, 90)))
        ag = (d - pd0).days
        rn = float(rng.gamma(1.0, 20.0))
        rows.append(dict(
            plot_id=p["plot_id"], date=str(d), crop_age_days=ag, variety=p["variety"],
            rain_last30_mm=round(rn, 1), brix=round(brx(ag, p["variety"], rn) + float(rng.normal(0, 0.8)), 1),
        ))
bdf = pd.DataFrame(rows).sort_values(["plot_id", "date"])
bdf["label"] = pd.cut(bdf.brix, [-1, 16, 18, 99], labels=["Not ready", "~2 weeks", "Ready"])
pdf.to_csv("plots.csv", index=False)
bdf.to_csv("brix_readings.csv", index=False)

ml = {
    "name": "Gokak demo mill", "mill_capacity_tcd": 5000, "season_start": "2026-10-15",
    "season_end": "2027-04-15", "note": "mill capacity",
}
json.dump(ml, open("mills.json", "w"), indent=2)

lt = bdf.sort_values("date").groupby("plot_id").last().reset_index().merge(
    pdf[["plot_id", "farmer_id", "village", "expected_tonnes"]], on="plot_id"
)
q = lt.sort_values("brix", ascending=False).to_dict("records")
sc, dy, us = [], 0, 0.0
for r in q:
    if dy >= 15:
        break
    if us + r["expected_tonnes"] > ml["mill_capacity_tcd"]:
        dy += 1
        us = 0.0
    if dy >= 15:
        break
    us += r["expected_tonnes"]
    sc.append(dict(
        date=str(t0 + dt.timedelta(days=dy + 1)), village=r["village"], plot=r["plot_id"],
        farmer=r["farmer_id"], tonnes=r["expected_tonnes"], brix=r["brix"], status="scheduled",
    ))
json.dump(sc, open("schedule_15d.json", "w"), indent=2, ensure_ascii=False)
print(len(pdf), "plots,", len(bdf), "Brix readings,", len(sc), "scheduled; label counts:\n", bdf.label.value_counts())
