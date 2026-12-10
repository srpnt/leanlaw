"""Join dated membership evidence without promoting catalogue observations into legal findings."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
from pathlib import Path
import re

from link_versions import ROOT, DATA


def read(name):
    return json.loads((ROOT / "data" / name).read_bytes())


def keyed(rows, field="id"):
    return {row[field]: row for row in rows}


def build():
    register = read("register/statutes.json")["records"]
    status = keyed(read("register/cutoff-status.json")["records"])
    details = read("register/details.json")
    manual = keyed(read("national/reviewed-events.json"))
    budgets = keyed(read("national/budget-effects.json")["records"])
    followup = keyed(read("national/primary-status-followup.json")["records"])
    expanded = keyed(read("national/expanded-cessation-review.json")["records"])
    court = defaultdict(list)
    for order in read("national/constitutional-court-effects.json")["effects"]:
        if order.get("target_eli"):
            court[order["target_eli"]].append(order)
    exceptions = keyed(read("cutoff-audit/exceptions.json"), "register_id")
    reviewed = keyed(read("register/primary-review.json")["records"], "record_id")
    clause_effects = read("national/reviewed-clause-effects.json")
    audited = read("cutoff-audit/audit-2026.json")["records"]
    new = {i: row for row in audited for i in row["register_same_publication"]}
    sources = keyed(read("statutes/manifest.json")["records"])
    with gzip.open(DATA / "version-links.jsonl.gz", "rt", encoding="utf-8") as stream:
        counts = Counter(r["parent_id"] for r in map(json.loads, stream) if r["relation"] == "Izmjene/dopune")
    output = []
    for r in register:
        i = r["id"]
        rec = status[i]
        src = sources[i]
        detail = details[i]
        evidence = []
        decision = rec["disposition"]
        dates = [n for group in detail["temporal_evidence"].values() for n in group]
        if decision == "catalogue_indicates_active" and any(n["role"] == "cessation" for n in dates):
            decision = "catalogue_active_with_qualified_cessation_note"
        budget = re.search(r"izvršavanju Državnog proračuna Republike Hrvatske za (\d{4})", r["title"])
        if budget and int(budget[1]) < 2026:
            decision = "review_prior_budget_year"
        if i in budgets:
            assessment = budgets[i]
            decision = assessment["disposition"]
            evidence.extend(assessment["own_provisions"] + assessment["successor_and_implementing_evidence"])
        for clause in clause_effects:
            if i in clause["targets"]:
                evidence.append(clause)
                decision = clause["status"]
        if i in manual:
            e = manual[i]
            decision = e["status"]
            evidence.append(e)
        if i in new:
            e = new[i]
            decision = e["cutoff_evidence"]
            evidence.append(dict(source=e["eli"], locator=e["commencement_article"],
                                 date=e["general_commencement"], exceptions=e["provision_exceptions"]))
        if i in exceptions:
            e = exceptions[i]
            decision = {"repealed": "excluded_repealed", "future": "future_under_commencement_clause"}[e["status"]]
            evidence.append(dict(source=e["evidence_eli"], locator=e["evidence_article"], date=e["event_date"]))
        if i in reviewed:
            e = reviewed[i]
            decision = {"repealed": "excluded_repealed"}.get(e["status"], e["status"])
            evidence.append(e)
        if r["title_form_review"]:
            decision = "separately_listed_constitution" if r["title"].startswith("Ustav ") else "outside_statute_form"
        if i in followup:
            e = followup[i]
            if e["previous_disposition"] != decision:
                raise ValueError(f"{i}: source assessment has changed since review")
            decision = e["disposition"]
            evidence.extend(e["evidence"])
        if i in expanded:
            e=expanded[i]
            evidence.extend(e["evidence"])
            replacement=e["replace_disposition"]
            if replacement and decision=="catalogue_indicates_active":
                decision=replacement
        for order in court.get(src.get("eli"),[]):
            date=order.get("effective_date")
            evidence.append(dict(source=order["court_eli"], locator=order["operative_point"], date=date,
                                 effect=order["effect_type"], note=order.get("finding") or order["operative_text"],
                                 additional_sources=[order[k] for k in ("later_eli","interim_court_eli","corroborating_court_eli","implementation_eli") if order.get(k)]))
            if order.get("court_deadline_at_cutoff"):
                evidence[-1]["court_deadline_at_cutoff"]=order["court_deadline_at_cutoff"]
                evidence[-1]["publication_anniversary"]=order["publication_anniversary"]
            if date and date<="2026-12-10" and order["effect_type"] in {"commencement_barred_then_deleted","interim_suspension_then_statutory_repeal"}:
                decision="court_"+order["effect_type"]+"_see_order"
            if order["effect_type"]=="annulment" and date and date<="2026-12-10":
                if order["scope"]=="whole_statute":
                    decision="court_annulled_whole_publication"
                elif decision in {"catalogue_indicates_active","commenced_and_listed_in_government_snapshot"}:
                    decision="court_annulled_provisions"
        output.append(dict(id=i, title=r["title"], issue=r["issue"], year=r["year"], gazette=r["gazette"],
                           catalogue_url=r["record_url"], publication_url=src.get("eli") or src.get("source_url"),
                           index_status=src["index_status"], as_of="2026-12-10", disposition=decision,
                           catalogue_disposition=rec["disposition"], catalogue_status=rec["catalogue_detail_status"],
                           commencement_dates=rec["unqualified_commencement_dates"],
                           cessation_dates=rec["unqualified_cessation_dates"], amendment_relations=counts[i],
                           evidence=evidence))
    for e in audited:
        if e["register_same_publication"]:
            continue
        output.append(dict(id=e["id"], title=e["title"], year=2026, issue=int(e["id"].split("-")[1]), gazette="NN",
                           catalogue_url=None, publication_url=e["eli"], index_status="cutoff_audit",
                           as_of="2026-12-10", disposition=e["cutoff_evidence"], catalogue_disposition="absent_from_facet",
                           catalogue_status=[], commencement_dates=[e["general_commencement"]], cessation_dates=[],
                           amendment_relations=None, evidence=[dict(source=e["eli"], locator=e["commencement_article"],
                                                                   date=e["general_commencement"])]))
    for r in read("national/unmatched-review.json")["records"]:
        if r["role"] != "adoption_of_federal_legislation":
            continue
        year, issue, _ = r["eli"].split("/sluzbeni/")[1].split("/")
        output.append(dict(id=r["catalogue_record_id"], title=r["title"].strip(), year=int(year), issue=int(issue),
                           gazette="NN", catalogue_url=r["catalogue_record_url"], publication_url=r["eli"],
                           index_status="adoption_act_source_reviewed", as_of="2026-12-10",
                           disposition=r["cutoff_finding"], catalogue_disposition="nested_adoption_record",
                           catalogue_status=r.get("catalogue_detail_status", []), commencement_dates=[],
                           cessation_dates=[], amendment_relations=None,
                           evidence=[dict(source=r["eli"], locator=r["locator"], note=r["note"],
                                          additional_sources=r.get("additional_sources", []))]))
    if len({r["id"] for r in output}) != len(output):
        raise ValueError("Duplicate ledger row")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = build()
    data = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode()
    fields = ["id", "title", "as_of", "disposition", "gazette", "issue", "year", "amendment_relations",
              "index_status", "publication_url", "catalogue_url", "primary_evidence_url"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fields, delimiter="\t", extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(dict(row, primary_evidence_url=" ".join(dict.fromkeys(e["source"] for e in row["evidence"]))))
    tsv = output.getvalue().encode("utf-8-sig")
    path = DATA / "cutoff-ledger.jsonl.gz"
    table = DATA / "cutoff-ledger.tsv"
    if args.check:
        if gzip.decompress(path.read_bytes()) != data or table.read_bytes() != tsv:
            raise SystemExit("National ledger differs")
    else:
        path.write_bytes(gzip.compress(data, mtime=0))
        table.write_bytes(tsv)
    print(Counter(r["disposition"] for r in rows))


if __name__ == "__main__":
    main()
