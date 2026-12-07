"""Rebuild the guide's JSON dataset from the included CSV catalogue."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE = ROOT / "data" / "library_catalogue.csv"
DEST = ROOT / "data" / "dataset.json"
FIELDS = ["book_id", "title", "author", "subject", "level", "copies_available", "shelf"]

with SOURCE.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
    if missing:
        raise ValueError("Missing CSV columns: " + ", ".join(missing))
    rows = []
    for row in reader:
        item = {field: row[field].strip() for field in FIELDS}
        item["copies_available"] = int(item["copies_available"])
        rows.append(item)

if len(rows) != 100:
    raise ValueError(f"Expected 100 records, found {len(rows)}.")
if len({row["book_id"] for row in rows}) != 100:
    raise ValueError("Book IDs must be unique.")
DEST.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Wrote 100 records to {DEST}")
