# Research: 010-municipalities

Measured 2026-12-13 on N03 2026 (per-prefecture zips, `N03-20260101_PP_GML.zip`, 446 MB in all) with mapshaper 0.8.13. Downloads and outputs stayed in `.local/n03/` (git-ignored).

## Regions

- 1,905 distinct `N03_007` values. Seven are `PP000` (所属未定地: Chiba, Tokyo, Aichi, Wakayama, Fukuoka, Kagoshima, Okinawa); none is empty. **Decision:** drop codes ending in `000`, leaving **1,898 municipalities**. (The spec's "polygons with no code" are these.)
- Largest prefecture: Hokkaido, 193 (including the six Northern Territories villages, `01695`–`01700`). Next: Nagano 76, Fukuoka 72. All within the target scale.
- Names (`N03_004` + `N03_005`, e.g. `大阪市中央区`) repeat once: Hokkaido's `泊村` (`01403`, 古宇郡) and `泊村` (`01696`, 国後郡). **Decision:** keep N03's names; codes are the IDs. The spec's "names are unique" is corrected to say so.

## Simplification and size

Per prefecture: dissolve by code, transverse Mercator centered on the prefecture, simplify, `keep-shapes`, `-clean`, SVG 800 wide, 2 decimals.

| Setting | All 47 SVGs | gzip (≈ wheel) | Notes |
|---|---|---|---|
| `resolution=1600x1600` | 9.7 MB | — | more detail than an 800-wide map shows |
| `resolution=800x800` | 6.1 MB (4.8 MB without Tokyo's in-place map) | 2.0 MB | Osaka and Hokkaido look right at 800 px |

**First decision (superseded 2026-12-14, below):** `resolution=800x800`: simplification follows the drawn size, so small and large prefectures get the same on-screen detail (a fixed percentage over-simplifies Osaka and under-simplifies Hokkaido). Outline JSON is about the size of the SVG. **SC-004 limit:** the municipality data adds at most 8 MB installed and 3 MB to the wheel; a test checks the installed size.

## One coordinate system (2026-12-14)

Several prefectures in one map (spec US2) need shared coordinates, which per-prefecture projections cannot give. Measured on the merged 47 layers: one Lambert conformal conic for Japan, dissolve, `-simplify interval=<m> keep-shapes -clean`.

| Interval | Kinki (25–30) | All 47 | Notes |
|---|---|---|---|
| 100 m | 470 KB | 5.2 MB (SVG 800 wide) / 6.0 MB, gzip 1.7 MB (1 unit = 1 km, 2 decimals) | Kinki borders join; Osaka zoomed from the Kinki map reads like Osaka's own map |
| 200 m | 260 KB | 2.9 MB | |
| 400 m | 150 KB | — | |

For comparison, the per-prefecture 800-wide setting gave 630 KB for Kinki and 6.1 MB in all. Coordinates rounded to an 800-wide Japan (≈ 37 m steps) show steps when zoomed to one prefecture; 1 km units with 2 decimals give 10 m steps, finer than the 100 m simplification.

**Decision:** one projection for all of Japan, `interval=100`, 1 unit = 1 km, 2 decimals. The SC-004 limit stays: at most 8 MB installed, 3 MB added to the wheel.

## Distant islands (renders at true positions)

- **Tokyo:** the 23 wards and Tama shrink to a speck in the top-left; the Izu islands run south, Ogasawara about 1,000 km away, Minamitorishima and Okinotorishima further.
- **Kagoshima:** the mainland takes the top third; the Satsunan islands run to Yoron.
- **Okinawa:** the main island, Sakishima and Daito are spread over a wide sea.
- **Nagasaki:** Tsushima to the north and a speck far to the southwest (part of 五島市) stretch the map, but the mainland stays readable.
- **Shimane:** Oki to the north; readable.
- Others (Hokkaido, Niigata/Sado, …): readable in place.

**Decision:** distant groups for Tokyo, Kagoshima and Okinawa only (see plan). Nagasaki and Shimane stay in place; revisit after the docs pictures.

## Tooling

mapshaper 0.8.13 through `npx`, as in `scripts/sample_maps/` (spec 003 research: MPL-2.0 is fine for a tool that is run, not distributed). No new dependency. Inset frames: the same rule as the sample maps (a padded bounding-box rectangle as the `_inset_frames` overlay; the build fails if a frame overlaps another region's box), here one frame per island group.
