# Phase -2: Preflight checks

Phase -2 captures the prerequisites and environment checks needed before advancing to
Phase 1 and beyond. It focuses on ensuring the development environment can support
video capture and UI work later in the roadmap.

## Goals

- Confirm Python 3.10+ is installed and available in the active environment.
- Verify required libraries import correctly (PySide6 and OpenCV).
- Establish a repeatable baseline by running the environment tests.

## Validation checklist

1. Create and activate the virtual environment described in the README.
2. Install dependencies with `pip install -r requirements.txt`.
3. Run `pytest` and confirm the environment test passes.
