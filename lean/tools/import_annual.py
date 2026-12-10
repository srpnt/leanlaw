"""Index NN's official-part annual exports through the December 2026 cutoff."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import time
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/annual"
TEMPLATE = "https://narodne-novine.nn.hr/get_index_file.aspx?year={}&type=csv"
# On 10 December the latest published issue was NN 142, dated 9 December.
LAST_YEAR, LAST_ISSUE = 2026, 142
FIELDS = ["Izdanje", "Broj dokumenta", "Naziv dokumenta", "Vrsta dokumenta",
          "Podvrsta dokumenta (ako je dokument razvrstan u vrstu ostalo)",
          "Cjeloviti dokument/izmjene/dopune/ukinut", "Donositelj dokumenta", "Poveznica"]


def build(cache, fetch):
    rows_out = []
    sources = []
    seen = set()
    for year in range(1990, LAST_YEAR + 1):
        path = cache / f"{year}.csv"
        url = TEMPLATE.format(year)
        if fetch and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            time.sleep(1.1)
            with urlopen(url, timeout=60) as response:
                body = response.read()
            if not body.decode("utf-8-sig").startswith("Izdanje\t"):
                raise ValueError(f"{year}: expected official annual export")
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(body)
            tmp.replace(path)
        raw = path.read_bytes()
        reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(reader) != FIELDS:
            raise ValueError(f"{year}: unexpected columns")
        n = selected = 0
        filtered_digest = hashlib.sha256()
        max_issue = 0
        for values in reader:
            issue_label, item, title, kind, subtype, role, issuer, eli = values
            match = re.fullmatch(r"https://narodne-novine\.nn\.hr/eli/sluzbeni/(\d{4})/(\d+)/[\da-zA-Z]+(?:/\d+)?", eli)
            if not match or int(match[1]) != year or eli in seen:
                raise ValueError(f"{year}: inconsistent or duplicate identifier {eli}")
            issue = int(match[2])
            if year == LAST_YEAR and issue > LAST_ISSUE:
                continue
            seen.add(eli)
            n += 1
            max_issue = max(issue, max_issue)
            filtered_digest.update(("\t".join(values) + "\n").encode())
            statutory_title = re.search(r"\b(zakon\w*|ustav\w*)\b", title, re.I)
            if kind not in {"zakon", "ustav"} and not statutory_title:
                continue
            selected += 1
            rows_out.append({"eli": eli, "title": title, "kind": kind, "gazette_role": role,
                             "issuer": issuer, "selection": "gazette_type" if kind in {"zakon", "ustav"} else "title_mention"})
        sources.append({"year": year, "url": url, "last_issue": max_issue, "total_rows": n,
                        "selected_rows": selected, "normalized_cutoff_rows_sha256": filtered_digest.hexdigest()})
    if sources[-1]["last_issue"] != LAST_ISSUE:
        raise ValueError("the 2026 export does not reach the required cutoff issue")
    content = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows_out).encode()
    return content, (json.dumps(sources, indent=2) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache-dir", type=Path, required=True)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    content, manifest = build(args.cache_dir, args.fetch)
    archive = DATA / "publications.jsonl.gz"
    sources = DATA / "sources.json"
    if args.check:
        if gzip.decompress(archive.read_bytes()) != content or sources.read_bytes() != manifest:
            raise SystemExit("Annual metadata changed. Review the differences.")
    else:
        DATA.mkdir(exist_ok=True, parents=True)
        archive.write_bytes(gzip.compress(content, mtime=0))
        sources.write_bytes(manifest)
    print(f"{content.count(bytes([10]))} statute-related publication records, 37 annual exports.")


if __name__ == "__main__":
    main()
