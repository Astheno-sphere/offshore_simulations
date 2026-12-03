"""Measured building heights from DOM minus DTM (offsim.worlds.osm.apply_dom_heights) on synthetic rasters, and the DOM order flow."""
import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
gpd = pytest.importorskip("geopandas")
from rasterio.transform import from_origin  # noqa: E402
from shapely.geometry import box  # noqa: E402

from offsim.worlds import fetch_world as fw  # noqa: E402
from offsim.worlds.osm import add_height_m, apply_dom_heights  # noqa: E402


def _tif(path, arr, tr, crs="EPSG:25832"):
    with rasterio.open(path, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1, dtype="float32", crs=crs,
                       transform=tr, nodata=-9999.0) as d:
        d.write(arr.astype("float32"), 1)


def _footprint(tr, c0, r0, c1, r1):
    """A footprint in EPSG:4326 covering raster cells [c0:c1] x [r0:r1] of a 1 m grid."""
    from pyproj import Transformer
    x0, y0 = tr * (c0, r0)
    x1, y1 = tr * (c1, r1)
    t = Transformer.from_crs(25832, 4326, always_xy=True).transform
    (a, b), (c, d) = t(x0, y1), t(x1, y0)
    return box(a, b, c, d)


def test_height_is_the_p90_of_dom_minus_dtm_and_a_tag_wins(tmp_path):
    tr = from_origin(500000, 6900100, 1.0, 1.0)
    dtm = np.full((100, 100), 20.0)
    dtm[:, 50:] = 30.0                                              # a sloping site: DTM differs under building B
    dom = dtm.copy()
    dom[10:30, 10:30] += 12.0                                       # building A: 12 m above ground
    dom[10:30, 60:80] += 7.0                                        # building B: 7 m above a higher DTM, so DOM alone would say 37 m
    dom[60:70, 10:20] += 0.5                                        # C: a hedge, below the 2 m floor
    dom[60:70, 60:70] += 9.0                                        # D: carries an OSM height tag
    _tif(tmp_path / "dom.tif", dom, tr)
    _tif(tmp_path / "dtm.tif", dtm, tr)
    g = gpd.GeoDataFrame({"height": [None, None, None, "15"],
                          "geometry": [_footprint(tr, 11, 11, 29, 29), _footprint(tr, 61, 11, 79, 29),
                                       _footprint(tr, 11, 61, 19, 69), _footprint(tr, 61, 61, 69, 69)]}, crs=4326)
    out = apply_dom_heights(add_height_m(g), tmp_path / "dom.tif", tmp_path / "dtm.tif")
    assert out.height_m.iloc[0] == pytest.approx(12.0, abs=0.01) and out.height_src.iloc[0] == "dom_minus_dtm_p90"
    assert out.height_m.iloc[1] == pytest.approx(7.0, abs=0.01)     # DOM minus DTM, not DOM
    assert out.height_src.iloc[2] == "none" and np.isnan(out.height_m.iloc[2])      # below the floor: untouched, not invented
    assert out.height_m.iloc[3] == 15.0 and out.height_src.iloc[3] == "height_tag"  # a tag wins over a measurement
    assert not out.height_assumption.iloc[0] and not out.height_assumption.iloc[1]  # measured, so not an assumption


def test_dom_order_goes_to_dom_raw_and_needs_a_uuid(tmp_path, monkeypatch):
    with pytest.raises(NotImplementedError, match="endpoint unverified: depth.kartverket_dom"):
        fw.kartverket_dom((1, 2, 3, 4), tmp_path, {})
    import io
    import zipfile
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("t.tif", b"II*\x00" + b"\x00" * 8)
    seq = iter([{"referenceNumber": "r", "files": [{"status": "ReadyForDownload", "downloadUrl": "http://x"}]}] * 3)

    def fake_json(path, payload=None, method=None, timeout=120):
        if path.startswith("/capabilities"):
            return {"supportsPolygonSelection": True}
        if path.startswith("/codelists/format"):
            return [{"name": "GeoTIFF"}]
        return next(seq)

    monkeypatch.setattr(fw, "_geonorge_json", fake_json)
    monkeypatch.setattr(fw, "get", lambda url, data=None, timeout=300: z.getvalue())
    r = fw.kartverket_dom((10.2, 58.95, 11.05, 59.95), tmp_path, {"metadata_uuid": "u"}, wait_s=60, poll_s=0)
    assert r["files"] == ["kartverket_dom_0.tif"] and (tmp_path / "dom_raw/kartverket_dom_0.tif").exists()
    assert not (tmp_path / "dem_raw").exists()                       # a surface model never becomes terrain


def test_nodata_footprint_is_absent_not_extruded_and_mismatched_grids_are_refused(tmp_path):
    tr = from_origin(500000, 6900100, 1.0, 1.0)
    dtm = np.full((100, 100), 20.0)
    dom = dtm + 10.0
    dom[:, 50:] = -9999.0                                           # no laser project east of col 50: nodata
    _tif(tmp_path / "dom.tif", dom, tr)
    _tif(tmp_path / "dtm.tif", dtm, tr)
    g = gpd.GeoDataFrame({"height": [None, None], "building:levels": [None, "4"],
                          "geometry": [_footprint(tr, 11, 11, 29, 29), _footprint(tr, 61, 11, 79, 29)]}, crs=4326)
    out = apply_dom_heights(add_height_m(g), tmp_path / "dom.tif", tmp_path / "dtm.tif")
    assert out.dom_status.tolist() == ["measured", "absent_no_coverage"] and out.dom_coverage.iloc[1] == 0.0
    assert out.height_src.iloc[1].startswith("levels_x") and out.height_assumption.iloc[1]   # falls back to a NAMED assumption
    man = out.attrs["height_manifest"]
    assert man["derived"] and man["dom_method"] == "Bin with Maximum Value" and man["assumptions"]["percentile"]["assumption"]
    assert "NN2000" in man["datum_note"] and man["n"] == {"measured": 1, "absent_no_coverage": 1}
    _tif(tmp_path / "dtm_utm33.tif", dtm, tr, crs="EPSG:25833")
    with pytest.raises(ValueError, match="different frames"):
        apply_dom_heights(g, tmp_path / "dom.tif", tmp_path / "dtm_utm33.tif")
    _tif(tmp_path / "dtm_2m.tif", dtm[::2, ::2], from_origin(500000, 6900100, 2.0, 2.0))
    with pytest.raises(ValueError, match="different resolution"):
        apply_dom_heights(g, tmp_path / "dom.tif", tmp_path / "dtm_2m.tif")


def test_probe_export_summarises_sea_and_nodata_in_memory(monkeypatch):
    import io
    from rasterio.io import MemoryFile
    a = np.full((40, 40), 5.0, "float32")
    a[:, :10] = -30.0                                               # a quarter of the grid is sea
    a[:4, :] = -9999.0                                              # a tenth is nodata
    with MemoryFile() as mf:
        with mf.open(driver="GTiff", height=40, width=40, count=1, dtype="float32", crs="EPSG:25832",
                     transform=from_origin(0, 40, 1, 1), nodata=-9999.0) as d:
            d.write(a, 1)
        blob = mf.read()

    class R(io.BytesIO):
        status, headers = 200, {"Content-Type": "image/tiff"}
        def __enter__(self): return self
        def __exit__(self, *e): return False
    monkeypatch.setattr(fw.urllib.request, "urlopen", lambda req, timeout=0: R(blob))
    r = fw.probe_export("http://h", "NHM_DTM_TOPOBATHY_25832", fw.OSLOFJORD_BBOX, 40)
    assert r["magic"].startswith("4949") and r["nodata_share"] == pytest.approx(0.1)
    assert r["sea_share_lt0"] == pytest.approx(0.25) and r["min"] == -30.0      # share of VALID cells, nodata excluded


def test_overpass_parse_and_tile_probe_import():
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import probe_dom_tile as pt
    assert pt.MOLDE[2] == 400.0 and set(pt.NCS_BOXES) >= {"north_sea_troll_oseberg", "haltenbanken_njord", "snohvit_barents"}
    els = {"elements": [{"id": 1, "tags": {"height": "12"}, "geometry": [{"lon": 7.1, "lat": 62.7}, {"lon": 7.1, "lat": 62.701},
                        {"lon": 7.101, "lat": 62.701}, {"lon": 7.1, "lat": 62.7}]}, {"id": 2, "geometry": [{"lon": 0, "lat": 0}]}]}
    import io

    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *e): return False
    import urllib.request as ur
    orig = ur.urlopen
    ur.urlopen = lambda req, timeout=0: R(json.dumps(els).encode())
    try:
        g = pt.overpass_buildings((7.0, 62.6, 7.2, 62.8))
    finally:
        ur.urlopen = orig
    assert len(g) == 1 and g.height.iloc[0] == "12"                     # the 1-point way is dropped, not guessed


def test_coverage_counts_cells_inside_the_footprint_not_its_bounding_box(tmp_path):
    """A diamond footprint: its bbox corners are outside it. Fully valid rasters must give coverage 1.0; half-nodata must give about 0.5."""
    from shapely.geometry import Polygon
    from pyproj import Transformer
    tr = from_origin(500000, 6900100, 1.0, 1.0)
    dtm = np.full((100, 100), 20.0)
    dom = dtm + 10.0
    t = Transformer.from_crs(25832, 4326, always_xy=True).transform
    c = (500050, 6900050)
    diamond = Polygon([t(c[0] - 20, c[1]), t(c[0], c[1] + 20), t(c[0] + 20, c[1]), t(c[0], c[1] - 20)])
    g = gpd.GeoDataFrame({"height": [None], "geometry": [diamond]}, crs=4326)
    _tif(tmp_path / "dtm.tif", dtm, tr)
    _tif(tmp_path / "dom.tif", dom, tr)
    full = apply_dom_heights(add_height_m(g), tmp_path / "dom.tif", tmp_path / "dtm.tif")
    assert full.dom_coverage.iloc[0] == pytest.approx(1.0) and full.dom_status.iloc[0] == "measured"
    dom[:, 50:] = -9999.0
    _tif(tmp_path / "dom_half.tif", dom, tr)
    half = apply_dom_heights(add_height_m(g), tmp_path / "dom_half.tif", tmp_path / "dtm.tif")
    assert half.dom_coverage.iloc[0] == pytest.approx(0.5, abs=0.08)
