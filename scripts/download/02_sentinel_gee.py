import os, json, ee, pandas as pd

ee.Initialize(project=os.environ["EE_PROJECT"])
s1_d, s2_d = os.environ["START"], os.environ["END"]
src = "data/plots.geojson" if os.path.exists("data/plots.geojson") else "data/taluk.geojson"
fc = ee.FeatureCollection(json.load(open(src)))
if "plot_id" not in fc.first().propertyNames().getInfo():
    fc = fc.map(lambda f: f.set("plot_id", f.id()))
crp = ee.ImageCollection("ESA/WorldCover/v200").first().eq(40)

cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(fc).filterDate(s1_d, s2_d).linkCollection(cs, ["cs_cdf"])


def idx(im):
    im = im.updateMask(im.select("cs_cdf").gte(0.6)).updateMask(crp)
    nv = im.normalizedDifference(["B8", "B4"]).rename("NDVI")
    nr = im.normalizedDifference(["B8", "B5"]).rename("NDRE")
    nw = im.normalizedDifference(["B8", "B11"]).rename("NDMI")
    return nv.addBands([nr, nw]).copyProperties(im, ["system:time_start"])


s1 = ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(fc).filterDate(s1_d, s2_d).filter(ee.Filter.eq("instrumentMode", "IW")).select(["VV", "VH"])


def ser(col, sc):
    def p_im(im):
        d = im.date().format("YYYY-MM-dd")
        return im.reduceRegions(fc, ee.Reducer.mean(), sc).map(lambda f: f.set("date", d).setGeometry(None))
    return col.map(p_im).flatten()


for nm, col, sc in [("s2_indices", s2.map(idx), 10), ("s1_backscatter", s1.map(lambda i: i.updateMask(crp)), 10)]:
    rw = ser(col, sc).getInfo()["features"]
    df = pd.DataFrame([r["properties"] for r in rw]).dropna()
    df.to_csv(f"data/{nm}.csv", index=False)
    print(nm, len(df), "rows -> data/" + nm + ".csv")
