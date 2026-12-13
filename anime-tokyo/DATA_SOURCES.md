# Data sources: everything we know about "what is where" in Tokyo

> Appendix to `../PLAN.md`. Used in Phase 3 (Tokyo into Blender) and Phase 5 (interiors).

> The data hosts below were **not reachable from the cloud session** that wrote this file. Downloads run on the
> owner's home machine. Raw data is large: never commit it to git
> (`data/raw/` is ignored).

## A. City geometry (the "every building" part)

### A1. Project PLATEAU (MLIT): the 3D city model of Japan ★ main source
- **What:** every building in Tokyo's 23 wards, with its footprint, height, storey count and use (`bldg:usage`). It is **LOD2** in central
  districts, with roof shapes and aerial roof and wall photo textures. Also roads (LOD1–3), bridges, rail, urban facilities (signals,
  benches, signs…), vegetation (single trees) and underground malls (Shinjuku and Shibuya station areas). Coverage varies by
  district; facilities and vegetation were modelled first in 西新宿, 大丸有, 南大沢 and the bay area (豊洲, 竹芝).
- **Where:**
  - [PLATEAU](https://www.mlit.go.jp/plateau/en/);
  - [open data by city](https://www.mlit.go.jp/plateau/open-data/);
  - [G-Spatial catalogue](https://www.geospatial.jp/ckan/dataset/plateau) (the Tokyo 23 wards dataset is `plateau-tokyo23ku`);
  - [PLATEAU VIEW](https://plateauview.mlit.go.jp/) to preview the data;
  - the PLATEAU data catalog API, which jeantimex/tokyo's `npm run fetch` already calls, per 3rd-level mesh.
- **Formats:** CityGML (the master format; this is what the pipeline reads), 3D Tiles, MVT and FBX/OBJ.
- **Licence:** PLATEAU's terms (CC BY 4.0 compatible). Credit: `出典：国土交通省 Project PLATEAU`.
- **Gotchas:**
  - Tokyo lists a mesh under every ward it touches → deduplicate by `gml:id` (the pipeline does this already).
  - Tokyo's own "road LOD2" equals the national LOD3.
  - PLATEAU 3D Tiles use `CESIUM_RTC` → apply the offset yourself if you load them directly.

### A2. OpenStreetMap ★ main source for "what is this place"
- **What:**
  - the road graph (lanes, one-way, layer, bridges, tunnels), railways, stations and platforms;
  - parks, water and trees;
  - **shops and POIs with name, `shop=*` / `amenity=*` type, `brand`, `cuisine`, `opening_hours` and `level`**;
  - building levels and roof shapes;
  - signals and crossings.
- **Where:**
  - the Overpass API (`https://overpass-api.de/api/interpreter`, or the community instance listed on
    [OSM wiki: Japan](https://wiki.openstreetmap.org/wiki/Japan));
  - bulk download from the [Geofabrik Kanto extract](https://download.geofabrik.de/asia/japan/kanto.html).
- **Licence:** **ODbL**. Credit: `© OpenStreetMap contributors`. If we publish a *derived database* (for example our shop list
  JSON), it must stay under ODbL. The game code itself can stay MIT.
- **Japanese chain naming conventions:** [OSM wiki: JA:Naming sample](https://wiki.openstreetmap.org/wiki/JA:Naming_sample).
- **Query we prepared:** `scripts/overpass/shinjuku_shops.overpassql` (every shop and amenity in the first area, with tags).

### A3. GSI (国土地理院): terrain and aerial photos
- **What:**
  - 5 m elevation (`dem5a`) and 10 m elevation (`dem`) tiles;
  - the seamless aerial photo (`seamlessphoto`), used as roof and ground colour and for audits.
- **Where:** `https://cyberjapandata.gsi.go.jp/xyz/...` ([tile list](https://maps.gsi.go.jp/development/ichiran.html)).
- **Licence:** the GSI terms of use. Credit: `出典：国土地理院（地理院タイル）`.

### A4. Tokyo Metropolitan Government: point clouds and 3D digital map (optional, very detailed)
- **3D point cloud of the 23 wards** (published 2024-10-31): airborne LiDAR, the most precise open point cloud in Japan,
  with a DSM grid of 0.25 m. Commercial and personal reuse is allowed.
  - Where to get it: in the [東京都デジタルツイン3Dビューア](https://3dview.tokyo-digitaltwin.metro.tokyo.lg.jp/), choose
    データを追加 → 点群データ → LP点群ダウンロード. See the
    [press release](https://www.metro.tokyo.lg.jp/information/press/2024/10/2024103126).
- **3D digital map** of the wards and Tama (published 2024-03-29).
- **What it is for:** checking the true heights of trees, walls and roof equipment, and auditing the accuracy of hero landmarks. Not needed for M1–M3.

### A5. Indoor maps (for station interiors)
- MLIT published **open indoor maps** of the **Shinjuku station area** (2017; updated 2020 with the new east–west passage)
  and the **Tokyo Station area** (2018; about 1 × 2 km). They cover passages, stairs, toilets and elevators, by floor.
  - Formats: Shapefile and PDF.
  - Specification: GSI's 階層別屋内地理空間情報データ仕様書（案）.
  - Where: the G-Spatial Information Center (search 新宿駅 屋内地図 / 東京駅周辺屋内地図).
  - Reports: [travelvoice](https://www.travelvoice.jp/20180913-117056), [MLIT](https://www.mlit.go.jp/common/001211511.pdf).
- **What it is for:** a walkable Shinjuku Station interior in a later milestone.

### A6. Tokyo open data catalogue
- [東京都オープンデータカタログ](https://catalog.data.metro.tokyo.lg.jp/): tree inventories, parks, bus stops, public toilets, and more.
  Useful for street trees (species, so the seasons are right) and for small public facilities.

## B. "What is inside each shop"

**No open dataset lists the actual contents of real shops.** This is what is available (details in `../PLAN.md`, Phase 5):

| Level | Source | Example |
|---|---|---|
| Type of shop | OSM `shop` / `amenity` / `cuisine` | `shop=convenience`, `amenity=restaurant` + `cuisine=ramen` |
| Name and brand | OSM `name`, `name:ja`, `brand` | a real name in text; **no logo** |
| Opening hours | OSM `opening_hours` | lights on or off, shutters down at night |
| Floor | OSM `level`, PLATEAU storeys | shops on the 2F and above get signs on the window |
| Interior layout | **generated** from a per-category template | konbini: shelves, fridges, counter, coffee machine, magazine rack |

Do **not** scrape Google Maps, Street View, Tabelog or similar: their terms forbid it. For hero shops, the owner may supply
photos they took themselves.

## C. Weathering With You places (points of interest, approximate)

`data/places/weathering_with_you.json` lists the publicly known real places linked to the film (Yoyogi Kaikan site,
Shinjuku Kabukicho, Ōgado-nishi, Tabata station south exit, Kōenji Hikawa shrine with the 気象神社, Ginza Asahi Inari shrine,
Roppongi Hills Sky Deck…). **The coordinates are approximate and must be checked on the map before use.**
We build the real place, not a copy of a film frame.

## D. Reference only: how a web project does it

jeantimex/tokyo:
- `npm run fetch -- --area=shinjuku` downloads PLATEAU (by mesh), OSM (Overpass), GSI DEM and the aerial photo into `data/raw/shinjuku/`;
- `npm run compile -- --area=shinjuku` writes the binary tiles into `public/tiles/shinjuku/`.

The Shinjuku area is already defined (centre 139.7005, 35.6896; 3×3 meshes ≈ 3.4 × 2.8 km).
