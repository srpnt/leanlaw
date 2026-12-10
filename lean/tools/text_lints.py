"""Mechanical text checks over the full text of every statute (zakon) in the gazette database.

    python3 tools/text_lints.py --db ../gazette-base/narodne-novine.sqlite

Three classes, modelled on dvns-law (Italy):

Scope: every official-part (SL) publication with readable text. Impossible dates are reported for
all of them (cohort `statute` or `other`); repeated words and passed deadlines for statutes only.
Corrections ("Ispravak …") are skipped because they quote the error they correct, and
consolidated texts ("pročišćeni tekst") because they republish earlier wording.

* impossible_date: a calendar date that does not exist ("31. travnja 2005.", "29. veljače 2023.").
  The calendar rule is proved per finding in Lean (CroatianLaw/K/Text.lean).
* repeated_word: the same word twice in a row ("iz iz", "ovoga ovoga"). Mechanical only.
* deadline_passed: a duty with a deadline ("dužni su … najkasnije do 31. prosinca 2019.") that
  had already passed on the publication date. Lean proves only the date comparison. Whether
  the sentence really sets a duty is a reading question; precision is measured on a judged sample.

Outputs results/text/<class>.csv (with body checksum and context), results/text/summary.json,
and the generated Lean file CroatianLaw/K/Text.lean. The database is not in the repository; the
outputs are, so the Lean build and CI do not need it.
"""
import argparse
import csv
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MONTHS = ["siječnja", "veljače", "ožujka", "travnja", "svibnja", "lipnja", "srpnja", "kolovoza",
          "rujna", "listopada", "studenoga|studenog", "prosinca"]
MONTH_RE = "|".join(f"(?:{m})" for m in MONTHS)
DATE = re.compile(rf"\b([0-3]?\d)\.\s*({MONTH_RE})\s+((?:19|20)\d\d)\.", re.I)
WORD_REP = re.compile(r"(?<![\w.-])([^\W\d_]{2,})[ \t]+\1(?![\w-])", re.I)
DUTY = re.compile(r"\b(dužn[aiou]?|obvez(?:an|na|ni|no)|mora(?:ju)?|uskladit(?:i|će)|donijet(?:i| će)|"
                  r"podnijet(?:i| će)|dostavit(?:i| će)|izradit(?:i| će)|osigurat(?:i| će)|provest(?:i| će))\b", re.I)
DEADLINE = re.compile(rf"\b(najkasnije do|u roku do|do)\s+([0-3]?\d)\.\s*({MONTH_RE})\s+((?:19|20)\d\d)\.", re.I)
# Repeats that are correct Croatian or a known source artefact, not drafting slips.
REPEAT_OK = {"ili", "bilo", "što", "kako", "koliko", "to", "da", "se", "sl", "ex", "tzv", "dr", "br", "st", "čl", "toč"}


def table_like(line, body, m):
    """Column headers and table rows repeat words by layout, not by a drafting slip."""
    if "|" in line or "___" in line or "..." in line:
        return True
    if len(re.findall(r"\d", line)) >= 6 or len(line.split()) <= 4:
        return True   # numeric rows, or a short line that is a table cell or heading
    if len(re.findall(r"\d", body[max(0, m.start() - 60):m.end() + 60])) >= 8:
        return True
    if len(WORD_REP.findall(line)) >= 2:   # several repeated pairs on one line = a laid-out table
        return True
    after = body[m.end():m.end() + 30].split()
    return bool(after) and after[0].lower() == m.group(1).lower()   # a word three times in a row


def binomial(a, b):
    """Latin species names (Dentex dentex, Capreolus capreolus) repeat the genus in lower case."""
    return a[:1].isupper() and b[:1].islower()


def month_no(name):
    name = name.lower()
    for i, m in enumerate(MONTHS, 1):
        if name in m.split("|"):
            return i
    raise ValueError(name)


def leap(y):
    return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0


def days_in(m, y):
    return 29 if m == 2 and leap(y) else 28 if m == 2 else 30 if m in (4, 6, 9, 11) else 31


def ctx(text, a, b, w=110):
    return re.sub(r"\s+", " ", text[max(0, a - w):a] + "⟦" + text[a:b] + "⟧" + text[b:b + w]).strip()


def article_at(text, pos):
    m = None
    for m in re.finditer(r"(?m)^\s*#*\s*Članak\s+(\d+[a-z]?)\.", text[:pos]):
        pass
    return m.group(1) if m else ""


def scan(db):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = con.execute("""SELECT eli, title, document_type, publication_date, body_sha256, body FROM reading
                          WHERE series='SL' AND coverage='text' AND body IS NOT NULL
                          ORDER BY year, issue, CAST(item AS INTEGER)""").fetchall()
    out = {"impossible_date": [], "repeated_word": [], "deadline_passed": []}
    for eli, title, dtype, pub, sha, body in rows:
        low = title.lower()
        if low.lstrip().startswith("ispravak") or "pročišćen" in low or "prečišćen" in low:
            continue  # corrections quote the error; consolidated texts republish earlier text
        body = body.replace("\u00ad", "")
        cohort = "statute" if dtype == "zakon" else "other"
        for m in DATE.finditer(body):
            d, mo, y = int(m.group(1)), month_no(m.group(2)), int(m.group(3))
            if not 1 <= d <= days_in(mo, y):
                out["impossible_date"].append(dict(cohort=cohort, document_type=dtype, eli=eli, title=title, published=pub, body_sha256=sha,
                                                   article=article_at(body, m.start()), day=d, month=mo, year=y,
                                                   match=m.group(0), context=ctx(body, m.start(), m.end())))
        for m in WORD_REP.finditer(body):
            w = m.group(1)
            line = body[body.rfind("\n", 0, m.start()) + 1: body.find("\n", m.end())]
            second = m.group(0).split()[-1]
            if (cohort != "statute" or w.lower() in REPEAT_OK or w.isupper() or w != second
                    or w.lower() == "predsjednik" or table_like(line, body, m)):
                continue  # statutes only; same case only (case changes are headings, tables, species names)
            out["repeated_word"].append(dict(cohort=cohort, document_type=dtype, eli=eli, title=title, published=pub, body_sha256=sha,
                                             article=article_at(body, m.start()), word=w,
                                             match=m.group(0), context=ctx(body, m.start(), m.end())))
        if pub and cohort == "statute":
            py, pm, pd = map(int, pub.split("-"))
            for m in DEADLINE.finditer(body):
                d, mo, y = int(m.group(2)), month_no(m.group(3)), int(m.group(4))
                if not 1 <= d <= days_in(mo, y) or (y, mo, d) >= (py, pm, pd):
                    continue
                sentence_start = max(body.rfind(".\n", 0, m.start()), body.rfind(". ", 0, m.start() - 1), 0)
                before = body[sentence_start:m.start()]
                after = body[m.end():m.end() + 60]
                if not DUTY.search(before) or re.match(r"\s*(godine\s*)?(primjenjuj|važi|vrijed)", after):
                    continue
                out["deadline_passed"].append(dict(cohort=cohort, document_type=dtype, eli=eli, title=title, published=pub, body_sha256=sha,
                                                   article=article_at(body, m.start()), day=d, month=mo, year=y,
                                                   pub_year=py, pub_month=pm, pub_day=pd,
                                                   match=m.group(0), context=ctx(body, m.start(), m.end())))
    return len(rows), out


def lean(out):
    lines = ["-- Generated by tools/text_lints.py. Do not edit.", "import CroatianLaw.TextRules", "",
             "namespace CroatianLaw.K.Text", "open CroatianLaw.TextRules", ""]
    for i, r in enumerate(out["impossible_date"]):
        lines.append(f"/-- {r['eli']} čl. {r['article'] or '?'}: {r['match']} -/")
        lines.append(f"theorem date_{i:04} : validDate {r['day']} {r['month']} {r['year']} = false := by decide +kernel")
    for i, r in enumerate(out["deadline_passed"]):
        lines.append(f"/-- {r['eli']} čl. {r['article'] or '?'}: {r['match']} (objavljeno {r['published']}) -/")
        lines.append(f"theorem deadline_{i:04} : validDate {r['day']} {r['month']} {r['year']} = true ∧ "
                     f"before {r['day']} {r['month']} {r['year']} {r['pub_day']} {r['pub_month']} {r['pub_year']} = true := by decide +kernel")
    lines += ["", "end CroatianLaw.K.Text", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    a = ap.parse_args()
    n, out = scan(a.db)
    d = ROOT / "results/text"
    d.mkdir(parents=True, exist_ok=True)
    for k, rows in out.items():
        with (d / f"{k}.csv").open("w", newline="", encoding="utf-8") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=["id", *rows[0].keys()], lineterminator="\n")
                w.writeheader()
                for i, r in enumerate(rows):
                    w.writerow({"id": f"{k[:4]}-{i:04}", **r})
    summary = {"publications_scanned": n, **{k: dict(Counter(r["cohort"] for r in v)) for k, v in out.items()},
               "repeated_word_top": Counter(r["word"].lower() for r in out["repeated_word"]).most_common(15)}
    (d / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "CroatianLaw/K/Text.lean").write_text(lean(out), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
