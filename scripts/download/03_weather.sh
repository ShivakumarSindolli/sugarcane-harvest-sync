#!/usr/bin/env bash
set -e; source config.sh; mkdir -p data
read LAT LON < <(python3 -c "import geopandas as g;c=g.read_file('data/taluk.geojson').geometry.centroid.iloc[0];print(round(c.y,4),round(c.x,4))")
curl -s "https://archive-api.open-meteo.com/v1/archive?latitude=$LAT&longitude=$LON&start_date=$START&end_date=$END&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,et0_fao_evapotranspiration,shortwave_radiation_sum&timezone=Asia%2FKolkata&format=csv" -o data/weather_openmeteo.csv
S=${START//-/}; E=${END//-/}
curl -s "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MAX,T2M_MIN,PRECTOTCORR,ALLSKY_SFC_SW_DWN,RH2M&community=AG&longitude=$LON&latitude=$LAT&start=$S&end=$E&format=CSV" -o data/weather_nasapower.csv
echo "Saved weather for $LAT,$LON"
