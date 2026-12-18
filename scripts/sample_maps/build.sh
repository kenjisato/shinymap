#!/usr/bin/env bash
# Maintainer-only: build the three sample maps from Natural Earth 5.1.1.
# Needs curl, unzip, Node (npx) and uv. Run with `make sample-maps` from the repo root.
# Downloads go to .cache/ (git-ignored); they are data and are never executed.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CACHE="$HERE/.cache"
DL="$CACHE/dl"
WORK="$CACHE/work"
BASE="https://naciscdn.org/naturalearth"
mapshaper() { npx --yes mapshaper@0.8.13 "$@"; }

mkdir -p "$DL" "$WORK"

NE_VERSION="5.1.1"

fetch() { # <scale> <name>
  local scale="$1" name="$2"
  local dir="$DL/$name"
  if ! cache_ok "$dir" "$name"; then
    [ ! -e "$dir" ] || echo "Discarding incomplete or wrong-version cache $dir" >&2
    rm -rf "$dir" "$DL/$name.zip" "$DL/$name.tmp"
    mkdir -p "$DL/$name.tmp"
    curl -fsSL -o "$DL/$name.zip" "$BASE/$scale/cultural/$name.zip"
    unzip -qo "$DL/$name.zip" -d "$DL/$name.tmp"
    cache_ok "$DL/$name.tmp" "$name" \
      || { echo "$name: download is incomplete or not Natural Earth $NE_VERSION" >&2; rm -rf "$DL/$name.tmp"; exit 1; }
    mv "$DL/$name.tmp" "$dir"  # in place only after everything checked out
  fi
}

# A cache entry is good if every needed part exists and VERSION.txt says exactly $NE_VERSION.
cache_ok() { # <dir> <name>
  local dir="$1" name="$2" ext
  for ext in shp shx dbf prj; do [ -f "$dir/$name.$ext" ] || return 1; done
  [ -f "$dir/$name.VERSION.txt" ] || return 1
  [ "$(head -n 1 "$dir/$name.VERSION.txt" | tr -d '[:space:]')" = "$NE_VERSION" ]
}

fetch 110m ne_110m_admin_0_countries
fetch 50m ne_50m_admin_1_states_provinces_lakes
fetch 10m ne_10m_admin_1_states_provinces

W="$DL/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp"
U="$DL/ne_50m_admin_1_states_provinces_lakes/ne_50m_admin_1_states_provinces_lakes.shp"
J="$DL/ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp"

# World: Antarctica out; Equal Earth (equal-area) centered on 11 E so the seam falls in the Bering Strait.
mapshaper "$W" -filter 'ADM0_A3 != "ATA"' \
  -simplify 30% keep-shapes -clean \
  -proj +proj=eqearth +lon_0=11 \
  -rename-layers world \
  -o "$WORK/world.svg" id-field=ADM0_A3 width=800 force
mapshaper "$W" -filter 'ADM0_A3 != "ATA"' -filter-fields ADM0_A3,NAME \
  -o "$WORK/world_names.csv" force

# US states: albersusa moves Alaska and Hawaii into insets. Nudge them so that their frames clear
# the bounding boxes of Arizona and Texas (the frame check in us_states.py fails otherwise).
mapshaper "$U" -filter 'adm0_a3=="USA"' -filter-fields postal,name \
  -o "$WORK/us_subset.shp" force
mapshaper "$WORK/us_subset.shp" \
  -simplify 20% keep-shapes -proj albersusa \
  -affine where='postal=="AK"' shift=0,-100000 \
  -affine where='postal=="HI"' shift=116000,-425000 \
  -rename-layers us_states \
  -o "$WORK/us_states.svg" id-field=postal width=800 force
mapshaper "$WORK/us_subset.shp" -o "$WORK/us_states_names.csv" force

# Japan: drop the far islands, project, move Okinawa ("47") to the Pacific side, at the lower right:
# the shift puts the right edge of its inset frame (japan.py) on the right edge of Hokkaido's box.
# Natural Earth codes some islands with the wrong prefecture (checked part by part against N03,
# #251); fix them by part centroid (degrees) before projecting:
# - the Amami Islands (east of 128.3 E, north of 27 N; Iotorishima and Iheya stay "47") are
#   Kagoshima's. They stay in the inset with Okinawa as part "46:amami", which japan.py joins to "46";
# - Nagashima and Shishijima (Kumamoto parts south of 32.3 N) are Kagoshima's.
mapshaper "$J" -filter 'adm0_a3=="JPN"' -each 'code=iso_3166_2.slice(3)' \
  -filter-fields code,name,name_ja \
  -clip bbox=122,24,146,46 \
  -simplify 20% keep-shapes -clean \
  -explode \
  -each 'if (code=="47" && this.centroidX > 128.3 && this.centroidY > 27) code="46:amami"' \
  -each 'if (code=="43" && this.centroidY < 32.3) code="46"' \
  -dissolve code \
  -proj +proj=tmerc +lon_0=137 \
  -affine where='code=="47" || code=="46:amami"' shift=1383370,420000 \
  -rename-layers japan \
  -o "$WORK/japan.svg" id-field=code width=800 force
mapshaper "$J" -filter 'adm0_a3=="JPN"' -each 'code=iso_3166_2.slice(3)' \
  -filter-fields code,name,name_ja \
  -o "$WORK/japan_names.csv" force

cd "$HERE/../.."  # repo root
uv run --package shinymap python -I "$HERE/finish.py" "$WORK"
