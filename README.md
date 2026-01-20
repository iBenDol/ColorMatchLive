# ColorMatchLive

ColorMatchLive is a Python project for live video preview and color matching workflows.
The initial goal is to set up a clean, modular foundation that will later support
video capture, analysis, and a PySide6 user interface.

## Project Structure

- `src/` — application source code.
- `docs/` — documentation.
- `tests/` — unit tests.
- `assets/` — static assets (icons, images).
- `scripts/` — helper scripts for setup and execution.

## Prerequisites

- Python 3.10+ (3.x)
- `pip`

## Setup

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python -m src.main
```

## Tests

```bash
pytest
```

## Roadmap

The project will grow in phases:

0. Phase -2: environment preflight checks (see `docs/phase_-2.md`).
1. Base structure, dependencies, and tests (current).
2. Video capture and preview.
3. Colorimetric calculations.
4. PySide6 UI.
5. Camera calibration.
6. Broader testing and validation.
