"""Networked-runner probe (read-only, nothing committed): (1) one 1 m DOM + DTM tile over central Molde, real OSM footprints from
Overpass, `apply_dom_heights`, a printed sanity summary (towns should land near 5 to 15 m) and a comparison with OSM `height` tags;
(2) coarse TOPOBATHY exports over Norwegian-shelf boxes to see where it holds sea and where the service stops.
Run in the fetch-world workflow (probe_hoydedata). Prints JSON; acceptance is a later commit that cites this transcript."""
import json
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

from offsim.worlds import fetch_world as fw

MOLDE = (7.1591, 62.7375, 400.0)             # lon, lat, half-side in metres
NCS_BOXES = {                                # (lon0, lat0, lon1, lat1, service)
    "north_sea_troll_oseberg": (2.0, 59.8, 4.5, 61.5, "NHM_DTM_TOPOBATHY_25832"),
    "haltenbanken_njord": (6.0, 64.0, 8.5, 65.5, "NHM_DTM_TOPOBATHY_25832"),
    "ekofisk_south": (1.5, 56.0, 3.5, 58.5, "NHM_DTM_TOPOBATHY_25832"),
    "snohvit_barents": (20.5, 70.8, 22.0, 71.6, "NHM_DTM_TOPOBATHY_25833"),
}


def overpass_buildings(bbox_wgs84, retries=3):
    import geopandas as gpd
    from shapely.geometry import Polygon
    w, s, e, n = bbox_wgs84
    q = f'[out:json][timeout:60];way["building"]({s},{w},{n},{e});out geom tags;'
    last = None
    for ep in (fw.OVERPASS, "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter") * retries:
        time.sleep(3)
        try:
            req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": q}).encode(), headers=fw.UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                els = json.loads(r.read())["elements"]
            break
        except Exception as ex:                                       # noqa: BLE001
            last = ex
    else:
        raise RuntimeError(f"overpass failed: {last!r}")
    rows = [{"height": (e.get("tags") or {}).get("height"), "building:levels": (e.get("tags") or {}).get("building:levels"),
             "osm_id": e["id"], "geometry": Polygon([(p["lon"], p["lat"]) for p in e["geometry"]])}
            for e in els if e.get("geometry") and len(e["geometry"]) >= 4]
    return gpd.GeoDataFrame(rows, crs=4326)


def tile(base=fw.HOYDEDATA_REST):
    from pyproj import Transformer
    from offsim.worlds.osm import add_height_m, apply_dom_heights, parse_height_m
    lon, lat, half = MOLDE
    x, y = Transformer.from_crs(4326, 25832, always_xy=True).transform(lon, lat)
    t = Transformer.from_crs(25832, 4326, always_xy=True).transform
    (w, s), (e, n) = t(x - half, y - half), t(x + half, y + half)
    out = {"tile_wgs84": [w, s, e, n], "half_m": half}
    with tempfile.TemporaryDirectory() as td:
        paths = {}
        for svc in ("NHM_DOM_25832", "NHM_DTM_25832"):
            r = fw.probe_export(base, svc, (w, s, e, n), px=int(2 * half), keep=True)
            blob = r.pop("blob", None)
            out[svc] = r
            if blob:
                paths[svc] = Path(td) / f"{svc}.tif"
                paths[svc].write_bytes(blob)
        if len(paths) < 2:
            out["error"] = "tile export failed"
            return out
        try:
            b = overpass_buildings((w, s, e, n))
        except Exception as ex:                                       # noqa: BLE001  keep the raster stats and the NCS part
            out["overpass_error"] = repr(ex)[:200]
            return out
        out["n_footprints"] = int(len(b))
        h = apply_dom_heights(add_height_m(b), paths["NHM_DOM_25832"], paths["NHM_DTM_25832"])
        out["status"] = {k: int(v) for k, v in h.dom_status.value_counts().items()}
        m = h[h.dom_status == "measured"].height_m
        if len(m):
            out["measured_height_m"] = {"n": int(len(m)), "p10": float(m.quantile(.1)), "median": float(m.median()), "p90": float(m.quantile(.9)),
                                        "max": float(m.max())}
        tag = h[h["height"].notna()].copy()
        if len(tag):
            tag["tag_m"] = tag["height"].map(parse_height_m)
            ok = tag[np.isfinite(tag.tag_m)]
            pairs = []
            for _, r in ok.iterrows():
                # a tagged footprint keeps its tag; remeasure just those to compare, on a copy with the tag hidden
                g1 = h.loc[[r.name]].copy()
                g1["height"] = None
                g1 = add_height_m(g1)
                d = apply_dom_heights(g1, paths["NHM_DOM_25832"], paths["NHM_DTM_25832"])
                pairs.append([float(r.tag_m), float(d.height_m.iloc[0]) if d.dom_status.iloc[0] == "measured" else None])
            out["tag_vs_dom_p90"] = pairs[:40]
        out["height_manifest"] = {k: v for k, v in h.attrs["height_manifest"].items() if k in ("dom_method", "percentile", "cell_m", "crs", "n")}
    return out


def ncs():
    res = {}
    for name, (w, s, e, n, svc) in NCS_BOXES.items():
        r = fw.probe_export(fw.HOYDEDATA_REST, svc, (w, s, e, n), px=300)
        r.pop("url", None)
        res[name] = r
    return res


if __name__ == "__main__":
    out = {"ncs_topobathy": ncs()}
    try:
        out["molde_tile"] = tile()
    except Exception as ex:                                           # noqa: BLE001
        out["molde_tile"] = {"error": repr(ex)[:300]}
    Path(sys.argv[1] if len(sys.argv) > 1 else "dom_tile_probe.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1, ensure_ascii=False))
