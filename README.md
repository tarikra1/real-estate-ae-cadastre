# Real Estate AE Cadastre & Spec Builder (`real-estate-ae-cadastre`)

[![CI](https://github.com/tarikra1/real-estate-ae-cadastre/actions/workflows/ci.yml/badge.svg)](https://github.com/tarikra1/real-estate-ae-cadastre/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/tarikra1/real-estate-ae-cadastre?include_prereleases)](https://github.com/tarikra1/real-estate-ae-cadastre/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)

> Zero-dependency ExtendScript (.jsx) motion-graphics compiler for Adobe After Effects generating aerial drone lot-boundary cadastre polygons, architectural spec grids, and POI distance pins.

---

## Why `real-estate-ae-cadastre` Exists

Motion designers editing real-estate drone showcases spend hours manually keyframing parcel boundary polygons, cadastre corner survey ticks, area callouts, and architectural specification lower-thirds across 16:9 and 9:16 deliverables. `real-estate-ae-cadastre` compiles clean, 100% native, plugin-free ES3 ExtendScript (`.jsx`) shape-layer rigs with Trim Paths draw-on choreography, cubic-Bezier velocity easing, and color-managed architectural palettes (`brass`, `ivory`, `emerald`).

---

## Architecture

```mermaid
flowchart LR
    A["Parcel Coordinates / Property Specs CLI or JSON"] --> B["Geometry & Aspect-Ratio Layout Solver (9:16 & 16:9)"]
    B --> C["Cadastre Survey Ticks + Trim-Paths Polygon Compiler"]
    B --> D["Architectural Hairline Spec Grid + POI Distance Pins"]
    C & D --> E["Clean ES3 ExtendScript (.jsx) Bundle"]
    E --> F["Live <200ms CEP Dispatch or Standalone AE Import"]
```

---

## Installation

```bash
# Core lightweight CLI & library
pip install git+https://github.com/tarikra1/real-estate-ae-cadastre.git

# Local editable development setup with test suite
git clone https://github.com/tarikra1/real-estate-ae-cadastre.git
cd real-estate-ae-cadastre
pip install -e ".[dev]"
```

Optional runtime extras (when applicable):

```bash
pip install real-estate-ae-cadastre
```

---

## Quick Start

### Command-Line Interface (`re-ae-cadastre`)

```bash
# Inspect version and structured package diagnostics
re-ae-cadastre --version
re-ae-cadastre --info-json

# Generate an aerial drone lot-boundary cadastre rig (.jsx) for a 9:16 Reel
re-ae-cadastre --preset lot-boundary --area "1,250 m²" --title "PARCELLE A-14" --palette brass --jsx-out ./lot_rig.jsx

# Build a complete drone showcase rig (lot boundary + architectural spec card + POI pins)
re-ae-cadastre --preset combo-showcase --area "840 m²" --specs "4|BEDS;3|BATHS;420 m²|LIVING;€1.45M|PRICE" --jsx-out ./showcase.jsx
```

### Python API

```python
import real_estate_ae_cadastre

print(real_estate_ae_cadastre.__version__)
```

---

## Maintainer Workflow & OpenAI Codex Automation

This repository includes an explicit [`AGENTS.md`](AGENTS.md) operational contract designed for **OpenAI Codex** and automated maintainer workflows:

- **Automated Pull Request Verification:** Multi-version Python matrix (`3.10`, `3.11`, `3.12`) executes `pytest` on every push and pull request via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
- **Zero-Touch Tag & Release Publishing:** Merging a version bump into `main` triggers [`.github/workflows/release.yml`](.github/workflows/release.yml) to verify tests, create an annotated Git tag, and publish official GitHub Release notes.
- **Triage & Security Guardrails:** Contributors and Codex agents follow strict zero-PII, cross-platform path portability, and deterministic unit-test coverage rules documented in [`AGENTS.md`](AGENTS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## Running Tests

```bash
pytest
```

## License

Released under the [MIT License](LICENSE). Maintained by [@tarikra1](https://github.com/tarikra1).
