#!/usr/bin/env bash
set -e; source config.sh; mkdir -p data/s2_raw
read -p "CDSE email: " U; read -s -p "Password: " P; echo
TOKEN=$(curl -s -d "client_id=cdse-public" -d "username=$U" --data-urlencode "password=$P" -d "grant_type=password" \
  https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
WKT=$(python3 -c "import geopandas as g;print(g.read_file('data/taluk.geojson').envelope.iloc[0].wkt)")
Q="Collection/Name eq 'SENTINEL-2' and contains(Name,'MSIL2A') and OData.CSC.Intersects(area=geography'SRID=4326;$WKT') and ContentDate/Start gt ${START}T00:00:00.000Z and Attributes/OData.CSC.DoubleAttribute/any(a:a/Name eq 'cloudCover' and a/OData.CSC.DoubleAttribute/Value lt 20)"
curl -sG "https://catalogue.dataspace.copernicus.eu/odata/v1/Products" --data-urlencode "\$filter=$Q" --data-urlencode "\$top=5" --data-urlencode "\$orderby=ContentDate/Start desc" \
 | python3 -c "import sys,json;[print(p['Id'],p['Name']) for p in json.load(sys.stdin)['value']]" | tee data/s2_raw/list.txt
while read ID NAME; do
  curl -L -H "Authorization: Bearer $TOKEN" "https://zipper.dataspace.copernicus.eu/odata/v1/Products($ID)/\$value" -o "data/s2_raw/$NAME.zip"
done < data/s2_raw/list.txt
