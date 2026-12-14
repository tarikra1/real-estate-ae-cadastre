"""v0.2.0 Extensions: Planar shoelace parcel area solver and GeoJSON polygon coordinate normalizer."""

from __future__ import annotations


def polygon_shoelace_area(points: list[list[float]]) -> float:
    if len(points) < 3:
        raise ValueError("Polygon requires at least 3 vertices.")
    acc = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return round(abs(acc) * 0.5, 3)


def normalize_geojson_ring_to_comp(ring: list[list[float]], comp_w: int = 1080, comp_h: int = 1920, margin: float = 0.18) -> list[list[float]]:
    coords = ring[:-1] if len(ring) > 3 and ring[0] == ring[-1] else ring
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(1e-9, max_x - min_x)
    span_y = max(1e-9, max_y - min_y)
    avail_w = comp_w * (1.0 - 2.0 * margin)
    avail_h = comp_h * (1.0 - 2.0 * margin)
    out: list[list[float]] = []
    for lon, lat in coords:
        px = comp_w * margin + ((lon - min_x) / span_x) * avail_w
        py = comp_h * (1.0 - margin) - ((lat - min_y) / span_y) * avail_h
        out.append([round(px, 1), round(py, 1)])
    return out
