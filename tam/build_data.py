#!/usr/bin/env python3
"""Rebuild the static TAM-builder data from the SalesTOOL ACRA spine.

Example:
    python3 site/tam/build_data.py \
      --db "$HOME/Library/Application Support/SalesTool-spine/spine.db" \
      --out site/tam/data.json

The source database is opened read-only. Only the public ACRA fields needed by
the beta builder are exported; no proprietary enrichment is included.
"""
import argparse
import json
import os
import sqlite3
from datetime import datetime, timezone


# SSIC 620 (software/IT services), 631 (computing infrastructure/data services),
# and 582 (software publishing). Matches the filter shown on the beta page.
SECTOR_CODES = (
    "62010", "62011", "62012", "62019", "62020", "62021", "62090", "62099",
    "63111", "63112", "63119", "63120", "58200",
)
DEFAULT_DB = os.environ.get(
    "SALESTOOL_SPINE_DB",
    os.path.expanduser("~/Library/Application Support/SalesTool-spine/spine.db"),
)


def build(db_path):
    con = sqlite3.connect("file:" + os.path.abspath(db_path) + "?mode=ro", uri=True)
    placeholders = ",".join("?" for _ in SECTOR_CODES)
    where = (
        "status='Live Company' AND entity_type='Local Company' "
        f"AND ssic_code IN ({placeholders})"
    )
    rows = con.execute(
        "SELECT name, uen, ssic_code, incorporated, postal, street "
        f"FROM corporate WHERE {where} "
        "ORDER BY incorporated DESC, name",
        SECTOR_CODES,
    ).fetchall()
    observed = con.execute(
        f"SELECT DISTINCT substr(observed_at,1,10) FROM corporate WHERE {where} "
        "AND observed_at IS NOT NULL ORDER BY 1",
        SECTOR_CODES,
    ).fetchall()
    con.close()

    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "source": "ACRA via data.gov.sg (Singapore Open Data Licence)",
        "observed": ", ".join(r[0] for r in observed),
        "fields": ["name", "uen", "ssic", "incorporated", "postal", "street"],
        "rows": [list(row) for row in rows],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "data.json"))
    args = ap.parse_args()
    data = build(args.db)
    if not data["rows"]:
        raise SystemExit("Refusing to write an empty dataset")
    if any(len(r) != 6 or not all(isinstance(v, str) for v in r) for r in data["rows"]):
        raise SystemExit("Unexpected data shape")
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(
        f"wrote {args.out}: {len(data['rows']):,} rows; "
        f"observed {data['observed']}; generated {data['generated']}"
    )


if __name__ == "__main__":
    main()
