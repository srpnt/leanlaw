"""Reconcile the change and related-document links of historical catalogue roots."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from check_historical_catalogue import title_key
from import_register import LOCATOR, BASE
from link_versions import ROOT, DATA


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    annual = defaultdict(set)
    with gzip.open(ROOT / "data/annual/publications.jsonl.gz", "rt", encoding="utf-8") as f:
        for r in map(json.loads, f):
            y, i = r["eli"].split("/")[5:7]
            annual[int(y), int(i), title_key(r["title"])].add(r["eli"])
    with gzip.open(DATA / "version-links.jsonl.gz", "rt", encoding="utf-8") as f:
        known = {r["target_id"]:r["eli"] for r in map(json.loads, f) if r["eli"]}
    current = {r["id"] for r in json.loads((ROOT / "data/register/statutes.json").read_bytes())["records"]}
    result = []
    with gzip.open(DATA / "historical-catalogue.jsonl.gz", "rt", encoding="utf-8") as stream:
        for row in map(json.loads, stream):
            if row["id"] in current:
                continue
            doc = json.loads((args.cache / (row["id"] + ".json")).read_bytes())
            if doc["id"] != row["id"]:
                raise ValueError(f'wrong historical root {row["id"]}')
            for m in doc["meta"]:
                if m["label"] not in {"Izmjene/dopune","Vidi i","Osnovni dokument","Temeljni propis"}:
                    continue
                for child in m["data"]:
                    ident = child.get("ri")
                    title = child["val"]
                    loc = LOCATOR.search(title)
                    editions = set()
                    if loc and loc[1] == "NN":
                        editions = annual[int(loc[3]), int(loc[2]), title_key(title[:loc.start()])]
                    if ident in known and (not editions or known[ident] in editions):
                        editions = {known[ident]}
                    result.append(dict(parent_id=row["id"], target_id=ident, title=title, relation=m["label"],
                                       record_url=BASE+"/"+ident if ident else None,
                                       eli=next(iter(editions)) if len(editions)==1 else None))
    payload = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"))+"\n" for r in result).encode()
    path = DATA / "historical-version-links.jsonl.gz"
    if args.check:
        if gzip.decompress(path.read_bytes()) != payload:
            raise SystemExit("Stale historical change links")
    else:
        path.write_bytes(gzip.compress(payload, mtime=0))
    print(Counter((r["relation"], bool(r["eli"])) for r in result))


if __name__ == "__main__":
    main()
