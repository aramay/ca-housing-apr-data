# Real Estate Climate Advisor - System Instructions

## Tech Stack & Environment
- Language: Python 3.11+ / JavaScript (React Frontend)
- Package Manager: uv (Use `uv pip install <package>` for dependencies)
- Environment: Always ensure the local `.venv` is active before running scripts.

## Core Commands
- Run Exploration Notebook: `uv run jupyter notebook`
- Run Streamlit UI: `uv run streamlit run app.py`
- Code Formatting: `black .` / `isort .`

## Architecture & Data Standards
- Data Directory: All raw CA open data (`.csv`, `.geojson`) must be stored in `/data`.
- Spatial Calculations: Use `GeoPandas` and `Shapely` for coordinate and boundary processing. Avoid looping over dataframes; prefer vectorized spatial operations.
- Vector Indexing: Metadata attributes for zip code filtering must follow zero-padded, strict 5-character string formatting (e.g., "09456").

## Code Style Guidelines
- Use clear docstrings for data parsing pipelines.
- Handle file exceptions explicitly when checking for local dataset existence.