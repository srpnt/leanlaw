"""Package page-located, uncorrected OCR review aids for the predecessor PDF originals."""

import argparse
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/predecessor-ocr"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path, help="directory with renderer's jobs.json")
    parser.add_argument("drafts", type=Path, help="directory of page-level OCR JSON records")
    args = parser.parse_args()
    sources = json.loads((ROOT / "data/statutes/manifest.json").read_text("utf-8"))["records"]
    sources = {r["id"]: r for r in sources if r["mapping"] == "outside_nn_annual_index"}
    by_id = {}
    jobs = json.loads((args.images / "jobs.json").read_text("utf-8"))
    for job in jobs:
        page = json.loads((args.drafts / Path(job["image"]).with_suffix(".json")).read_text("utf-8"))
        row = sources[job["id"]]
        if (page["id"] != job["id"] or page["page"] != job["page"]
                or page["pdf_sha256"] != row["pdf_sha256"] or page["pdf_sha256"] != job["pdf_sha256"]):
            raise ValueError(f"{job['image']}: OCR page and PDF provenance differ")
        by_id.setdefault(row["id"], []).append(page)
    if set(by_id) != set(sources):
        raise ValueError("Some predecessor originals have no page results")
    texts = OUTPUT / "texts"
    texts.mkdir(parents=True, exist_ok=True)
    summary = []
    with (OUTPUT / "pages.tsv").open("w", newline="", encoding="utf-8-sig") as file:
        index = csv.writer(file, delimiter="\t", lineterminator="\n")
        index.writerow(["id_kataloga", "naslov", "stranica_pdf", "izvorna_stranica", "sha256_pdf",
                        "ocr_ocjena", "broj_znakova", "prijepis"])
        for id, pages in by_id.items():
            row = sources[id]
            body = [f"STROJNO PREPOZNAT TEKST · NEPROVJEREN PRIJEPIS\n{row['title']}\n"
                    f"{row['gazette']} {row['issue']}/{row['year']} · Katalog {id}\n{row['source_url']}\n"
                    f"SHA-256 {row['pdf_sha256']}\n"
                    "Obuhvaćene su cijele skenirane stranice, uključujući susjedne propise.\n"]
            for n, page in enumerate(pages, 1):
                if page["page"] != n:
                    raise ValueError(f"{id}: unexpected page number")
                text = page["text"].rstrip()
                url = row["source_url"] + f"#page={n}"
                body.append(f"\n===== PDF {n}/{len(pages)} =====\n{url}\n\n{text}\n")
                index.writerow([id, row["title"], n, url, row["pdf_sha256"], page["ocr_confidence"],
                                len(text), "texts/" + id + ".txt"])
            encoded = "".join(body).encode("utf-8")
            (texts / (id + ".txt")).write_bytes(encoded)
            summary.append({"id": id, "title": row["title"], "source_url": row["source_url"],
                            "pdf_sha256": row["pdf_sha256"], "pages": len(pages),
                            "pages_with_ocr_text": sum(bool(p["text"].strip()) for p in pages),
                            "transcript": "texts/" + id + ".txt",
                            "transcript_sha256": hashlib.sha256(encoded).hexdigest()})
    index = {"engine": "tesseract.js 7.0.0 (CPU WebAssembly, Croatian)",
             "model_sha256": "9e515d9832ce259dbab550b1cc6b998f8b929faf2edacaaca981b05adb130571",
             "scope": "Physical PDF pages, including neighboring publications; uncorrected machine text",
             "physical_pages": len(jobs), "records": summary}
    (OUTPUT / "index.json").write_bytes((json.dumps(index, ensure_ascii=False, indent=2) + "\n").encode())
    print(f"Packaged {len(by_id)} PDF transcripts covering {len(jobs)} physical pages")


if __name__ == "__main__":
    main()
