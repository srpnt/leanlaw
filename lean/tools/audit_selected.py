"""Verify selected citation fragments and their targets against cached gazette HTML."""

import argparse
import json
from pathlib import Path
import re
import sys

from audit_source import PublishedText


DATA = Path(__file__).resolve().parents[1] / "data" / "selected-references.json"


def read_provisions(path, publication_id):
    page = PublishedText()
    page.feed(path.read_text(encoding="utf-8-sig"))
    page.close()
    expected_eli = "https://narodne-novine.nn.hr/eli/sluzbeni/" + publication_id.replace("-", "/")
    if page.eli != expected_eli:
        raise ValueError(f"{path.name}: ELI differs from the selected publication")
    articles = {}
    article = paragraph = None
    for classes, content in page.blocks:
        heading = re.fullmatch(r"Članak (\d+)\.", content)
        if heading:
            article, paragraph = heading[1], None
            if article in articles:
                raise ValueError(f"{path.name}: duplicate article {article}")
            articles[article] = {None: []}
            continue
        if article is None:
            continue
        if "Klasa2" in classes and content.lower().startswith("klasa:"):
            break
        numbered = re.match(r"^\((\d+)\)\s+", content)
        if numbered:
            paragraph = numbered[1]
            if paragraph in articles[article]:
                raise ValueError(f"{path.name}: duplicate paragraph {article}({paragraph})")
            articles[article][paragraph] = []
        articles[article][paragraph].append(content)
    return articles


def read_target(fragment, source_article):
    """Read the three forms of Croatian locator used in this sample."""
    law = re.search(r"\bčlanka (\d+)\.(?: stavka (\d+)\.)? ovoga Zakona$", fragment)
    if law:
        return law[1], law[2]
    same = re.search(r"\bstavka (\d+)\. ovoga članka$", fragment)
    if same and not re.search(r"\bčlank\w*\s+\d", fragment, re.I):
        return source_article, same[1]
    raise ValueError(f"unrecognised citation form: {fragment}")


def verify(articles, row):
    rid = row["id"]
    source, target = row["source"], row["target"]
    source_article = articles.get(source["article"])
    if source_article is None or source["paragraph"] not in source_article:
        raise ValueError(f"{rid}: source absent from HTML")
    if source["paragraph"] is None:
        blocks = [block for group in source_article.values() for block in group]
    else:
        blocks = source_article[source["paragraph"]]
    fragment = row["quote"]
    if not fragment or sum(block.count(fragment) for block in blocks) != 1:
        raise ValueError(f"{rid}: expected one occurrence of the fragment at the source")
    if read_target(fragment, source["article"]) != (target["article"], target["paragraph"]):
        raise ValueError(f"{rid}: recorded target differs from the citation wording")
    if target["paragraph"] not in articles.get(target["article"], {}):
        raise ValueError(f"{rid}: target absent from HTML")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True, help="directory of <year>-<issue>-<item>.html files")
    args = parser.parse_args()
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    if not rows:
        raise ValueError("no selected references")
    publications = {}
    for row in rows:
        key = row["publication_id"]
        if not re.fullmatch(r"\d{4}-\d+-\d+", key):
            raise ValueError(f"unexpected publication ID: {key}")
        if key not in publications:
            publications[key] = read_provisions(args.cache_dir / f"{key}.html", key)
        verify(publications[key], row)
    print(f"Matched {len(rows)} selected fragments and targets in {len(publications)} official publications.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Selected citation audit failed: {error}")
