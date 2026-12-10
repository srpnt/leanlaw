"""Verify ordinary-series gazette body availability and archive missing official text formats."""

import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
import hashlib
import json
from html import unescape
from pathlib import Path
import re
from urllib.parse import urljoin
from zipfile import ZipFile

from archive_changes import Client
from check_historical_catalogue import title_key
from import_gazette import write_atomic
from import_statute_texts import BodyLines, ROOT
from archive_ordinary_series import selection


def body_lines(raw):
    p=BodyLines()
    p.feed(raw.decode("utf-8-sig"))
    p.close()
    p.line()
    return p.lines


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original",type=Path,required=True)
    p.add_argument("--amendment",type=Path,required=True)
    p.add_argument("--ordinary-supplement",type=Path)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    selected,previous=selection()
    reviewed=json.loads((ROOT/"data/national/alternate-text-reviews.json").read_bytes())
    base=json.loads((ROOT/"data/statutes/manifest.json").read_bytes())["records"]
    original={r["eli"]:r for r in base if r.get("eli")}
    client=Client(1.7)
    statuses=Counter()
    cases=[]
    with ExitStack() as stack:
        archives={k:stack.enter_context(ZipFile(getattr(args,k))) for k in ("original","amendment")}
        entries=[dict(eli=eli,title=selected.get(eli,eli),**info) for eli,info in previous.items() if eli]
        if args.ordinary_supplement:
            archives["ordinary_supplement"]=stack.enter_context(ZipFile(args.ordinary_supplement))
            seen={r["eli"] for r in entries}
            manifest=gzip.decompress(archives["ordinary_supplement"].read("ordinary-source-manifest.jsonl.gz"))
            entries.extend(r for r in map(json.loads,manifest.splitlines()) if r["eli"] not in seen)
        by_eli={r["eli"]:r for r in entries}
        for r in sorted(entries,key=lambda r:r["eli"]):
            eli=r["eli"]
            raw=archives[r["collection"]].read(r["member"])
            if hashlib.sha256(raw).hexdigest()!=r["sha256"]:
                raise ValueError(f"{eli} archive hash mismatch")
            lines=body_lines(raw)
            if lines and len(" ".join(lines))>120:
                statuses["html_body_available"]+=1
                continue
            case=dict(eli=eli,title=r["title"],landing_sha256=r["sha256"])
            cases.append(case)
            old=original.get(eli,{})
            format_=old.get("text_format")
            if eli in reviewed:
                record=reviewed[eli]
                if "cache_file" in record:
                    path=args.cache/record["cache_file"]
                    if args.fetch and not path.exists():
                        _,content=client.get(record["source"])
                        write_atomic(path,content)
                    content=path.read_bytes()
                else:
                    other=by_eli[record["source"]]
                    content=archives[other["collection"]].read(other["member"])
                if hashlib.sha256(content).hexdigest()!=record["sha256"]:
                    raise ValueError(f"{eli} alternate source hash mismatch")
                case.update(record)
            elif format_ in {"print_html","pdf"} and old.get(format_+"_sha256"):
                case.update(status="alternate_in_original_archive",format=format_,sha256=old[format_+"_sha256"],
                            source=old[format_+"_url"])
            else:
                text=raw.decode("utf-8-sig")
                match=re.search(r"fullViewLink\s*=\s*['\"]([^'\"]+)['\"]",text)
                name=eli.split("/sluzbeni/")[1].replace("/","-")
                if match:
                    url=urljoin(eli,unescape(match[1]))
                    path=args.cache/(name+".html")
                    if args.fetch and not path.exists():
                        _,content=client.get(url)
                        write_atomic(path,content)
                    if path.exists():
                        content=path.read_bytes()
                        html=content.decode("utf-8-sig")
                        heading=re.search(r"<h3[^>]*>(.*?)</h3>",html,re.I|re.S)
                        if heading and title_key(r["title"]) in title_key(unescape(heading[1])) and len(" ".join(body_lines(content)))>120:
                            case.update(status="official_print_html",source=url,cache_file=path.name,
                                        sha256=hashlib.sha256(content).hexdigest())
                if "status" not in case:
                    case.update(status="landing_page_requires_review")
                    if match:
                        case.update(print_source=urljoin(eli,unescape(match[1])))
            statuses[case["status"]]+=1
    print(dict(statuses))
    if not args.ordinary_supplement:
        return
    out=dict(coverage=dict(statuses),short_or_empty_gazette_bodies=cases)
    payload=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
    dest=ROOT/"data/national/alternate-texts.json"
    if args.check:
        if dest.read_bytes()!=payload:
            raise ValueError("Text format audit differs")
    else:
        write_atomic(dest,payload)


if __name__=="__main__":
    main()
