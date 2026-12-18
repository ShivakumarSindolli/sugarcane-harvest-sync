import datetime as dt
import json
import os
import sys

import db


def start():
    import ee
    ee.Initialize(project=os.environ["EE_PROJECT"])
    return ee


def s2(ee, aoi, d1, d2):
    cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

    def cl(im):
        im = im.updateMask(im.select("cs_cdf").gte(0.6))
        return im.normalizedDifference(["B8", "B4"]).rename("NDVI").copyProperties(im, ["system:time_start"])

    return (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(aoi).filterDate(d1, d2)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60)).linkCollection(cs, ["cs_cdf"]).map(cl)
    )


def pull(fs, tb, n=50):
    ee = start()
    t = db.today()
    out = 0
    for i in range(0, len(fs), n):
        ch = fs[i:i + n]
        y0 = (t - dt.timedelta(days=365)).isoformat()
        y1 = (t - dt.timedelta(days=330)).isoformat()
        ls = {r["farm"]: r for r in db.rows(f"select farm, min(d) a, max(d) b, count(*) n from {tb} where farm in (%s) group by farm" % ",".join(str(f["id"]) for f in ch))}

        def frm(k):
            r = ls.get(k)
            if not r or r["n"] < int(db.g("min_ndvi", 3)) or r["a"] > y1:
                return y0
            return r["b"]

        d1 = min(frm(f["id"]) for f in ch)
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry(json.loads(f["geo"])), {"fid": f["id"]}) for f in ch])
        col = s2(ee, fc.geometry(), d1, (t + dt.timedelta(days=1)).isoformat())

        def red(im):
            d = ee.Date(im.get("system:time_start")).format("YYYY-MM-dd")
            r = im.reduceRegions(collection=fc, reducer=ee.Reducer.mean(), scale=10)
            return r.filter(ee.Filter.notNull(["mean"])).map(lambda f: f.set("d", d))

        rs = col.map(red).flatten().getInfo()["features"]
        rw = {}
        for r in rs:
            p = r["properties"]
            rw.setdefault((p["fid"], p["d"]), []).append(p["mean"])
        with db.con() as c:
            c.executemany(f"insert or replace into {tb} values (?,?,?)", [(k[0], k[1], sum(v) / len(v)) for k, v in rw.items()])
        out += len(rw)
        print(tb, min(i + n, len(fs)), "/", len(fs), "done")
    return out


def ndvi():
    n = pull(db.rows("select id, geo from af"), "ndvi")
    db.s("ndvi_at", db.ts())
    return n


def tfields(k=300, mn=0.7):
    import random
    vs = [r["name"] for r in db.rows("select name from vars order by name")]
    have = {r["field"] for r in db.rows("select field from tfarm")}
    fs = [r for r in db.rows("select id, geo, lat, lon from fields where score >= ? order by id", (mn,)) if r["id"] not in have]
    rg = random.Random(7)
    pk = rg.sample(fs, min(k, len(fs)))
    vp = db.rows("select village, avg(lat) la, avg(lon) lo from af group by village")
    with db.con() as c:
        for f in pk:
            v = min(vp, key=lambda x: (x["la"] - f["lat"]) ** 2 + (x["lo"] - f["lon"]) ** 2)["village"] if vp else ""
            c.execute("insert into tfarm (field, variety, pdate, village, geo) values (?,?,?,?,?)", (f["id"], rg.choice(vs), "", v, f["geo"]))
    return pull(db.rows("select id, geo from tfarm"), "tndvi")


def fields(sz=12, cmp_=1.0):
    ee = start()
    aoi = ee.FeatureCollection(json.loads((db.rt / "data" / "real" / "taluk.geojson").read_text())).geometry()
    t = db.today()
    yr = t.year if t.month > 5 else t.year - 1
    bds = ["B2", "B3", "B4", "B8", "B11"]
    cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

    def cl(im):
        im = im.updateMask(im.select("cs_cdf").gte(0.6))
        return im.select(bds).divide(10000).addBands(im.normalizedDifference(["B8", "B4"]).rename("NDVI")).copyProperties(im, ["system:time_start"])

    def col(a, b):
        return (
            ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(aoi).filterDate(a, b)
            .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60)).linkCollection(cs, ["cs_cdf"]).map(cl)
        )

    crp = ee.ImageCollection("ESA/WorldCover/v200").first().eq(40)
    cm = col(f"{yr}-01-01", f"{yr}-06-01").median().updateMask(crp).clip(aoi)
    ye = ee.Date(f"{yr}-06-01")
    ys = ye.advance(-12, "month")

    def gm(i):
        st = ys.advance(ee.Number(i), "month")
        c = col(st, st.advance(1, "month")).select("NDVI")
        em = ee.Image.constant(0).rename("NDVI").updateMask(ee.Image.constant(0))
        nv = ee.Image(ee.Algorithms.If(c.size().gt(0), c.median(), em))
        hs = nv.mask().reduce(ee.Reducer.min())
        return nv.gte(0.4).unmask(0).rename("green").addBands(hs.unmask(0).rename("seen"))

    cn = ee.ImageCollection(ee.List.sequence(0, 11).map(gm)).sum()
    sc = cn.select("green").divide(cn.select("seen").max(1)).rename("cane_score")
    sn = ee.Algorithms.Image.Segmentation.SNIC(
        image=cm.select(bds + ["NDVI"]), size=sz, compactness=cmp_, connectivity=8,
        neighborhoodSize=2 * sz, seeds=ee.Algorithms.Image.Segmentation.seedGrid(sz),
    )
    st = sn.select("clusters").updateMask(crp).addBands(cm.select("NDVI")).addBands(sc)
    vc = st.reduceToVectors(
        geometry=aoi, scale=10, geometryType="polygon", eightConnected=False, labelProperty="cluster",
        reducer=ee.Reducer.mean().forEach(["ndvi_mean", "cane_score"]), maxPixels=1e10, bestEffort=True,
    )
    vc = vc.map(lambda f: f.setGeometry(f.geometry().simplify(5)).set("area_ha", f.geometry().area(1).divide(10000)))
    vc = vc.filter(ee.Filter.gte("area_ha", 0.2)).filter(ee.Filter.lte("area_ha", 20))
    n = vc.size().getInfo()
    fs = []
    for o in range(0, n, 2000):
        fs += vc.toList(2000, o).getInfo()
    out = []
    for i, f in enumerate(fs, 1):
        p = f["properties"]
        out.append({"type": "Feature", "geometry": f["geometry"], "properties": {
            "field_id": f"F{i:05d}", "area_ha": round(p["area_ha"], 2),
            "ndvi_mean": round(p.get("ndvi_mean") or 0, 3), "cane_score": round(p.get("cane_score") or 0, 2),
        }})
    (db.rt / "data" / "real" / "fields.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": out}))
    return len(out)


if __name__ == "__main__":
    db.init()
    a = sys.argv[1:]
    w = a[0] if a else "ndvi"
    if w == "fields":
        print(fields(), "fields detected")
    elif w == "train":
        print(tfields(int(a[1]) if len(a) > 1 else 300), "ndvi readings for training fields")
    else:
        print(ndvi(), "ndvi readings for registered farms")
