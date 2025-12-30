# csv-json-ingestion

Small project to ingest CSVs and convert/transform them to JSON according to mappings in `config/mapping.yaml`.

Quick start

1. Create a virtual environment and activate it (recommended):

   python -m venv .venv
   source .venv/bin/activate

2. Install dependencies:

   pip install -r requirements.txt

3. Run tests:

   pytest

Repository layout

- `config/` — configuration files (e.g., `mapping.yaml`)
- `data/` — sample input/output data
- `src/` — source code
- `tests/` — test suite

Notes

- Update `requirements.txt` if you add packages.
- If you'd like, I can add a minimal `src/main.py`, a sample test in `tests/`, or initialize a `pyproject.toml` for packaging.
