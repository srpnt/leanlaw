"""Verify explicit citations from one original Croatian statute edition to another."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

from check_historical_catalogue import publication_role, title_key
from find_cessation_clauses import ISSUE
from import_statute_texts import BodyLines, HEADING, INLINE_HEADING, PARAGRAPH, ROOT


REFERENCE = re.compile(
    r"\b(?:član(?:ak|ka|ku|kom)|čl\.)\s*(\d{1,4}[a-z]?)\.?\s+"
    r"(?:(?:stav(?:ak|ka|ku|kom)|st\.)\s*(\d{1,3})\.?\s+)?"
    r"(?:Zakona|Zakonu|Zakon)\s+(o\s+[^()«»“”\n]{2,240}?)\s*"
    r"\(\s*[«»“”\"']*\s*Narodne novine[«»“”\"']?\s*,?\s*(?:br\.?|broj(?:evi)?)?"
    r"(?P<issues>[^()]{1,250}?)\)",re.I)
SIGNATURE = re.compile(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])",re.I)


def sources():
    base = ROOT / "data/statutes"
    records = json.loads((base/"manifest.json").read_bytes())["records"]
    with gzip.open(base/"articles.jsonl.gz","rt",encoding="utf-8") as f:
        inventory = {r["id"]:{a["number"]:a["paragraphs"] for a in r["articles"]} for r in map(json.loads,f)}
    return records,inventory


def scan(archive):
    records,indexes = sources()
    targets = defaultdict(list)
    for r in records:
        name = title_key(r["title"])
        if r["gazette"] == "NN" and name.startswith("zakon o "):
            targets[name,r["year"],r["issue"]].append(r)
    findings = []
    sources_checked = []
    for r in records:
        if (r.get("index_status") != "indexed_article_sequence" or not r.get("html_sha256")
                or not r.get("eli") or r["title_form_review"] or publication_role(r["title"]) != "possible_base"):
            continue
        raw = archive.read("documents/"+r["html_sha256"]+".html")
        if hashlib.sha256(raw).hexdigest() != r["html_sha256"]:
            raise ValueError(f"{r['id']} archive hash mismatch")
        page = BodyLines()
        page.feed(raw.decode("utf-8-sig"))
        page.close()
        observed = {}
        blocks = []
        article = paragraph = None
        for line_no,line in enumerate(page.lines,1):
            inline = INLINE_HEADING.match(line)
            heading = HEADING.fullmatch(inline[1] if inline else line)
            if heading:
                article = str(int(heading[1])) + (heading[2] or "").lower()
                if article in observed:
                    break
                observed[article] = []
                paragraph = None
                if not inline:
                    continue
                line = line[inline.end():]
            if not article:
                continue
            if SIGNATURE.match(line):
                break
            marker = PARAGRAPH.match(line)
            if marker:
                paragraph = marker[1]
                observed[article].append(paragraph)
            if REFERENCE.search(line):
                blocks.append((article,paragraph,line_no,line))
        if observed != indexes.get(r["id"]):
            continue
        sources_checked.append(r["id"])
        for a,p,line_no,line in blocks:
            for m in REFERENCE.finditer(line):
                issues = set()
                for issue,year in ISSUE.findall(m["issues"]):
                    yr = int(year)
                    if len(year)==2:
                        yr += 2000 if yr <= 26 else 1900
                    issues.add((yr,int(issue)))
                if not issues:
                    continue
                name = title_key("Zakon "+m[3])
                ids = {x["id"]:x for y,i in issues for x in targets[name,y,i]}
                entry = dict(source_id=r["id"],source_eli=r["eli"],source_article=a,source_paragraph=p,
                             body_line=line_no,start=m.start(),end=m.end(),
                             quote=m[0],target_name="Zakon "+m[3],target_article=m[1].lower(),
                             target_paragraph=m[2],cited_issues=sorted(issues),candidate_ids=sorted(ids))
                if len(ids) != 1:
                    entry["finding"]="multiple_original_editions" if ids else "target_outside_title_issue_match"
                else:
                    id_,target=next(iter(ids.items()))
                    entry.update(target_id=id_,target_source=target.get("eli") or target["source_url"])
                    if id_ == r["id"]:
                        entry["finding"]="self_reference"
                    else:
                        labels=indexes.get(id_,{})
                        if m[1].lower() in labels and (not m[2] or m[2] in labels[m[1].lower()]):
                            entry["finding"]="address_in_cited_original"
                        elif target["index_status"]=="indexed_article_sequence":
                            entry["finding"]="address_absent_from_explicit_original_index"
                        else:
                            entry["finding"]="target_index_incomplete"
                findings.append(entry)
    return sources_checked,findings


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path)
    p.add_argument("--lean-input",type=Path)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    output=ROOT/"results/cross-statute-references.jsonl.gz"
    coverage=ROOT/"results/cross-statute-coverage.json"
    if args.lean_input:
        with gzip.open(output,"rt",encoding="utf-8") as f, args.lean_input.open("w",encoding="utf-8",newline="") as out:
            for r in map(json.loads,f):
                if r["finding"] in ("address_in_cited_original","address_absent_from_explicit_original_index"):
                    out.write("\t".join(r[k] or "" for k in ("source_id","source_article","source_paragraph",
                                "target_id","target_article","target_paragraph","finding"))+"\n")
        return
    if not args.archive:
        p.error("--archive is required")
    with ZipFile(args.archive) as z:
        ids,rows=scan(z)
    raw="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows).encode()
    counts=Counter(r["finding"] for r in rows)
    stats=dict(coverage="Complete HTML original-edition indexes with matching article and paragraph inventory. Requires an explicit numbered article, optionally a paragraph, followed by the named law and its NN issue citation in the same text block.",source_ids=ids,counts=dict(counts))
    summary=(json.dumps(stats,ensure_ascii=False,indent=2)+"\n").encode()
    if args.check:
        if gzip.decompress(output.read_bytes())!=raw or coverage.read_bytes()!=summary:
            raise ValueError("Cross-statute reference results differ")
    else:
        output.write_bytes(gzip.compress(raw,mtime=0))
        coverage.write_bytes(summary)
    print(len(ids),"editions scanned",dict(counts))


if __name__=="__main__":
    main()
