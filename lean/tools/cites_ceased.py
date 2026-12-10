"""Citations from a statute in force to a statute no longer in force (dated).

    python3 tools/cites_ceased.py --db ../gazette-base/narodne-novine.sqlite

Reads the cross-statute citations that Lean checks (check_cross_statute,
check_historical_cross_references), the dated status index and the catalogue's cessation dates.
A row is kept when the citing statute is listed in force at the cutoff and the cited statute is not.

* broken_since: the cited statute's cessation date from the Central Catalogue (when recorded).
* born_broken: the citing statute was published after that date, so the citation never worked.
* kind: what the citing article does, read from its text (with --db): `repeal_clause` (it repeals
  the cited statute, which is why the statute is no longer in force), `transitional` (it keeps old
  law alive for pending matters), or `other`. Only `other` rows are candidates for a stale citation.

This is a candidate list. Only the citing provision as originally published is read. A later
amendment may have replaced the citation, and the repealing act may say that references to the old
statute now mean the new one. Lean proves the date comparisons (CroatianLaw/K/Ceased.lean).
"""
import argparse
import re
import csv
import gzip
import json
import sqlite3
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = date(2026, 12, 10)


def export(tool):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "t.tsv"
        subprocess.run([sys.executable, "-B", f"tools/{tool}.py", "--lean-input", str(out)], cwd=ROOT, check=True)
        return [line.split("\t") for line in out.read_text(encoding="utf-8").splitlines() if line]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", help="gazette database, for exact publication dates of the citing statutes")
    a = ap.parse_args()
    status = list(csv.DictReader(open(ROOT / "data/national/status-at-cutoff.tsv", encoding="utf-8-sig"), delimiter="\t"))
    by_id = {}
    for r in status:
        for c in (x.strip() for x in r["catalogue_ids"].split(",")):
            if c:
                by_id.setdefault(c, r)
        by_id.setdefault(r["publication_or_source"], r)
    inactive = {x["id"]: x for x in map(json.loads, gzip.open(ROOT / "data/national/inactive-evidence.jsonl.gz", "rt"))}
    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True) if a.db else None

    def pubdate(eli):
        if con and eli.startswith("https://narodne-novine.nn.hr/eli/"):
            row = con.execute("SELECT publication_date FROM publications WHERE eli=?", (eli,)).fetchone()
            if row and row[0]:
                return row[0]
        return ""

    def article_text(eli, art):
        if not con:
            return ""
        row = con.execute("SELECT body FROM reading WHERE eli=?", (eli,)).fetchone()
        if not row or not row[0]:
            return ""
        body = row[0].replace("\u00ad", "")
        heads = list(re.finditer(r"(?m)^\s*#*\s*Član(?:ak)?\s+(\d+[a-z]?)\.", body))
        for i, h in enumerate(heads):
            if h.group(1) == art:
                end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
                return re.sub(r"\s+", " ", body[h.end():end]).strip()
        return ""

    def kind_of(text):
        low = text.lower()
        if re.search(r"prestaj[eu] važiti|stavlja(?:ju)? se izvan snage|prestaj[eu] se primjenjivati", low):
            return "repeal_clause"
        if re.search(r"dovršit će se|započet[aiou]? (?:po|prema)|do stupanja na snagu|do donošenja|"
                     r"nastavlja(?:ju)? (?:s radom|primjenjivati)|ostaj[eu] na snazi|primjenjivat će se", low):
            return "transitional"
        return "other" if text else "unread"

    def cessation(rec):
        dates = []
        for c in (x.strip() for x in rec["catalogue_ids"].split(",")):
            for note in inactive.get(c, {}).get("cessation", []):
                if note.get("role") == "cessation" and note.get("single_unqualified_date"):
                    dates += note["dates"]
        return min(dates) if dates else ""

    rows = export("check_cross_statute") + export("check_historical_cross_references")
    out = []
    for s, sa, sp, t, ta, tp, finding in rows:
        src, dst = by_id.get(s), by_id.get(t)
        if not src or not dst:
            continue
        if not src["cutoff_evidence_class"].startswith("Listed current"):
            continue
        if not dst["cutoff_evidence_class"].startswith(("Catalogue cessation", "Documented repeal")):
            continue
        ceased = cessation(dst)
        published = pubdate(src["publication_or_source"])
        years = round((CUTOFF - date.fromisoformat(ceased)).days / 365.25, 1) if ceased else ""
        text = article_text(src["publication_or_source"], sa)
        out.append(dict(kind=kind_of(text), source=src["publication_or_source"], source_title=src["title"], source_published=published,
                        source_article=sa, source_paragraph=sp, target=dst["publication_or_source"],
                        target_title=dst["title"], target_class=dst["cutoff_evidence_class"],
                        target_article=ta, target_paragraph=tp, address_finding=finding,
                        target_ceased=ceased, years_broken=years,
                        born_broken=bool(ceased and published and published > ceased),
                        article_text=text[:600]))
    out.sort(key=lambda r: (r["source"], r["source_article"], r["target"]))
    path = ROOT / "results/cites-ceased.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", *out[0].keys()], lineterminator="\n")
        w.writeheader()
        for i, r in enumerate(out):
            w.writerow({"id": f"cc-{i:04}", **r})

    def dmy(iso):
        y, m, d = map(int, iso.split("-"))
        return f"{d} {m} {y}"
    lines = ["-- Generated by tools/cites_ceased.py. Do not edit.", "import CroatianLaw.TextRules", "",
             "namespace CroatianLaw.K.Ceased", "open CroatianLaw.TextRules", ""]
    for i, r in enumerate(out):
        if not r["target_ceased"]:
            continue
        rel = "before" if r["born_broken"] else None
        lines.append(f"/-- cc-{i:04}: {r['source']} čl. {r['source_article']} → {r['target']} (prestao {r['target_ceased']}) -/")
        stmt = f"before {dmy(r['target_ceased'])} 10 12 2026 = true"
        if rel:
            stmt += f" ∧ before {dmy(r['target_ceased'])} {dmy(r['source_published'])} = true"
        lines.append(f"theorem cc_{i:04} : {stmt} := by decide +kernel")
    lines += ["", "end CroatianLaw.K.Ceased", ""]
    (ROOT / "CroatianLaw/K/Ceased.lean").write_text("\n".join(lines), encoding="utf-8")
    dated = [r for r in out if r["years_broken"] != ""]
    from collections import Counter
    summary = {"rows": len(out), "by_kind": dict(Counter(r["kind"] for r in out)), "dated": len(dated),
               "born_broken": sum(r["born_broken"] for r in out),
               "born_broken_other": sum(r["born_broken"] and r["kind"] == "other" for r in out),
               "citing_statutes": len({r["source"] for r in out}), "cited_statutes": len({r["target"] for r in out}),
               "median_years_broken": sorted(r["years_broken"] for r in dated)[len(dated) // 2] if dated else None}
    (ROOT / "results/cites-ceased.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
