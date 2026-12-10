"""Collect provision-specific questions for legal review of the cutoff register."""

import argparse
import csv
import io
import json

from link_versions import DATA, ROOT


def build():
    rows = []

    def add(group, title, source, locator, known, question, witnesses):
        rows.append((group, title, source, locator, known, question, " | ".join(dict.fromkeys(witnesses))))

    def read(name):
        return json.loads((DATA / name).read_bytes())

    for r in read("adopted-predecessor-status.json")["named_instruments"]:
        if r["review_result"] not in {"continuing_status_open", "same_issue_conflict_open", "catalogue_evidence_only"}:
            continue
        witnesses = [e["source"] for e in r["provision_evidence"]]
        if r["match"]:
            witnesses.append(r["match"]["url"])
        loc = f"Article {r['article']}, text block {r['block']}"
        if r.get("item"):
            loc += f", item {r['item']}"
        info = ", ".join(f"{e['series']} {e['issue']}/{e['year']}" for e in r["cited_federal_issues"])
        add("1991 reception", r["title_as_printed"], r["adoption"], loc,
            f"{r['review_result']} | {info}",
            "Identify the later Croatian provision or succession instrument governing the cited federal edition on the cutoff.",
            witnesses)

    for r in read("omitted-predecessors.json")["records"]:
        add("Protected area", r["title"], r["original_publication"]["source_url"],
            f"Original article {r['original_publication']['commencement_article']}", r["case"],
            "Which provisions of the original designation still govern after boundary, category and management changes?",
            [e["url"] for e in r["evidence"]])

    for r in read("independent-title-review.json")["reviewed_variants_or_additions"].values():
        if r["result"] not in {"secondary_candidate_status_open", "federal_printed_publication_confirmed_status_open",
                               "original_recovered_status_open", "historical_property_effect_attested"}:
            continue
        add("Historical statute", r["title"], r.get("evidence") or r["index_url"], r["issue_labels"], r["note"],
            "Identify the publication establishing general cessation or a provision still in force, with any historical saving clause.",
            [r[k] for k in ("index_url", "additional_source", "contemporary_index", "court_source") if r.get(k)]+r.get("additional_sources", []))

    for r in read("historical-residual-review.json"):
        if r["finding"].startswith("review_"):
            add("Residual provisions", r["title"], r["source"], r["locator"], r["note"],
                "Identify the successor provision and applicable commencement date for each retained item.",
                [r["catalogue_url"]]+r.get("additional_sources", []))

    for r in read("unmatched-review.json")["records"]:
        if r["cutoff_finding"]=="levy_period_ended_formal_status_requires_review":
            add("Time-limited statute", r["title"], r["eli"], r["locator"], r["note"],
                "Identify any provision that formally repealed the act or governs the distribution of outstanding proceeds.", [])

    for r in json.loads((ROOT / "data/register/primary-review.json").read_bytes())["records"]:
        if r.get("review_question"):
            add("Conditional cessation", r.get("title") or f"Government record {r['record_id']}", r["source"],
                ", ".join(r.get("articles", [])), r["note"], r["review_question"], r.get("additional_sources", []))

    treaty = ROOT / "data/ratifications"
    followup = {r["eli"]: r for r in json.loads((treaty / "later-domestic-evidence.json").read_bytes())["publications"]}
    statuses = json.loads((treaty / "cutoff-status.json").read_bytes())
    for r in statuses["publications"] + statuses["register_only_statutes"]:
        if r["status_at_cutoff"] != "commencement_only":
            continue
        report = followup[r["eli"]]
        witnesses = []
        for field in ("domestic_title_hits", "later_domestic_witnesses", "treaty_notice_title_hits"):
            witnesses.extend(e["url"] for e in report[field] if isinstance(e, dict) and e.get("url"))
        add("Domestic treaty statute", r["title"], r["eli"], r.get("gazette_commencement_date") or "",
            "The domestic ratification or implementing statute took effect. Later domestic-status evidence is incomplete.",
            "Determine whether the domestic act itself was repealed or remains in force on 10 December 2026.", witnesses)

    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(("question_group", "title", "source", "locator", "finding", "question_for_review", "additional_sources"))
    writer.writerows(sorted(rows, key=lambda x:(x[0],x[1].casefold(),x[2],x[3])))
    return output.getvalue().encode("utf-8-sig"), len(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    payload, count = build()
    path = DATA / "questions-for-review.tsv"
    if args.check:
        if path.read_bytes() != payload:
            raise SystemExit("Legal review queue differs")
    else:
        path.write_bytes(payload)
    print(f"{count} targeted statutory-status questions")
