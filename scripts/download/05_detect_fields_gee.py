import argparse
import datetime as dt
import json
import math
import os
import pathlib

import ee

ap = argparse.ArgumentParser()
ap.add_argument("--lon", type=float, default=74.83)
ap.add_argument("--lat", type=float, default=16.17)
ap.add_argument("--size-km", type=float, default=10.0)
ap.add_argument("--taluk", action="store_true")
ap.add_argument("--year", type=int, default=None)
ap.add_argument("--snic-size", type=int, default=12)
ap.add_argument("--compactness", type=float, default=1.0)
ap.add_argument("--max-fields", type=int, default=15000)
ap.add_argument("--drive", action="store_true")
ap.add_argument("--out", default="data/fields.geojson")
a = ap.parse_args()

ee.Initialize(project=os.environ["EE_PROJECT"])

if a.taluk:
    src = next(f for f in ["data/taluk.geojson", "data/real/taluk.geojson"] if os.path.exists(f))
    aoi = ee.FeatureCollection(json.load(open(src))).geometry()
else:
    hf = a.size_km * 500
    dy = hf / 111_320
    dx = hf / (111_320 * math.cos(math.radians(a.lat)))
    aoi = ee.Geometry.Rectangle([a.lon - dx, a.lat - dy, a.lon + dx, a.lat + dy])

td = dt.date.today()
yr = a.year or (td.year if td.month > 5 else td.year - 1)
ds, de = f"{yr}-01-01", f"{yr}-06-01"
ye = ee.Date(de)
ys = ye.advance(-12, "month")
print(f"AOI: {'taluk' if a.taluk else f'{a.size_km} km box at {a.lon}, {a.lat}'}; dry season {yr}")

bds = ["B2", "B3", "B4", "B8", "B11"]
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")


def s2(st, en):
    def cln(im):
        im = im.updateMask(im.select("cs_cdf").gte(0.6))
        nv = im.normalizedDifference(["B8", "B4"]).rename("NDVI")
        return im.select(bds).divide(10000).addBands(nv).copyProperties(im, ["system:time_start"])
    return (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(aoi).filterDate(st, en)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60))
        .linkCollection(cs, ["cs_cdf"]).map(cln)
    )


crp = ee.ImageCollection("ESA/WorldCover/v200").first().eq(40)
cmp = s2(ds, de).median().updateMask(crp).clip(aoi)


def gm(i):
    st = ys.advance(ee.Number(i), "month")
    col = s2(st, st.advance(1, "month")).select("NDVI")
    emp = ee.Image.constant(0).rename("NDVI").updateMask(ee.Image.constant(0))
    nv = ee.Image(ee.Algorithms.If(col.size().gt(0), col.median(), emp))
    hs = nv.mask().reduce(ee.Reducer.min())
    return nv.gte(0.4).unmask(0).rename("green").addBands(hs.unmask(0).rename("seen"))


mns = ee.ImageCollection(ee.List.sequence(0, 11).map(gm))
cnt = mns.sum()
csc = cnt.select("green").divide(cnt.select("seen").max(1)).rename("cane_score")

sds = ee.Algorithms.Image.Segmentation.seedGrid(a.snic_size)
snc = ee.Algorithms.Image.Segmentation.SNIC(
    image=cmp.select(bds + ["NDVI"]), size=a.snic_size, compactness=a.compactness,
    connectivity=8, neighborhoodSize=2 * a.snic_size, seeds=sds,
)
cls = snc.select("clusters").updateMask(crp)

stk = cls.addBands(cmp.select("NDVI")).addBands(csc)
vec = stk.reduceToVectors(
    geometry=aoi, scale=10, geometryType="polygon", eightConnected=False, labelProperty="cluster",
    reducer=ee.Reducer.mean().forEach(["ndvi_mean", "cane_score"]), maxPixels=1e10, bestEffort=True,
)


def tdy(f):
    ar = f.geometry().area(1).divide(10000)
    return (
        f.setGeometry(f.geometry().simplify(5))
        .set({"area_ha": ar, "field_id": ee.String("F").cat(ee.Number(f.get("cluster")).format("%d"))})
    )


flds = (
    vec.map(tdy).filter(ee.Filter.gte("area_ha", 0.2)).filter(ee.Filter.lte("area_ha", 20))
    .select(["field_id", "area_ha", "ndvi_mean", "cane_score"])
)

if a.drive:
    tk = ee.batch.Export.table.toDrive(collection=flds, description="detected_fields", fileNamePrefix="fields", fileFormat="GeoJSON")
    tk.start()
    print("Drive export started (task id", tk.id, "). Download fields.geojson from Google Drive when done.")

n = flds.size().getInfo()
print(n, "fields detected")
if n > a.max_fields:
    raise SystemExit(f"Too many fields for a direct download (>{a.max_fields}); use --drive or a smaller AOI.")

fs = []
for off in range(0, n, 2000):
    fs += flds.toList(2000, off).getInfo()
    print(f"  downloaded {len(fs)}/{n}")
out = []
for i, f in enumerate(fs, 1):
    pr = f["properties"]
    out.append({
        "type": "Feature",
        "geometry": f["geometry"],
        "properties": {
            "field_id": f"F{i:05d}",
            "area_ha": round(pr["area_ha"], 2),
            "ndvi_mean": round(pr.get("ndvi_mean") or 0, 3),
            "cane_score": round(pr.get("cane_score") or 0, 2),
        },
    })
pt = pathlib.Path(a.out)
pt.parent.mkdir(parents=True, exist_ok=True)
pt.write_text(json.dumps({
    "type": "FeatureCollection",
    "name": f"SNIC field segments {yr}",
    "method": "S2 dry-season median + SNIC superpixels",
    "features": out,
}))
print("Saved", pt, "-> copy to <project>/data/real/fields.geojson")
