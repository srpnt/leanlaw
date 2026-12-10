"""Cache and index as-published gazette texts referenced by the national catalogue."""

import argparse
from collections import defaultdict
import csv
from datetime import date
import hashlib
import gzip
from html import unescape
from html.parser import HTMLParser
from io import StringIO
import http.client
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import time
import unicodedata
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile

from import_gazette import Publication, write_atomic


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "statutes"
HOST = "narodne-novine.nn.hr"
BASE = "https://" + HOST
INPUT_FIELDS = ("id", "record_url", "title", "gazette", "year", "issue",
                "title_marks_inactive", "title_form_review", "eli", "publication_title",
                "publication_type", "mapping", "catalogue_source", "conflicting_elis")
FILE_SUFFIX = {"html": ".html", "pdf": ".pdf", "print_html": ".print.html"}


def title_key(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFC", text).casefold())


def annual_records(directory):
    by_title = defaultdict(list)
    by_item = {}
    for path in sorted(directory.glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                issue = re.fullmatch(r"NN (\d+)/(\d+)", row["Izdanje"])
                eli = row["Poveznica"].strip()
                if not issue or not eli.startswith(BASE + "/eli/sluzbeni/"):
                    continue
                key = (int(issue[2]), int(issue[1]))
                entry = {"eli": eli, "publication_title": row["Naziv dokumenta"],
                         "publication_type": row["Vrsta dokumenta"]}
                by_title[key + (title_key(row["Naziv dokumenta"]),)].append(entry)
                by_item[key + (eli.rsplit("/", 1)[-1],)] = entry
    return by_title, by_item


class GazetteClient:
    """Single connection and shared pacing for every request, including redirects."""

    def __init__(self):
        self.connection = None
        self.next_request = 0.0
        self.months = {}

    def get(self, url):
        for attempt in range(3):
            target = urlsplit(url)
            if target.scheme != "https" or target.netloc != HOST:
                raise ValueError(f"Unrecognized publication host: {target.netloc}")
            time.sleep(max(0.0, self.next_request - time.monotonic()))
            self.next_request = time.monotonic() + 0.72
            if self.connection is None:
                self.connection = http.client.HTTPSConnection(HOST, timeout=30)
            try:
                self.connection.request("GET", target.path, headers={"User-Agent": "lean-croatian-law/0.1"})
                response = self.connection.getresponse()
                raw = response.read()
                if response.status in (301, 302, 307, 308):
                    return self.get(urljoin(url, response.headers["Location"]))
                if response.status == 200:
                    return url, raw
                if response.status not in (429, 500, 502, 503, 504):
                    raise ValueError(f"HTTP {response.status}")
                retry_after = response.getheader("Retry-After", "")
                time.sleep(int(retry_after) if retry_after.isdecimal() else 2 ** (attempt + 1))
            except (OSError, http.client.HTTPException):
                if attempt == 2:
                    raise
            self.connection.close()
            self.connection = None
        raise ValueError("Transient failure after three attempts")

    def url(self, eli):
        year, issue, item = eli.rsplit("/", 3)[1:]
        month = self.months.get((year, issue))
        return f"{BASE}/clanci/sluzbeni/{year}_{month}_{issue}_{item}.html" if month else eli

    def learn(self, url):
        m = re.fullmatch(r"https://narodne-novine\.nn\.hr/clanci/sluzbeni/(\d{4})_(\d{2})_(\d+)_[^/]+\.html", url)
        if m:
            self.months[(m[1], m[3])] = m[2]


def mapping(records, annual, details):
    by_title, by_item = annual
    reviews = json.loads((DATA / "mapping-review.json").read_text("utf-8"))
    result = []
    for r in records:
        row = {k: r[k] for k in ("id", "record_url", "title", "gazette", "year", "issue",
                                  "title_marks_inactive", "title_form_review")}
        result.append(row)
        key = (r["year"], r["issue"])
        physical = []
        detail = details / (r["id"] + ".json") if details else None
        if detail and detail.exists():
            payload = json.loads(detail.read_text(encoding="utf-8-sig"))
            if payload.get("public-file"):
                physical.append(payload["public-file"])
            for field in payload.get("meta", []):
                if field["label"] == "Poveznica na originalni dokument":
                    physical.extend(i["link"] for i in field["data"] if i.get("link"))
        if r["gazette"] != "NN" or not r["year"] or r["year"] < 1990:
            row["mapping"] = "outside_nn_annual_index"
        else:
            hits = by_title.get(key + (title_key(r["title"]),), [])
            if len(hits) == 1:
                row.update(hits[0], mapping="issue_and_title")
            else:
                row["mapping"] = "unmatched" if not hits else "ambiguous_title"
            named = {}
            for link in physical:
                # The catalogue archive often embeds NN's original filename in its path.
                m = re.search(r"/(\d{4})_\d{2}_(\d+)_([\w-]+)\.html?(?:$|[?#])", link, re.I)
                item = m[3] if m and (int(m[1]), int(m[2])) == key else None
                old = re.search(r"/www\.nn\.hr/clanci/sluzbeno/(\d{4})/(\d+)\.htm(?:$|[?#])", link, re.I)
                if not item and old and int(old[1]) == r["year"]:
                    item = str(int(old[2]))
                entry = by_item.get(key + (item,))
                if entry:
                    named[entry["eli"]] = entry
            if len(named) == 1 and not hits:
                row.update(next(iter(named.values())), mapping="catalogue_publication_filename")
            elif named and (len(named) != 1 or row.get("eli") not in named):
                row["conflicting_elis"] = sorted(set(named).union(e["eli"] for e in hits))
                reviewed = reviews.get(r["id"], {})
                if reviewed and reviewed["chosen"] == row.get("eli") and set(named) == {reviewed["rejected"]}:
                    row["mapping"] = "reviewed_issue_and_title"
                else:
                    row.pop("eli", None)
                    row["mapping"] = "source_conflict"
        if physical:
            row["catalogue_source"] = physical[0]
    return result


def cache_records(rows, directory, fetch, gazette_cache):
    directory.mkdir(parents=True, exist_ok=True)
    client = GazetteClient()
    previous_urls = {
        r["eli"]: r["url"] for r in json.loads(
            (ROOT / "data/gazette/inventory.json").read_text("utf-8"))["publications"]
    }
    for row in rows:
        original = row.get("catalogue_source", "")
        canonical = re.search(r"(?:narodne-novine\.nn\.hr/)?clanci/sluzbeni/(\d{4}_\d{2}_\d+_[\w-]+\.html)(?:$|[?#])",
                              original, re.I)
        if canonical:
            client.learn(BASE + "/clanci/sluzbeni/" + canonical[1])
    for receipt in directory.glob("*.url"):
        client.learn(receipt.read_text("utf-8"))
    failures = {}
    for n, row in enumerate(rows, 1):
        if "eli" not in row:
            continue
        stem = "-".join(row["eli"].rsplit("/", 3)[1:])
        if not re.fullmatch(r"\d{4}-\d+-[\w-]+", stem):
            raise ValueError(f"Unexpected ELI: {row['eli']}")
        source = directory / (stem + ".html")
        receipt = directory / (stem + ".url")
        if source.exists() and receipt.exists():
            continue
        old = gazette_cache / source.name if gazette_cache else None
        try:
            if old and old.is_file() and row["eli"] in previous_urls:
                raw = old.read_bytes()
                actual = previous_urls[row["eli"]]
            else:
                if not fetch:
                    continue
                actual, raw = client.get(client.url(row["eli"]))
            if row["eli"].encode() not in raw or len(raw) < 400:
                raise ValueError("downloaded page lacks expected ELI")
            write_atomic(source, raw)
            write_atomic(receipt, actual.encode("utf-8"))
            client.learn(actual)
        except (OSError, ValueError, http.client.HTTPException) as exc:
            failures[row["id"]] = str(exc)
        if n % 50 == 0:
            print(f"Processed {n}/{len(rows)} catalogue rows", flush=True)
    return failures


def cache_archives(rows, directory):
    """Fetch originals linked by the government catalogue when NN has no matching ELI."""
    for row in rows:
        url = row.get("catalogue_source", "")
        address = urlsplit(url)
        if ("eli" in row or address.scheme != "https" or address.hostname != "sredisnjikatalogrh.gov.hr"
                or not address.path.startswith("/indigo/")):
            continue
        prefix = directory / ("archive-" + row["id"])
        if prefix.with_suffix(".url").exists() and any(prefix.with_suffix(ext).exists() for ext in (".pdf", ".html")):
            continue
        time.sleep(1.6)
        try:
            request = Request(url, headers={"User-Agent": "lean-croatian-law/0.1"})
            with urlopen(request, timeout=30) as reply:
                raw = reply.read()
                actual = reply.geturl()
            if raw[:5] == b"%PDF-":
                suffix = ".pdf"
            elif any(s in raw[:8192].lower() for s in (b"<html", b"<!doctype html")):
                suffix = ".html"
            else:
                raise ValueError("unrecognized archive format")
            write_atomic(prefix.with_suffix(suffix), raw)
            write_atomic(prefix.with_suffix(".url"), actual.encode("utf-8"))
            prefix.with_suffix(".error").unlink(missing_ok=True)
        except (OSError, ValueError, http.client.HTTPException) as exc:
            write_atomic(prefix.with_suffix(".error"), str(exc).encode("utf-8"))


class BodyLines(HTMLParser):
    """Extract visual lines from the gazette body across old and modern HTML layouts."""
    boundaries = {"div", "p", "center", "h1", "h2", "h3", "h4", "h5", "h6", "br",
                  "hr", "li", "tr", "td", "th", "pre", "blockquote", "table"}

    def __init__(self, archived=False):
        super().__init__()
        self.active = archived
        self.depth = 0
        self.hidden = False
        self.lines = []
        self.parts = []

    def line(self):
        s = " ".join("".join(self.parts).replace("\xad", "").split())
        if s:
            self.lines.append(s)
        self.parts.clear()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if not self.active and tag == "div" and "sl-content" in d.get("class", "").split():
            self.active, self.depth = True, 1
        elif self.depth and tag == "div":
            self.depth += 1
        if tag in {"style", "script"}:
            self.hidden = True
        if tag in self.boundaries:
            self.line()

    def handle_endtag(self, tag):
        if tag in self.boundaries:
            self.line()
        if tag in {"style", "script"}:
            self.hidden = False
        if self.depth and tag == "div":
            self.depth -= 1
            if not self.depth:
                self.active = False

    def handle_data(self, text):
        if self.active and not self.hidden:
            self.parts.append(text)


HEADING = re.compile(r"(?i:Član(?:ak)?|Čanak|Čalanak)\.?\s*(\d{1,4})(?:\s*\.?\s*([a-z]))?\s*[.,]*")
INLINE_HEADING = re.compile(r"^(Član(?:ak)?\s*\d{1,4}\.)\s+(?=[A-ZČĆĐŠŽ(])")
PARAGRAPH = re.compile(r"^\(\s*(\d{1,3})\s*\)(?=\s|[A-ZČĆĐŠŽ]|$)")


def article_inventory(lines, restrict_paragraphs):
    articles, errors, bad_paragraphs = [], [], []
    seen_heading = False
    for line in lines:
        inline = INLINE_HEADING.match(line) if not restrict_paragraphs else None
        heading = HEADING.fullmatch(inline[1] if inline else line)
        if heading:
            number = str(int(heading[1])) + (heading[2] or "").lower()
            articles.append({"number": number, "paragraphs": []})
            seen_heading = True
            if inline:
                para = PARAGRAPH.match(line[inline.end():])
                if para:
                    articles[-1]["paragraphs"].append(para[1])
        elif seen_heading:
            if re.match(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])", line, re.I):
                break
            para = PARAGRAPH.match(line)
            if para and not restrict_paragraphs:
                articles[-1]["paragraphs"].append(para[1])
    if not articles:
        return [], "no_article_headings", []
    last = 0
    previous_suffix = ""
    decreasing = False
    duplicates = set()
    for article in articles:
        token = re.fullmatch(r"(\d+)([a-z]?)", article["number"])
        n, suffix = int(token[1]), token[2]
        if (n, suffix) < (last, previous_suffix):
            decreasing = True
        elif (n, suffix) == (last, previous_suffix):
            duplicates.add(article["number"])
        if (suffix and (n != last or suffix <= previous_suffix)) or (not suffix and n != last + 1):
            errors.append(article["number"])
        last, previous_suffix = n, suffix
        ps = article["paragraphs"]
        if ps != [str(i + 1) for i in range(len(ps))]:
            bad_paragraphs.append(article["number"])
            article["paragraphs"] = []
            article["paragraphs_omitted"] = True
    if errors:
        if not decreasing:
            unambiguous = [a for a in articles if a["number"] not in duplicates]
            return unambiguous, "partial_article_sequence", errors[:20]
        return [], "article_sequence_needs_review", errors[:20]
    if bad_paragraphs:
        return articles, "indexed_some_paragraphs_omitted", bad_paragraphs
    return articles, "indexed_article_sequence", []


def pdf_lines(path, item):
    if item is not None:
        # Per-item PDFs sometimes reproduce whole two-column pages with neighboring acts.
        # Reading the underlying content stream could put the right column first.
        import pdfplumber
        lines = []
        with pdfplumber.open(str(path)) as gazette:
            for page in gazette.pages:
                for left, right in ((0, page.width / 2), (page.width / 2, page.width)):
                    column = page.crop((left, 0, right, page.height))
                    text = column.extract_text(x_tolerance=1) or ""
                    lines.extend(" ".join(line.split()) for line in text.splitlines())
        if item not in lines:
            raise ValueError(f"Printed item marker {item} missing in PDF")
        lines = lines[lines.index(item) + 1:]
        first = next((i for i, t in enumerate(lines) if HEADING.fullmatch(t)), None)
        if first is None or not re.fullmatch(r"Član(?:ak)?\s*1\s*\.?", lines[first], re.I):
            raise ValueError("Could not isolate the first article of this publication")
        end = next((i for i in range(first + 1, len(lines)) if re.match(r"^Klasa\s*:", lines[i], re.I)), None)
        if end is None:
            raise ValueError("Could not isolate the signature of this publication")
        return lines[first:end]
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    lines = []
    for page in reader.pages:
        lines.extend(" ".join(line.split()) for line in (page.extract_text() or "").splitlines())
    return lines


def make_index(rows, directory, fetch_missing_pdf=False, errors=None, check=False):
    from collections import Counter
    DATA.mkdir(parents=True, exist_ok=True)
    findings, indexes = [], []
    client = GazetteClient()
    errors = errors or {}
    for source in rows:
        row = dict(source)
        findings.append(row)
        key = "-".join(row["eli"].rsplit("/", 3)[1:]) if "eli" in row else "archive-" + row["id"]
        path = directory / (key + ".html")
        pdf = directory / (key + ".pdf")
        receipt = directory / (key + ".url")
        if (not path.exists() and not pdf.exists()) or not receipt.exists():
            row["index_status"] = "source_not_cached"
            note = directory / (key + ".error")
            if note.exists():
                row["retrieval_error"] = note.read_text("utf-8")
            if row["id"] in errors:
                row["retrieval_error"] = errors[row["id"]]
            continue
        row["source_url"] = receipt.read_text("utf-8")
        is_amendment = bool(re.search(r"\b(?:izmjen\w*|dopun\w*)\s+(?:i\s+\w+\s+)?(?:Zakon|Ustav)", row["title"], re.I))
        lines = []
        use_pdf = not path.exists()
        if path.exists():
            raw = path.read_bytes()
            row["html_sha256"] = hashlib.sha256(raw).hexdigest()
            parser = BodyLines(archived="eli" not in row)
            html = raw.decode("utf-8-sig", "replace")
            if "eli" in row:
                page = Publication()
                page.feed(html[:html.lower().find("</head>")])
                year, issue, _ = row["eli"].rsplit("/", 3)[1:]
                gazette_heading = re.search(
                    rf"<h3>\s*NN\s+{issue}/{year}\s*\(\s*(\d+)\.\s*(\d+)\.\s*(\d{{4}})\.", html, re.I)
                if page.eli == row["eli"]:
                    dates = page.metadata.get((row["eli"], "date_publication"), [])
                    if len(dates) == 1:
                        row["publication_date"] = dates[0]
                elif page.eli is None and gazette_heading and f'href="{row["eli"]}"' in html:
                    d, m, y = map(int, gazette_heading.groups())
                    row["publication_date"] = date(y, m, d).isoformat()
                else:
                    row["unverified_sha256"] = row.pop("html_sha256")
                    row["index_status"] = "source_identity_mismatch"
                    continue
            parser.feed(html)
            parser.close()
            parser.line()
            lines = parser.lines
            if not lines and "eli" in row:
                # The publisher occasionally has usable print HTML while the main page shows an error.
                print_path = directory / (key + ".print.html")
                print_url = row["source_url"].replace("/clanci/sluzbeni/", "/clanci/sluzbeni/full/", 1)
                if fetch_missing_pdf and not print_path.exists() and not pdf.exists() and print_url != row["source_url"]:
                    try:
                        _, text = client.get(print_url)
                        if b"sl-content" in text:
                            write_atomic(print_path, text)
                    except (OSError, ValueError, http.client.HTTPException):
                        pass  # The official PDF below is the alternate source format.
                if print_path.exists():
                    printed = print_path.read_bytes()
                    print_html = printed.decode("utf-8-sig", "replace")
                    displayed = re.search(r"<h3[^>]*>(.*?)</h3>", print_html, re.I | re.S)
                    if displayed and title_key(row["publication_title"]) in title_key(unescape(displayed[1])):
                        print_body = BodyLines()
                        print_body.feed(print_html)
                        print_body.close()
                        print_body.line()
                        if any(HEADING.fullmatch(s) for s in print_body.lines):
                            lines = print_body.lines
                            row["print_html_sha256"] = hashlib.sha256(printed).hexdigest()
                            row["print_html_url"] = print_url
            if not lines and "eli" in row:
                pdf_url = row["eli"] + "/pdf"
                if fetch_missing_pdf and not pdf.exists() and pdf_url in html:
                    try:
                        actual, content = client.get(pdf_url)
                        if not content.startswith(b"%PDF-"):
                            raise ValueError("gazette format is not PDF")
                        write_atomic(pdf, content)
                        write_atomic(directory / (key + ".pdf.url"), actual.encode("utf-8"))
                    except (OSError, ValueError, http.client.HTTPException) as exc:
                        row["pdf_error"] = str(exc)
                use_pdf = pdf.exists()
        row["text_format"] = "pdf" if use_pdf else ("print_html" if row.get("print_html_url") else "html")
        if use_pdf:
            row["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
            pdf_receipt = directory / (key + ".pdf.url")
            row["pdf_url"] = pdf_receipt.read_text("utf-8") if pdf_receipt.exists() else row["source_url"]
            try:
                item = row["eli"].rsplit("/", 1)[-1] if "eli" in row else None
                lines = pdf_lines(pdf, item)
            except ImportError as exc:
                raise RuntimeError("pypdf and pdfplumber are needed to reproduce the PDF inventories") from exc
            except Exception as exc:
                row["index_status"] = "pdf_extraction_needs_review"
                row["pdf_error"] = type(exc).__name__
                continue
        if not any(lines):
            row["index_status"] = "pdf_requires_ocr" if use_pdf else "html_body_unavailable"
            continue
        articles, status, issues = article_inventory(lines, is_amendment)
        if status == "no_article_headings" and row["title"].startswith("Odluka "):
            points = []
            for line in lines:
                if points and re.match(r"^Klasa\s*:", line, re.I):
                    break
                if re.fullmatch(r"[IVXLCDM]+\.", line):
                    points.append(line[:-1])
            if points and points[0] == "I":
                row["decision_point_labels"] = points
                status = "decision_with_numbered_points"
        if use_pdf and status == "no_article_headings":
            status = "pdf_text_needs_review"
        row.update(index_status=status, article_count=len(articles),
                   numbered_paragraph_count=sum(len(a["paragraphs"]) for a in articles))
        if issues:
            row["numbering_review"] = issues
        if is_amendment:
            row["paragraph_scope"] = "article_headings_only"
        if articles:
            indexes.append({"id": row["id"], "articles": articles})
    statuses = dict(sorted(Counter(r["index_status"] for r in findings).items()))
    manifest = {
        "catalogue_records": len(findings),
        "records_with_validated_files": sum(bool(r.get("html_sha256") or r.get("pdf_sha256")) for r in findings),
        "mapping_counts": dict(sorted(Counter(r["mapping"] for r in findings).items())),
        "status_counts": statuses,
        "articles_indexed": sum(len(r["articles"]) for r in indexes),
        "explicit_paragraphs_indexed": sum(len(a["paragraphs"]) for r in indexes for a in r["articles"]),
        "records": findings,
    }
    print("Index status:", statuses, flush=True)
    stream = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in indexes)
    review = StringIO(newline="")
    table = csv.writer(review, delimiter="\t", lineterminator="\n")
    table.writerow(["id_kataloga", "naslov", "glasilo", "izdanje", "status_obrade", "oznake_za_pregled",
                    "izvor", "odluka_pregledavatelja", "bilješka"])
    for r in findings:
        if r["index_status"] != "indexed_article_sequence":
            table.writerow([r["id"], r["title"], r["gazette"], f"{r['issue']}/{r['year']}",
                            r["index_status"], ", ".join(r.get("numbering_review", [])),
                            r.get("pdf_url") or r.get("source_url") or r.get("record_url"), "", ""])
    tsv = review.getvalue().encode("utf-8-sig")
    if check:
        if manifest != json.loads((DATA / "manifest.json").read_text("utf-8")):
            raise ValueError("Rebuilt source manifest differs from the project manifest")
        if stream.encode() != gzip.decompress((DATA / "articles.jsonl.gz").read_bytes()):
            raise ValueError("Rebuilt article index differs from the project index")
        if tsv != (DATA / "pregled-teksta.tsv").read_bytes():
            raise ValueError("Rebuilt review list differs from the project list")
    else:
        write_atomic(DATA / "manifest.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode())
        write_atomic(DATA / "articles.jsonl.gz", gzip.compress(stream.encode(), mtime=0))
        write_atomic(DATA / "pregled-teksta.tsv", tsv)
    return manifest


def source_archive(manifest, directory, target):
    """Include only public document payloads explicitly listed by the catalogue manifest."""
    bundle_records = []
    added = set()
    temp = target.with_name(target.name + ".part")
    try:
        with ZipFile(temp, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
            for record in manifest["records"]:
                row = dict(record)
                key = "-".join(row["eli"].rsplit("/", 3)[1:]) if "eli" in row else "archive-" + row["id"]
                files = {}
                for ext, suffix in FILE_SUFFIX.items():
                    digest = row.get(ext + "_sha256")
                    if not digest:
                        continue
                    path = directory / (key + suffix)
                    name = f"documents/{digest}{suffix}"
                    if name not in added:
                        content = path.read_bytes()
                        if hashlib.sha256(content).hexdigest() != digest:
                            raise ValueError(f"{path}: changed since index generation")
                        archive.writestr(name, content)
                        added.add(name)
                    files[ext] = name
                row["files"] = files
                bundle_records.append(row)
            archive.writestr("manifest.json", json.dumps(
                {**manifest, "records": bundle_records},
                ensure_ascii=False, indent=2).encode("utf-8"))
            archive.writestr("README.txt", (
                "Croatian legislative source publications\n\n"
                "Open manifest.json and look up a title or government catalogue ID. Each files entry "
                "points to an original public HTML page or PDF named for its SHA-256 digest. "
                "The source_url and pdf_url fields identify where the files came from. An empty "
                "files object indicates that no source bytes were validated for that record.\n\n"
                "The government catalogue supplies the candidate list. The NN annual indexes and "
                "the catalogue's original-document links identify corresponding publications. "
                "Earlier official gazettes are represented by government archive copies where available. "
                "See text_format and index_status for scanned PDFs and numbering that needs review.\n\n"
                "These are individual publication texts. Applicability at a chosen date may depend "
                "on subsequent amendments, repeal or transitional provisions. HTML captures the "
                "gazette page itself; externally linked images and annex resources require the "
                "publisher's website. The proof project's data/statutes directory describes indexing coverage.\n"
            ).encode("utf-8"))
        with ZipFile(temp) as archive:
            if archive.testzip() is not None:
                raise ValueError("Source archive CRC check failed")
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)
    print(f"Packaged {len(added)} distinct source files for {len(bundle_records)} records", flush=True)


def verify_archive(path):
    """Rebuild the published local inventory from archived source bytes in a fresh cache."""
    inputs = []
    failures = {}
    with TemporaryDirectory() as work, ZipFile(path) as archive:
        cache = Path(work)
        published = json.loads(archive.read("manifest.json"))
        for record in published["records"]:
            key = "-".join(record["eli"].rsplit("/", 3)[1:]) if "eli" in record else "archive-" + record["id"]
            if not re.fullmatch(r"(?:\d{4}-\d+-[\w-]+|archive-\d+)", key):
                raise ValueError("Invalid source key")
            for ext, filename in record["files"].items():
                digest = record.get(ext + "_sha256", "")
                if ext not in FILE_SUFFIX or not re.fullmatch("[0-9a-f]{64}", digest) or filename != f"documents/{digest}{FILE_SUFFIX[ext]}":
                    raise ValueError(f"{key}: invalid archive member")
                raw = archive.read(filename)
                if hashlib.sha256(raw).hexdigest() != digest:
                    raise ValueError(f"{key}: source digest mismatch")
                (cache / (key + FILE_SUFFIX[ext])).write_bytes(raw)
            if record["files"]:
                (cache / (key + ".url")).write_text(record["source_url"], "utf-8")
                if "pdf_url" in record:
                    (cache / (key + ".pdf.url")).write_text(record["pdf_url"], "utf-8")
            if "retrieval_error" in record:
                failures[record["id"]] = record["retrieval_error"]
            inputs.append({k: record[k] for k in INPUT_FIELDS if k in record})
        make_index(inputs, cache, errors=failures, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annual-dir", type=Path)
    parser.add_argument("--cache-dir", type=Path)
    parser.add_argument("--details-dir", type=Path)
    parser.add_argument("--gazette-cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--fetch-archives-only", action="store_true",
                        help="retrieve unmatched state catalogue archive originals only")
    parser.add_argument("--fetch-pdfs", action="store_true", help="retrieve official PDFs for empty legal HTML bodies")
    parser.add_argument("--source-archive", type=Path, help="write a local ZIP containing validated source bytes")
    parser.add_argument("--verify-archive", type=Path, help="verify the source ZIP and reproduce the project indexes offline")
    args = parser.parse_args()
    if args.verify_archive:
        verify_archive(args.verify_archive)
        return
    if not args.cache_dir:
        parser.error("--cache-dir is required to import from NN")
    records = json.loads((ROOT / "data/register/statutes.json").read_text("utf-8"))["records"]
    if args.annual_dir:
        rows = mapping(records, annual_records(args.annual_dir), args.details_dir)
    else:
        frozen = json.loads((DATA / "manifest.json").read_text("utf-8"))["records"]
        rows = [{k: r[k] for k in INPUT_FIELDS if k in r} for r in frozen]
        if [r["id"] for r in rows] != [r["id"] for r in records]:
            raise ValueError("Source manifest and register IDs differ; rebuild the mapping with --annual-dir")
    print(f"{sum('eli' in r for r in rows)}/{len(rows)} source publications matched", flush=True)
    if args.fetch_archives_only:
        args.cache_dir.mkdir(parents=True, exist_ok=True)
        cache_archives(rows, args.cache_dir)
        return
    failures = cache_records(rows, args.cache_dir, args.fetch, args.gazette_cache)
    if args.fetch:
        write_atomic(args.cache_dir / "failures.json", json.dumps(failures, ensure_ascii=False).encode("utf-8"))
    elif (args.cache_dir / "failures.json").exists():
        failures = json.loads((args.cache_dir / "failures.json").read_text("utf-8"))
    print(f"{len(failures)} retrieval errors", flush=True)
    manifest = make_index(rows, args.cache_dir, args.fetch_pdfs, failures)
    if args.source_archive:
        source_archive(manifest, args.cache_dir, args.source_archive)


if __name__ == "__main__":
    main()
