"""Find later statutory cessation clauses mentioning laws named in Croatian adoption acts."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import gzip
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

from check_historical_catalogue import title_key
from find_cessation_clauses import CESSATION, ISSUE
from import_statute_texts import BodyLines, HEADING, ROOT


def load(name):
    with gzip.open(ROOT / "data/national" / (name + ".jsonl.gz"), "rt", encoding="utf-8") as stream:
        yield from map(json.loads,stream)


def issue_pairs(text):
    return {(int(issue), int(year[-2:])) for issue,year in ISSUE.findall(text)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for collection in ("original","amendment","ordinary_supplement"):
        parser.add_argument("--"+collection.replace("_","-"), type=Path, required=True, dest=collection)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    targets = defaultdict(list)
    for adopted in load("1991-adoptions"):
        for ref in adopted["citation_leads"]:
            key = re.sub(r"^(?:(?:zakon[a-z]*|odluka o proglašenju)\s+)+","",title_key(ref["title_candidate"]))
            if len(key) < 9:
                continue
            targets[key].append((adopted["eli"],ref))
    clauses = []
    counts = Counter()
    with ExitStack() as stack:
        archives={kind:stack.enter_context(ZipFile(getattr(args,kind))) for kind in
                  ("original","amendment","ordinary_supplement")}
        for record in load("ordinary-source-manifest"):
            eli = record["eli"]
            if int(eli.split("/sluzbeni/")[1][:4]) < 1991:
                continue
            raw = archives[record["collection"]].read(record["member"])
            if hashlib.sha256(raw).hexdigest() != record["sha256"]:
                raise ValueError(f"{eli} checksum mismatch")
            page = BodyLines()
            page.feed(raw.decode("utf-8-sig"))
            page.close()
            blocks = defaultdict(list)
            article = None
            for line in page.lines:
                heading = HEADING.fullmatch(line)
                if heading:
                    article = heading[1] + (heading[2] or "")
                elif article and re.match(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])",line,re.I):
                    break
                elif article:
                    blocks[article].append(line)
            counts["article_sections_available" if blocks else "no_parsed_article_section"] += 1
            for article,lines in blocks.items():
                body = " ".join(lines)
                if not CESSATION.search(body):
                    continue
                normalized = " "+title_key(body)+" "
                cited_issues = issue_pairs(body)
                for key, refs in targets.items():
                    if " "+key+" " not in normalized:
                        continue
                    for adoption,ref in refs:
                        if adoption == eli:
                            continue
                        same = sorted(cited_issues & issue_pairs(ref["passage"]))
                        issue = int(adoption.split("/")[-2])
                        clauses.append(dict(source=eli,source_title=record["title"],article=article,
                            source_sha256=record["sha256"],adoption=adoption,adoption_article=ref["article"],
                            adoption_block=ref["block"],predecessor=ref["title_candidate"],matched_federal_issues=same,
                            adoption_issue_mentioned=(issue,91) in cited_issues,text=body))
    payload="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in clauses).encode()
    target=ROOT/"data/national/predecessor-cessation-leads.jsonl.gz"
    if args.check:
        if gzip.decompress(target.read_bytes()) != payload:
            raise ValueError("Predecessor cessation leads differ")
    else:
        target.write_bytes(gzip.compress(payload,mtime=0))
    print(dict(counts),len(clauses),"lead pairs for",len({c["predecessor"] for c in clauses}),"title candidates")


if __name__=="__main__":
    main()
