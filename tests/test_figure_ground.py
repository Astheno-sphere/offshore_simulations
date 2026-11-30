"""tools/figure_ground.py (practice lane). Synthetic geometry only: world data is gitignored and never a test dependency."""
import sys
from pathlib import Path

import geopandas as gpd
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import figure_ground as fg  # noqa: E402


def _layer():
    """A dense cluster of small sheds in the SW and one large block in the NE, in a UTM-like frame."""
    sheds = [box(100 + 12 * i, 100 + 12 * j, 108 + 12 * i, 108 + 12 * j) for i in range(8) for j in range(8)]   # 64 x 64 m2
    block = [box(900, 900, 1000, 1000)]                                                                          # 10,000 m2
    return gpd.GeoDataFrame(geometry=sheds + block, crs=32632)


def test_window_ranking_count_vs_area():
    g = _layer()
    (cx_c, cy_c), n = fg.densest_window(g, 300, 1.0, by="count")
    (cx_a, cy_a), a = fg.densest_window(g, 300, 1.0, by="area")
    assert cx_c < 400 and cy_c < 400 and n == 64          # count picks the shed cluster
    assert cx_a > 700 and cy_a > 700 and a >= 10000       # area picks the block: pulls toward a town centre, away from villa garages


def test_window_is_deterministic():
    g = _layer()
    assert fg.densest_window(g, 300, 0.8, by="area") == fg.densest_window(g, 300, 0.8, by="area")


def test_rings_handles_polygon_and_multipolygon():
    from shapely.geometry import MultiPolygon
    p = box(0, 0, 1, 1)
    assert len(fg._rings(p)) == 1
    assert len(fg._rings(MultiPolygon([p, box(3, 3, 4, 4)]))) == 2
    assert fg._rings(box(0, 0, 1, 1).boundary) == []       # a line has no ring: skipped, not crashed
