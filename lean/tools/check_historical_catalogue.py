"""Reconcile gazette candidates with the complete legislative-act type search."""

import argparse
from collections import defaultdict
from datetime import date
import gzip
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request

from import_register import BASE, FILTERS, Source, short_row


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/national"


def title_key(title):
    title = unicodedata.normalize("NFKC", title).replace("\u00ad", "").casefold().strip()
    title = re.sub(r"^(?:ukaz|odluka) o (?:proglašenju|donošenju) zakona? o ", "zakon o ", title)
    return " ".join(re.findall(r"\w+", title))


def publication_role(title):
    s = " ".join(title.casefold().split())
    if re.search(r"\b(ispravak|ispravka|ispravci|ispravku)\b", s[:55]):
        return "correction"
    if re.search(r"\bpr[oe]čišćeni (?:tekst|tekt)\b", s):
        return "consolidation"
    if re.match(r"(?:zakon\s+|.{0,55}\bo )(?:[oi] )?(izmjen(?:a|i|ama|e)|dopun(?:a|i|ama|e)|promjeni)\b", s):
        return "amendment_candidate"
    if re.match(r".{0,55}\bo (?:prestan(?:ku|u) važenja|ukidanju|stavljanju (?:izvan|van) snage)\b", s):
        return "repeal_instrument"
    return "possible_base"


def historical(cache, fetch):
    rows = []
    source = Source(fetch, date(2026, 12, 10), interval=1.2)
    total = None
    page = 1
    while total is None or len(rows) < total:
        params = dict(db="pprh", page=page, size=100, catalogFilter="",
                      checkboxFilter="searchonly[]=title", highlight=0, linksFilter="")
        params["search-results"] = 1
        req = Request(BASE + "?" + urlencode(params), data=json.dumps([FILTERS[0]]).encode(),
                      headers={"Content-Type": "application/json"})
        obj = source.read(cache / f"p{page}.json", req, lambda j: bool(j.get("meta")))
        if total is None:
            total = obj["meta"]["total"]
        rows.extend(short_row(r) for r in obj["data"])
        if total != obj["meta"]["total"] or obj["meta"]["to"] != len(rows) or not obj["data"]:
            raise ValueError(f"incomplete historical results at page {page}")
        page += 1
    if len({r["id"] for r in rows}) != total:
        raise ValueError("duplicate or missing historical records")
    return sorted(rows, key=lambda r: r["id"])


def build(history):
    by_issue_title = defaultdict(list)
    by_title = defaultdict(list)
    for r in history:
        key = title_key(r["title"])
        by_title[key].append(r["id"])
        by_issue_title[r["gazette"], r["year"], r["issue"], key].append(r["id"])
    active = {r["id"] for r in json.loads((ROOT / "data/register/statutes.json").read_bytes())["records"]}
    by_id = {r["id"]: r for r in history}
    by_file = defaultdict(set)
    for ident, detail in json.loads((DATA / "identity-evidence.json").read_bytes()).items():
        rec = by_id[ident]
        if rec["gazette"] != "NN":
            continue
        issue, year = rec["issue"], rec["year"]
        for link in detail["original_file_links"]:
            modern = re.search(r"/(\d{4})_\d{2}_(\d+)_([\w-]+)\.html?(?:$|[?#])", link, re.I)
            legacy = re.search(r"/www\.nn\.hr/clanci/sluzbeno/(\d{4})/(\d+)\.htm(?:$|[?#])", link, re.I)
            if modern and (int(modern[1]), int(modern[2])) == (year, issue):
                by_file[(year, issue, modern[3])].add(ident)
            elif legacy and int(legacy[1]) == year:
                by_file[(year, issue, str(int(legacy[2])))].add(ident)
    if not active <= {r["id"] for r in history}:
        raise ValueError("current statutory result missing from the all-status query")
    result = []
    with gzip.open(ROOT / "data/annual/publications.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["kind"] != "zakon":
                continue
            year, issue = map(int, row["eli"].split("/")[5:7])
            key = title_key(row["title"])
            title_ids = by_issue_title["NN", year, issue, key]
            file_ids = sorted(by_file.get((year, issue, row["eli"].rsplit("/", 1)[1]), ()))
            matches = sorted(set(title_ids + file_ids))
            result.append({"eli": row["eli"], "title": row["title"], "title_role": publication_role(row["title"]),
                           "same_publication_ids": matches, "title_match_ids": title_ids, "source_file_match_ids": file_ids,
                           "other_issue_same_title_ids": [v for v in by_title[key] if v not in matches],
                           "current_facet_ids": [v for v in matches if v in active]})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache-dir", type=Path, required=True)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    history = historical(args.cache_dir, args.fetch)
    rows = build(history)
    gaps = [r for r in rows if r["title_role"] == "possible_base" and not r["same_publication_ids"]]
    outputs = {"historical-catalogue.jsonl.gz": history, "gazette-crosswalk.jsonl.gz": rows}
    for name, items in outputs.items():
        payload = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in items).encode()
        path = DATA / name
        if args.check:
            if gzip.decompress(path.read_bytes()) != payload:
                raise ValueError(f"stale {name}")
        else:
            path.write_bytes(gzip.compress(payload, mtime=0))
    print(f"{len(history)} historical catalogue IDs; {len(rows)} gazette statute-type rows; "
          f"{len(gaps)} possible base publications without an exact same-issue title or filename match.")


if __name__ == "__main__":
    main()
