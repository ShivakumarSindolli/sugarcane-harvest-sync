import argparse
import json
import math
import pathlib

import numpy as np

rt = pathlib.Path(__file__).resolve().parents[1]
rl = rt / "data" / "real" / "fields.geojson"
ot = rt / "data" / "synthetic" / "fields.geojson"
x0, y0, sz = 74.83, 16.17, 10_000
tr = 1_500


def mk(sd=11):
    rng = np.random.default_rng(sd)
    mx = 111_320 * math.cos(math.radians(y0))
    my = 111_320

    def ll(x, y):
        return [round(x0 + x / mx, 6), round(y0 + y / my, 6)]

    def cts(lo, hi, st):
        o = [lo]
        while o[-1] < hi:
            o.append(o[-1] + rng.uniform(*st))
        return np.array(o)

    hf = sz / 2
    xs = cts(-hf, hf, (60, 180))
    ys = cts(-hf, hf, (60, 170))
    jx = rng.uniform(-18, 18, (len(xs), len(ys)))
    jy = rng.uniform(-18, 18, (len(xs), len(ys)))
    wv = [(rng.uniform(0.3, 1.2) / 1000, rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)) for _ in range(4)]

    def wt(x, y):
        return sum(math.sin(k * (x * math.cos(a) + y * math.sin(a)) + ph) for k, a, ph in wv) / len(wv)

    fs = []
    i = 0
    while i < len(xs) - 1:
        sp = 2 if rng.random() < 0.15 and i + 2 < len(xs) else 1
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + sp]) / 2, (ys[j] + ys[j + 1]) / 2
            if math.hypot(cx, cy) < tr or rng.random() < 0.12:
                continue
            cr = [(i, j), (i + sp, j), (i + sp, j + 1), (i, j + 1)]
            pts = [(xs[a] + jx[a, b], ys[b] + jy[a, b]) for a, b in cr]
            ar = 0.5 * abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 10_000
            if not 0.3 <= ar <= 3.0:
                continue
            w = wt(cx, cy)
            cn = float(np.clip(0.45 + 0.35 * w + rng.normal(0, 0.18), 0, 1))
            nv = float(np.clip(0.25 + 0.4 * cn + rng.normal(0, 0.06), 0.05, 0.9))
            rg = [ll(x, y) for x, y in pts]
            fs.append({
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [rg + [rg[0]]]},
                "properties": {"field_id": f"F{len(fs) + 1:05d}", "area_ha": round(ar, 2), "ndvi_mean": round(nv, 3), "cane_score": round(cn, 2)},
            })
        i += sp
    return {"type": "FeatureCollection", "name": "Demo field mosaic around Gokak", "synthetic": True, "features": fs}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if rl.exists() and not a.force:
        print("data/real/fields.geojson found, nothing to do")
    else:
        gj = mk()
        ot.write_text(json.dumps(gj))
        print(len(gj["features"]), "demo fields ->", ot.relative_to(rt))
