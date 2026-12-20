#!/usr/bin/env bash
# Maintainer-only: build shinymapjp's municipality maps from 国土数値情報（行政区域データ）N03, 2026 edition.
# Needs curl, unzip, Node (npx) and uv. Run with `make municipalities` from the repo root.
# Downloads go to .cache/ (git-ignored); they are data and are never executed. Only screen
# coordinates leave the cache (spec 010 FR-004).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CACHE="$HERE/.cache"
DL="$CACHE/dl"
WORK="$CACHE/work"
BASE="https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2026"
mapshaper() { npx --yes mapshaper@0.8.13 "$@"; }

mkdir -p "$DL" "$WORK"

# Download each prefecture's zip once; SHA256SUMS pins the exact files the data was built from.
for p in $(seq -w 1 47); do
  zip="N03-20260101_${p}_GML.zip"
  [ -f "$DL/$zip" ] || curl -fsSL -o "$DL/$zip.tmp" "$BASE/$zip" && { [ ! -f "$DL/$zip.tmp" ] || mv "$DL/$zip.tmp" "$DL/$zip"; }
done
(cd "$DL" && shasum -a 256 -c --quiet "$HERE/SHA256SUMS") \
  || { echo "N03 downloads differ from SHA256SUMS; delete $DL and retry" >&2; exit 1; }

SHP=()
for p in $(seq -w 1 47); do
  dir="$WORK/src/$p"
  if [ ! -f "$dir/N03-20260101_$p.shp" ]; then
    rm -rf "$dir" && mkdir -p "$dir"
    unzip -qo "$DL/N03-20260101_${p}_GML.zip" 'N03-20260101_*.shp' 'N03-20260101_*.shx' \
      'N03-20260101_*.dbf' 'N03-20260101_*.prj' 'N03-20260101_*.cpg' -d "$dir"
  fi
  SHP+=("$dir/N03-20260101_$p.shp")
done

# All of Japan in one run, so every prefecture shares one projection and one simplification and
# shared borders stay identical on both sides (plan decisions 1-3). Codes ending in 000 are
# 所属未定地, not municipalities. 1 SVG unit = 1 km (svg-scale is metres per unit).
# PARENT names the whole a ward belongs to: its designated city, or 特別区部 for Tokyo's 23
# special wards. The wholes are dissolved from the simplified wards, so their borders match
# their neighbors' (plan decision 11).
# Spec 012: prefectures dissolved from the same simplified municipalities, each distant island
# group kept as its own part "<code>:<group>" (finish.py's ISLAND_GROUPS) so it can move.
ISLAND_PARTS="$(cd "$HERE/../.." && uv run --package shinymapjp python -I "$HERE/finish.py" --groups-json)"
PKEY="PKEY = ($ISLAND_PARTS)[N03_007] || N03_007.slice(0, 2)"

mapshaper -i "${SHP[@]}" combine-files encoding=utf8 \
  -merge-layers force \
  -filter '!N03_007.endsWith("000")' \
  -dissolve N03_007 copy-fields=N03_001,N03_004,N03_005 \
  -proj '+proj=lcc +lat_1=33 +lat_2=43 +lat_0=37 +lon_0=137 +datum=WGS84' \
  -simplify interval=200 keep-shapes \
  -clean \
  -rename-layers japan \
  -each 'PARENT = N03_005 ? N03_004 : (N03_001 == "東京都" && N03_004.endsWith("区") ? "特別区部" : "")' \
  -filter 'PARENT != ""' + name=wholes \
  -dissolve PARENT \
  -each 'N03_007 = PARENT' \
  -each "$PKEY" target=japan \
  -dissolve PKEY target=japan + name=prefs \
  -each 'N03_007 = PKEY' target=prefs \
  -o "$WORK/japan.svg" target=japan,wholes,prefs id-field=N03_007 svg-scale=1000 precision=0.01 force \
  -filter-fields N03_007,N03_001,N03_004,N03_005,PARENT target=japan \
  -o "$WORK/japan_names.csv" target=japan force

cd "$HERE/../.."  # repo root
uv run --package shinymapjp python -I "$HERE/finish.py" "$WORK"
