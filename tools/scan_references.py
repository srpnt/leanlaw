"""Audit numbered locator expressions in the original six NN publications."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

from audit_source import PublishedText


ROOT = Path(__file__).resolve().parents[1]
PILOT = "2024-14-252"
ORIGINALS = ("2019-17-356", "2022-46-572", PILOT, "2024-14-254", "2024-36-567", "2024-152-2502")
ARTICLE = r"član(?:ak|ka|ku|kom|aka|ci|cima|ke)|čl\."
PARAGRAPH = r"stav(?:ak|ka|ku|kom|aka|ci|cima|ke)|st\."
OTHER = (r"podstav(?:ak|ka|ku|kom|aka|ci|cima|ke)|toč(?:ka|ke|ki|kom|kama|aka|ku)|"
         r"podtoč(?:ka|ke|ki|kom|kama|aka|ku)|alinej(?:a|e|i|u|om)|"
         r"prilog(?:a|u|om)?|dije(?:la|lu|lom)|dio|glav(?:a|e|i|u|om)|"
         r"odjelj(?:ak|ka|ku|kom)|t\.")
# Roman labels must be uppercase even though Croatian unit names are case-insensitive.
LABEL = r"(?:\d+[a-zčćžšđ]?\b\.?|(?-i:[IVXLCDM]+)\b\.?|[a-zčćžšđ]\))"
TOKEN = re.compile(rf"\b(?P<unit>{ARTICLE}|{PARAGRAPH}|{OTHER})\s+(?P<number>{LABEL})", re.I)
LINK = re.compile(r"\s*(?:(?:,\s*)?(?:i/ili|ili|i|te|do)\s+|,\s*|[–—-]\s*)", re.I)
BARE = re.compile(LABEL, re.I)
OWNER = re.compile(r"\s+(?:ovoga|ovog|ovome|ovom|ove)\s+(Zakona|Zakonu|članka|članku|stavka|stavku)\b", re.I)
EXTERNAL = re.compile(r"\s+(?:Uredb\w*|Direktiv\w*|Ugovor\w*|Zakon\w*|Pravilnik\w*|Odluk\w*|Konvencij\w*)\b", re.I)
INSTRUMENT = re.compile(
    r"\b(?:Zakon(?:a|u|om)?\s+o\b|(?:Uredb\w*|Direktiv\w*|Odluk\w*)\s+"
    r"(?:\((?:EU|EZ|EEZ)\)|\d{2,4}/\d+)|Narodn(?:e novine|im novinama)[«“”\x22]?,?\s*(?:br\.|broj))",
    re.I,
)


def locator_kind(unit):
    if re.fullmatch(ARTICLE, unit, re.I):
        return "article"
    if re.fullmatch(PARAGRAPH, unit, re.I):
        return "paragraph"
    return "subdivision"


def expression(text, first):
    """Consume adjacent subdivisions and coordinated labels before deciding their owner."""
    parts = [first]
    end = first.end()
    compound = False
    while True:
        separator = LINK.match(text, end)
        next_start = separator.end() if separator else end + len(text[end:]) - len(text[end:].lstrip())
        part = TOKEN.match(text, next_start)
        bare = BARE.match(text, next_start) if separator and not part else None
        if not (part or bare):
            break
        compound |= separator is not None
        if part:
            parts.append(part)
        end = (part or bare).end()
    owner = OWNER.match(text, end)
    if owner:
        end = owner.end()
    return parts, compound, owner, end


def classify(text, first, source_article):
    parts, compound, owner, end = expression(text, first)
    kinds = [locator_kind(p["unit"]) for p in parts]
    nums = [p["number"].rstrip(".") for p in parts]
    form = "+".join(kinds) if not compound else "coordinated"
    target = None
    if compound:
        reason = "compound_or_range"
    elif "subdivision" in kinds:
        reason = "subdivision_outside_index"
    elif owner is None:
        reason = "other_instrument" if EXTERNAL.match(text, end) else "owner_unspecified"
    elif not all(p["number"].endswith(".") and n.isdecimal() for p, n in zip(parts, nums)):
        reason = "nonstandard_label"
    else:
        owner_name = owner[1].casefold()
        if owner_name in ("zakona", "zakonu") and kinds in (["article"], ["article", "paragraph"]):
            target = {"article": nums[0], "paragraph": nums[1] if len(nums) == 2 else None}
        elif owner_name in ("članka", "članku") and kinds == ["paragraph"]:
            target = {"article": source_article, "paragraph": nums[0]}
        reason = "explicit_owner" if target else "conflicting_or_unsupported_owner"
    return end, form, reason, target


def scan_block(key, article, paragraph, block, text, inventory):
    cursor = 0
    while True:
        number = TOKEN.search(text, cursor)
        named = INSTRUMENT.search(text, cursor)
        if not (named or number):
            return
        if number and (not named or number.start() <= named.start()):
            start = number.start()
            end, form, reason, target = classify(text, number, article)
        else:
            start, end = named.span()
            form, reason, target = "instrument_marker", "named_instrument_or_gazette_marker", None
        status = "review"
        if target:
            if target["article"] not in inventory:
                status = "missing_article"
            elif target["paragraph"] and target["paragraph"] not in inventory[target["article"]]:
                status = "missing_paragraph"
            else:
                status = "present"
        yield {
            "id": f"nn-{key}-a{article}-b{block}-c{start}",
            "source": {"article": article, "paragraph": paragraph}, "block": block,
            "start": start, "end": end, "form": form, "status": status, "target": target, "reason": reason,
        }
        cursor = end


def scan(key, path, eli, articles, inspect_id=None):
    raw = path.read_bytes()
    page = PublishedText()
    page.feed(raw.decode("utf-8-sig"))
    page.close()
    if page.eli != eli:
        raise ValueError(f"{key}: HTML has unexpected ELI")
    inventory = {a["number"]: a["paragraphs"] for a in articles}
    seen = {}
    article = paragraph = None
    occurrences = []
    block_count = 0
    signature = False
    for classes, content in page.blocks:
        heading = re.fullmatch(r"Članak (\d+)\.", content)
        if heading:
            article, paragraph, block = heading[1], None, 0
            if article in seen:
                raise ValueError(f"{key}: repeated article heading {article}")
            seen[article] = []
        elif article and "Klasa2" in classes and content.lower().startswith("klasa:"):
            signature = True
            break
        elif article and "T-9-8" in classes and content:
            block += 1
            block_count += 1
            marker = re.match(r"^\((\d+)\)\s+", content)
            if marker:
                paragraph = marker[1]
                seen[article].append(paragraph)
            for record in scan_block(key, article, paragraph, block, content, inventory):
                occurrences.append(record)
                if inspect_id == record["id"]:
                    start, end = record["start"], record["end"]
                    print(f"{eli} | Article {article} | paragraph {paragraph or 'unnumbered'} | block {block}")
                    print(content[max(0, start - 65):start] + "[[" + content[start:end] + "]]" + content[end:end + 65])
                    print(record["status"], record["reason"], record["target"] or "")
        elif article and content and "pcenter" not in classes:
            raise ValueError(f"{key}: unknown body style in article {article}: {', '.join(sorted(classes))}")
    if seen != inventory or not signature:
        raise ValueError(f"{key}: gazette article/paragraph inventory or end marker differs")
    return {"publication_id": key, "eli": eli, "html_sha256": sha256(raw).hexdigest(),
            "article_count": len(seen), "block_count": block_count, "occurrences": occurrences}


def render(cache, pilot_html, inspect_id=None):
    data = ROOT / "data"
    lookup = {p["id"]: p for p in json.loads((data / "gazette/inventory.json").read_text("utf-8"))["publications"]}
    pilot = json.loads((data / "pilot.json").read_text("utf-8"))
    lookup[PILOT] = {**pilot["publication"], "articles": pilot["articles"]}
    pubs = []
    for key in ORIGINALS:
        pub = lookup[key]
        path = pilot_html if key == PILOT else cache / f"{key}.html"
        pubs.append(scan(key, path, pub["eli"], pub["articles"], inspect_id))
    data = {"schema_version": 1, "scope": "Six original publications as published, statutory body before signature",
            "publications": pubs}
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(["eli", "article", "paragraph", "block", "start", "end", "reason", "occurrence_id"])
    for pub in pubs:
        for row in pub["occurrences"]:
            if row["status"] == "review":
                writer.writerow([pub["eli"], row["source"]["article"], row["source"]["paragraph"],
                                 row["block"], row["start"], row["end"], row["reason"], row["id"]])
    return data, {"reference-scan.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                  "reference-scan-review.tsv": buf.getvalue()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--pilot-html", type=Path, required=True)
    parser.add_argument("--check", action="store_true", help="compare generated reports without writing")
    parser.add_argument("--show", metavar="OCCURRENCE_ID", help="display the source passage without writing reports")
    args = parser.parse_args()
    data, outputs = render(args.cache_dir, args.pilot_html, args.show)
    if args.show:
        if not any(r["id"] == args.show for p in data["publications"] for r in p["occurrences"]):
            raise ValueError(f"unknown occurrence ID: {args.show}")
        return
    for name, contents in outputs.items():
        path = ROOT / "results" / name
        if args.check:
            if not path.exists() or path.read_text("utf-8") != contents:
                raise ValueError(f"source scan differs: {name}")
        else:
            path.write_bytes(contents.encode("utf-8"))
    for pub in data["publications"]:
        counts = Counter(r["status"] for r in pub["occurrences"])
        print(pub["publication_id"], pub["article_count"], pub["block_count"], dict(counts))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"Reference scan failed: {exc}")
