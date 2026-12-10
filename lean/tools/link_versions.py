"""Reconcile each Central Catalogue relation with the gazette publication in the cited issue."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from check_historical_catalogue import title_key
from import_register import LOCATOR, BASE


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/national"


def build():
    by_issue = defaultdict(set)
    with gzip.open(ROOT / "data/annual/publications.jsonl.gz", "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            year, issue = row["eli"].split("/")[5:7]
            by_issue[int(year), int(issue), title_key(row["title"])].add(row["eli"])
    details = json.loads((ROOT / "data/register/details.json").read_bytes())
    overrides = DATA / "version-identity.json"
    evidence = json.loads(overrides.read_bytes()) if overrides.exists() else {}
    rows = []
    for parent, detail in sorted(details.items()):
        for relation, links in sorted(detail["relations"].items()):
            for link in links:
                loc = LOCATOR.search(link["title"])
                titles = set()
                if loc and loc[1] == "NN":
                    titles = by_issue[int(loc[3]), int(loc[2]), title_key(link["title"][:loc.start()])]
                documented = evidence.get(link["id"], {})
                matched = sorted(titles)
                method = "exact_issue_title" if len(matched) == 1 else "unresolved"
                if documented.get("eli"):
                    if matched and documented["eli"] not in matched:
                        raise ValueError(f'Conflicting title and source matches for {link["id"]}')
                    matched = [documented["eli"]]
                    method = documented.get("method", "original_filename")
                rows.append(dict(parent_id=parent, relation=relation, target_id=link["id"],
                                 title=link["title"], record_url=BASE + "/" + link["id"],
                                 eli=matched[0] if len(matched) == 1 else None,
                                 archive_source=documented.get("source") if not matched else None, method=method))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = build()
    encoded = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows).encode()
    dest = DATA / "version-links.jsonl.gz"
    if args.check:
        if gzip.decompress(dest.read_bytes()) != encoded:
            raise SystemExit("Stale version links")
    else:
        dest.write_bytes(gzip.compress(encoded, mtime=0))
    print(len(rows), "relationships", Counter((r["relation"], bool(r["eli"])) for r in rows))


if __name__ == "__main__":
    main()
