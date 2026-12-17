import json
import subprocess
import sys

import numpy as np
import pandas as pd

import maturity as m

ha_c = 0.4047


def fields_path():
    p1 = m.REAL / "fields.geojson"
    if p1.exists():
        return p1
    p2 = m.SYN / "fields.geojson"
    if not p2.exists():
        subprocess.run([sys.executable, str(m.ROOT / "scripts" / "make_demo_fields.py")], check=True)
    return p2


def load_fields():
    p = fields_path()
    gj = json.loads(p.read_text())
    gj["synthetic"] = p.parent == m.SYN
    return gj


def pick_fields(df, gj, sd=5):
    arr = []
    for f in gj["features"]:
        if f["properties"]["area_ha"] >= 0.3:
            arr.append(f)
    if len(arr) < len(df):
        raise ValueError("not enough fields")
    sc = []
    for f in arr:
        v = f["properties"].get("cane_score") or 0
        sc.append(v + 0.02)
    w = np.array(sc) ** 3
    idx = np.random.default_rng(sd).choice(len(arr), size=len(df), replace=False, p=w / w.sum())
    res = {}
    i = 0
    for pid in df.plot_id:
        res[pid] = arr[idx[i]]
        i += 1
    return res


def registered_plots():
    df = pd.read_csv(m.SYN / "plots.csv")
    gj = load_fields()
    mp = pick_fields(df, gj)
    out = []
    for p in df.itertuples():
        f = mp[p.plot_id]
        ha = f["properties"]["area_ha"]
        y = p.expected_tonnes / (p.area_acres * ha_c)
        out.append({
            "type": "Feature",
            "geometry": f["geometry"],
            "properties": {
                "plot_id": p.plot_id,
                "farmer_id": p.farmer_id,
                "village": p.village,
                "variety": p.variety,
                "planting_date": p.planting_date,
                "field_id": f["properties"]["field_id"],
                "area_ha": ha,
                "expected_tonnes": round(ha * y, 1),
                "synthetic": True,
            },
        })
    return {
        "type": "FeatureCollection",
        "name": "Registered cane plots",
        "fields_synthetic": gj["synthetic"],
        "features": out,
    }
