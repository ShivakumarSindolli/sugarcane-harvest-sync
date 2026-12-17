#!/usr/bin/env bash
set -e; source config.sh; mkdir -p data
[ -f data/gadm41_IND_3.json ] || { wget -O data/gadm3.zip https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IND_3.json.zip && unzip -o data/gadm3.zip -d data; }
python3 - <<PY
import geopandas as gpd
g = gpd.read_file("data/gadm41_IND_3.json")
t = g[(g.NAME_2.str.contains("Bel", case=False)) & (g.NAME_3.str.lower()=="${TALUK}".lower())]
assert len(t), "Taluk not found; check spelling: " + ", ".join(sorted(g[g.NAME_2.str.contains("Bel",case=False)].NAME_3))
t.to_file("data/taluk.geojson", driver="GeoJSON")
print("Saved data/taluk.geojson  bbox:", t.total_bounds, " centroid:", t.geometry.centroid.iloc[0])
PY
