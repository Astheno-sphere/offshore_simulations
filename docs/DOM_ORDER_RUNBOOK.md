# Manual order: DOM1 + DTM1 for building heights

No agent can do this from the Claude workspace (hoydedata.no is off its allowlist), and no Geonorge order API is confirmed for DOM1
(`docs/AUDIT.md` Audit 12). Until a probe says otherwise this is a manual step, like `kystverket-hais`.

## What to order
- Area: the world's bbox. Oslofjord box: `10.20, 58.95, 11.05, 59.95` (west, south, east, north, EPSG:4326). Molde: take it from `offsim/worlds/world-molde` manifest.
- Products: DOM1 (surface) and DTM1 (terrain), GeoTIFF, the **same UTM zone** (Oslofjord: UTM32, EPSG:25832) and the same cell size. Mixed zones or cell sizes are refused by `apply_dom_heights`.
- Coverage is project-limited: DOM1/DTM1 exist only where a laser project exists. Expect gaps; the code reports them, it does not fill them.

## Where it goes (never committed)
- `data/worlds/<world>/dom_raw/*.tif` (DOM1), `data/worlds/<world>/dem_raw/*.tif` (DTM1). `.gitignore` already excludes `data/`.
- A manifest next to them, `dom_raw/manifest.json`, with: `source` (hoydedata.no), `licence` (CC BY 4.0), `credit` ("Hoydedata DOM1/DTM1 (C) Kartverket, CC BY 4.0"), `epoch` (project year shown on the download page), `uuid` (dataset uuid shown there), `download_date` (UTC).

## Run
```python
import geopandas as gpd
from offsim.worlds.osm import apply_dom_heights, add_height_m
b = apply_dom_heights(add_height_m(gpd.read_file("osm/buildings.geojson")), "dom_raw/dom1.tif", "dem_raw/dtm1.tif")
print(b.attrs["height_manifest"]["n"], b.dom_status.value_counts(), b[b.dom_status == "measured"].height_m.describe())
```
Sanity: a town's median measured height should be roughly 5 to 15 m; a median far outside that means a datum, unit or tile mismatch, not a result.

## Frame credit
"Building heights: DOM1-DTM1 p90, Kartverket CC BY 4.0 · footprints (c) OSM contributors" (`osm.DOM_CREDIT`). The p90 is a roof proxy with a vegetation-overhang bias (DOM is a max-bin surface); say so in the method line.
