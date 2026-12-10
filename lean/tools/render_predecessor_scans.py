"""Render the state archive PDFs to local grayscale images for optional OCR."""

import argparse
import hashlib
import json
from pathlib import Path

import pypdfium2 as pdfium


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="directory with archive-REGISTER_ID.pdf files")
    parser.add_argument("images", type=Path, help="working directory for renderings and jobs.json")
    args = parser.parse_args()
    args.images.mkdir(parents=True, exist_ok=True)
    jobs = []
    records = json.loads((ROOT / "data/statutes/manifest.json").read_text("utf-8"))["records"]
    for r in records:
        if r["mapping"] != "outside_nn_annual_index":
            continue
        path = args.cache / f"archive-{r['id']}.pdf"
        if hashlib.sha256(path.read_bytes()).hexdigest() != r["pdf_sha256"]:
            raise ValueError(f"{path}: wrong source bytes")
        document = pdfium.PdfDocument(str(path))
        for i in range(len(document)):
            image = args.images / f"{r['id']}-p{i + 1:03d}.png"
            page = document[i]
            scale = min(200 / 72, 2700 / max(page.get_size()))
            bitmap = page.render(scale=scale, grayscale=True)
            bitmap.to_pil().save(image, compress_level=1)
            jobs.append({"id": r["id"], "page": i + 1, "image": image.name, "pdf_sha256": r["pdf_sha256"]})
            bitmap.close()
            page.close()
        document.close()
    (args.images / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    print(f"Rendered {len(jobs)} source pages")


if __name__ == "__main__":
    main()
