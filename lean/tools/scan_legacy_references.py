"""Replay explicit internal references in bounded, original Gazette HTML editions."""

import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

from check_historical_catalogue import publication_role
from import_statute_texts import BodyLines, HEADING, INLINE_HEADING, PARAGRAPH
from scan_references import INSTRUMENT, ROOT, scan_block


RESULTS = ROOT / "results"
DETAILS = RESULTS / "legacy-references.jsonl.gz"
COVERAGE = RESULTS / "legacy-reference-coverage.json"
WORKSHEET = RESULTS / "legacy-reference-review.tsv"
SIGNATURE = re.compile(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])", re.I)
LAW_HEADING = re.compile(r"^(?:(?:ustavni|kazneni|obiteljski|pomorski|prekršajni|carinski|ovršni|stečajni|opći porezni)\s+)?(?:zakon|zakonik)\b", re.I)
IMPORTED = re.compile(r"\b(?:potvrđivanju|ratifikaciji|preuzimanju|o prihvaćanju članstva|o prestanku zakona)\b", re.I)
AMENDING = re.compile(r"(?:mijenja(?:ju)? se|dodaj[eu] se).{0,110}(?:glasi|glase)\b", re.I)
OTHER_INSTRUMENT = re.compile(r"\b(?:Ustav(?:a|u|om)?|Uredb\w*|Direktiv\w*|Sporazum\w*|Pravilnik\w*|"
                              r"Konvencij\w*|Statut\w*|Poslovnik\w*|Protokol\w*|Povelj\w*)\b|"
                              r"\b(?:posebn\w*|kaznen\w*|drug\w*)\s+zakon\w*\b", re.I)
MARKERS = set('»«„“”"')
STARTS = {'»': '«', '„': '“', '“': '”', '"': '"'}
REVIEW_COLUMNS = ["record_id", "title", "eli", "source_article", "source_paragraph", "target_article",
                  "target_paragraph", "index_result", "target_paragraph_labels", "target_block_count",
                  "source_context", "target_first_block", "occurrence_id"]


class OutsideLayout(ValueError):
    """Reason the statutory body's boundaries or publication identity were not established."""


class GazetteLines(BodyLines):
    def __init__(self):
        super().__init__()
        self.elis = set()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a":
            url = d.get("href", "")
            if re.fullmatch(r"https://narodne-novine\.nn\.hr/eli/sluzbeni/\d+/\d+[a-zA-Z]?/\d+", url):
                self.elis.add(url)
        if tag == "meta" and d.get("typeof") == "http://data.europa.eu/eli/ontology#LegalResource":
            self.elis.add(d.get("about"))
        super().handle_starttag(tag, attrs)


def bounded_blocks(raw, record, articles):
    page = GazetteLines()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    page.line()
    if page.elis != {record["eli"]}:
        raise OutsideLayout("missing_or_multiple_publication_eli")
    before_first = []
    seen = []
    blocks = {}
    article = paragraph = None
    for i, line in enumerate(page.lines):
        inline = INLINE_HEADING.match(line)
        heading = HEADING.fullmatch(inline[1] if inline else line)
        if heading:
            article = str(int(heading[1])) + (heading[2] or "").lower()
            if article in blocks:
                raise OutsideLayout("duplicate_article_label")
            seen.append({"number": article, "paragraphs": []})
            blocks[article] = []
            paragraph = None
            if not inline:
                continue
            line = line[inline.end():]
        elif article is None:
            before_first.append(line)
            continue
        elif SIGNATURE.match(line):
            if not re.search(r"\bSABOR(?:A|U)?\b", " ".join(page.lines[i:i+15]), re.I):
                raise OutsideLayout("unconfirmed_parliamentary_signature")
            break
        if marker := PARAGRAPH.match(line):
            paragraph = marker[1]
            seen[-1]["paragraphs"].append(paragraph)
        blocks[article].append((paragraph, line))
    else:
        raise OutsideLayout("no_signature_after_article_body")
    if not any(LAW_HEADING.match(line) for line in before_first[-30:]):
        raise OutsideLayout("no_identifiable_law_heading_before_first_article")
    if not seen or seen[0]["number"] != "1" or seen != articles:
        raise OutsideLayout("source_article_or_paragraph_sequence_differs")
    if not all(blocks.values()):
        raise OutsideLayout("empty_article")
    if not re.search(r"\bstupa\s+na\s+snagu\b", " ".join(t for _, t in blocks[article]), re.I):
        raise OutsideLayout("no_commencement_formula_in_last_article")
    if any(AMENDING.search(t) for items in blocks.values() for _, t in items):
        raise OutsideLayout("embedded_legislative_amendment_wording")
    return blocks


def quote_bounds(text, stack):
    """Cross-block quote state. Hold the full line for review whenever it touches a quotation."""
    touched = bool(stack)
    for ch in text:
        if ch not in MARKERS:
            continue
        touched = True
        if stack and ch == stack[-1]:
            stack.pop()
        elif ch in STARTS:
            stack.append(STARTS[ch])
        elif ch in {"«", "”"}:
            # Some old editions reverse guillemets. Ambiguous opening stays excluded.
            stack.append("»" if ch == "«" else "“")
    return touched


def scan_edition(record, articles, raw):
    blocks = bounded_blocks(raw, record, articles)
    inventory = {a["number"]: a["paragraphs"] for a in articles}
    key = "-".join(record["eli"].split("/sluzbeni/")[1].split("/"))
    occurrences = []
    review_rows = []
    quotes = []
    for article, items in blocks.items():
        for position, (paragraph, text) in enumerate(items, start=1):
            quoted = quote_bounds(text, quotes)
            # Standalone captions preceding the next article can follow the previous normal block.
            reason = ("quoted_or_quote_state_uncertain" if quoted else
                      "named_instrument_in_source_block" if INSTRUMENT.search(text) or OTHER_INSTRUMENT.search(text) else
                      "possible_caption_or_incomplete_line" if not PARAGRAPH.match(text)
                      and not re.search(r"[.!?;:]$", text) else None)
            for occ in scan_block(key, article, paragraph, position, text, inventory):
                if reason and occ["status"] != "review":
                    occ.update(status="review", reason=reason, target=None)
                occurrences.append(occ)
                if occ["status"].startswith("missing_"):
                    target = occ["target"]
                    target_lines = blocks.get(target["article"], [])
                    start, end = occ["start"], occ["end"]
                    context = text[max(0, start-85):start] + "⟦" + text[start:end] + "⟧" + text[end:end+85]
                    review_rows.append([record["id"], record["title"], record["eli"], article, paragraph,
                                        target["article"], target["paragraph"], occ["status"],
                                        ",".join(inventory.get(target["article"], [])), len(target_lines), context,
                                        target_lines[0][1][:170] if target_lines else "", occ["id"]])
    return occurrences, review_rows, sum(map(len, blocks.values()))


def export_input(path):
    with gzip.open(DETAILS, "rt", encoding="utf-8") as src, path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        for row in map(json.loads, src):
            for occ in row["occurrences"]:
                if occ["status"] != "review":
                    writer.writerow([row["id"], occ["id"], occ["source"]["article"], occ["source"]["paragraph"],
                                     occ["target"]["article"], occ["target"]["paragraph"], occ["status"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--lean-input", type=Path, help="export existing results in the seven-column replay format")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.lean_input:
        export_input(args.lean_input)
        return
    if not args.archive:
        parser.error("--archive is required")
    data = ROOT / "data/statutes"
    records = {r["id"]: r for r in json.loads((data / "manifest.json").read_bytes())["records"]}
    with gzip.open(data / "articles.jsonl.gz", "rt", encoding="utf-8") as stream:
        indexes = {r["id"]: r["articles"] for r in map(json.loads, stream)}
    original = json.loads((RESULTS / "national-reference-coverage.json").read_bytes())
    coverage, details = [], []
    sheet = io.StringIO(newline="")
    writer = csv.writer(sheet, delimiter="\t", lineterminator="\n")
    writer.writerow(REVIEW_COLUMNS)
    with ZipFile(args.archive) as source:
        for previous in original:
            if previous["coverage"] != "layout_requires_review":
                continue
            rec = records[previous["id"]]
            row = {k: rec[k] for k in ("id", "eli", "title", "html_sha256")}
            coverage.append(row)
            try:
                if (rec["index_status"] != "indexed_article_sequence" or rec["title_form_review"]
                        or publication_role(rec["title"]) != "possible_base" or IMPORTED.search(rec["title"])):
                    raise OutsideLayout("other_or_imported_instrument")
                raw = source.read("documents/" + row["html_sha256"] + ".html")
                if sha256(raw).hexdigest() != row["html_sha256"]:
                    raise ValueError(f"{row['id']}: HTML hash mismatch")
                occurrences, reviews, count = scan_edition(rec, indexes[row["id"]], raw)
            except OutsideLayout as exc:
                row.update(coverage="excluded", reason=str(exc))
                continue
            row.update(coverage="scanned", article_count=len(indexes[row["id"]]), block_count=count,
                       counts=dict(Counter(o["status"] for o in occurrences)))
            details.append({"id": row["id"], "eli": row["eli"], "occurrences": occurrences})
            writer.writerows(reviews)
    raw = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in details).encode()
    description = (json.dumps(coverage, ensure_ascii=False, indent=1) + "\n").encode()
    worksheet = sheet.getvalue().encode("utf-8-sig")
    if args.check:
        if gzip.decompress(DETAILS.read_bytes()) != raw or COVERAGE.read_bytes() != description or WORKSHEET.read_bytes() != worksheet:
            raise SystemExit("Legacy source or results differ")
    else:
        DETAILS.write_bytes(gzip.compress(raw, mtime=0))
        COVERAGE.write_bytes(description)
        WORKSHEET.write_bytes(worksheet)
    print(Counter(r.get("reason", "scanned") for r in coverage))
    print(sum((Counter(r.get("counts", {})) for r in coverage), Counter()))


if __name__ == "__main__":
    main()
