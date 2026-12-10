"""Seek primary source pointers for unlinked change records of historical parent acts."""

import argparse
from collections import Counter
from datetime import date
import gzip
import json
from pathlib import Path

from link_versions import DATA
from verify_version_records import acquire, index_annual, publication_link


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--annual-dir", type=Path, required=True)
    parser.add_argument("--reuse-dir", action="append", type=Path, default=[])
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.snapshot_date = date(2026, 12, 10)
    with gzip.open(DATA / "historical-version-links.jsonl.gz", "rt", encoding="utf-8") as f:
        missing = [dict(r, method="unresolved") for r in map(json.loads,f) if r["target_id"] and not r["eli"]]
    acquire(args, missing)
    annual = index_annual(args.annual_dir)
    evidence = {}
    for r in missing:
        ident = r["target_id"]
        record = json.loads((args.cache_dir / "details" / (ident+".json")).read_bytes())
        evidence[ident] = publication_link(record, r, annual, {})
    payload = (json.dumps(evidence, ensure_ascii=False, indent=1) + "\n").encode()
    path = DATA / "historical-version-evidence.json"
    if args.check:
        if path.read_bytes() != payload:
            raise SystemExit("Stale historical change identities")
    else:
        path.write_bytes(payload)
    print(Counter(r["method"] for r in evidence.values()))


if __name__ == "__main__":
    main()
