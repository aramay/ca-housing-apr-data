"""Convert CA APR data-dictionary Word docs (.docx) into machine-readable JSON.

The California Housing Element APR publishes each table's field definitions as a
Word document containing a single table with the columns:
    Field Name | Field Label | Data Type | Field Definition | Valid Values

This script parses any number of those .docx files (stdlib only -- no python-docx)
and emits one JSON file per table plus a combined index, for a downstream loader to
consume for typing/validation.

Usage:
    python src/convert_data_dictionary.py                 # convert all dicts in data/
    python src/convert_data_dictionary.py path/to/dict.docx [...]
"""

import glob
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

# WordprocessingML namespace
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W_TBL = f"{{{W}}}tbl"
W_TR = f"{{{W}}}tr"
W_TC = f"{{{W}}}tc"
W_P = f"{{{W}}}p"
W_T = f"{{{W}}}t"

# Map a header label (lower-cased) to the canonical record key.
HEADER_MAP = {
    "field name": "field_name",
    "field label": "field_label",
    "data type": "data_type",
    "field definition": "definition",
    "valid values (if applicable)": "valid_values_raw",
    "valid values": "valid_values_raw",
}

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(REPO_ROOT, "data")
OUTPUT_DIR = os.path.join(REPO_ROOT, "src", "dictionaries")


def _cell_text(tc):
    """Return a cell's text, joining each <w:p> paragraph with a newline.

    Multi-paragraph cells (e.g. the UNIT_CAT code list, multi-year definitions)
    must keep their line breaks so valid-value lists stay separable.
    """
    paragraphs = []
    for p in tc.iter(W_P):
        runs = "".join(t.text or "" for t in p.iter(W_T))
        paragraphs.append(runs)
    text = "\n".join(paragraphs)
    # Collapse runs of spaces/tabs within a line but preserve newlines.
    text = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n"))
    return text.strip("\n").strip()


def _parse_valid_values(raw):
    """Best-effort parse of the Valid Values cell into a list.

    `raw` is always preserved separately; this is a convenience view. Returns
    None when the cell is empty or reads as prose rather than an enumeration.
    """
    if not raw:
        return None

    # Multi-line cells: one value per line (e.g. UNIT_CAT codes).
    lines = [ln.strip() for ln in raw.split("\n") if ln.strip()]
    if len(lines) > 1:
        # Strip trailing/leading connector words ("R (renter), or" -> "R (renter)").
        cleaned = [re.sub(r"(,\s*or|\bor)\s*$", "", ln).strip().rstrip(",").strip() for ln in lines]
        cleaned = [re.sub(r"^or\s+", "", ln).strip() for ln in cleaned]
        return [ln for ln in cleaned if ln]

    single = lines[0]
    # Prose / non-enumerations we deliberately leave unparsed.
    low = single.lower()
    if low.startswith("optional") or low.startswith("for aprs") or len(single) > 80:
        return None

    # Simple comma- (or "or"-) separated enumerations: "Yes, No" / "R (renter), or O (owner)".
    if "," in single:
        parts = [p.strip().lstrip("or ").strip() for p in single.split(",")]
        parts = [p for p in parts if p]
        if parts:
            return parts

    return [single]


def parse_docx_dictionary(path):
    """Parse one data-dictionary .docx into a list of field records.

    Returns (dataset_name, fields). Raises ValueError if no table is found.
    """
    with zipfile.ZipFile(path) as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)

    table = root.find(f".//{W_TBL}")
    if table is None:
        raise ValueError(f"No Word table found in {path}")

    rows = []
    for tr in table.findall(W_TR):
        cells = [_cell_text(tc) for tc in tr.findall(W_TC)]
        rows.append(cells)

    if not rows:
        raise ValueError(f"Empty table in {path}")

    # Header row -> column index -> canonical key (matched by text, not position).
    header = rows[0]
    col_keys = {}
    for idx, label in enumerate(header):
        key = HEADER_MAP.get(label.strip().lower())
        if key:
            col_keys[idx] = key

    fields = []
    for cells in rows[1:]:
        # Skip blank/separator rows.
        if not any(c.strip() for c in cells):
            continue
        record: dict[str, object] = {
            "field_name": "",
            "field_label": "",
            "data_type": "",
            "definition": "",
            "valid_values_raw": "",
        }
        for idx, value in enumerate(cells):
            key = col_keys.get(idx)
            if key:
                record[key] = value
        if not record["field_name"]:
            continue
        record["valid_values"] = _parse_valid_values(record["valid_values_raw"])
        fields.append(record)

    dataset_name = _dataset_name(root)
    return dataset_name, fields


def _dataset_name(root):
    """Extract the 'Dataset Name: ...' line that precedes the table, if present."""
    for p in root.iter(W_P):
        text = "".join(t.text or "" for t in p.iter(W_T)).strip()
        if text.lower().startswith("dataset name:"):
            return text.split(":", 1)[1].strip()
    return None


def table_key_from_filename(path):
    """Derive a table key like 'tablea' from the docx filename."""
    name = os.path.basename(path).lower()
    m = re.search(r"table([a-z0-9]+)", name)
    if m:
        return f"table{m.group(1)}"
    # Fallback: filename without extension.
    return os.path.splitext(os.path.basename(path))[0]


def convert(paths, output_dir=OUTPUT_DIR):
    os.makedirs(output_dir, exist_ok=True)
    combined = {}

    for path in sorted(paths):
        key = table_key_from_filename(path)
        try:
            dataset_name, fields = parse_docx_dictionary(path)
        except (ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as e:
            print(f"  SKIP {os.path.basename(path)}: {e}")
            continue

        payload = {
            "table": key,
            "dataset_name": dataset_name,
            "source_file": os.path.relpath(path, REPO_ROOT),
            "fields": fields,
        }
        out_path = os.path.join(output_dir, f"{key}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        combined[key] = {"dataset_name": dataset_name, "fields": fields}
        print(f"  {key}: {len(fields)} fields -> {os.path.relpath(out_path, REPO_ROOT)}")

    if combined:
        index_path = os.path.join(output_dir, "_all.json")
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(combined, f, indent=2, ensure_ascii=False)
        print(f"  index: {len(combined)} tables -> {os.path.relpath(index_path, REPO_ROOT)}")

    return combined


def main(argv):
    if argv:
        paths = argv
    else:
        paths = glob.glob(os.path.join(DATA_DIR, "*datadictionary*.docx"))

    if not paths:
        print("No data-dictionary .docx files found.")
        return 1

    print(f"Converting {len(paths)} data dictionary file(s):")
    convert(paths)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
