import json, sys, pathlib
from shapely.geometry import shape, mapping
from shapely.ops import transform
from pyproj import Transformer

p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/real/fields.geojson")
gj = json.loads(p.read_text())
f1 = Transformer.from_crs(4326, 32643, always_xy=True).transform
f2 = Transformer.from_crs(32643, 4326, always_xy=True).transform

r_cnt = s_cnt = 0
for f in gj["features"]:
    g = transform(f1, shape(f["geometry"]))
    if g.geom_type == "MultiPolygon":
        g = max(g.geoms, key=lambda x: x.area)
    g = g.buffer(8).buffer(-8).simplify(6)
    if g.is_empty:
        continue
    mr = g.minimum_rotated_rectangle
    if g.area / mr.area > 0.75:
        g = mr
        r_cnt += 1
    else:
        s_cnt += 1
    f["geometry"] = mapping(transform(f2, g))
    f["properties"]["area_ha"] = round(g.area / 10000, 2)

gj["method"] = gj.get("method", "") + " + regularized"
p.write_text(json.dumps(gj))
print(f"{r_cnt} fields squared to rectangles, {s_cnt} smoothed -> {p}")
