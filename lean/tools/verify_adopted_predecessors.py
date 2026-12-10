"""Verify the coverage and source identities of the annotated 1991 adoption review."""

from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse


DATA = Path(__file__).resolve().parents[1] / "data" / "national"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(stem):
    with gzip.open(DATA / (stem + ".jsonl.gz"), "rt", encoding="utf-8") as file:
        return list(map(json.loads, file))


def main():
    report = json.loads((DATA / "adopted-predecessor-status.json").read_text("utf-8"))
    originals = {r["eli"]: r for r in rows("1991-adoptions")}
    roots = {r["id"]: r for r in rows("historical-catalogue")}
    counts = report["counts"]
    instruments = {r["key"]: r for r in report["named_instruments"]}
    require(len(instruments) == len(report["named_instruments"]) == counts["article_1_named_instruments"], "duplicate or missing instrument")
    require(len(originals) == counts["editions"] == len(report["editions"]), "edition count mismatch")
    for edition in report["editions"]:
        require(originals[edition["eli"]]["source_sha256"] == edition["original_sha256"], "edition hash mismatch")

    occurrences = {(row["edition"], row["lead"]): row for row in report["lead_audit"]}
    expected = {(url.split("/")[-1], number) for url, pub in originals.items()
                for number in range(1, len(pub["citation_leads"]) + 1)}
    require(set(occurrences) == expected and len(expected) == len(report["lead_audit"]), "unaccounted citation lead")
    for url, pub in originals.items():
        for number, lead in enumerate(pub["citation_leads"], 1):
            fact = occurrences[(url.split("/")[-1], number)]
            require((fact["article"], fact["block"]) == (lead["article"], lead["block"]), "wrong citation location")
            for key in fact["target_keys"]:
                target = instruments[key]
                require(target["adoption"] == url, "wrong adoption publication")
                if fact["role"] == "operative_adoption_list":
                    require(number in target["input_leads"] and target["block"] == lead["block"], "wrong target link")
    for key, target in instruments.items():
        article = originals[target["adoption"]]["articles"]["1"]
        require(0 < target["block"] <= len(article), f"{key}: missing original location")
        require(target["title_as_printed"] in article[target["block"] - 1], f"{key}: title absent")
        for evidence in target["provision_evidence"]:
            require(urlparse(evidence["source"]).scheme == "https", f"{key}: missing public source")
            require(re.fullmatch(r"[a-f0-9]{64}", evidence["source_sha256"]), f"{key}: missing source hash")
            require(all(evidence.get(k) for k in ("article", "kind", "note")), f"{key}: unlocated evidence")
        if match := target["match"]:
            record = roots[match["id"]]
            identity = ("title", "gazette", "issue", "year")
            require(all(record[k] == match[k] for k in identity), f"{key}: wrong root")
            first = target["cited_federal_issues"][0]
            require((match["year"], match["issue"]) == (first["year"], first["issue"]), f"{key}: wrong edition")
    require(dict(Counter(r["review_result"] for r in instruments.values())) == counts["review_results"], "status counts differ")
    require(dict(Counter(r["role"] for r in occurrences.values())) == counts["lead_roles"], "role counts differ")
    require(sum(bool(r["match"]) for r in instruments.values()) == counts["verified_federal_root_identities"], "identity count differs")
    for stem in ("1991-adoptions", "historical-catalogue", "cutoff-ledger", "inactive-evidence"):
        raw = gzip.decompress((DATA / (stem + ".jsonl.gz")).read_bytes())
        require(hashlib.sha256(raw).hexdigest() == report["inputs"][stem], f"{stem}: source changed")
    print(f"{len(originals)} editions, {len(occurrences)} leads, {len(instruments)} named targets verified")


if __name__ == "__main__":
    main()
