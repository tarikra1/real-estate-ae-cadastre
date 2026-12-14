from real_estate_ae_cadastre.v2_extensions import normalize_geojson_ring_to_comp, polygon_shoelace_area


def test_shoelace_and_geojson_projection():
    rect = [[0.0, 0.0], [100.0, 0.0], [100.0, 50.0], [0.0, 50.0]]
    assert polygon_shoelace_area(rect) == 5000.0
    ring = [[-7.62, 33.58], [-7.61, 33.58], [-7.61, 33.59], [-7.62, 33.59], [-7.62, 33.58]]
    projected = normalize_geojson_ring_to_comp(ring, 1080, 1920)
    assert len(projected) == 4
    assert all(0 <= p[0] <= 1080 and 0 <= p[1] <= 1920 for p in projected)
