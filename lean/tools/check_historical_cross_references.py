"""Identify gazette editions outside the main register cited by explicit article and issue."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from archive_changes import Client
from check_historical_catalogue import title_key
from import_gazette import write_atomic
from import_statute_texts import BodyLines, ROOT, article_inventory


def lines(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:
        yield from map(json.loads,f)


def candidates():
    national=ROOT/"data/national"
    editions=defaultdict(list)
    for r in lines(ROOT/"data/annual/publications.jsonl.gz"):
        y,i,*_ = r["eli"].split("/sluzbeni/")[1].split("/")
        editions[title_key(r["title"]),int(y),int(i)].append(r)
    roles={r["eli"]: r["title_role"] for r in lines(national/"gazette-crosswalk.jsonl.gz")}
    roles.update((r["eli"],r["role"]) for r in lines(national/"other-gazette-headings.jsonl.gz"))
    roles.update((r["eli"],r["role"]) for r in json.loads((national/"unmatched-review.json").read_bytes())["records"])
    for r in lines(ROOT/"results/cross-statute-references.jsonl.gz"):
        if r["finding"]!="target_outside_title_issue_match":
            continue
        key=title_key(r["target_name"])
        choices={e["eli"]:e for y,i in r["cited_issues"] for e in editions[key,y,i]}
        if len(choices)==1:
            eli,ed=next(iter(choices.items()))
            yield r,eli,ed["title"],roles.get(eli)
        else:
            yield r,None,None,None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path)
    p.add_argument("--reuse",type=Path,action="append",default=[])
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--check",action="store_true")
    p.add_argument("--lean-input",type=Path)
    args=p.parse_args()
    result=ROOT/"results/historical-cross-statute.jsonl.gz"
    if args.lean_input:
        with args.lean_input.open("w",encoding="utf-8",newline="") as out:
            for r in lines(result):
                if r["finding"] in ("address_in_cited_original","address_absent_from_explicit_original_index"):
                    out.write("\t".join(r[k] or "" for k in ("source_id","source_article","source_paragraph","target_eli","target_article","target_paragraph","finding"))+"\n")
        return
    if not args.cache:
        p.error("--cache required")
    args.cache.mkdir(parents=True,exist_ok=True)
    client=Client(2.4)
    for folder in [args.cache]+args.reuse:
        for path in folder.glob("*.url"):
            client.learn(path.read_text("utf-8").strip())
    editions={}
    report=[]
    labels={}
    for r,eli,title,role in candidates():
        row={k:r[k] for k in ("source_id","source_eli","source_article","source_paragraph","body_line","start",
                              "end","quote","target_name","target_article","target_paragraph","cited_issues")}
        report.append(row)
        row.update(target_eli=eli,gazette_role=role)
        if not eli or role not in {"possible_base","catalogue_inactive","official_consolidation","consolidation"}:
            row["finding"]="no_unique_eligible_gazette_edition"
            continue
        if eli not in editions:
            fname=eli.split("/sluzbeni/")[1].replace("/","-")+".html"
            path=next((d/fname for d in [args.cache]+args.reuse if (d/fname).is_file()),None)
            if not path:
                if not args.fetch:
                    raise ValueError(f"{eli} missing from cache")
                path=args.cache/fname
                actual,raw=client.get(client.url(eli))
                if eli.encode() not in raw:
                    raise ValueError(f"{eli} source mismatch")
                write_atomic(path,raw)
                write_atomic(path.with_suffix(".url"),actual.encode())
                client.learn(actual)
            raw=path.read_bytes()
            if eli.encode() not in raw:
                raise ValueError(f"{eli} source mismatch")
            page=BodyLines()
            page.feed(raw.decode("utf-8-sig"))
            page.close()
            arts,status,_=article_inventory(page.lines,False)
            editions[eli]=dict(eli=eli,title=title,role=role,sha256=hashlib.sha256(raw).hexdigest(),
                               index_status=status,articles=arts)
            labels[eli]={a["number"]:a["paragraphs"] for a in arts}
        ed=editions[eli]
        a,p=r["target_article"],r["target_paragraph"]
        locator=labels[eli]
        if a in locator and (not p or p in locator[a]):
            row["finding"]="address_in_cited_original"
        elif ed["index_status"]=="indexed_article_sequence":
            row["finding"]="address_absent_from_explicit_original_index"
        else:
            row["finding"]="target_index_incomplete"
        if role in {"official_consolidation","consolidation"}:
            row["finding"]=row["finding"].replace("original","consolidation")
    for path,rows in ((result,report),(ROOT/"data/national/referenced-editions.jsonl.gz",sorted(editions.values(),key=lambda e:e["eli"]))):
        body="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows).encode()
        if args.check:
            if gzip.decompress(path.read_bytes())!=body:
                raise ValueError(f"{path.name} differs")
        else:
            write_atomic(path,gzip.compress(body,mtime=0))
    print(len(editions),"identified editions",Counter(r["finding"] for r in report))


if __name__=="__main__":
    main()
