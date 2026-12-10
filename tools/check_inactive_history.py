"""Screen the remaining all-status legislative entries for contradictory evidence."""

import argparse
from collections import Counter
from datetime import date
import gzip
import json
from pathlib import Path
from urllib.request import Request

from import_register import Source, temporal_evidence
from link_versions import ROOT, DATA


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    day = date(2026, 12, 10)
    source = Source(args.fetch, day, 0.9)
    active = {r["id"] for r in json.loads((ROOT / "data/register/statutes.json").read_bytes())["records"]}
    result = []
    with gzip.open(DATA / "historical-catalogue.jsonl.gz", "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["id"] in active:
                continue
            doc = source.read(args.cache / (row["id"] + ".json"), Request(row["record_url"]),
                              lambda obj: obj.get("id") == row["id"])
            if doc.get("id") != row["id"]:
                raise ValueError(f'Unexpected record for {row["id"]}')
            fields = {m["label"]: m["data"] for m in doc["meta"]}
            notes = fields.get("Napomene", []) + fields.get("Napomena", [])
            dates = [n for n in temporal_evidence(notes) if n["role"] == "cessation"]
            status = [item["val"] for item in fields.get("Status propisa", [])]
            row_out = dict(id=row["id"], title=row["source_title"], url=row["record_url"], status=status,
                           cessation=dates, cessation_notes=[n["val"] for n in notes if "datum prestanka" in n["val"].casefold()])
            if any(n["single_unqualified_date"] and n["dates"][0] <= day.isoformat() for n in dates):
                row_out["finding"] = "catalogue_dated_cessation"
            else:
                row_out["finding"] = "review_qualified_or_missing_cessation"
            if status not in (["NE VAŽI!"], ["NEVAŽEĆI PROPIS"]):
                row_out["finding"] = "review_status"
            result.append(row_out)
    raw = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in result).encode()
    dest = DATA / "inactive-evidence.jsonl.gz"
    if args.check:
        if gzip.decompress(dest.read_bytes()) != raw:
            raise SystemExit("Stale inactive evidence")
    else:
        dest.write_bytes(gzip.compress(raw, mtime=0))
    print(Counter(r["finding"] for r in result))


if __name__ == "__main__":
    main()
