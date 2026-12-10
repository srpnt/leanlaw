"""Reconcile domestic statute titles with the government's international catalogue."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from import_gazette import write_atomic
from import_ratifications import DATA, CUTOFF

BASE = "https://sredisnjikatalogrh.gov.hr/api/search"
PAGE = 100


def load(cache, name, indicator, fetch):
    results = {}
    page = 1
    expected = None
    while True:
        path=cache/f"{name}-{page:02}.json"
        if fetch and not path.is_file():
            params={"db":"murh","page":page,"size":PAGE,"catalogFilter":"","checkboxFilter":"searchonly[]=title",
                    "highlight":0,"linksFilter":"","search-results":1}
            filtering=([{"key":"indikator","values":indicator}] if indicator else [])
            req=Request(BASE+"?"+urlencode(params),data=json.dumps(filtering).encode(),
                        headers={"Content-Type":"application/json"})
            time.sleep(0.85)
            with urlopen(req, timeout=30) as reply:
                dt=parsedate_to_datetime(reply.headers["Date"]).astimezone(timezone.utc).date()
                if dt != CUTOFF:
                    raise ValueError(f"{path.name}: response outside snapshot day")
                raw=reply.read()
            payload=json.loads(raw)
            if not isinstance(payload.get("data"),list):
                raise ValueError(f"{path.name}: missing data array")
            write_atomic(path,raw)
        obj=json.loads(path.read_bytes())
        total=obj["meta"]["total"]
        if expected is not None and total!=expected:
            raise ValueError("register total changed across pages")
        expected=total
        for r in obj["data"]:
            if r["id"] in results:
                raise ValueError(f"duplicate {name} row {r['id']}")
            results[r["id"]]=r["title"]
        if len(results)>=expected:
            break
        if len(obj["data"])!=PAGE:
            raise ValueError(f"{path}: incomplete page")
        page+=1
    if len(results)!=expected:
        raise ValueError(f"{name}: result count mismatch")
    return results


def key(title):
    s=unicodedata.normalize("NFKC",title).replace("\u00ad","").casefold()
    s=" ".join(re.findall(r"\w+",s)).strip()
    s=re.sub(r"^(?:(?:odluk[au] [o0] proglašenju )?zakona |\d+ \d+ \d+ \d+ zakon |odzakon |odluku o proglzakon )","zakon ",s)
    return re.sub(r"^zakono potvrđivanju ","zakon o potvrđivanju ",s)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    cache=args.cache/"register"
    cache.mkdir(parents=True,exist_ok=True)
    allrec=load(cache,"all",None,args.fetch)
    active=load(cache,"current","Da",args.fetch)
    inactive=load(cache,"noncurrent","Ne",args.fetch)
    if (set(active)&set(inactive)) or (set(active)|set(inactive))-set(allrec):
        raise ValueError("inconsistent register status partitions")
    by={}
    unlinked={}
    for rid,title in allrec.items():
        # A child treaty record can mention its ratification statute in parentheses;
        # the parent record's title itself must be a domestic statute.
        m=re.fullmatch(r"\s*(.+?)[ ,;]*\(?\s*NN\s*[-–]\s*MU\s+(\d+)\s*/\s*(\d{4})\s*\)?[. ]*",title,re.I)
        if not m:
            continue
        clean=key(m[1])
        if not re.match(r"^(?:ustavni )?zakon\b",clean):
            continue
        item=dict(id=rid,title=title,api=BASE+"/"+rid+"?catalog=1",
                  status="listed_current" if rid in active else "listed_noncurrent" if rid in inactive else "status_unspecified")
        by.setdefault((int(m[3]),int(m[2]),clean),[]).append(item)
        unlinked[rid]=item
    allrows=[]
    for r in json.loads((DATA/"catalogue.json").read_text("utf8"))["candidate_publications"]:
        found=by.get((r["year"],r["issue"],key(r["title"])),[])
        for x in found:
            unlinked.pop(x["id"],None)
        allrows.append({"url":r["url"],"title":r["title"],"issue":r["issue"],"year":r["year"],
                        "register_matches":found})
    obj={"as_of":CUTOFF.isoformat(),"register_collection":"murh",
         "all_register_records":len(allrec),"all_current_register_records":len(active),
         "all_noncurrent_register_records":len(inactive),
         "match_rule":"direct statute title and NN-MU issue/year; unique matches carry the domestic record's status",
         "publications":allrows,"unmatched_statute_register_titles":list(unlinked.values())}
    encoded=json.dumps(obj,ensure_ascii=False,indent=2)+"\n"
    path=DATA/"register-status.json"
    if args.check:
        if path.read_text("utf8")!=encoded:
            raise ValueError("domestic statute status reconciliation differs")
    else:
        write_atomic(path,encoded.encode())
    counts=Counter(r["register_matches"][0]["status"] for r in allrows if len(r["register_matches"])==1)
    print(len(allrec),len(active),len(inactive),dict(counts), "unmatched direct statute register records",len(unlinked))


if __name__=="__main__":
    main()
