# Session History & Roadmap — CA APR Housing Data

> Living handoff doc for future sessions. Most recent session first.
> Project: enrich CA Housing Element Annual Progress Report (APR) data into a
> searchable property feature matrix (`vstore_payload`) for a frontend product.

---

## Session — 2026-06-12

### Summary
Focused on the **Table A** pipeline. Made the data dictionaries machine-readable,
then continued the notebook's cleaning of `tablea.csv`. Also triaged a broken
wildfire-hazard approach and the multi-CSV structure of the dataset.

### Work completed
1. **Data-dictionary converter** — new `src/convert_data_dictionary.py`
   - Stdlib-only (`zipfile` + `xml.etree`) — no new deps. `python-docx` is **not** installed.
   - Parses the Word table in any `data/*datadictionary*.docx`, maps columns by header text,
     joins multi-paragraph cells with `\n`, best-effort parses the "Valid Values" cell.
   - Emits `src/dictionaries/<table>.json` per table + combined `src/dictionaries/_all.json`.
   - Verified on Table A: 26 fields; `UNIT_CAT` (6 codes), `APPLICATION_STATUS`,
     `DENSITY_BONUS_RECEIVED`, `TENURE` all parse correctly.
   - Re-run after adding more dicts: `.venv/bin/python src/convert_data_dictionary.py`

2. **Notebook cleaning** — `src/ca_apr_data_exploration.ipynb` (Table A)
   - **Step 4 (new):** collapse whitespace/newlines in `STREET_ADDRESS` (~19k rows);
     Title-case `JURIS_NAME` (was ALL-CAPS, now matches `CNTY_NAME`); parse
     `APP_SUBMIT_DT` → `datetime64`.
   - **Step 5 (new):** clip 5 negative `TOT_DISAPPROVED_UNITS` → 0; bucket geocoder
     `SCORE` into `GEOCODE_CONFIDENCE` (High ≥98 / Medium ≥90 / Low <90).
   - **Step 6 (fixed):** affordability bug — the old `TOTAL_AFFORDABLE_UNITS` summed only
     `VLOW/LOW/MOD _DR`, omitting the acutely-low & extremely-low tiers. Now uses the full
     income ladder. Added `TOTAL_DEED_RESTRICTED_UNITS` (DR only). Both surfaced in
     `vstore_payload` (now 330,155 × 29).

### Key facts established (don't re-derive)
- **The 12 `data/table*.csv` files are different APR report sections with different schemas —
  do NOT merge them.** Keep each table separate (a future loader returns a dict of frames).
  Key-column names are inconsistent across tables (`JURIS_NAME`/`JURISDICTION`/`JURISDICITON`,
  `CNTY_NAME`/`COUNTY`).
- `tablea.csv` = 356,982 rows; after dropping null/`0.0` coords → **330,155** geocoded rows.
- `tablea.csv` is **pre-enriched beyond the official dictionary**: adds `LATITUDE`, `LONGITUDE`,
  `STD_ADDRESS`, `SCORE` (geocoder match score 0–100), the `ACUTELY_LOW_*`/`EXTREMELY_LOW_*`
  income tiers, `HISTORIC_SITES`, `PROJECT_TYPE`. `TENURE` is already `Owner`/`Renter`
  (dict says `R`/`O`). → A dictionary-driven loader must treat undocumented columns as pass-through.
- Income tiers are mutually-exclusive AMI buckets: `affordable + above_mod == proposed` for
  99.7% of rows (validates the affordability aggregate).
- `tablea2.csv` (~1.0M rows / 291MB) = building *activity* (entitlements/permits/CofO) — richer
  "what got built" data than Table A's *applications*, but heavy.

### Open decisions (need user input)
- **Affordability headline definition.** `TOTAL_AFFORDABLE_UNITS` now includes NDR
  (non-deed-restricted) + moderate-income units → doubled the count (221k→422k). Adding the
  acutely/extremely tiers is an unambiguous fix; folding in NDR is a judgment call (NDR isn't
  legally guaranteed affordable). Both columns kept so the product can choose. **Confirm which
  is the headline number.**
- **`TOT_APPROVED_UNITS.fillna(0)`** (inherited) treats 124k pending/unknown rows as "0 approved."
  Consider a nullable type if approved-vs-pending matters downstream.

### Known-broken / parked
- `src/evaluate_comprehensive_wildfire_hazard.py` — per-point ArcGIS REST query. **Does not
  scale** to 330k rows and has bugs: fabricates `"VERY HIGH"` on unknown LRA fields; returns
  `success: True` even on total failure; short-circuits on first layer despite "comprehensive."
  Endpoint/schema unverified.
- `data/fhsz_sra.zip` is **not a zip** — it's a 195-byte `301 Moved Permanently` HTML page
  (download failed via WAF/redirect). Bulk FHSZ polygon download is currently **not available**
  per user, so the spatial-join enrichment is deferred.

---

## Roadmap / Next phases

### Phase: remaining table dictionaries (next)
- User will download data dictionaries for the other tables (`tableb..l`) as `.docx` into `data/`.
- Re-run `src/convert_data_dictionary.py` — it auto-discovers `*datadictionary*.docx` and produces
  one JSON per table + refreshes `_all.json`. Confirm field counts line up with each CSV header.

### Phase: loader module (planned, not built)
- `src/load_apr_data.py` → `load_apr_tables(data_dir) -> dict[str, DataFrame]`, one cleaned frame
  per table, **no concat**. Normalize the inconsistent key columns to canonical names
  (`jurisdiction`, `county`, `year`, `apn`). Optionally use the `dictionaries/*.json` to enforce
  dtypes and validate categoricals (undocumented columns pass through).
- Then refactor the notebook to import the loader instead of hard-coding `pd.read_csv(tablea.csv)`.

### Phase: wildfire enrichment (deferred — blocked on data access)
- Preferred approach once FHSZ polygons are obtainable: download SRA + LRA FHSZ layers once,
  `gpd.sjoin(gdf, fhsz, predicate="within")` — vectorized, no per-row HTTP, no fabricated values.
- The REST script could survive only as a single-address lookup tool after its bugs are fixed.

### Phase: export `vstore_payload`
- Persist the cleaned Table A payload (e.g., GeoParquet/GeoJSON) and/or load into the vector store.

---

## Environment notes
- Python venv: `.venv/` (Python 3.13). Has `pandas` 3.0.3, `geopandas` 1.1.3.
  **Missing:** `python-docx`, `lxml`, `pyyaml`, `jupyter`/`nbconvert`, `requests` (used by wildfire script).
- Run scripts with `.venv/bin/python`.
- Notebook outputs may be stale after edits — re-run top-to-bottom in a Jupyter env to refresh
  (no kernel in the venv; don't install jupyter unless refreshed outputs are wanted).
