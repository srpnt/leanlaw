"""Draw the random paragraph sample for the double reading, and estimate prevalence from it.

    python3 tools/sample_paragraphs.py draw --db ../gazette-base/narodne-novine.sqlite   # writes sample/sample-200.csv
    python3 tools/sample_paragraphs.py estimate sample/reader-a.tsv sample/reader-b.tsv  # after two readings

Mechanical checks find only what they are built to find, so their counts are a floor. To estimate
how many paragraphs of the law in force contain an error of any kind, two people read the same
random sample independently (sample/INSTRUCTIONS.md), disagreements are adjudicated, and the share
with an error is projected onto all paragraphs with references, with a Wilson 95% interval.
Method after dvns-law (Italy). The seed is fixed, so the sample is reproducible.
"""
import csv
import math
import random
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261210
N = 200
REF = re.compile(r"\b(članka|članku|članak|članaka|stavka|stavku|stavaka|točke|točki|Zakona|zakona|Uredbe|propisa)\b")


def paragraphs(body):
    body = body.replace("\u00ad", "")
    heads = list(re.finditer(r"(?m)^\s*#*\s*Članak\s+(\d+[a-z]?)\.\s*$", body))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        text = body[h.end():end].strip()
        parts = re.split(r"(?m)^\s*\((\d+)\)\s+", text)
        if len(parts) > 1:
            for k in range(1, len(parts) - 1, 2):
                yield h.group(1), parts[k], re.sub(r"\s+", " ", parts[k + 1]).strip()
        elif text:
            yield h.group(1), "", re.sub(r"\s+", " ", text).strip()


def draw(db):
    status = list(csv.DictReader(open(ROOT / "data/national/status-at-cutoff.tsv", encoding="utf-8-sig"), delimiter="\t"))
    in_force = sorted({r["publication_or_source"] for r in status
                       if r["cutoff_evidence_class"].startswith("Listed current")
                       and r["publication_or_source"].startswith("https://narodne-novine.nn.hr/eli/sluzbeni/")})
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    pool = []
    for eli in in_force:
        row = con.execute("SELECT title, body FROM reading WHERE eli=? AND coverage='text'", (eli,)).fetchone()
        if not row or not row[1]:
            continue
        for art, par, text in paragraphs(row[1]):
            if REF.search(text) and len(text) < 4000:
                pool.append((eli, row[0], art, par, text))
    rng = random.Random(SEED)
    sample = rng.sample(pool, N)
    out = ROOT / "sample/sample-200.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sample_id", "eli", "title", "article", "paragraph", "text"])
        for i, s in enumerate(sample):
            w.writerow([f"s{i:03}", *s])
    (ROOT / "sample/pool.txt").write_text(f"statutes in force with text: {len(in_force)}\n"
                                          f"paragraphs with a reference: {len(pool)}\nseed: {SEED}\n", encoding="utf-8")
    print(f"pool {len(pool)} paragraphs with references in {len(in_force)} statutes in force; wrote {out}")


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def estimate(a_path, b_path):
    read = lambda p: {r["sample_id"]: r["verdict"] for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")}
    a, b = read(a_path), read(b_path)
    ids = sorted(set(a) | set(b))
    err = lambda v: v not in ("ok", "", None)
    agree = sum(err(a.get(i, "ok")) == err(b.get(i, "ok")) for i in ids) / max(len(ids), 1)
    both = sum(err(a.get(i, "ok")) and err(b.get(i, "ok")) for i in ids)
    pool = int(re.search(r"paragraphs with a reference: (\d+)", (ROOT / "sample/pool.txt").read_text()).group(1))
    lo, hi = wilson(both, N)
    print(f"errors confirmed by both readers: {both}/{N} ({both / N:.1%}); raw agreement {agree:.1%}")
    print(f"projected onto {pool:,} paragraphs: {round(both / N * pool):,} (95% interval {round(lo * pool):,}–{round(hi * pool):,})")
    print("disagreements to adjudicate:", [i for i in ids if err(a.get(i, "ok")) != err(b.get(i, "ok"))])


if __name__ == "__main__":
    if sys.argv[1:2] == ["draw"]:
        draw(sys.argv[sys.argv.index("--db") + 1])
    elif sys.argv[1:2] == ["estimate"]:
        estimate(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
