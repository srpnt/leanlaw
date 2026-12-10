"""Build a single source-finding index across acts, editions, historical records and treaty statutes."""

import argparse
from collections import Counter, defaultdict
import gzip
import json

from link_versions import ROOT, DATA


def jlines(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        yield from map(json.loads, stream)


def build():
    rows = {}
    def row(url, title, series, key=None):
        if not url:
            raise ValueError(f"No public locator for {title}")
        return rows.setdefault(key or url, dict(key=key or url, url=url, title=title.strip(),
                               series=series, roles=set(), ids=set(), links=set(), findings=set(), evidence=set()))

    annual = {r["eli"]: r for r in jlines(ROOT / "data/annual/publications.jsonl.gz")}
    historic = {r["id"]:r for r in jlines(DATA / "historical-catalogue.jsonl.gz")}
    inactive = {r["id"]:r["finding"] for r in jlines(DATA / "inactive-evidence.jsonl.gz")}
    current = list(jlines(DATA / "cutoff-ledger.jsonl.gz"))
    known_urls = defaultdict(set)
    for r in annual.values():
        if r["kind"] == "ustav":
            row(r["eli"], r["title"], "NN")["roles"].add("gazette_constitution_category")
    constitutional = json.loads((DATA / "constitutional-publications.json").read_bytes())
    for r in constitutional["records"]:
        e = row(r["eli"],r["title"],"NN")
        e["roles"].add(r["role"])
        e["findings"].add(r["role"])
        if r["role"] == "misindexed_statute_promulgation" and r["eli"].endswith("/1995/23/478"):
            e["findings"].add("historical_statute_repealed")
            e["ids"].add("2603974")
        if isinstance(r["evidence"],str) and r["evidence"].startswith("https://"):
            e["evidence"].add(r["evidence"])
    for r in jlines(DATA / "gazette-crosswalk.jsonl.gz"):
        e = row(r["eli"], r["title"], "NN")
        e["roles"].add(r["title_role"])
        for i in r["same_publication_ids"]:
            known_urls[i].add(r["eli"])
    for r in jlines(DATA / "other-gazette-headings.jsonl.gz"):
        e = row(r["eli"], r["title"], "NN")
        e["roles"].add(r["role"])
        for i in r["catalogue_ids"]:
            known_urls[i].add(r["eli"])
    for r in json.loads((DATA / "unmatched-review.json").read_bytes())["records"]:
        e = row(r["eli"], r["title"], "NN")
        e["roles"].add(r["role"])
        e["findings"].add(r["cutoff_finding"])
        if r.get("catalogue_record_id"):
            known_urls[r["catalogue_record_id"]].add(r["eli"])
    for r in current:
        url = r["publication_url"] or r["catalogue_url"]
        known_urls[r["id"]].add(url)
        e = row(url, r["title"], r["gazette"] or "catalogue")
        e["roles"].add("cutoff_ledger")
        e["findings"].add(r["disposition"])
        if r["catalogue_url"]:
            e["ids"].add(r["id"])
            e["evidence"].add(r["catalogue_url"])
        for item in r["evidence"]:
            if isinstance(item, dict):
                e["evidence"].update(v for v in item.values() if isinstance(v, str) and v.startswith("https://"))
                e["evidence"].update(v for v in item.get("additional_sources", []) if isinstance(v,str) and v.startswith("https://"))
    for i, h in historic.items():
        urls = known_urls[i] or [h["record_url"]]
        for url in urls:
            e = row(url, h["title"], h["gazette"] or "catalogue")
            e["ids"].add(i)
            e["evidence"].add(h["record_url"])
            if i in inactive:
                e["roles"].add("historical_catalogue_root")
                e["findings"].add(inactive[i])
    for r in json.loads((DATA / "historical-residual-review.json").read_bytes()):
        for url in known_urls[r["id"]] or [r["catalogue_url"]]:
            rows[url]["findings"].add(r["finding"])
            if r.get("source"):
                rows[url]["evidence"].add(r["source"])
            rows[url]["evidence"].update(r.get("additional_sources", []))
    changes = {r["id"]:r for r in jlines(DATA / "version-records.jsonl.gz")}
    historical_children = {r["id"]:r for r in jlines(DATA / "historical-child-status.jsonl.gz")}
    successors = {r["id"]:r for r in json.loads((DATA / "child-successor-followup.json").read_bytes())["records"]}
    evidence = json.loads((DATA / "historical-version-evidence.json").read_bytes())
    for kind in ("version-links.jsonl.gz", "historical-version-links.jsonl.gz"):
        for r in jlines(DATA / kind):
            i = r["target_id"]
            info = changes.get(i, {})
            child = historical_children.get(i, {})
            child_elis = child.get("elis", [])
            url = r["eli"] or info.get("eli") or evidence.get(i, {}).get("eli")
            if not url and len(child_elis) == 1:
                url = child_elis[0]
            if not url and len(known_urls[i]) == 1:
                url = next(iter(known_urls[i]))
            if not url:
                url = info.get("source_file") or r.get("archive_source") or evidence.get(i, {}).get("source") or child.get("source_file") or r["record_url"]
            if not url:
                continue
            series = "NN" if "/eli/sluzbeni/" in url else "catalogue"
            e = row(url, annual.get(url, {}).get("title", r["title"]), series)
            e["roles"].add("linked_change_document" if r["relation"] == "Izmjene/dopune" else "related_document")
            e["links"].add((r["parent_id"],r["relation"]))
            if i:
                e["ids"].add(i)
            if r.get("record_url"):
                e["evidence"].add(r["record_url"])
            if info.get("status_evidence"):
                e["findings"].add(info["status_evidence"])
            elif kind == "historical-version-links.jsonl.gz":
                e["findings"].add("linked_from_historical_root")
            if info.get("primary_status_review"):
                effect = info["primary_status_review"]
                e["findings"].add(effect["finding"])
                if effect.get("source"):
                    e["evidence"].add(effect["source"])
                e["evidence"].update(effect.get("additional_sources", []))
            if child:
                if child["status"] == ["NE VAŽI!"]:
                    e["findings"].add("child_catalogue_marks_inactive")
                elif child["status"] == ["VAŽEĆI PROPIS"]:
                    e["findings"].add("child_catalogue_marks_active")
                else:
                    e["findings"].add("child_status_missing_or_nonstandard")
                if child.get("provision_review"):
                    e["findings"].add(child["provision_review"]["finding"])
            if i in successors:
                e["findings"].add(successors[i]["outcome"])
                e["evidence"].update(w["url"] for w in successors[i]["evidence"])
    for r in json.loads((ROOT / "data/cutoff-audit/amendments-2026.json").read_bytes()):
        e = row(r["eli"], r["title"], "NN")
        e["findings"].add(r["finding"])
        if r.get("provision_exception"):
            e["findings"].add("commencement_has_provision_exceptions")
    parks = json.loads((DATA / "omitted-predecessors.json").read_bytes())
    for r in parks["records"]:
        urls = r["direct_original_scan_urls"] + [s["url"] for s in r["evidence"]]
        e = row(urls[0], r["title"], "NN (historic)", key=r["key"])
        e["roles"].add("historical_parliamentary_designation")
        e["findings"].add("protection_continues_original_act_status_open")
        e["evidence"].update(urls + [parks["ministry_register"]["description"]])
    independent = json.loads((DATA / "independent-title-review.json").read_bytes())
    historical_roles = {"historic_rule_application", "former_federal_law_historical_effect_attested",
                        "historical_property_effect_attested", "secondary_candidate_status_open",
                        "federal_printed_publication_confirmed_status_open", "historical_statute_expressly_repealed",
                        "original_recovered_status_open", "federal_adoption_subsequent_status_review"}
    for r in independent["reviewed_variants_or_additions"].values():
        if r["result"] in historical_roles:
            e = row(r["index_url"], r["title"], "Historical bibliography")
            e["roles"].add("historical_instrument_candidate")
            e["findings"].add(r["result"])
            e["evidence"].update(r[k] for k in ("evidence","additional_source","contemporary_index","court_source","applicable_statutory_rule")
                                 if isinstance(r.get(k), str) and r[k].startswith("https://"))
            e["evidence"].update(r.get("additional_sources", []))
    adopted=json.loads((DATA/"adopted-predecessor-status.json").read_bytes())
    by_id=defaultdict(list)
    for entry in rows.values():
        for ident in entry["ids"]:
            by_id[str(ident)].append(entry)
    for r in adopted["named_instruments"]:
        match=r.get("match")
        # A separately published Croatian adoption act and its federal target have distinct identities.
        original_entries=by_id.get(str(match["id"]),[]) if match else []
        if match:
            original_entries=[e for e in original_entries if e["url"] != r["adoption"] and
                              (e["series"].startswith("Sl.") or e["url"]==match["url"])]
        if not original_entries:
            original=next((v["source"] for v in r["provision_evidence"] if v["kind"]=="original_federal_gazette"),None)
            url=original or (match or {}).get("url") or r["adoption"]
            key=r.get("public_index") or (match or {}).get("url") or ("hr-adopted-"+r["key"])
            original_entries=[row(url,r["title_as_printed"],"Federal predecessor",key=key)]
            if original and r.get("public_index"):
                original_entries[0]["evidence"].add(r["public_index"])
                original_entries[0]["url"]=original
        for e in original_entries:
            e["findings"].add(r["review_result"])
            e["roles"].add("federal_statute_named_in_adoption_act")
            e["evidence"].add(r["adoption"])
            e["evidence"].update(v["source"] for v in r["provision_evidence"])
            if match:
                e["ids"].add(match["id"])
                e["evidence"].add(match["url"])
    court=json.loads((DATA/"constitutional-court-effects.json").read_bytes())
    for r in court["reviewed_2026"]+court["effects"]:
        e=row(r["court_eli"],r["docket_title"],"NN")
        e["roles"].add("constitutional_court_decision")
        e["findings"].add("constitutional_court_decision")
        e["evidence"].add(r["source"])
    for r in court["effects"]:
        target=r.get("target_eli") or r.get("target_url")
        if not target:
            continue
        e=row(target,r["target_title"],"NN" if r.get("target_eli") else "catalogue")
        e["roles"].add("statute_or_edition_reviewed_by_court")
        if r["effect_type"]=="annulment" and r.get("effective_date") and r["effective_date"]<="2026-12-10":
            finding="court_annulled_whole_publication" if r["scope"]=="whole_statute" else "court_annulled_provisions"
        elif r.get("court_deadline_at_cutoff")=="after_2026-12-10":
            finding="court_annulment_deadline_after_cutoff"
        else:
            finding="court_"+r["effect_type"]+"_see_order"
        e["findings"].add(finding)
        e["evidence"].add(r["court_eli"])
        for key in ("later_eli", "interim_court_eli", "corroborating_court_eli", "implementation_eli"):
            if r.get(key):
                e["evidence"].add(r[key])
    mu = json.loads((ROOT / "data/ratifications/cutoff-status.json").read_bytes())
    for s in mu["publications"] + mu["register_only_statutes"]:
        e = row(s["eli"] or s["url"], s["title"], "NN-MU")
        e["roles"].add(s["statute_role"] or "domestic_statute_in_international_series")
        e["findings"].add(s["status_at_cutoff"])
        e["ids"].update(r["id"] for r in s["register_records"])
        e["evidence"].update(r["api"] for r in s["register_records"])
        if not s.get("eli") and s["url"].startswith("https://sredisnjikatalogrh.gov.hr/"):
            e["roles"].add("domestic_register_without_gazette_publication_match")
        for supporting in s.get("additional_evidence", {}).values():
            if isinstance(supporting, str) and supporting.startswith("https://"):
                e["evidence"].add(supporting)
        if s["commencement_date_conflict"]:
            e["findings"].add("commencement_dates_disagree")
    for s in mu["unresolved_register_identities"]:
        e = row(s["api"], s["title"], "NN-MU catalogue")
        e["roles"].add("domestic_register_record")
        e["findings"].add("unresolved_publication_identity")
        e["ids"].add(s["id"])
    repeals = json.loads((ROOT / "data/ratifications/domestic-repeals.json").read_bytes())
    for r in repeals["overrides"]:
        entry = rows[r["target_eli"]]
        entry["findings"].add(r["status_at_cutoff"])
        entry["evidence"].add(r["source_eli"])
    for e in rows.values():
        if not e["findings"]:
            e["findings"].add("individual_status_undetermined")
        e["ids"] = set(map(str,e["ids"]))
        for k in ("roles","findings","ids","links","evidence"):
            e[k]=sorted(e[k])
    return sorted(rows.values(),key=lambda r:(r["series"],r["title"].casefold(),r["key"]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args=parser.parse_args()
    rows=build()
    raw="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows).encode()
    lines=["\t".join(["series","title","publication_or_source","roles","source_findings","catalogue_ids","additional_evidence","record_key"])]
    for r in rows:
        fields=[r["series"],r["title"],r["url"],", ".join(r["roles"]),", ".join(r["findings"]),
                ", ".join(r["ids"]), " | ".join(r["evidence"]), r["key"]]
        lines.append("\t".join(" ".join(field.split()) for field in fields))
    tsv=("\n".join(lines)+"\n").encode("utf-8-sig")
    path=DATA/"publication-census.jsonl.gz"
    table=DATA/"publication-census.tsv"
    if args.check:
        if gzip.decompress(path.read_bytes())!=raw or table.read_bytes()!=tsv:
            raise SystemExit("Stale publication census")
    else:
        path.write_bytes(gzip.compress(raw,mtime=0))
        table.write_bytes(tsv)
    print(len(rows),Counter(r["series"] for r in rows))


if __name__=="__main__":
    main()
