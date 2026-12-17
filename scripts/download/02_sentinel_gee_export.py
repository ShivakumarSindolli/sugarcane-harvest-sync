import json
import os
import ee

ee.Initialize(project=os.environ["EE_PROJECT"])

if os.path.exists("data/plots.geojson"):
    fp = "data/plots.geojson"
    px = 10
else:
    fp = "data/taluk.geojson"
    px = 30

with open(fp) as fh:
    geo = ee.FeatureCollection(json.load(fh))

dt_a = os.environ["START"]
dt_b = os.environ["END"]
lc = ee.ImageCollection("ESA/WorldCover/v200").first().eq(40)
cld = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

col_opt = (
    ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
    .filterBounds(geo)
    .filterDate(dt_a, dt_b)
    .linkCollection(cld, ["cs_cdf"])
)

col_sar = (
    ee.ImageCollection("COPERNICUS/S1_GRD")
    .filterBounds(geo)
    .filterDate(dt_a, dt_b)
    .filter(ee.Filter.eq("instrumentMode", "IW"))
    .select(["VV", "VH"])
)

def add_bands(x):
    ok = x.select("cs_cdf").gte(0.6)
    m = x.updateMask(ok).updateMask(lc)
    b1 = m.normalizedDifference(["B8", "B4"]).rename("NDVI")
    b2 = m.normalizedDifference(["B8", "B5"]).rename("NDRE")
    b3 = m.normalizedDifference(["B8", "B11"]).rename("NDMI")
    return ee.Image.cat([b1, b2, b3]).copyProperties(x, ["system:time_start"])

def mask_sar(x):
    return x.updateMask(lc)

opt_ready = col_opt.map(add_bands)
sar_ready = col_sar.map(mask_sar)

def run_tbl(ic):
    def one(z):
        s = z.date().format("YYYY-MM-dd")
        tb = z.reduceRegions(collection=geo, reducer=ee.Reducer.mean(), scale=px, tileScale=4)
        return tb.map(lambda row: row.set("date", s).setGeometry(None))
    return ic.map(one).flatten().filter(ee.Filter.notNull(["date"]))

jobs = [
    ("s2_indices", opt_ready),
    ("s1_backscatter", sar_ready),
]

for k, v in jobs:
    jb = ee.batch.Export.table.toDrive(
        collection=run_tbl(v),
        description=k,
        folder="sugarcane_gee",
        fileNamePrefix=k,
        fileFormat="CSV",
    )
    jb.start()
    print("Started", k, "task id", jb.id)

print("Check progress at https://code.earthengine.google.com/tasks , then download the CSVs from Drive/sugarcane_gee into data/")
