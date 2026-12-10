"""Preserve Croatia's 1991 adoption instruments and trace their named predecessor laws."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import time

from archive_changes import Client
from import_gazette import write_atomic
from import_statute_texts import BodyLines, HEADING
from check_historical_catalogue import title_key
from link_versions import ROOT, DATA


TITLE = re.compile(r"^\s*(?:(?:odluka|ukaz) o proglašenju )?zakona? o preuzimanju\b", re.I)
LAW = re.compile(r"\b((?:Zakon(?:a|u)?|zakonik)\s+(?:o\s+)?.{3,400}?)\s*\(\s*[«»“”\"']*\s*"
                 r"(?:Službeni\s+list|Sl\.\s*l(?:ist)?\.)\s*(?:SFRJ|FNRJ)?[^)]{0,220}\)", re.I)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--reuse", action="append", type=Path, default=[])
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    with gzip.open(ROOT / "data/annual/publications.jsonl.gz", "rt", encoding="utf-8") as f:
        selected = [r for r in map(json.loads,f) if "/1991/" in r["eli"] and TITLE.match(r["title"])]
    with gzip.open(DATA / "historical-catalogue.jsonl.gz", "rt", encoding="utf-8") as f:
        hist = defaultdict(list)
        for r in map(json.loads,f):
            hist[title_key(r["title"])].append(r["id"])
    client=Client(3.2)
    results=[]
    for r in selected:
        eli = r["eli"]
        stem = eli.split("/sluzbeni/")[1].replace("/","-")
        filename=stem+".html"
        path=args.cache/filename
        if not path.exists():
            earlier=next((d/filename for d in args.reuse if (d/filename).is_file()),None)
            if earlier:
                body=earlier.read_bytes()
            elif args.fetch:
                actual,body=client.get(client.url(eli))
                client.learn(actual)
            else:
                raise ValueError(f"{eli} missing from cache")
            if eli.encode() not in body:
                raise ValueError(f"{eli} identity mismatch")
            write_atomic(path, body)
        body=path.read_bytes()
        if eli.encode() not in body:
            raise ValueError(f"{eli} identity mismatch")
        doc=BodyLines()
        doc.feed(body.decode("utf-8-sig"))
        groups={}
        article=None
        for line in doc.lines:
            head=HEADING.fullmatch(line)
            if head:
                article=head[1]+(head[2] or "")
                groups.setdefault(article,[])
            elif article and re.match(r"^(?:Klasa\s*:|Urbroj\s*:|Broj\s*:\s*\d+[\s/-])",line,re.I):
                break
            elif article:
                groups[article].append(line)
        refs=[]
        for article,lines in groups.items():
            for idx,line in enumerate(lines,1):
                for match in LAW.finditer(line):
                    name=re.sub(r"^Zakona?\s+","Zakon ",match[1],flags=re.I)
                    refs.append(dict(article=article,block=idx,passage=match[0],title_candidate=name,
                                     same_title_catalogue_ids=hist.get(title_key(name),[])))
        results.append(dict(title=r["title"].strip(),eli=eli,source_sha256=hashlib.sha256(body).hexdigest(),
                            articles=groups,citation_leads=refs))
    payload="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in results).encode()
    target=DATA/"1991-adoptions.jsonl.gz"
    if args.check:
        if gzip.decompress(target.read_bytes())!=payload:
            raise SystemExit("1991 adoption inventory differs")
    else:
        target.write_bytes(gzip.compress(payload,mtime=0))
    print(len(results),"adoption-heading publications,",sum(len(r["citation_leads"]) for r in results),
          "named predecessor reference leads,",sum(not r["articles"] for r in results),"unparsed bodies")


if __name__=="__main__":
    main()
