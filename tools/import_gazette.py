"""Reproduce the selected Narodne novine publications' article inventories."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.request import Request, urlopen

from audit_source import PublishedText


GAZETTE = "https://narodne-novine.nn.hr"
ELI = "http://data.europa.eu/eli/ontology#"
DATA = Path(__file__).resolve().parents[1] / "data" / "gazette"
ARTICLE = re.compile(r"Članak (\d+)\.")


class Publication(PublishedText):
    """Keep the original ELI metadata alongside normalized HTML paragraphs."""

    def __init__(self):
        super().__init__()
        self.metadata = {}

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if tag == "meta":
            fields = dict(attrs)
            prop = fields.get("property", "")
            if prop.startswith(ELI):
                key = (fields.get("about"), prop[len(ELI):])
                value = fields.get("content") or fields.get("resource")
                if value:
                    self.metadata.setdefault(key, []).append(value)

    def single(self, subject, prop):
        values = self.metadata.get((subject, prop), [])
        if len(values) != 1:
            raise ValueError(f"{subject}: expected one value for {prop}")
        return values[0]


def extract(raw, seed, publication_id, url):
    page = Publication()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    eli = f"{GAZETTE}/eli/sluzbeni/{publication_id.replace('-', '/')}"
    if page.eli != eli or page.single(eli, "type_document") != f"{GAZETTE}/resource/authority/document-type/ZAKON":
        raise ValueError(f"{publication_id}: gazette identifier or document type mismatch")
    title = page.single(eli + "/hrv", "title")
    publication_date = date.fromisoformat(page.single(eli, "date_publication"))
    kind = seed["kind"]
    if kind not in {"act", "amendment"}:
        raise ValueError(f"Unknown kind {kind}")

    articles = []
    body = []
    saw_signature = False
    for classes, content in page.blocks:
        heading = ARTICLE.fullmatch(content)
        if heading:
            number = heading[1]
            if number != str(len(articles) + 1):
                raise ValueError(f"{publication_id}: unexpected article sequence at {number}")
            articles.append({"number": number, "paragraphs": []})
        if not articles:
            continue
        if "Klasa2" in classes and content.lower().startswith("klasa:"):
            saw_signature = True
            break
        body.append(content)
        numbered = re.match(r"^\((\d+)\)\s", content)
        if numbered and kind == "act":
            paragraphs = articles[-1]["paragraphs"]
            if numbered[1] != str(len(paragraphs) + 1):
                raise ValueError(f"{publication_id}: unexpected paragraph sequence in article {len(articles)}")
            paragraphs.append(numbered[1])
    if not saw_signature or len(articles) != seed["last_article"]:
        raise ValueError(f"{publication_id}: expected {seed['last_article']} articles followed by signature")

    return {
        "id": publication_id,
        "title": title,
        "publication_date": publication_date.isoformat(),
        "kind": kind,
        "eli": eli,
        "url": url,
        "amends": sorted(set(page.metadata.get((eli, "amends"), []))),
        "paragraph_scope": "explicitly_numbered" if kind == "act" else "not_indexed",
        "html_sha256": sha256(raw).hexdigest(),
        "body_sha256": sha256("\n".join(body).encode("utf-8")).hexdigest(),
        "articles": articles,
    }


def write_atomic(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(data)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def retrieve(url):
    sleep(1.1)
    request = Request(url, headers={"User-Agent": "lean-croatian-law/0.1 (publication inventory)"})
    with urlopen(request, timeout=30) as reply:
        return reply.read()


def audit_issue_coverage(cache_dir, fetch, records):
    """Compare every selected type=zakon record with the official issue index."""
    for spec in json.loads((DATA / "issues.json").read_text(encoding="utf-8")):
        year, issue = spec["year"], spec["issue"]
        path = cache_dir / f"issue-{year}-{issue}.html"
        url = (f"{GAZETTE}/search.aspx?sortiraj=4&kategorija=1&godina={year}"
               f"&broj={issue}&rpp=200&qtype=1&pretraga=da")
        if not path.exists() and not fetch:
            raise ValueError(f"{path}: absent from cache. Pass --fetch to retrieve it.")
        raw = path.read_bytes() if path.exists() else retrieve(url)
        # This is the issue index's explicit document type, not a title heuristic.
        matches = re.findall(
            rf'<div class="official-number-and-date">NN {issue}/{year},\s*\((\d+)\),\s*([^,<]+),',
            raw.decode("utf-8-sig"))
        documents = dict(matches)
        if len(matches) != len(documents) or len(documents) != spec["document_count"]:
            raise ValueError(f"NN {issue}/{year}: issue index incomplete or changed")
        expected = {f"{year}-{issue}-{n}" for n, kind in documents.items() if kind.strip() == "zakon"}
        actual = {r["id"] for r in records if r["id"].startswith(f"{year}-{issue}-")}
        if len(expected) != spec["law_count"] or actual != expected:
            raise ValueError(f"NN {issue}/{year}: zakon selection differs from the issue index")
        if not path.exists():
            write_atomic(path, raw)
        print(f"NN {issue}/{year}: all {len(expected)} zakon publications in {len(documents)} entries")


def import_publications(cache_dir, fetch):
    seeds = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    publications = []
    seen = set()
    if fetch:
        cache_dir.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        stem = seed["html_stem"]
        if not re.fullmatch(r"\d{4}_\d{2}_\d+_\d+", stem):
            raise ValueError(f"Malformed NN publication identifier {stem}")
        year, _, issue, item = stem.split("_")
        key = f"{year}-{issue}-{item}"
        if key in seen:
            raise ValueError(f"Duplicate publication {key}")
        seen.add(key)
        path = cache_dir / f"{key}.html"
        url = f"{GAZETTE}/clanci/sluzbeni/{stem}.html"
        if path.exists():
            record = extract(path.read_bytes(), seed, key, url)
        elif fetch:
            raw = retrieve(url)
            record = extract(raw, seed, key, url)
            write_atomic(path, raw)
        else:
            raise ValueError(f"{path}: absent from cache. Pass --fetch to retrieve it.")
        publications.append(record)
    audit_issue_coverage(cache_dir, fetch, publications)
    return publications


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True, help="directory for local official HTML files")
    parser.add_argument("--fetch", action="store_true", help="download missing HTML, at most one request per second")
    parser.add_argument("--check", action="store_true", help="compare source content and inventory to the saved snapshot")
    args = parser.parse_args()
    records = import_publications(args.cache_dir, args.fetch)
    path = DATA / "inventory.json"
    if args.check:
        saved = json.loads(path.read_text(encoding="utf-8"))["publications"]
        if len(saved) != len(records):
            raise ValueError("publication count differs from inventory.json")
        for actual, expected in zip(records, saved):
            # Chrome outside the article body (e.g. the NN footer) may change over time.
            if actual["html_sha256"] != expected["html_sha256"]:
                print(f"{actual['id']}: HTML bytes differ from the saved retrieval")
            if {**actual, "html_sha256": expected["html_sha256"]} != expected:
                raise ValueError(f"{actual['id']}: inventory, metadata or article body differs")
    else:
        data = json.dumps({"publications": records}, ensure_ascii=False, indent=2) + "\n"
        write_atomic(path, data.encode("utf-8"))
    print(f"{len(records)} publications, {sum(len(r['articles']) for r in records)} articles, "
          f"{sum(len(a['paragraphs']) for r in records for a in r['articles'])} explicitly numbered paragraphs")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Gazette import failed: {error}")
