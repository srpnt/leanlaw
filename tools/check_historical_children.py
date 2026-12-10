"""Verify the catalogue statuses of statute-form children of historical parent records."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from email.utils import parsedate_to_datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from check_historical_catalogue import DATA, publication_role
from check_other_headings import START
from import_register import BASE, Source, atomic_write, temporal_evidence

DAY = date(2026, 12, 10)
OUTPUT = DATA / "historical-child-status.jsonl.gz"
CATALOGUE_HOST = "sredisnjikatalogrh.gov.hr"


class ArchiveRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, url):
        if urlsplit(url).hostname != CATALOGUE_HOST:
            raise ValueError("outside_government_archive")
        return super().redirect_request(req, fp, code, msg, headers, url)


def available_texts(cache, groups, local_dirs, fetch):
    """Fetch only documents that their own catalogue detail marks active."""
    identities = json.loads((DATA / "historical-version-evidence.json").read_bytes())
    opener = build_opener(ArchiveRedirect())
    out = cache / "texts"
    out.mkdir(parents=True, exist_ok=True)
    items = {}
    for path in sorted((cache / "details").glob("*.json")):
        ident = path.stem
        record = json.loads(path.read_bytes())
        statuses = [v["val"] for m in record.get("meta",[]) if m["label"] == "Status propisa" for v in m["data"]]
        if statuses != ["VAŽEĆI PROPIS"] or ident not in groups:
            continue
        receipt = out / (ident+".json")
        if receipt.exists():
            saved = json.loads(receipt.read_bytes())
            if saved.get("path"):
                actual = hashlib.sha256((out / saved["path"]).read_bytes()).hexdigest()
                if actual != saved["sha256"]:
                    raise ValueError(f"{ident}: damaged cached original")
            items[ident] = saved
            continue
        if not fetch:
            raise ValueError("Missing current-flag source receipt: "+ident)
        url = record.get("public-file")
        saved = {"catalogue_source":url}
        elis = {r["eli"] for r in groups[ident] if r.get("eli")}
        evidence = identities.get(ident,{})
        if evidence.get("eli"):
            elis.add(evidence["eli"])
        # A reviewed minor title variant independently matches the State archive's original filename.
        if ident == "2601076":
            elis.add("https://narodne-novine.nn.hr/eli/sluzbeni/1990/47/868")
        local = None
        raw = None
        for eli in sorted(elis):
            stem = "-".join(eli.rsplit("/",3)[1:])
            candidates = (directory / (stem + ext) for directory in local_dirs for ext in (".html", ".pdf"))
            local = next((path for path in candidates if path.exists()), None)
            if local:
                raw=local.read_bytes()
                sidecar=local.with_suffix(".url")
                saved.update(method="existing_gazette_copy",eli=eli,
                             url=sidecar.read_text("utf-8").strip() if sidecar.exists() else eli)
                break
        try:
            if not local:
                if urlsplit(url or "").hostname != CATALOGUE_HOST:
                    raise ValueError("no_government_hosted_original")
                time.sleep(2.5)
                with opener.open(url,timeout=30) as response:
                    raw = response.read()
                    saved.update(method="government_archive",url=response.geturl())
            if raw.startswith(b"%PDF-"):
                ext=".pdf"
            elif re.search(br"<(?:!doctype\s+html|html\b|body\b|head\b)",raw[:12000],re.I):
                ext=".html"
            else:
                raise ValueError("unrecognized_document_format")
            source_path = out/(ident+ext)
            atomic_write(source_path,raw)
            saved.update(path=source_path.name,sha256=hashlib.sha256(raw).hexdigest())
        except HTTPError as exc:
            if exc.code not in {403,404,410}:
                raise
            saved.update(http_status=exc.code,status="unavailable")
        except ValueError as exc:
            saved.update(status="unavailable",reason=str(exc))
        atomic_write(receipt,(json.dumps(saved,ensure_ascii=False)+"\n").encode())
        items[ident]=saved
    return items


def load_rows(name):
    with gzip.open(DATA / (name + ".jsonl.gz"), "rt", encoding="utf-8") as f:
        return list(map(json.loads, f))


def scope():
    root_ids = {row["id"] for table in ("historical-catalogue", "cutoff-ledger") for row in load_rows(table)}
    covered = root_ids | {row["target_id"] for row in load_rows("version-links")}
    groups = defaultdict(list)
    historical_links = load_rows("historical-version-links")
    wanted = {r["target_id"] for r in historical_links if r["target_id"] and r["target_id"] not in covered
              and START.match(r["title"].strip())}
    for r in historical_links:
        if r["target_id"] in wanted:
            groups[r["target_id"]].append(r)
    return groups


def capture(cache, reuse, groups, fetch):
    source = Source(fetch, DAY, 0.9)
    receipt = cache / "capture-date.txt"
    if receipt.exists() and receipt.read_text("utf-8").strip() != DAY.isoformat():
        raise ValueError("Cache snapshot date mismatch")
    if fetch and not receipt.exists():
        atomic_write(receipt, (DAY.isoformat()+"\n").encode())
    counts = Counter()
    for n, ident in enumerate(sorted(groups), 1):
        path = cache / "details" / (ident + ".json")
        if path.exists():
            counts["cached"] += 1
            continue
        copied = False
        for directory in reuse:
            old = directory / path.name
            if old.exists():
                raw = old.read_bytes()
                record = json.loads(raw)
                if record.get("id") == ident and isinstance(record.get("meta"), list) and not record.get("cache_entry_kind"):
                    atomic_write(path, raw)
                    copied = True
                    break
        if copied:
            counts["reused"] += 1
        else:
            try:
                source.read(path, Request(f"{BASE}/{ident}"),
                            lambda r: r["id"] == ident and isinstance(r["meta"], list))
                counts["downloaded"] += 1
            except HTTPError as exc:
                if exc.code != 404 or parsedate_to_datetime(exc.headers["Date"]).date() != DAY:
                    raise
                atomic_write(path, json.dumps({"id":ident, "http_status":404, "response_date":DAY.isoformat(),
                                               "cache_entry_kind":"http_error"}).encode())
                counts["http_404"] += 1
        if n % 50 == 0:
            print(f"{n}/{len(groups)} IDs processed, {dict(counts)}",flush=True)
    print(dict(counts),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--reuse-dir", type=Path, action="append", default=[])
    parser.add_argument("--local-texts", type=Path, action="append", default=[])
    parser.add_argument("--collect-texts-only", action="store_true",
                        help="collect active-flag texts for the detail records available so far")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fetch", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    groups = scope()
    print(f"{len(groups)} distinct catalogue IDs",flush=True)
    if args.collect_texts_only:
        sources = available_texts(args.cache_dir,groups,args.local_texts,args.fetch)
        print(f"{len(sources)} current-flag source receipts")
        return
    capture(args.cache_dir, args.reuse_dir, groups, args.fetch)
    sources = available_texts(args.cache_dir, groups, args.local_texts, args.fetch)
    rows = build(groups, args.cache_dir, sources)
    payload = "".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows).encode()
    if args.check:
        if gzip.decompress(OUTPUT.read_bytes()) != payload:
            raise SystemExit("Stale historical child status evidence")
    else:
        atomic_write(OUTPUT,gzip.compress(payload, mtime=0))
    print(Counter(tuple(r["status"]) for r in rows))


def build(groups, cache, sources):
    with (DATA / "historical-child-effects.json").open(encoding="utf-8") as inp:
        report = json.load(inp)
        reviews = report["reviews"]
    if reviews.keys() != sources.keys():
        raise ValueError(f"{len(reviews)} effect reviews for {len(sources)} current-flag children")
    counts = Counter(review["finding"] for review in reviews.values())
    if report["as_of"] != DAY.isoformat() or counts != report["status_counts"]:
        raise ValueError("Inconsistent effect-review summary")
    parent_data = {row["id"]: row for row in load_rows("inactive-evidence")}
    source_identities = json.loads((DATA / "historical-version-evidence.json").read_bytes())
    rows = []
    for ident, links in sorted(groups.items()):
        record = json.loads((cache / "details" / (ident + ".json")).read_bytes())
        if record.get("id") != ident:
            raise ValueError("Unexpected catalogue ID: " + ident)
        fields = {m["label"]: m["data"] for m in record.get("meta", [])}
        notes = fields.get("Napomene", []) + fields.get("Napomena", [])
        title = record.get("title") or links[0]["title"]
        elis = {link["eli"] for link in links if link.get("eli")}
        verified_eli = source_identities.get(ident, {}).get("eli")
        if verified_eli:
            elis.add(verified_eli)
        if ident in reviews and "reviewed_publication" in reviews[ident]:
            elis.add(reviews[ident]["reviewed_publication"]["eli"])
        parent_ids = sorted({link["parent_id"] for link in links})
        parents = {i: {"status": parent_data[i]["status"], "cessation": parent_data[i]["cessation"]} for i in parent_ids}
        raw_fields = {key: record.get(key) for key in ("id", "title", "meta", "public-file")}
        serialized = json.dumps(raw_fields, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        row = {
            "id": ident, "record_url": f"{BASE}/{ident}", "snapshot_date": DAY.isoformat(),
            "title": title, "heading_role": publication_role(title),
            "promulgation_heading": bool(re.match(r"^(?:Odluka|Ukaz) o proglašenju\b", title, re.I)),
            "status": [x["val"] for x in fields.get("Status propisa", [])],
            "record_type": [x["val"] for x in fields.get("Vrsta propisa", fields.get("Vrsta akta", []))],
            "source_file": record.get("public-file"), "elis": sorted(elis),
            "notes": [x["val"] for x in notes],
            "exact_original_document_links": [
                v["link"] for v in fields.get("Poveznica na originalni dokument", []) if v.get("link")
            ],
            "temporal_evidence": temporal_evidence(notes),
            "parent_links": links, "historical_parent_records": parents,
            "record_base_relations": [
                {"label": label, "id": item.get("ri"), "title": item.get("val")}
                for label, items in fields.items() if label.startswith(("Osnovni", "Temeljni"))
                for item in items
            ],
            "child_record_relations": [
                {"relation": label, "id": item.get("ri"), "title": item.get("val")}
                for label in ("Izmjene/dopune", "Vidi i", "Podzakonski akti") for item in fields.get(label, [])
            ],
            "http_status": record.get("http_status", 200),
            "record_fields_sha256": hashlib.sha256(serialized).hexdigest() if not record.get("http_status") else None,
        }
        if ident in reviews:
            if reviews[ident]["source_sha256"] != sources[ident].get("sha256"):
                raise ValueError("Reviewed text differs for "+ident)
            for citation in reviews[ident].get("related_editions", []):
                if "government_copy" in citation:
                    copy = citation["government_copy"]
                    path = cache / "support" / copy["path"]
                    if hashlib.sha256(path.read_bytes()).hexdigest() != copy["sha256"]:
                        raise ValueError(f"{ident}: damaged corroborating edition")
                if "government_copy_sha256" in citation:
                    if sources[citation["catalogue_id"]]["sha256"] != citation["government_copy_sha256"]:
                        raise ValueError(f"{ident}: different corroborating source")
            row["source_copy"] = sources[ident]
            row["provision_review"] = reviews[ident]
        rows.append(row)
    return rows


if __name__=="__main__":
    main()
