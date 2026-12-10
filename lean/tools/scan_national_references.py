"""Extend the original-publication scan to compatible complete HTML layouts."""

import argparse
from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_historical_catalogue import publication_role
from scan_references import ROOT, scan, PublishedText


def export_input(path):
    with gzip.open(ROOT / "results/national-references.jsonl.gz", "rt", encoding="utf-8") as src:
        with path.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, delimiter="\t", lineterminator="\n")
            for row in map(json.loads, src):
                for occ in row["occurrences"]:
                    if occ["status"] != "review":
                        writer.writerow([row["id"], occ["id"], occ["source"]["article"], occ["source"]["paragraph"],
                                         occ["target"]["article"], occ["target"]["paragraph"], occ["status"]])


def review_rows(raw, record, cases, articles):
    page = PublishedText()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    blocks = {}
    article = None
    for classes, content in page.blocks:
        heading = re.fullmatch(r"Članak (\d+)\.", content)
        if heading:
            article = heading[1]
            blocks[article] = []
        elif article and "Klasa2" in classes and content.lower().startswith("klasa:"):
            break
        elif article and "T-9-8" in classes and content:
            blocks[article].append(content)
    for case in cases:
        source, target = case["source"], case["target"]
        text = blocks[source["article"]][case["block"] - 1]
        start, end = case["start"], case["end"]
        before = text[max(0, start - 60):start]
        after = text[end:end + 60]
        preview = blocks.get(target["article"], [])
        labels = next((a["paragraphs"] for a in articles if a["number"] == target["article"]), [])
        yield [record["title"], record["eli"], source["article"], source["paragraph"], target["article"],
               target["paragraph"], ",".join(labels), len(preview), before + "⟦" + text[start:end] + "⟧" + after,
               (preview[0][:130] if preview else ""), case["id"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--lean-input", type=Path, help="export existing results for the Lean checker, then exit")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.lean_input:
        export_input(args.lean_input)
        return
    if not args.archive:
        parser.error("--archive is required for a source scan")
    data = ROOT / "data/statutes"
    records = json.loads((data / "manifest.json").read_bytes())["records"]
    with gzip.open(data / "articles.jsonl.gz", "rt", encoding="utf-8") as stream:
        indexes = {r["id"]: r["articles"] for r in map(json.loads, stream)}
    details = []
    summary = []
    review = io.StringIO(newline="")
    worksheet = csv.writer(review, delimiter="\t", lineterminator="\n")
    worksheet.writerow(["zakon", "izvor", "izvorni_članak", "izvorni_stavak", "ciljni_članak", "ciljni_stavak",
                        "označeni_stavci_cilja", "broj_tekstualnih_blokova_cilja", "navod_u_kontekstu",
                        "početak_ciljnog_članka", "oznaka"])
    with ZipFile(args.archive) as source, TemporaryDirectory() as temp:
        path = Path(temp) / "publication.html"
        for r in records:
            row = {"id": r["id"], "eli": r.get("eli")}
            summary.append(row)
            if (not r.get("eli") or r["index_status"] != "indexed_article_sequence" or r["title_form_review"]
                    or publication_role(r["title"]) != "possible_base"):
                row["coverage"] = "outside_scan_selection"
                continue
            key = "-".join(r["eli"].split("/sluzbeni/")[1].split("/"))
            path.write_bytes(source.read("documents/" + r["html_sha256"] + ".html"))
            try:
                report = scan(key, path, r["eli"], indexes[r["id"]])
            except ValueError as exc:
                row.update(coverage="layout_requires_review", note=str(exc))
                continue
            if report["html_sha256"] != r["html_sha256"]:
                raise ValueError(f"{key}: source changed")
            occurrences = report.pop("occurrences")
            cases = [o for o in occurrences if o["status"].startswith("missing_")]
            if cases:
                worksheet.writerows(review_rows(path.read_bytes(), r, cases, indexes[r["id"]]))
            row.update(coverage="scanned", **{k: report[k] for k in ("block_count", "article_count", "html_sha256")},
                       counts=dict(Counter(record["status"] for record in occurrences)))
            details.append({"id": r["id"], "eli": r["eli"], "occurrences": occurrences})
    raw = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in details).encode()
    info = json.dumps(summary, ensure_ascii=False, indent=1).encode() + b"\n"
    dest = ROOT / "results/national-references.jsonl.gz"
    manifest = ROOT / "results/national-reference-coverage.json"
    review_path = ROOT / "results/provjera-nacionalnih-uputa.tsv"
    tsv = review.getvalue().encode("utf-8-sig")
    if args.check:
        if gzip.decompress(dest.read_bytes()) != raw or manifest.read_bytes() != info or review_path.read_bytes() != tsv:
            raise SystemExit("National reference results differ")
    else:
        dest.write_bytes(gzip.compress(raw, mtime=0))
        manifest.write_bytes(info)
        review_path.write_bytes(tsv)
    print(Counter(r["coverage"] for r in summary))
    print(sum((Counter(r.get("counts", {})) for r in summary), Counter()))


if __name__ == "__main__":
    main()
