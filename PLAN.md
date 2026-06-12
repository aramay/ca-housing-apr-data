# Plan: Convert APR Data Dictionaries (.docx) → Machine-Readable JSON

> **Status: IMPLEMENTED** (2026-06-12). `src/convert_data_dictionary.py` built and verified;
> Table A converted to `src/dictionaries/tablea.json` + `_all.json`. Notebook cleaning (Steps 4–6)
> also completed. See `SESSION_HISTORY.md` for the full record.

## Context
The CA APR project has 12 data tables (`data/table*.csv`), each a different section of the
Housing Element Annual Progress Report with its **own schema** — they are *not* merged. To load,
type, and validate each table reliably, we need each table's official field definitions in a
machine-readable form. The state publishes these as Word docs (e.g.
`data/annualprogressreport_tablea_datadictionary-1.docx`). The user is downloading the dictionaries
for the remaining tables and wants a converter that turns **any** of these `.docx` dictionaries into
structured JSON the future loader (`src/load_apr_data.py`) can consume.

Key facts established during exploration:
- Each dictionary is a **real Word table** inside `word/document.xml` (Table A = 27 `<w:tr>` rows:
  1 header + 26 fields). Columns: *Field Name, Field Label, Data Type, Field Definition, Valid Values*.
- `python-docx`, `lxml`, and `pyyaml` are **NOT** in `.venv`; `pandas`/`geopandas` are. So the parser
  uses **stdlib only** (`zipfile` + `xml.etree.ElementTree`) — no new dependencies.
- The CSVs are **pre-enriched beyond the official spec**: `tablea.csv` adds `LATITUDE`, `LONGITUDE`,
  `STD_ADDRESS`, `SCORE` (geocoder output), extra income tiers (`ACUTELY_LOW_*`, `EXTREMELY_LOW_*`),
  `HISTORIC_SITES`, `PROJECT_TYPE` — none of which appear in the dictionary. Values are also
  transformed (`TENURE` is `Owner`/`Renter` in CSV vs `R`/`O` in the dict). The converter only
  encodes what the dict states; reconciling enriched columns is the loader's job (future work).

## Deliverable
New file: **`src/convert_data_dictionary.py`** — a dependency-free converter.

### Behavior
1. Discover input docs: glob `data/*datadictionary*.docx` (configurable input dir / explicit paths).
2. Derive the table key from each filename via regex `table([a-z0-9]+)` →
   `annualprogressreport_tablea_datadictionary-1.docx` → `tablea`.
3. Parse each docx:
   - Open with `zipfile`, read `word/document.xml`, parse with `xml.etree.ElementTree`
     (namespace `w = http://schemas.openxmlformats.org/wordprocessingml/2006/main`).
   - Locate the first `<w:tbl>`; iterate `<w:tr>` rows; for each `<w:tc>` cell, concatenate all
     `<w:t>` runs, **joining multiple `<w:p>` paragraphs with `\n`** (cells like the `UNIT_CAT`
     valid-values list and multi-paragraph definitions span several paragraphs).
   - Treat the **first row as headers**; map columns **by header text** (not fixed index) so a
     table with reordered/missing columns still parses correctly.
4. Emit one record per field:
   ```json
   {
     "field_name": "UNIT_CAT",
     "field_label": "Unit Category",
     "data_type": "Text",
     "definition": "Unit category of the development",
     "valid_values_raw": "SFA: Single-Family Attached Unit\nSFD: ...",
     "valid_values": ["SFA: Single-Family Attached Unit", "SFD: ...", ...]
   }
   ```
   - `valid_values_raw`: verbatim cell text (always preserved — lossless).
   - `valid_values`: **best-effort** parse into a list — split multi-line cells by `\n`, and simple
     `"Yes, No"` / `"Approved, Pending, ..."` cells by comma. If the cell is empty or prose
     (e.g. "Optional field"), set `valid_values` to `null` and keep the text in `_raw`. Parsing is
     intentionally conservative; `_raw` is the source of truth.
5. Output:
   - Per-table file: `src/dictionaries/<table>.json` (committed with code; the loader imports these).
   - Combined index: `src/dictionaries/_all.json` mapping `{table_key: {dataset_name, fields:[...]}}`.
   - Each table JSON also carries `dataset_name` (from the doc's "Dataset Name:" line / first cell)
     and `source_file`.
6. CLI: `python src/convert_data_dictionary.py` converts everything found; print a summary
   (`tablea: 26 fields → src/dictionaries/tablea.json`). Re-runnable / idempotent.

### Design choices (defaults — easy to change)
- **JSON, one file per table + combined index.** JSON because it's stdlib and trivially loaded by
  the future loader. (YAML would need a new dep.)
- **Output under `src/dictionaries/`** so the schemas are version-controlled alongside the loader
  that consumes them (the `.docx` sources stay in `data/`).
- **Lossless first:** always keep `valid_values_raw`; the structured `valid_values` is a convenience.

## Critical files
- New: `src/convert_data_dictionary.py`
- New (generated): `src/dictionaries/tablea.json`, `.../_all.json` (+ one per future table)
- Input (read-only): `data/*datadictionary*.docx`
- Future consumer (not in this task): `src/load_apr_data.py`, `src/ca_apr_data_exploration.ipynb`

## Verification
1. Run `.venv/bin/python src/convert_data_dictionary.py`.
2. Confirm `src/dictionaries/tablea.json` exists with **26 field records**.
3. Spot-check structured parsing:
   - `UNIT_CAT.valid_values` is a 6-item list (`SFA…`, `SFD…`, `2 to 4…`, `5+…`, `ADU…`, `MH…`).
   - `APPLICATION_STATUS.valid_values` == `["Approved","Pending","Disapproved","Withdrawn"]`.
   - `DENSITY_BONUS_RECEIVED.valid_values` == `["Yes","No"]`.
   - `JURIS_NAME.valid_values` is `null`, `valid_values_raw` empty.
4. Validate JSON loads cleanly: `.venv/bin/python -c "import json; json.load(open('src/dictionaries/tablea.json'))"`.
5. When the user adds more `*datadictionary*.docx` files, re-run and confirm each produces a
   matching `<table>.json` with field counts that line up with the CSV headers.
