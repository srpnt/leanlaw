"""Reproduce the Croatian Central Catalogue legislative-act status snapshot."""

import argparse
from collections import Counter
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://sredisnjikatalogrh.gov.hr/api/search"
FILTERS = [
    {"key": "vrsta_akta_prepared", "values": "zakonski akt"},
    {"key": "indikator", "values": "Da"},
]
PAGE_SIZE = 100
LOCATOR = re.compile(r"\s*\((NN|Sl\. l\. [A-Z]+) (\d+)/(\d{4})\)(?:\s*-\s*NE VAŽI!)?\s*$")


def atomic_write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(contents)
    tmp.replace(path)


def page_request(page, filters=FILTERS, term=None):
    params = {"db":"pprh", "page":page, "size":PAGE_SIZE, "catalogFilter":"",
              "checkboxFilter":"searchonly[]=title;filteras[vazeci]=1", "highlight":0,
              "linksFilter":"", "search-results":1}
    if term:
        params["term"] = term
    return Request(BASE + "?" + urlencode(params), data=json.dumps(filters).encode(),
                   headers={"Content-Type":"application/json"})


class Source:
    def __init__(self, fetch, snapshot_date, interval=0.75):
        self.fetch = fetch
        self.previous = 0.0
        self.snapshot_date = snapshot_date
        self.interval = interval

    def read(self, path, request, valid):
        if path.exists():
            return json.loads(path.read_bytes())
        if not self.fetch:
            raise ValueError(f"Missing cache file {path}. Supply --fetch to retrieve it.")
        for attempt in range(3):
            time.sleep(max(0, self.previous + self.interval - time.monotonic()))
            self.previous = time.monotonic()
            try:
                with urlopen(request, timeout=30) as response:
                    http_date = response.headers.get("Date")
                    received = parsedate_to_datetime(http_date) if http_date else datetime.now(timezone.utc)
                    if received.astimezone(timezone.utc).date() != self.snapshot_date:
                        raise ValueError(f"{path.name}: live response is outside the requested snapshot day")
                    raw = response.read()
                record = json.loads(raw)
                if not valid(record) or record.get("errorMessage"):
                    raise ValueError(f"Unexpected catalogue response for {path.name}")
                atomic_write(path, raw)
                return record
            except (TimeoutError, URLError) as exc:
                if attempt == 2 or (isinstance(exc, HTTPError) and exc.code not in {429,500,502,503,504}):
                    raise
                time.sleep(2 ** (attempt + 1))


def all_rows(cache, source, all_types=False, term=None):
    rows = []
    total = None
    page = 1
    while total is None or len(rows) < total:
        filters = [FILTERS[1]] if all_types else FILTERS
        if term:
            name = f"title-query-{page:02}.json"
        else:
            name = f"all-active-{page:03}.json" if all_types else f"status-page-{page:02}.json"
        record = source.read(cache / name, page_request(page, filters,term),
                             lambda obj: obj.get("meta") and isinstance(obj.get("data"), list))
        meta = record["meta"]
        if total is None:
            total = meta["total"]
        if meta["total"] != total or len(record["data"]) != min(PAGE_SIZE, total-len(rows)):
            raise ValueError(f"Result set changed or was truncated at page {page}")
        rows.extend(record["data"])
        if meta["to"] != len(rows):
            raise ValueError(f"Unexpected page boundary at {page}")
        page += 1
    if len({r["id"] for r in rows}) != total:
        raise ValueError("Duplicate catalogue record across pages")
    return rows


def short_row(row):
    ident = row["id"]
    if not re.fullmatch(r"[0-9]+", ident):
        raise ValueError(f"Unrecognized record ID: {ident}")
    title = row["title"]
    match = LOCATOR.search(title)
    return {
        "id":ident, "title":title[:match.start()] if match else title, "source_title":title,
        "gazette":match[1] if match else None, "issue":int(match[2]) if match else None,
        "year":int(match[3]) if match else None, "record_url":f"{BASE}/{ident}",
        "title_marks_inactive":"NE VAŽI!" in title,
        "title_form_review": bool(re.match(r"^(Pravilnik|Uredba|Odluka|Ustav)\b", title)),
    }


DATE_IN_NOTE = re.compile(r"(?<!\d)(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})(?!\d)")


def temporal_evidence(items):
    evidence = []
    for pos, item in enumerate(items, start=1):
        note = item.get("val") or ""
        dates = []
        for day, month, year in DATE_IN_NOTE.findall(note):
            try:
                dates.append(date(int(year), int(month), int(day)).isoformat())
            except ValueError:
                # The public record can contain a typographical error. Keep it visible.
                dates.append(f"invalid:{day}.{month}.{year}")
        role = "other"
        for label, kind in (("datum stupanja na snagu", "commencement"),
                            ("datum prestanka važenja", "cessation"),
                            ("datum početka primjene", "application")):
            if note.casefold().startswith(label):
                role = kind
                break
        if dates or role != "other":
            value = note.partition(":")[2].strip().rstrip(".")
            evidence.append({"note_number":pos, "role":role, "dates":dates,
                             "single_unqualified_date":role != "other" and bool(DATE_IN_NOTE.fullmatch(value))})
    return evidence


def detail_snapshot(cache, source, rows):
    results = {}
    # Unmatched predecessor gazettes and conflicting titles need the strongest evidence first.
    for pos,row in enumerate(sorted(rows, key=lambda r: (r["gazette"] == "NN" and (r["year"] or 0) >= 1990,
                                                         not r["title_marks_inactive"], r["id"]))):
        ident = row["id"]
        path = cache/"details"/(ident+".json")
        try:
            record = source.read(path, Request(row["record_url"]),
                                 lambda obj: obj.get("id") == ident and isinstance(obj.get("meta"),list))
        except HTTPError as exc:
            if exc.code != 404:
                raise
            captured = parsedate_to_datetime(exc.headers["Date"]).date().isoformat()
            if captured != source.snapshot_date.isoformat():
                raise ValueError(f"HTTP 404 for {ident} on a different snapshot day") from exc
            record = {"cache_entry_kind":"http_error", "http_status":exc.code, "date":captured,
                      "requested_url":row["record_url"], "id":ident, "title":row["source_title"],
                      "meta":[], "public-file":None}
            atomic_write(path,json.dumps(record,ensure_ascii=False).encode())
        if record["id"] != ident or record["title"] != row["source_title"]:
            raise ValueError(f"Inconsistent catalogue detail for {ident}")
        details = {field["label"]:field["data"] for field in record["meta"]}
        source_fields = {key:record.get(key) for key in ("id","title","meta","public-file")}
        source_hash = hashlib.sha256(json.dumps(source_fields, ensure_ascii=False, sort_keys=True,
                                                 separators=(",",":")).encode()).hexdigest()
        result = {"record_status":[i["val"] for i in details.get("Status propisa",[])],
                  "record_type":[i["val"] for i in details.get("Vrsta propisa",details.get("Vrsta akta",[]))],
                  "source_file":record.get("public-file"), "record_sha256":source_hash,
                  "relations":{}, "temporal_evidence":{}}
        if record.get("cache_entry_kind") == "http_error":
            result.update({"retrieval_status":record["http_status"], "record_sha256":None,
                           "requested_url":row["record_url"], "response_date":record["date"]})
        for label,items in details.items():
            if label in {"Napomene","Napomena"}:
                result["temporal_evidence"][label] = temporal_evidence(items)
            elif any(s in label.lower() for s in ("izmjen","dopun","važen","pročišćen","isprav","osnovni propis","temeljni propis","izvorn","stavlj","prest","vidi i")):
                result["relations"][label] = [{"title":i["val"],"id":i.get("ri")} for i in items]
        results[ident] = result
        if (pos+1) % 100 == 0:
            print(f"Read {pos+1} catalogue details",flush=True)
    return results


def other_candidates(rows, known):
    # Check title forms of Croatian legislative enactments without relying on type metadata.
    # Named codes typically begin with an adjective (e.g. Pomorski zakonik).
    pattern = re.compile(r"^(?:(?:\w+[ -]){0,3}(?:zakon|zakonik)\b|ustav\b)", re.I)
    remaining = [short_row(r) for r in rows if r["id"] not in known]
    return [r for r in remaining if pattern.search(r["title"]) and
            not re.match(r"^(Pravilnik|Uredba|Odluka|Rješenje|Ispravak|Tumačenje|Prijedlog|Pravila|Naputak)\b",r["title"], re.I)]


def assess(rows, details, cutoff):
    results = []
    for row in rows:
        detail = details[row["id"]]
        evidence = [ev for group in detail["temporal_evidence"].values() for ev in group]
        starts = sorted({d for ev in evidence if ev["role"] == "commencement" and
                         ev["single_unqualified_date"] for d in ev["dates"] if not d.startswith("invalid:")})
        ends = sorted({d for ev in evidence if ev["role"] == "cessation" and
                       ev["single_unqualified_date"] for d in ev["dates"] if not d.startswith("invalid:")})
        status = detail["record_status"]
        if detail.get("retrieval_status") == 404:
            disposition = "detail_unavailable_http_404"
        elif row["title_form_review"] or detail["record_type"] not in (["zakonski akt"], ["zakon Republike Hrvatske"]):
            disposition = "review_document_type"
        elif starts and min(starts) > cutoff and not any(
            ev["role"] == "commencement" and not ev["single_unqualified_date"] for ev in evidence
        ):
            disposition = "catalogue_lists_future_commencement"
        elif status == ["NE VAŽI!"] and ends and max(ends) <= cutoff:
            disposition = "catalogue_lists_cessation_by_cutoff"
        elif status == ["VAŽEĆI PROPIS"] and starts and min(starts) <= cutoff and not ends:
            disposition = "catalogue_indicates_active"
        else:
            disposition = "review_status_or_dates"
        results.append({"id":row["id"], "official_record":row["record_url"],
                        "catalogue_detail_status":status, "unqualified_commencement_dates":starts,
                        "unqualified_cessation_dates":ends, "disposition":disposition})
    return {"as_of":cutoff,"evidence_source":"Government catalogue record metadata",
            "counts":dict(sorted(Counter(r["disposition"] for r in results).items())),
            "records":sorted(results,key=lambda r:r["id"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--snapshot-date", required=True, type=date.fromisoformat,
                        help="Date on which the live status search was captured (ISO format)")
    parser.add_argument("--fetch",action="store_true",help="retrieve missing pages from the public register")
    parser.add_argument("--details",action="store_true",help="also collect source links, statuses and dated notes")
    parser.add_argument("--cross-check",action="store_true",help="also screen every current-status type for potentially misclassified statutes")
    parser.add_argument("--interval",type=float,default=0.75,help="minimum interval in seconds between request starts")
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    if args.interval < 0.75:
        parser.error("minimum delay is 0.75 seconds")
    receipt = args.cache_dir / "capture-date.txt"
    if receipt.exists() and receipt.read_text(encoding="utf-8").strip() != args.snapshot_date.isoformat():
        parser.error("cache capture date differs; choose the original date or use a new cache directory")
    source = Source(args.fetch, args.snapshot_date, args.interval)
    rows = [short_row(r) for r in all_rows(args.cache_dir, source)]
    data = {"captured_on":args.snapshot_date.isoformat(), "collection":"pprh","filters":FILTERS,
            "status_scope":"Current government catalogue facets at capture, subject to reconciliation.",
            "total":len(rows), "records":sorted(rows,key=lambda r:r["id"])}
    artifacts = {"statutes.json":data}
    if args.details:
        artifacts["details.json"]=detail_snapshot(args.cache_dir, source, rows)
        artifacts["cutoff-status.json"]=assess(rows, artifacts["details.json"],args.snapshot_date.isoformat())
    if args.cross_check:
        broader = all_rows(args.cache_dir, source, all_types=True)
        title_results = all_rows(args.cache_dir, source, all_types=True,term="zakon")
        known = {r["id"] for r in rows}
        broad_ids = {r["id"] for r in broader}
        if not known.union(r["id"] for r in title_results).issubset(broad_ids):
            raise ValueError("Narrower query contains IDs absent from all-type current results")
        outside = [short_row(r) for r in title_results if r["id"] not in known]
        relation_titles = {"amending_act": r"^(?:Ustavni )?Zakon o (?:izmjen|dopun)",
                           "repealing_act": r"^(?:Ustavni )?Zakon o (?:prestanku važenja|stavljanju (?:izvan|van) snage)"}
        artifacts["other-candidates.json"] = {
            "captured_on":args.snapshot_date.isoformat(), "all_type_current_facet_total":len(broader),
            "statutory_facet_total":len(known), "rows_outside_statutory_facet":len(broader)-len(known),
            "all_ids_sha256":hashlib.sha256("\n".join(sorted(r["id"] for r in broader)).encode()).hexdigest(),
            "title_search_zakon_total":len(title_results),
            "title_search_zakon_outside_statutory_facet_by_first_word":dict(sorted(Counter(
                r["title"].split()[0] for r in outside).items())),
            "title_search_zakon_outside_statutory_facet":sorted(outside,key=lambda r:r["id"]),
            "statutory_facet_relation_titles":{kind:sorted(r["id"] for r in rows if re.match(pattern,r["title"],re.I))
                                              for kind,pattern in relation_titles.items()},
            "related_nonstatutory_forms":sorted((short_row(r) for r in broader if r["id"] not in known and
                                             re.match(r"^(Ustavna odluka|Državni proračun)\b",r["title"],re.I)),
                                            key=lambda r:r["id"]),
            "candidates":sorted(other_candidates(broader,known),key=lambda r:r["id"]),
        }
    for name,obj in artifacts.items():
        path=ROOT/"data/register"/name
        output=(json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
        if args.check:
            if path.read_bytes()!=output:
                raise ValueError(f"Updated artefact differs: {name}")
        else:
            atomic_write(path,output)
    if args.fetch and not receipt.exists():
        atomic_write(receipt,(args.snapshot_date.isoformat()+"\n").encode())
    print(f"Checked {len(rows)} distinct register rows." if args.check else f"Saved {len(rows)} distinct register rows.")


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError) as err:
        sys.exit(f"Register import failed: {err}")
