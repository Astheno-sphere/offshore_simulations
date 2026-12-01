"""Practice lane: a figure-ground plan of a real plot from a pulled world, through the pixel gate.

    PYTHONPATH=. python tools/figure_ground.py --world molde [--palette amber-black] [--window-m 450] [--out out/fg_molde.png]

Why this exists: sixteen thousand words of visual doctrine and one frame with two empty placeholders. This draws a real
plot from real OSM geometry so the gate has something dense to judge, and so we can compare it with a reference by eye.

Colour carries the one fact the data supports, the provenance of each building's height (offsim.worlds.osm sets
`height_src`): a tagged height is the accent, levels x 3 is the comparison colour (assumed, tagged as such on the frame),
no height at all is the muted base. Nothing on the frame is a result. Every figure is a count taken from the layer it
draws, the frame is stamped DRAFT, and it never leaves the practice lane (no `report:` ref exists for it).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import box

from offsim.cinema import look, visual_gate as vg
from offsim.cinema.draw import Canvas
from offsim.motion import evidence as ev

ROOT = Path(__file__).resolve().parents[1]
W, H = ev.W, ev.H
MX = 65                                   # same margin as the evidence template


def densest_window(bld_m: gpd.GeoDataFrame, side_m: float, aspect: float = 1.0, by: str = "area", step_m: float = 25.0):
    """Centre of the side_m x (side_m*aspect) window with the most building centroids (by='count') or the most footprint
    area (by='area'; default). Count picks villa suburbs full of garages; built area pulls toward the town centre. Grid scan,
    deterministic. Returns (centre, score)."""
    c = np.array([(p.x, p.y) for p in bld_m.geometry.centroid])
    w = bld_m.area.to_numpy() if by == "area" else np.ones(len(bld_m))
    hw, hh = side_m / 2, side_m * aspect / 2
    x0, y0, x1, y1 = bld_m.total_bounds
    best, bc = -1.0, None
    for cx in np.arange(x0 + hw, x1 - hw + 1, step_m):
        for cy in np.arange(y0 + hh, y1 - hh + 1, step_m):
            m = (abs(c[:, 0] - cx) <= hw) & (abs(c[:, 1] - cy) <= hh)
            sc = float(w[m].sum())
            if sc > best:
                best, bc = sc, (float(cx), float(cy))
    return bc, best


def _rings(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    return [list(p.exterior.coords) for p in polys if p.geom_type == "Polygon"]


PANEL_H = 700                              # map panel height in px; the text block below needs the rest of the 4:5 frame


def build(world: str, palette: str, window_m: float, by: str = "area"):
    wd = ROOT / "data/worlds" / world / "osm"
    bld = gpd.read_file(wd / "buildings.geojson").to_crs(32632)
    roads = gpd.read_file(wd / "roads.geojson").to_crs(32632)
    pw = W - 2 * MX                                       # panel width px
    aspect = PANEL_H / pw
    wh = window_m * aspect                                # window height m
    (cx, cy), score = densest_window(bld, window_m, aspect, by)
    win = box(cx - window_m / 2, cy - wh / 2, cx + window_m / 2, cy + wh / 2)
    b = bld[bld.intersects(win)].copy()
    r = roads[roads.intersects(win)].copy()
    pal = look.PALETTES[palette]

    px0, py0 = MX, 126
    s = pw / window_m                                     # px per metre
    to_px = lambda x, y: (px0 + (x - (cx - window_m / 2)) * s, py0 + PANEL_H - (y - (cy - wh / 2)) * s)

    cv = Canvas(W, H, pal["ground"], ss=2)
    cv.polygon([(px0, py0), (px0 + pw, py0), (px0 + pw, py0 + PANEL_H), (px0, py0 + PANEL_H)], fill=pal["ground_deep"])
    # roads: hairlines under the figure; a street is ground, not figure
    for g in r.geometry:
        g = g.intersection(win)
        for part in ([g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))):
            if part.geom_type == "LineString" and len(part.coords) > 1:
                cv.line([to_px(*c) for c in part.coords], pal["muted"], width=1.0, alpha=0.55)
    counts = {"none": 0, "levels_x3_assumption": 0, "height_tag": 0}
    fill = {"none": (pal["ink"], 0.20), "levels_x3_assumption": (pal["comparison"], 0.78), "height_tag": (pal["accent"], 1.0)}
    for src in ("none", "levels_x3_assumption", "height_tag"):        # draw order: unknown first, accent on top
        for g, hs in zip(b.geometry, b["height_src"]):
            if hs != src:
                continue
            counts[src] += 1
            for ring in _rings(g.intersection(win)):
                col, a = fill[src]
                cv.polygon([to_px(*c) for c in ring], fill=col, stroke=pal["ground"], width=0.8, alpha=a)

    # leader line to the one sourced height: routed over empty ground. Candidate directions and lengths are tried in order and the
    # first whose line and label box touch no building footprint (in panel px) wins; if none is clear the label is omitted
    # rather than drawn across the data.
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union
    px_polys = [Polygon([to_px(*c) for c in ring]) for g in b.geometry for ring in _rings(g.intersection(win)) if len(ring) > 3]
    occupied = unary_union([p.buffer(2.0) for p in px_polys if p.is_valid])
    panel = box(px0, py0, px0 + pw, py0 + PANEL_H)
    for g, hs, h in zip(b.geometry, b["height_src"], b["height_m"]):
        if hs != "height_tag" or g.intersection(win).is_empty:
            continue
        ax, ay = to_px(g.centroid.x, g.centroid.y)
        self_poly = unary_union([Polygon([to_px(*c) for c in ring]) for ring in _rings(g.intersection(win)) if len(ring) > 3])
        label = f"{h:.0f} m  SOURCED"
        lw = cv.measure(label, ev.FONT_M, ev.S_LABEL, 1.5)
        placed = False
        for dist in range(60, 331, 30):
            for ang in (-45, -60, -30, -75, -90, -15, -105, -120, -135, 180, 165, 150, 0, 15, 30, 45, 60, 75, 90, 105, 120, 135):
                a = np.radians(ang)
                lx, ly = ax + dist * np.cos(a), ay + dist * np.sin(a)
                side = 1 if np.cos(a) >= 0 else -1
                x_end = lx + side * (16 + 8 + lw)
                path = LineString([(ax, ay), (lx, ly), (lx + side * 16, ly)])
                box_ = box(min(lx, x_end), ly - 12, max(lx, x_end), ly + 8)
                hit = occupied.difference(self_poly.buffer(3.0))
                if panel.contains(path) and panel.contains(box_) and not path.intersects(hit) and not box_.intersects(hit):
                    cv.line([(ax + 6 * np.cos(a), ay + 6 * np.sin(a)), (lx, ly), (lx + side * 16, ly)], pal["accent"], width=1.2)
                    cv.text(lx + side * 24 if side > 0 else lx - 24, ly + 5, label, ev.FONT_M, ev.S_LABEL, pal["accent"],
                            tracking=1.5, anchor="l" if side > 0 else "r")
                    placed = True
                    break
            if placed:
                break

    # frame furniture, drawn in the evidence template's own type steps so the gate sees one scale
    cv.text(MX, 0.065 * H, f"REAL PLOT  /  {world.upper()}  /  OSM  ODbL", ev.FONT_M, ev.S_LABEL, pal["muted"], tracking=2.5)
    cv.text(W - MX, 0.04 * H, "DRAFT, NOT REPORTABLE", ev.FONT, ev.S_LABEL, pal["comparison"], tracking=2.5, anchor="r")
    total = sum(counts.values())
    y = py0 + PANEL_H + 74
    cv.text(MX, y, f"{total}", ev.FONT_N, ev.S_DISPLAY, pal["accent"])
    nw = cv.measure(f"{total}", ev.FONT_N, ev.S_DISPLAY)
    cv.text(MX + nw + 14, y - 6, "BUILDINGS IN THE PLOT", ev.FONT_M, ev.S_LABEL, pal["ink"], tracking=2.0)
    y += 44
    rows = [("height_tag", pal["accent"], 1.0, "HEIGHT TAGGED"),
            ("levels_x3_assumption", pal["comparison"], 0.78, "LEVELS x 3, ASSUMED"),
            ("none", pal["ink"], 0.20, "NO HEIGHT IN OSM")]
    x = MX
    for key, col, a, label in rows:
        cv.polygon([(x, y - 14), (x + 18, y - 14), (x + 18, y + 2), (x, y + 2)], fill=col, alpha=a)
        t = f"{counts[key]}  {label}"
        cv.text(x + 28, y, t, ev.FONT_M, ev.S_LABEL, pal["ink"], tracking=1.0)
        x += 28 + cv.measure(t, ev.FONT_M, ev.S_LABEL, 1.0) + 34
    unknown = counts["none"]
    head = f"Most of this plot has no sourced height" if unknown > total / 2 else "Heights in this plot are part sourced"
    for ln in ev._wrap(cv, head, ev.FONT, ev.S_HEAD, W - 2 * MX)[:2]:
        y += 66
        cv.text(MX, y, ln, ev.FONT, ev.S_HEAD, pal["ink"])
    y += 40
    cv.text(MX, y, "THIS FRAME IS NOT", ev.FONT_M, ev.S_METHOD, pal["comparison"], tracking=2.5)
    y += 24
    cv.text(MX, y, "3D massing, a result or a survey: footprints only, no height is drawn.", ev.FONT_R, ev.S_LABEL, pal["muted"])
    y += 34
    cv.text(MX, y, "METHOD", ev.FONT_M, ev.S_METHOD, pal["comparison"], tracking=2.5)
    y += 22
    cv.text(MX, y, f"window chosen by {'built area' if by == 'area' else 'building count'} over the pulled box, 25 m steps, EPSG:32632",
            ev.FONT_R, ev.S_METHOD, pal["muted"])
    cv.text(MX, H - 54, "OpenStreetMap contributors, ODbL", ev.FONT_R, ev.S_LABEL, pal["muted"])
    return cv.to_pil().convert("RGB"), counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="molde")
    ap.add_argument("--palette", default="amber-black")
    ap.add_argument("--window-m", type=float, default=450.0)
    ap.add_argument("--by", choices=("area", "count"), default="area")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    with vg.capture_text() as texts:
        img, counts = build(a.world, a.palette, a.window_m, a.by)
    ok, why, rep = ev.gate(img, a.palette, texts)
    out = Path(a.out or ROOT / f"out/fg_{a.world}_{a.palette}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"{out}  counts={counts}  gate={'PASS' if ok else 'FAIL'}")
    for w in why:
        print("  FAIL", w)
    for w in rep.get("warnings", []):
        print("  warn", w)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
