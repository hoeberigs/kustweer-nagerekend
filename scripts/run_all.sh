#!/bin/sh
set -e
python3 scripts/download.py data/raw
mkdir -p data/ext out
for f in data/raw/*.zip; do unzip -oq "$f" -d data/ext; done
python3 -I scripts/load.py data/ext data/hourly.parquet
python3 -I scripts/missing.py data/hourly.parquet out/missing_by_var.csv out/missing_by_year.csv
python3 -I scripts/core.py data/hourly.parquet out scripts 330 1996 2025
python3 -I scripts/core.py data/hourly.parquet out scripts 330 2015 2025
python3 -I scripts/core.py data/hourly.parquet out scripts 215 2015 2025
python3 -I scripts/core.py data/hourly.parquet out scripts 210 1996 2015
python3 -I scripts/robust.py data/hourly.parquet out scripts
python3 -I scripts/sensitivity.py data/hourly.parquet out scripts
python3 -I scripts/extra.py data/hourly.parquet out scripts
python3 -I scripts/segments.py data/hourly.parquet out scripts
python3 -I scripts/coast.py data/hourly.parquet out scripts
python3 -I scripts/report_data.py out
python3 -I scripts/build_report.py report/template.html out/report_data.json rapport.html
python3 -I scripts/tapestry.py data/hourly.parquet video/tapestry.json scripts
python3 -I scripts/build_video.py report/video_template.html video/tapestry.json video/index.html
