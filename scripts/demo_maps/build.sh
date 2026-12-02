#!/usr/bin/env bash
# Maintainer-only: build the three demo maps from Natural Earth 5.1.1.
# Needs curl, unzip, Node (npx) and uv. Run with `make demo-maps` from the repo root.
# Downloads go to .cache/ (git-ignored); they are data and are never executed.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CACHE="$HERE/.cache"
DL="$CACHE/dl"
WORK="$CACHE/work"
BASE="https://naciscdn.org/naturalearth"
mapshaper() { npx --yes mapshaper@0.8.13 "$@"; }

mkdir -p "$DL" "$WORK"

fetch() { # <scale> <name>
  local scale="$1" name="$2"
  if [ ! -f "$DL/$name/$name.shp" ]; then
    curl -fsSL -o "$DL/$name.zip" "$BASE/$scale/cultural/$name.zip"
    mkdir -p "$DL/$name"
    unzip -qo "$DL/$name.zip" -d "$DL/$name"
  fi
  grep -q '^5\.1\.1' "$DL/$name/$name.VERSION.txt" \
    || { echo "$name is not Natural Earth 5.1.1" >&2; exit 1; }
}

fetch 110m ne_110m_admin_0_countries
fetch 50m ne_50m_admin_1_states_provinces_lakes
fetch 10m ne_10m_admin_1_states_provinces

W="$DL/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp"
U="$DL/ne_50m_admin_1_states_provinces_lakes/ne_50m_admin_1_states_provinces_lakes.shp"
J="$DL/ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp"

# World: Antarctica out; Equal Earth (equal-area) centred on 11 E so the seam falls in the Bering Strait.
mapshaper "$W" -filter 'ADM0_A3 != "ATA"' \
  -simplify 30% keep-shapes -clean \
  -proj +proj=eqearth +lon_0=11 \
  -rename-layers world \
  -o "$WORK/world.svg" id-field=ADM0_A3 width=800 force
mapshaper "$W" -filter 'ADM0_A3 != "ATA"' -filter-fields ADM0_A3,NAME \
  -o "$WORK/world_names.csv" force

# US states: albersusa moves Alaska and Hawaii into insets. Nudge them so that their frames clear
# the bounding boxes of Arizona and Texas (the frame check in finish.py fails otherwise).
mapshaper "$U" -filter 'adm0_a3=="USA"' -filter-fields postal,name \
  -o "$WORK/us_subset.shp" force
mapshaper "$WORK/us_subset.shp" \
  -simplify 20% keep-shapes -proj albersusa \
  -affine where='postal=="AK"' shift=0,-100000 \
  -affine where='postal=="HI"' shift=116000,-425000 \
  -rename-layers us_states \
  -o "$WORK/us_states.svg" id-field=postal width=800 force
mapshaper "$WORK/us_subset.shp" -o "$WORK/us_states_names.csv" force

# Japan: drop the far islands, project, move Okinawa ("47") to the Pacific side, south of Kii and Kanto.
mapshaper "$J" -filter 'adm0_a3=="JPN"' -each 'code=iso_3166_2.slice(3)' \
  -filter-fields code,name,name_ja \
  -clip bbox=122,24,146,46 \
  -simplify 20% keep-shapes -clean \
  -proj +proj=tmerc +lon_0=137 \
  -affine where='code=="47"' shift=1100000,420000 \
  -rename-layers japan \
  -o "$WORK/japan.svg" id-field=code width=800 force
mapshaper "$J" -filter 'adm0_a3=="JPN"' -each 'code=iso_3166_2.slice(3)' \
  -filter-fields code,name,name_ja \
  -o "$WORK/japan_names.csv" force

cd "$HERE/../.."  # repo root
uv run --package shinymap python -I "$HERE/finish.py" "$WORK"
