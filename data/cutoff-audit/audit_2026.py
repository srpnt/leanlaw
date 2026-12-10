"""Reconcile the 2026 NN base-statute cohort with the saved government status query."""

import argparse
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import time
import unicodedata
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from import_gazette import Publication


def norm(s):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", s).casefold()))


def records(annual, register):
    with annual.open(encoding="utf-8-sig", newline="") as stream:
        rows = [r for r in csv.DictReader(stream, delimiter="\t")
                if r["Vrsta dokumenta"] == "zakon" and int(r["Izdanje"].split("/")[0].split()[1]) <= 142]
    pages = sorted(register.glob("status-page-??.json"))
    results = {}
    total = set()
    for path in pages:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        total.add(data["meta"]["total"])
        for rec in data["data"]:
            if rec["id"] in results:
                raise ValueError(f"duplicate register id {rec['id']}")
            results[rec["id"]] = rec["title"]
    if total != {len(results)}:
        raise ValueError("incomplete register snapshot")
    for row in rows:
        title = row["Naziv dokumenta"]
        if re.match(r"^(?:Ispravak|Zakon o (?:izmjen|dopun))", title, re.I):
            continue
        issue = int(row["Izdanje"].split("/")[0].split()[1])
        matches = []
        for rid, registered in results.items():
            m = re.fullmatch(r"(.+) \(NN (\d+)/(\d{4})\)", registered)
            if m and norm(m[1]) == norm(title):
                matches.append({"id": rid, "issue": int(m[2]), "year": int(m[3])})
        yield dict(id=f"2026-{issue}-{row['Broj dokumenta']}", title=title, eli=row["Poveznica"],
                   register_same_publication=[r["id"] for r in matches if r["year"] == 2026 and r["issue"] == issue],
                   register_other_editions=[r for r in matches if not (r["year"] == 2026 and r["issue"] == issue)])


def read_article_blocks(raw, eli):
    page = Publication()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    if page.eli != eli:
        raise ValueError(f"unexpected ELI for {eli}")
    publication = page.single(eli, "date_publication")
    parts = {}
    article = None
    for classes, content in page.blocks:
        heading = re.fullmatch(r"Članak\s+(\d+[a-z]?)\.", content)
        if heading:
            article = heading[1]
            parts.setdefault(article, [])
        elif article and content.casefold().startswith("klasa:"):
            break
        elif article and content:
            parts[article].append(content)
    return publication, parts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--annual", type=Path, required=True)
    p.add_argument("--register", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--inspect", action="store_true")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if args.fetch:
        args.cache.mkdir(parents=True, exist_ok=True)
    findings = []
    cohort = list(records(args.annual, args.register))
    for r in cohort:
        dst = args.cache / (r["id"] + ".html")
        if not dst.exists() and args.fetch:
            time.sleep(1.7)
            req = Request(r["eli"], headers={"User-Agent": "Croatian-law-pilot/0.1 (cutoff audit)"})
            with urlopen(req, timeout=30) as reply:
                raw = reply.read()
                canonical = reply.geturl()
            read_article_blocks(raw, r["eli"])
            dst.with_suffix(".url").write_text(canonical, encoding="utf-8")
            dst.write_bytes(raw)
        raw = dst.read_bytes()
        published, articles = read_article_blocks(raw, r["eli"])
        pdf_hash = None
        if not articles:
            path = dst.with_suffix(".pdf")
            if not path.exists() and args.fetch:
                time.sleep(1.7)
                with urlopen(r["eli"] + "/pdf", timeout=30) as reply:
                    pdf = reply.read()
                    pdf_url = reply.geturl()
                if not pdf.startswith(b"%PDF-"):
                    raise ValueError(f"{r['id']}: missing gazette PDF")
                path.write_bytes(pdf)
                path.with_suffix(".pdf.url").write_text(pdf_url, encoding="utf-8")
            pdf_hash = sha256(path.read_bytes()).hexdigest()
        if args.inspect:
            print(r["id"],published)
            if not articles:
                print("PDF manual review:",r["eli"]+"/pdf",pdf_hash)
                continue
            print(next(reversed(articles)), " ".join(next(reversed(articles.values()))))
            for n, blocks in articles.items():
                for block in blocks:
                    if re.search(r"(?:prestaje|prestaju)\s+(?:važiti|važiti i|važiti odredbe)\s+Zakon", block, re.I):
                        print("REPEAL",n,block[:450])
            continue
        notes = json.loads((HERE / "commencement.json").read_text("utf-8"))[r["id"]]
        n = notes["commencement_article"]
        if articles:
            body = " ".join(articles[n])
            if not re.search(r"stupa(?:ju)? na snagu", body, re.I):
                raise ValueError(f"{r['id']}: commencement language absent from Article {n}")
            if sha256(body.encode()).hexdigest() != notes["article_text_sha256"]:
                raise ValueError(f"{r['id']}: commencement passage changed")
        elif pdf_hash != notes["reviewed_pdf_sha256"]:
            raise ValueError(f"{r['id']}: reviewed PDF changed")
        findings.append({**r, "published": published, "html_sha256": sha256(raw).hexdigest(), **notes})
    if args.inspect:
        return
    by_eli = {r["eli"]: r for r in findings}
    for row in json.loads((HERE / "exceptions.json").read_text("utf-8")):
        source = by_eli[row["evidence_eli"]]
        raw = (args.cache / (source["id"] + ".html")).read_bytes()
        _, blocks = read_article_blocks(raw, source["eli"])
        body = " ".join(blocks[row["evidence_article"]])
        if sha256(body.encode()).hexdigest() != row["evidence_article_sha256"]:
            raise ValueError(f"{row['register_id']}: source for status exception changed")
        if row["event_date"] != source["general_commencement"]:
            raise ValueError(f"{row['register_id']}: event date differs from general commencement")
    output = {"as_of":"2026-12-10","last_issue":"NN 142/2026","records":findings}
    encoded = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    saved = HERE / "audit-2026.json"
    if args.check:
        if saved.read_text("utf-8") != encoded:
            raise ValueError("published audit differs from current inputs")
    else:
        saved.write_bytes(encoded.encode("utf-8"))
    print(f"{len(findings)} gazette base publications compared to the dated government snapshot")


if __name__ == "__main__":
    main()
