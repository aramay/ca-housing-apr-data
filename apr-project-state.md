# APR Project State

Project goal: clean/enrich CA Housing Element APR data into a searchable `vstore_payload`
for a frontend product. Full session-by-session handoff lives in **`SESSION_HISTORY.md`**
(read it first).

## Non-obvious facts
- The 12 `data/table*.csv` files are **different APR report sections with different schemas —
  do NOT merge them.** Keep separate; key-column names are inconsistent across tables
  (`JURIS_NAME`/`JURISDICTION`/`JURISDICITON`, `CNTY_NAME`/`COUNTY`).
- `tablea.csv` is **pre-enriched beyond the official data dictionary** (adds geocode columns
  `LATITUDE`/`LONGITUDE`/`STD_ADDRESS`/`SCORE`, extra income tiers `ACUTELY_LOW_*`/`EXTREMELY_LOW_*`,
  `HISTORIC_SITES`, `PROJECT_TYPE`; `TENURE` already `Owner`/`Renter`). A dictionary-driven loader
  must pass through undocumented columns.
- Income tiers are mutually-exclusive AMI buckets: `affordable + above_mod == proposed` for 99.7%
  of rows.
- `data/fhsz_sra.zip` is a **broken download** (195-byte HTML 301 page, not a zip). Wildfire
  enrichment is deferred — bulk FHSZ polygon download is "not available" per user.
- Data dictionaries (`.docx`) → JSON via `src/convert_data_dictionary.py` (stdlib only; re-run
  to pick up newly-added dicts).

## Open decision (2026-06-12)
Affordability headline — `TOTAL_AFFORDABLE_UNITS` now includes non-deed-restricted (NDR) +
moderate units (221k→422k). User must confirm whether the headline should include NDR or lead
with `TOTAL_DEED_RESTRICTED_UNITS`.
