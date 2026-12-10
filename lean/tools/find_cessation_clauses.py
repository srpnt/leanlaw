"""Find sourced leads for partial or full cessation involving a listed statutory edition."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

from import_statute_texts import BodyLines, HEADING, ROOT
from check_historical_catalogue import title_key


CESSATION = re.compile(r"prest(?:aje|aju|ao|ala|alo)\s+(?:da\s+)?(?:važ|se\s+primjenj)|"
                       r"(?:stavlj\w+|stavit\w+)\s+(?:se\s+)?(?:izvan|van)\s+snage|ukida(?:ju)?\s+se", re.I)
ISSUE = re.compile(r"(?<![\d/])(\d{1,3})\s*/\s*(\d{4}|\d{2})(?!\d)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", required=True, type=Path)
    p.add_argument("--changes", type=Path)
    p.add_argument("--ordinary-supplement", type=Path, help="include statutory publications outside the first two archives")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    data = ROOT / "data"
    records = json.loads((data / "statutes/manifest.json").read_bytes())["records"]
    by_issue = defaultdict(list)
    for r in records:
        if r["gazette"] == "NN" and r["year"]:
            key = re.sub(r"^.*?\bzakon\w*\s+", "", title_key(r["title"])).strip()
            if len(key) >= 5:
                by_issue[r["year"], r["issue"]].append((r, key))
    candidates = []
    documents = {}
    with ZipFile(args.archive) as z:
        for r in records:
            if r.get("eli") and r.get("html_sha256"):
                name = "documents/" + r["html_sha256"] + ".html"
                documents[r["eli"]] = z.read(name)
    if args.changes:
        with ZipFile(args.changes) as z:
            for entry in json.loads(z.read("manifest.json")):
                if entry.get("eli") and entry["status"] == "archived":
                    documents[entry["eli"]] = z.read("publications/" + entry["filename"])
    if args.ordinary_supplement:
        with ZipFile(args.ordinary_supplement) as z:
            manifest = gzip.decompress(z.read("ordinary-source-manifest.jsonl.gz"))
            for entry in map(json.loads,manifest.splitlines()):
                if entry["collection"] == "ordinary_supplement":
                    raw = z.read(entry["member"])
                    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
                        raise ValueError(f"{entry['eli']} hash mismatch")
                    documents[entry["eli"]] = raw
    coverage = Counter()
    for eli, raw in sorted(documents.items()):
        page = BodyLines()
        page.feed(raw.decode("utf-8-sig"))
        page.close()
        if not page.lines:
            coverage["empty_body"] += 1
            continue
        coverage["examined"] += 1
        article = None
        blocks = defaultdict(list)
        for line in page.lines:
            if article and re.match(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])", line, re.I):
                break
            head = HEADING.fullmatch(line)
            if head:
                article = head[1] + (head[2] or "")
            elif article:
                blocks[article].append(line)
        for num, lines in blocks.items():
            body = " ".join(lines)
            if not CESSATION.search(body):
                continue
            normalized = title_key(body)
            matched = {}
            for issue, year in ISSUE.findall(body):
                year = int(year)
                if year < 100:
                    year += 2000 if year <= 26 else 1900
                for r, key in by_issue[year, int(issue)]:
                    if r.get("eli") != eli and (" " + key + " ") in (" " + normalized + " "):
                        matched[r["id"]] = r["title"]
            if matched:
                candidates.append(dict(source=eli, article=num, sha256=hashlib.sha256(body.encode()).hexdigest(),
                                       target_candidates=matched, text=body))
    raw = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"))+"\n" for r in candidates).encode()
    path = data / "national" / ("ordinary-cessation-clauses.jsonl.gz" if args.ordinary_supplement else
                                "cessation-clause-leads.jsonl.gz")
    if args.check:
        if gzip.decompress(path.read_bytes()) != raw:
            raise SystemExit("Cessation clause leads differ")
    else:
        path.write_bytes(gzip.compress(raw, mtime=0))
    print(coverage, len(candidates), "matched clauses")


if __name__ == "__main__":
    main()
