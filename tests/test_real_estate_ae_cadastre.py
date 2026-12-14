import json
from real_estate_ae_cadastre import __version__
from real_estate_ae_cadastre.cli import main as cli_main


def test_cli_info_json(capsys):
    rc = cli_main(["--info-json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["package"] == "real-estate-ae-cadastre"
    assert payload["version"] == __version__

from real_estate_ae_cadastre.builder import PALETTES, parse_pins, parse_points, parse_specs


def test_cadastre_parsers_and_palettes():
    pts = parse_points("120,300;820,290;900,740;100,760", 1080, 1920)
    assert len(pts) == 4
    default_pts = parse_points(None, 1080, 1920)
    assert len(default_pts) == 4
    specs = parse_specs("4|BEDS;3|BATHS;420 m²|SURFACE")
    assert specs[0] == {"value": "4", "label": "BEDS"}
    pins = parse_pins("540,620|METRO|4 MIN")
    assert pins[0]["label"] == "METRO"
    assert "brass" in PALETTES and "emerald" in PALETTES
