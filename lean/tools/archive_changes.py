"""Archive official amendment and correction publications linked by the Central Catalogue."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

from import_gazette import write_atomic
from import_statute_texts import GazetteClient
from link_versions import ROOT


def target_groups():
    with gzip.open(ROOT / "data/national/version-links.jsonl.gz", "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    result = {}
    for r in rows:
        if r["relation"] == "Izmjene/dopune" and r["eli"]:
            result.setdefault(r["eli"], set()).add("catalogue_change")
    for file, field in [("gazette-crosswalk.jsonl.gz", "title_role"), ("other-gazette-headings.jsonl.gz", "role")]:
        with gzip.open(ROOT / "data/national" / file, "rt", encoding="utf-8") as stream:
            for r in map(json.loads, stream):
                if r[field] == "repeal_instrument":
                    result.setdefault(r["eli"], set()).add("gazette_repeal_heading")
                if "/2026/" in r["eli"] and r[field] in {"amendment_candidate", "correction"}:
                    result.setdefault(r["eli"], set()).add("cutoff_year_change")
    known = set()
    for file in ("version-links.jsonl.gz", "historical-version-links.jsonl.gz"):
        with gzip.open(ROOT / "data/national" / file, "rt", encoding="utf-8") as stream:
            known.update(r["eli"] for r in map(json.loads, stream) if r["eli"])
    earlier = json.loads((ROOT / "data/national/historical-version-evidence.json").read_bytes())
    known.update(v.get("eli") or v.get("filename_eli") for v in earlier.values())
    with gzip.open(ROOT / "data/national/gazette-crosswalk.jsonl.gz", "rt", encoding="utf-8") as stream:
        for r in map(json.loads, stream):
            if not r["same_publication_ids"] and r["eli"] not in known and r["title_role"] != "possible_base":
                result.setdefault(r["eli"], set()).add("unmatched_change_or_edition")
    return result


def predecessor_sources(cache, fetch):
    with gzip.open(ROOT / "data/national/version-links.jsonl.gz", "rt", encoding="utf-8") as stream:
        rows = [r for r in map(json.loads, stream) if r["relation"] == "Izmjene/dopune" and not r["eli"]]
    distinct = {r["target_id"]: r for r in rows}
    for ident, rec in sorted(distinct.items()):
        url = rec["archive_source"]
        row = dict(target_id=ident, eli=None, url=url)
        path = cache / f"historical-{ident}.pdf"
        try:
            if not url or urlsplit(url).hostname != "sredisnjikatalogrh.gov.hr":
                raise ValueError("unresolved_government_source")
            if not path.exists():
                if not fetch:
                    raise ValueError("unavailable_in_cache")
                time.sleep(2.0)
                with urlopen(url, timeout=40) as response:
                    raw = response.read()
                if not raw.startswith(b"%PDF-"):
                    raise ValueError("expected_archival_pdf")
                write_atomic(path, raw)
            raw = path.read_bytes()
            if not raw.startswith(b"%PDF-"):
                raise ValueError("unexpected_source_file")
            row.update(status="archived", filename=path.name, sha256=hashlib.sha256(raw).hexdigest())
            yield row, path
        except (ValueError, OSError) as exc:
            row.update(status="unavailable", reason=str(exc))
            yield row, None


class Client(GazetteClient):
    def __init__(self, interval):
        super().__init__()
        self.interval = interval
        self.previous = 0

    def get(self, url):
        time.sleep(max(0, self.previous + self.interval - time.monotonic()))
        self.previous = time.monotonic()
        return super().get(url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--base-cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--interval", type=float, default=1.6)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--historical-only", action="store_true", help="cache pre-1990 PDFs and exit")
    parser.add_argument("--supplement-only", action="store_true",
                        help="cache reviewed identity matches and gazette repeal headings, then exit")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache-from-year", type=int,
                        help="retrieve a selected range in reverse date order and leave the manifest untouched")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    if args.historical_only:
        print(Counter(r["status"] for r, _ in predecessor_sources(args.cache, args.fetch)))
        return
    client = Client(args.interval)
    for folder in filter(None, [args.base_cache, args.cache]):
        for file in folder.glob("*.url"):
            client.learn(file.read_text("utf-8"))
    rows = []
    files = []
    groups = target_groups()
    selected = sorted(groups)
    if args.supplement_only:
        identities = json.loads((ROOT / "data/national/version-identity.json").read_bytes())
        extra = {v["eli"] for v in identities.values() if v.get("eli")}
        selected = [e for e in selected if "gazette_repeal_heading" in groups[e] or e in extra]
    if args.cache_from_year:
        selected = sorted((e for e in selected if int(e.split("/")[5]) >= args.cache_from_year), reverse=True)
    for eli in selected:
        name = eli.split("/sluzbeni/")[1].replace("/", "-")
        path = args.cache / (name + ".html")
        receipt = path.with_suffix(".url")
        if args.base_cache and (args.base_cache / path.name).exists() and (args.base_cache / receipt.name).exists():
            path, receipt = args.base_cache / path.name, args.base_cache / receipt.name
        row = {"eli": eli, "selection": sorted(groups[eli])}
        try:
            if not (path.exists() and receipt.exists()):
                if not args.fetch:
                    raise ValueError("unavailable_in_cache")
                actual, raw = client.get(client.url(eli))
                if eli.encode() not in raw or len(raw) < 400:
                    raise ValueError("publication_identifier_missing")
                write_atomic(path, raw)
                write_atomic(receipt, actual.encode("utf-8"))
                client.learn(actual)
            raw = path.read_bytes()
            if eli.encode() not in raw:
                raise ValueError("unexpected_publication")
            row.update(status="archived", url=receipt.read_text("utf-8"), filename=path.name,
                       sha256=hashlib.sha256(raw).hexdigest())
            files.append(path)
        except (ValueError, OSError) as exc:
            row.update(status="unavailable", reason=str(exc))
        rows.append(row)
        if len(rows) % 150 == 0:
            print(len(rows), "publications examined", flush=True)
    if args.cache_from_year or args.supplement_only:
        print(Counter(r["status"] for r in rows))
        return
    for r, path in predecessor_sources(args.cache, args.fetch):
        rows.append(r)
        if path:
            files.append(path)
    data = json.dumps(rows, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"
    manifest = ROOT / "data/national/amendment-sources.json"
    if args.check:
        if json.loads(manifest.read_bytes()) != rows:
            raise SystemExit("amendment source inventory differs")
    else:
        write_atomic(manifest, data)
    if args.archive:
        staging = args.archive.with_suffix(".tmp")
        with ZipFile(staging, "w", ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", data)
            for path in files:
                archive.write(path, "publications/" + path.name)
        staging.replace(args.archive)
    print(Counter(r["status"] for r in rows))


if __name__ == "__main__":
    main()
