"""Screen statute-form and promulgation headings outside the gazette's statute type."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
import re

from check_historical_catalogue import publication_role, title_key, ROOT, DATA


START = re.compile(r"^(?:(?:\w+[ -]){0,3}(?:zakon|zakonik)\b|(?:ukaz|odluka)\s+o\s+"
                   r"(?:proglašenju|donošenju)\s+(?:(?:\w+)\s+){0,3}(?:zakona?|zakonika?)\b)", re.I)
REVIEWS = {
    "1990/31/611": ("constitutional_transition_requires_review", None,
                    "Articles 1–5 implement the 1990 amendments, with a September 1990 deadline and immediate institutional changes."),
    "1990/56/1093": ("catalogue_inactive", "2601133", "Promulgation of the same constitutional act in the cited issue."),
    "1991/13/365": ("catalogue_inactive", "2601252", "Promulgation of the same constitutional act in the cited issue."),
    "1991/65/1663": ("catalogue_inactive", "2601721", "Promulgation heading contains transcription errors."),
    "1992/22/499": ("amendment_candidate", None, "Amends the 1990 Krka National Park spatial plan decision."),
    "1992/39/994": ("amendment_candidate", None, "Adds a provision to the federal criminal statute adoption act."),
    "1992/91/2369": ("catalogue_inactive", "2602489", "Contribution legislation for 1993, with title spelling differences."),
    "1995/106/1748": ("catalogue_inactive", "2604421", "Promulgation and historical title spellings differ."),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    current = {r["eli"]: r["id"] for r in json.loads((ROOT / "data/statutes/manifest.json").read_bytes())["records"]
               if r.get("eli")}
    historic = defaultdict(list)
    history = list(map(json.loads, gzip.open(DATA / "historical-catalogue.jsonl.gz", "rt", encoding="utf-8")))
    by_id = {r["id"]: r for r in history}
    for r in history:
        if r["gazette"] == "NN":
            historic[r["year"], r["issue"], title_key(r["title"])].append(r["id"])
    out = []
    with gzip.open(ROOT / "data/annual/publications.jsonl.gz", "rt", encoding="utf-8") as stream:
        for r in map(json.loads, stream):
            title = r["title"].strip()
            if (r["kind"] in {"zakon", "ustav"} or not START.match(title)
                    or re.match(r"^(?:Ispravak|Tumačenje|Pravilnik|Uredba)\b", title, re.I)):
                continue
            key = r["eli"].split("/sluzbeni/")[1]
            year, issue = map(int, key.split("/")[:2])
            norm = title_key(title)
            ids = historic[year, issue, norm]
            role = publication_role(norm)
            note = None
            if r["kind"] == "pročišćeni tekst":
                role = "consolidation"
            if r["eli"] in current:
                ids = [current[r["eli"]]]
            if key in REVIEWS:
                role, identity, note = REVIEWS[key]
                if identity:
                    ids = [identity]
                    if not by_id[identity]["title_marks_inactive"]:
                        raise ValueError(f"{identity}: expected inactive historical record")
            out.append(dict(eli=r["eli"], title=r["title"], gazette_type=r["kind"], role=role,
                            catalogue_ids=ids, note=note))
    payload = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"))+"\n" for r in out).encode()
    path = DATA / "other-gazette-headings.jsonl.gz"
    if args.check:
        if gzip.decompress(path.read_bytes()) != payload:
            raise SystemExit("Stale other-type heading inventory")
    else:
        path.write_bytes(gzip.compress(payload, mtime=0))
    print(len(out), Counter(r["role"] for r in out), "base candidates lacking a match",
          [r["eli"] for r in out if r["role"] == "possible_base" and not r["catalogue_ids"]])


if __name__ == "__main__":
    main()
