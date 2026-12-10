"""Compare the pilot inventory and selected citation fragments with NN 14/2024-252."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen


PILOT = Path(__file__).resolve().parents[1] / "data" / "pilot.json"
URL = "https://narodne-novine.nn.hr/clanci/sluzbeni/2024_02_14_252.html"
NUMBERED_CITATION = re.compile(r"\b(?:član(?:ak|ka|ku|kom)|stav(?:ak|ka|ku|kom))\s+\d+\.", re.I)


class PublishedText(HTMLParser):
    """This edition's HTML marks headings and body paragraphs with distinct CSS classes."""

    def __init__(self):
        super().__init__()
        self.eli = None
        self.blocks = []
        self.chunks = None
        self.classes = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("typeof") == "http://data.europa.eu/eli/ontology#LegalResource":
            self.eli = attrs.get("about")
        if tag == "p":
            self.classes = set(attrs.get("class", "").split())
            self.chunks = []
        if tag == "br" and self.chunks is not None:
            self.chunks.append(" ")

    def handle_data(self, data):
        if self.chunks is not None:
            self.chunks.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.chunks is not None:
            self.blocks.append((self.classes, " ".join("".join(self.chunks).split())))
            self.chunks = None


def articles_from(blocks):
    articles = {}
    article = paragraph = None
    for classes, content in blocks:
        heading = re.fullmatch(r"Članak (\d+)\.", content)
        if heading:
            article, paragraph = heading[1], None
            if article in articles:
                raise ValueError(f"duplicate article {article} in HTML")
            articles[article] = {}
        elif article and "Klasa2" in classes:
            break  # The final signature follows the text of Article 20.
        elif article and "T-9-8" in classes:
            numbered = re.match(r"^\((\d+)\)\s+", content)
            if numbered:
                paragraph = numbered[1]
                if paragraph in articles[article]:
                    raise ValueError(f"duplicate paragraph {article}({paragraph}) in HTML")
            articles[article].setdefault(paragraph, []).append(content)
    return articles


def audit(data, html, candidates):
    page = PublishedText()
    page.feed(html)
    page.close()
    if page.eli != data["publication"]["eli"]:
        raise ValueError("the ELI in the HTML differs from the publication in pilot.json")

    articles = articles_from(page.blocks)
    inventory = [{"number": a, "paragraphs": [p for p in pars if p is not None]}
                 for a, pars in articles.items()]
    if inventory != data["articles"]:
        raise ValueError("article or numbered paragraph inventory differs from the publication")

    for ref in data["references"]:
        source = ref["source"]
        paragraphs = articles[source["article"]]
        # A whole-article locator can place the fragment in any of its paragraphs.
        blocks = ([b for group in paragraphs.values() for b in group] if source["paragraph"] is None
                  else paragraphs.get(source["paragraph"], []))
        if not ref["quote"].strip() or not any(ref["quote"] in block for block in blocks):
            raise ValueError(f"{ref['id']}: citation fragment absent at the source locator")

    count = sum(len(a["paragraphs"]) for a in inventory)
    print(f"Matched {len(articles)} articles, {count} numbered paragraphs "
          f"and {len(data['references'])} citation fragments to the publication.")
    if candidates:
        print("Source locations containing explicit article or paragraph citation wording:")
        for article, paragraphs in articles.items():
            for paragraph, blocks in paragraphs.items():
                if any(NUMBERED_CITATION.search(block) for block in blocks):
                    location = article if paragraph is None else f"{article}({paragraph})"
                    print(f"  {location}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("html", nargs="?", type=Path, help="saved HTML for NN 14/2024-252")
    source.add_argument("--fetch", action="store_true", help="read this edition once from Narodne novine")
    parser.add_argument("--candidates", action="store_true", help="list locations for further citation review")
    args = parser.parse_args()
    data = json.loads(PILOT.read_text(encoding="utf-8-sig"))
    if args.fetch:
        if data["publication"]["url"] != URL:
            raise ValueError("the pilot URL differs from the source supported by this auditor")
        with urlopen(URL, timeout=30) as reply:
            html = reply.read().decode("utf-8-sig")
    else:
        html = args.html.read_text(encoding="utf-8-sig")
    audit(data, html, args.candidates)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Source audit failed: {error}")
