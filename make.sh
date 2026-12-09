#!/bin/bash
# make.sh — build cold-plunge-ice-fill-water-log.ots, run tests, make PDF preview and screenshots.
# Needs python3 + openpyxl, node, soffice, pdftoppm, ImageMagick.
set -e
cd "$(dirname "$0")"
N=cold-plunge-ice-fill-water-log
T=$(mktemp -d); SO="soffice -env:UserInstallation=file://$T/prof --headless"
python3 src/build.py "$T/$N.xlsx"
$SO --convert-to ods --outdir "$T" "$T/$N.xlsx" >/dev/null
$SO --convert-to ots:calc8_template --outdir "$T" "$T/$N.ods" >/dev/null
cp "$T/$N.ots" "$N.ots"
python3 tests/run_tests.py
$SO --convert-to pdf --outdir "$T" "$N.ots" >/dev/null
cp "$T/$N.pdf" "$N-preview.pdf"
pdftoppm -png -r 110 -f 1 -l 2 "$N-preview.pdf" "$T/p"
P1=$(ls "$T"/p-*1.png); P2=$(ls "$T"/p-*2.png)
convert "$P1" -trim -bordercolor white -border 30 +repage screenshot-ice.png
convert "$P2" -trim -bordercolor white -border 30 +repage screenshot-fill-line.png
rm -rf "$T"
ls -la "$N.ots" "$N-preview.pdf" screenshot-*.png
