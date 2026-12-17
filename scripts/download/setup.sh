#!/usr/bin/env bash
set -e
sudo apt-get update && sudo apt-get install -y python3-venv python3-pip unzip curl wget gdal-bin
python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install earthengine-api geopandas shapely pandas requests
earthengine authenticate
echo "Now set your Earth Engine Cloud project: export EE_PROJECT=your-project-id"
