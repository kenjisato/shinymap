# Municipality maps: source, license, accuracy

## Source

「国土数値情報（行政区域データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html）をもとに shinymapjp 作成（2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）

The maps in this folder are derived from the Administrative Boundaries data (N03) of the
National Land Numerical Information, Ministry of Land, Infrastructure, Transport and Tourism,
2026 edition (boundaries as of 2026-01-01).

## Processing

- The 47 prefecture files were merged. Areas coded `PP000` (所属未定地, not part of any
  municipality) were dropped.
- Polygons were dissolved by 地方公共団体コード (`N03_007`), one region per municipality; a
  designated city's wards are separate regions.
- All of Japan was projected with one Lambert conformal conic projection and simplified to a
  200 m tolerance; coordinates are screen units of 1 km, rounded to 10 m. The files hold no
  latitude or longitude.
- `13_inset.json`, `46_inset.json` and `47_inset.json` move distant island groups into
  framed insets, scaled down for Tokyo; the groups are listed in each file's metadata
  (`island_groups`). `13_inset_list.json` places Tokyo's insets south of the Boso Peninsula,
  for maps of several prefectures. In both Tokyo inset files, Minamitorishima (part of
  小笠原村) is left out. The other files keep every island where it is.
- Region names join `N03_004` and `N03_005` (e.g. 大阪市中央区).
- The `<PP>_wholes.json` files hold each designated city as one region, and Tokyo's 23
  special wards as one region (特別区部, `13100`), dissolved from the simplified wards. Their
  codes and names are e-Stat's.
- `prefectures.json` holds each prefecture as one region, dissolved from the simplified
  municipalities, with each distant island group as a separate part;
  `prefectures_inset.json` and `prefectures_inset_list.json` hold those parts moved as in
  the inset files. Prefecture names are `N03_001`; the English names are Natural Earth's.

- `index.csv` lists every municipality code in N03 with its prefecture code, its name, and,
  for a designated city's ward or a Tokyo special ward, the code of its city (`parent`), taken
  from N03's attributes, not from the shapes. The build and the tests check the maps against it.

Built by `scripts/municipalities/build.sh` in the shinymap repository.

## Not for surveying

These maps are simplified illustrations for data display. They are not survey results and
must not be used for surveying or for anything that needs positional accuracy.

## License

The data in this folder is licensed under the Creative Commons Attribution 4.0 International
License (CC BY 4.0); the license text is in `LICENSES/CC-BY-4.0.txt` of the shinymapjp
distribution and at https://creativecommons.org/licenses/by/4.0/legalcode. When you publish a
map made from it, show the source credit above. The shinymapjp code is MIT-licensed.
