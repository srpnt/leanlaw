"""Follow explicit catalogue links from treaty records to domestic publication records."""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from datetime import timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from import_gazette import write_atomic
from import_ratifications import CUTOFF, DATA, additional_source_candidates, get, text
from reconcile_ratifications import BASE, key, load

PUB = re.compile(r"((?:ustavni )?zakon\b.+?)[ ,;]*\(?\s*NN\s*[-–]\s*MU\s+(\d+)\s*/\s*(\d{4})\s*\)?\s*\)?[. ]*$",re.I)


def published(title):
    clean=re.sub(r"(?:[. ]+NE VAŽI[!. ]*)$","", " ".join(title.split()), flags=re.I)
    match = PUB.fullmatch(clean)
    return (int(match[3]), int(match[2]), key(match[1])) if match else None


def nested(title):
    for marker in re.finditer(r"\(\s*(?=(?:ustavni )?zakon\b)",title,re.I):
        publication = published(title[marker.end():])
        if publication:
            return publication
    return None


def fields(obj, label):
    return [v for field in obj.get("meta",[]) if field["label"]==label for v in field["data"]]


def government_file_key(url, expected_year, expected_issue):
    """Return an exact Gazette identity from government-published NN file paths."""
    if not url or not url.startswith(("https://sredisnjikatalogrh.gov.hr/indigo/","https://narodne-novine.nn.hr/")):
        return None
    old=re.search(r"/www\.nn\.hr/clanci/medjunarodni/(\d{4})/(\d+)\.html?$",url,re.I)
    if old and int(old[1])==expected_year:
        return expected_year,expected_issue,int(old[2])
    modern=re.search(r"/narodne-novine\.nn\.hr/clanci/medunarodni/(?:full/)?(\d{4})_\d+_(\d+)_(\d+)\.html?$",url,re.I)
    if modern and (int(modern[1]),int(modern[2]))==(expected_year,expected_issue):
        return expected_year,expected_issue,int(modern[3])
    return None


def title_in_document(normalized_title,cache,row):
    p=cache/"texts"/row["url"].rsplit("/",1)[1]
    if not p.exists():return False
    html=p.read_text("utf-8-sig").split('id="html-content-frame"',1)[-1].split('id="sticky-anchor2"',1)[0]
    return normalized_title in key(text(html))


def folded(title):
    letters=unicodedata.normalize("NFKD",key(title).replace("đ","d"))
    return "".join(c for c in letters if c.isalnum())


def alternative_titles(cache):
    titles=defaultdict(set)
    for filename in ["publications.json","additional-publications.json"]:
        for r in json.loads((DATA/filename).read_bytes())["publications"]:
            if r.get("source_kind")!="statute":continue
            k=r["year"],r["issue"]
            titles[k,folded(r["title"])].add(r["url"])
            name=r["url"].rsplit("/",1)[1]
            p=cache/"texts"/name
            if r.get("alternate_publication") or not p.exists():p=cache/"alternate"/name
            if not p.exists():continue
            html=p.read_text("utf-8-sig").split('id="html-content-frame"',1)[-1].split('id="sticky-anchor2"',1)[0]
            html=re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>|<!--.*?-->","",html,flags=re.I|re.S)
            body=text(html).replace("\u00ad","")[:7500]
            prom=re.search(r"\bproglašavam\s+(zakon\s+.{4,1200}?)\s*[,]?\s*\bkoj(?:ega|eg|i)\s+(?:je|su)\s+",body,re.I)
            if prom:
                titles[k,folded(prom[1])].add(r["url"])
    return titles


def record(cache, rid, fetch, clock):
    path = cache/"details"/(rid+".json")
    missing=cache/"details"/(rid+".error.json")
    if missing.exists():
        return json.loads(missing.read_bytes()),sha256(missing.read_bytes()).hexdigest()
    old = cache/("register-"+rid+".json")
    if not path.exists() and old.exists():
        write_atomic(path,old.read_bytes())
    if not path.exists():
        if not fetch:
            raise FileNotFoundError(path)
        url=BASE+"/"+rid+"?catalog=1"
        for attempt in range(3):
            time.sleep(max(0,clock[0]+1.3-time.monotonic()))
            clock[0]=time.monotonic()
            try:
                with urlopen(Request(url,headers={"User-Agent":"Croatian-law-pilot/0.1 (public catalogue inventory)"}),timeout=30) as reply:
                    dt=parsedate_to_datetime(reply.headers["Date"]).astimezone(timezone.utc).date()
                    if dt!=CUTOFF:
                        raise ValueError(f"{rid}: response outside snapshot day")
                    raw=reply.read()
                if json.loads(raw).get("id")!=rid:
                    raise ValueError(f"{rid}: response ID mismatch")
                write_atomic(path,raw)
                break
            except HTTPError as exc:
                if exc.code in (404,410) or attempt==2:
                    error={"id":rid,"unavailable":True,"http_status":exc.code,"url":url}
                    content=(json.dumps(error,ensure_ascii=False,indent=2)+"\n").encode()
                    write_atomic(missing,content)
                    return error,sha256(content).hexdigest()
                time.sleep(2**attempt)
            except OSError:
                if attempt==2:
                    raise
                time.sleep(2**attempt)
    raw=path.read_bytes()
    obj=json.loads(raw)
    if obj.get("id")!=rid:
        raise ValueError(f"{rid}: cached ID mismatch")
    return obj,sha256(raw).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    (args.cache/"details").mkdir(parents=True,exist_ok=True)
    clock=[0.0]
    for evidence in json.loads((DATA/"register-identity-reviews.json").read_bytes()).values():
        if "source_file" not in evidence:continue
        path=args.cache/evidence["source_file"]
        path.parent.mkdir(parents=True,exist_ok=True)
        raw=get(evidence["source"],path) if args.fetch else path.read_bytes()
        if sha256(raw).hexdigest()!=evidence["sha256"]:raise ValueError(f"{path.name}: independent edition evidence changed")
    allrec=load(args.cache/"register","all",None,False)
    names=alternative_titles(args.cache)
    by=defaultdict(list)
    by_id=defaultdict(list)
    candidates=json.loads((DATA/"catalogue.json").read_bytes())["candidate_publications"]
    for c in candidates+additional_source_candidates(args.cache,candidates):
        by[c["year"],c["issue"],key(c["title"])].append(c)
        if c["item"].isdigit():
            by_id[c["year"],c["issue"],int(c["item"])].append(c)
    children=defaultdict(list)
    direct=defaultdict(list)
    for rid,title in allrec.items():
        if (k:=published(title)):
            direct[k].append(rid)
        elif (k:=nested(title)):
            children[k].append(rid)
    parents={}
    unlinked=[]
    # Prioritize the publications that already have exact Gazette title matches.
    for i,k in enumerate(sorted(set(direct)|set(children),key=lambda k:(k not in by,k)),1):
        parent_ids=set(direct.get(k,[]))
        child_source={}
        for child_id in sorted(children.get(k,[])):
            child,child_hash=record(args.cache,child_id,args.fetch,clock)
            if child.get("unavailable"):
                unlinked.append({"year":k[0],"issue":k[1],"title_normalized":k[2],"inaccessible_child":child})
                continue
            targets=[x["ri"] for x in fields(child,"Vidi") if x.get("ri") and published(x["val"])==k]
            if targets:
                parent_ids.update(targets)
                child_source={rid:{"id":child_id,"sha256":child_hash} for rid in targets}
                break
        if not parent_ids:
            unlinked.append({"year":k[0],"issue":k[1],"title_normalized":k[2],"child_record_ids":children[k]})
        for rid in sorted(parent_ids):
            obj,h=record(args.cache,rid,args.fetch,clock)
            if obj.get("unavailable"):
                unlinked.append({"year":k[0],"issue":k[1],"title_normalized":k[2],"inaccessible_parent":obj,
                                 "via_child":child_source.get(rid)})
                continue
            if published(obj["title"])!=k:
                raise ValueError(f"{rid}: parent title changed")
            file_key=government_file_key(obj.get("public-file"),k[0],k[1])
            file_rows=by_id.get(file_key,[])
            parents[rid]={"id":rid,"title":obj["title"],"year":k[0],"issue":k[1],
                          "api":BASE+"/"+rid+"?catalog=1","sha256":h,"via_child":child_source.get(rid),
                          "document_types":[x["val"] for x in fields(obj,"Tip dokumentacije")],
                          "domestic_status":[x["val"] for x in fields(obj,"Status propisa")],
                          "notes":[x["val"] for x in fields(obj,"Napomena")],
                          "public_file":obj.get("public-file"),
                          "gazette_exact_matches":[x["url"] for x in by.get(k,[])],
                          "gazette_folded_title_matches":sorted(names.get(((k[0],k[1]),folded(k[2])),[])),
                          "gazette_file_identity_candidates":[{"url":x["url"],"title":x["title"],
                              "normalized_title_similarity":round(SequenceMatcher(None,k[2],key(x["title"]),autojunk=False).ratio(),4),
                              "parent_title_in_publication":k[2]==key(x["title"]) or title_in_document(k[2],args.cache,x)}
                              for x in file_rows]}
        if i%50==0:
            print(i,"parent titles examined;",len(parents),"parent records",flush=True)
    out={"as_of":str(CUTOFF),"method":"Direct domestic register title or explicit Vidi link with matching domestic statute title and NN-MU issue/year. Status and notes are copied only from the domestic statute record.",
         "parent_records":list(sorted(parents.values(),key=lambda r:(r["year"],r["issue"],r["id"]))),
         "unresolved_links":unlinked}
    encoded=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
    target=DATA/"domestic-register.json"
    if args.check:
        if target.read_bytes()!=encoded:
            raise ValueError("domestic register reconciliation changed")
    else:
        write_atomic(target,encoded)
    print("Parents",len(parents),"unresolved",len(unlinked),"status",Counter(tuple(v["domestic_status"]) for v in parents.values()),flush=True)


if __name__=="__main__":
    main()
