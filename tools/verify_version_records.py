"""Capture and verify the government records referenced by statutory source histories."""

import argparse
from collections import Counter, defaultdict
from datetime import date
from email.utils import parsedate_to_datetime
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import unquote
from urllib.request import Request

from import_register import BASE, LOCATOR, Source, atomic_write, temporal_evidence
from check_historical_catalogue import title_key


ROOT = Path(__file__).resolve().parents[1]
NATIONAL = ROOT / "data/national"
ELI_BASE = "https://narodne-novine.nn.hr/eli/sluzbeni/"

# Original filename, issue and variant titles checked against the Gazette.
REVIEWED_FILENAMES = {
    "2600811": "1990/5/58",
    "2600812": "1990/5/59",
    "2600985": "1990/30/608",
    "2601410": "1991/34/959",
    "2601627": "1991/55/1512",
    "2601755": "1991/70/1845",
    "2602139": "1992/43/1091",
    "2602442": "1992/86/2229",
    "2602526": "1993/6/60",
    "2602840": "1993/66/1310",
    "2604043": "1995/34/682",
    "2605149": "1997/11/174",
    "2605284": "1997/33/482",
    "2605967": "1998/48/604",
    "2606038": "1998/66/805",
    "2606835": "1999/39/794",
    "2607407": "1999/128/2011",
    "2608068": "2000/73/1579",
    "2608485": "2000/131/2461",
    "2608741": "2001/34/604",
    "2609453": "2001/118/2001",
    "2610210": "2002/86/1427",
    "2614929": "2006/57/1353",
    "2616345": "2007/76/2407",
    "2618575": "2008/152/4155",
    "2619107": "2009/36/795",
    "2619111": "2009/36/792",
    "2619112": "2009/36/793",
    "2620992": "2010/48/1197",
    "2622146": "2011/14/265",
    "2622264": "2011/27/558",
    "2622625": "2011/55/1193",
    "2622926": "2011/84/1795",
    "2623010": "2011/90/1924",
    "2623680": "2012/12/337",
    "2624757": "2012/120/2586",
    "2624804": "2012/126/2705",
    "2625210": "2013/18/295",
    "2625211": "2013/18/299",
    "2627125": "2014/5/93",
    "2628711": "2014/147/2756",
    "2633306": "2018/46/866",
    "3017925": "2022/114/1712",
    "3108093": "2023/123/1701",
    "3110625": "2023/156/2395",
    "3113107": "2024/27/404",
    "3113874": "2024/36/574",
    "3120346": "2024/136/2246",
    "3121506": "2024/152/2515",
    "3128919": "2025/105/1474",
}



def get_links():
    with gzip.open(NATIONAL/"version-links.jsonl.gz", "rt", encoding="utf-8") as fp:
        return [json.loads(line) for line in fp]


def acquire(args, links):
    source = Source(args.fetch, args.snapshot_date, 1.13)
    grouped = defaultdict(list)
    for link in links:
        grouped[link["target_id"]].append(link)
    ids = sorted(grouped, key=lambda ident:(all(r["eli"] and r["method"] != "original_filename" for r in grouped[ident]), ident))
    cache = args.cache_dir
    receipt=cache/"capture-date.txt"
    if receipt.exists() and receipt.read_text(encoding="utf-8").strip()!=args.snapshot_date.isoformat():
        raise ValueError("The cached register capture day differs from --snapshot-date")
    if args.fetch and not receipt.exists():
        atomic_write(receipt,(args.snapshot_date.isoformat()+"\n").encode())
    counts = Counter()
    for pos,ident in enumerate(ids,1):
        path = cache/"details"/(ident+".json")
        if path.exists():
            counts["cached"] += 1
            continue
        for directory in args.reuse_dir:
            old = directory/(ident+".json")
            if old.exists():
                raw = old.read_bytes()
                obj = json.loads(raw)
                if obj.get("id") == ident and isinstance(obj.get("meta"),list) and not obj.get("cache_entry_kind"):
                    atomic_write(path,raw)
                    break
        if path.exists():
            counts["reused"] += 1
            continue
        try:
            source.read(path,Request(BASE+"/"+ident),lambda obj:obj["id"]==ident and isinstance(obj["meta"],list))
            counts["received"] += 1
        except HTTPError as exc:
            if exc.code!=404:
                raise
            captured=exc.headers.get("Date")
            if not captured or parsedate_to_datetime(captured).date()!=args.snapshot_date:
                raise ValueError(f"HTTP 404 fell outside the capture day for {ident}") from exc
            marker={"id":ident,"http_status":404,"response_date":args.snapshot_date.isoformat(),
                    "requested_url":BASE+"/"+ident,"cache_entry_kind":"http_error"}
            atomic_write(path,json.dumps(marker).encode())
            counts["http_404"] += 1
        if pos%50==0:
            print(f"Read {pos}/{len(ids)} unique target records",flush=True)
    print(dict(counts),flush=True)


def index_annual(directory):
    by_eli = {}
    by_title = defaultdict(set)
    descriptions = {}
    for path in sorted(directory.glob("*.csv")):
        with path.open(encoding="utf-8-sig",newline="") as fp:
            for row in csv.DictReader(fp,delimiter="\t"):
                eli = row["Poveznica"].strip()
                url = re.fullmatch(r"https://narodne-novine\.nn\.hr/eli/sluzbeni/(\d{4})/(\d+)/(\d+(?:/\d+)?)",eli)
                if not url:
                    continue
                title = row["Naziv dokumenta"].strip()
                by_eli[eli] = title
                by_title[int(url[1]),int(url[2]),title_key(title)].add(eli)
                descriptions[eli]={"title":title,"kind":row["Vrsta dokumenta"],
                                   "role":row["Cjeloviti dokument/izmjene/dopune/ukinut"],
                                   "issuer":row["Donositelj dokumenta"]}
    return by_eli,by_title,descriptions


def filename_eli(link,year,issue):
    link = unquote(link or "")
    modern = re.search(r"/(\d{4})_\d{2}_(\d+)_(\d+)\.html?(?:$|[?#])",link,re.I)
    legacy = re.search(r"/www\.nn\.hr/clanci/sluzbeno/(\d{4})/(\d+)\.htm(?:$|[?#])",link,re.I)
    if modern and (int(modern[1]),int(modern[2]))==(year,issue):
        item = int(modern[3])
    elif legacy and int(legacy[1])==year:
        item = int(legacy[2])
    else:
        return None
    return f"https://narodne-novine.nn.hr/eli/sluzbeni/{year}/{issue}/{item}"


def publication_link(record, link, annual, accepted):
    by_eli,by_title,_ = annual
    loc = LOCATOR.search(link["title"])
    supplement = re.search(r"\(NN (\d+)[A-Z]/(\d{4})\)\s*(?:-\s*NE VAŽI!)?$",link["title"])
    file_url = record.get("public-file")
    result = {"eli":None,"source":file_url,"record_url":link["record_url"]}
    if record.get("http_status"):
        result["detail_http_status"]=record["http_status"]
    if not supplement and (not loc or loc[1]!="NN" or int(loc[3])<1990):
        result["method"]="outside_annual_index"
        return result
    year,issue = (int(supplement[2]),int(supplement[1])) if supplement else (int(loc[3]),int(loc[2]))
    name=title_key(link["title"][:(supplement or loc).start()])
    if supplement:
        result["catalogue_supplement_issue"] = supplement[0].strip()
    possible=by_title.get((year,issue,name),set())
    filename=filename_eli(file_url,year,issue)
    if filename in by_eli:
        result["filename_eli"]=filename
        result["annual_title"]=by_eli[filename]
        if possible and filename not in possible:
            result.update(method="filename_and_title_conflict", title_matches=sorted(possible))
        elif title_key(re.sub(r"\s*\(NN br\. \d+[A-Z]\)\s*$","",by_eli[filename]))==name or accepted.get(link["target_id"])==filename:
            result.update(eli=filename,method="original_filename")
        else:
            result["method"]="filename_requires_title_review"
    elif len(possible)==1:
        found=next(iter(possible))
        result.update(eli=found,method="exact_full_annual_title_in_issue",annual_title=by_eli[found])
    else:
        result.update(method="unresolved",title_matches=sorted(possible))
    body_reviews = {"2601329":("1991/26/732","The Gazette web title names a misdemeanour law. The decision heading and clause I identify the Civil Procedure Act and the federal issue list printed in the catalogue."),
                    "3142553":("2026/142/1788","The official text amends the contributions statute in the cited issue. The catalogue relation omits the words 'i dopuni' and the detail endpoint returned HTTP 404.")}
    if link["target_id"] in body_reviews and not result["eli"]:
        tail,note=body_reviews[link["target_id"]]
        eli=ELI_BASE+tail
        if eli not in by_eli or not eli.startswith(ELI_BASE+f"{year}/{issue}/"):
            raise ValueError(f"Issue changed for reviewed source {eli}")
        result.update(eli=eli,method="reviewed_publication_text",annual_title=by_eli[eli],review_note=note)
    return result


def identity_results(cache, links, annual, accepted):
    result={}
    for link in links:
        ident=link["target_id"]
        if ident in result or (link["eli"] and link["method"]=="exact_issue_title"):
            continue
        path=cache/"details"/(ident+".json")
        if path.exists():
            result[ident]=publication_link(json.loads(path.read_bytes()),link,annual,accepted)
    return dict(sorted(result.items()))


OPERATIVE_NOTE = re.compile(r"prestaj|prestank|ukinut|ukid[ae]|stavlj.{0,20}izvan snage|stupanj|stupa(?:ju)? na snagu|primjenj|počet.{0,8}primjene",re.I)

# The successor's repeal clause explicitly identifies the old enactment's issue.
REPEALED_EDITIONS = [
    ("2611874","2025/136/2009","46–47","2025-11-13"),
    ("2625012","2026/69/829","44–45","2026-07-07"),
    ("2625716 2628994 2634559","2026/69/831","141–142","2026-07-29"),
    ("2626841","2026/86/1071","118–119","2026-11-20"),
    ("2633382 2634749 2637503","2026/114/1367","196–197","2026-10-15"),
    ("2634957","2026/22/254","389–390","2026-03-13"),
    ("2635747","2024/136/2241","17–18","2024-12-05"),
]

# Own Gazette commencement clauses for records with absent/conflicting detail.
COMMENCEMENTS = [
    ("3112496","2024/14/255","38","2024-02-15","The date labelled cessation in the record is the amendment's commencement under its own eighth-day clause."),
    ("3121511","2024/152/2518","6","2025-12-09","The amendment expressly fixes this date."),
    ("3122952","2025/17/164","63","2025-06-01","The amendment expressly fixes this date."),
    ("3121093","2024/145/2378","3","2025-01-01","The amendment expressly fixes this date."),
    ("3132131","2025/146/2167","26","2025-12-11","The amendment commences on the eighth day after publication."),
    ("3136722","2026/55/690","33","2026-06-04","The statute commences on the eighth day after publication."),
    ("3136724","2026/55/692","70","2026-06-04","General commencement on the eighth day after publication. New article 92a(1), (4) and (6) is delayed a further year."),
    ("3137250","2026/69/830","31","2026-07-07","The statute commences on the eighth day after publication."),
    ("3141811","2026/132/1578","I–II","2026-11-17","This government decision repeals the previous retail price-list decision on the stated date."),
    ("3142553","2026/142/1788","11","2027-01-01","The amendment expressly fixes a future commencement."),
    ("3142554","2026/142/1787","14–15","2027-01-01","Future commencement. Article 14 separately ends the amended article 7a on 30 June 2029."),
    ("3142555","2026/142/1786","10","2026-12-17","Future commencement on the eighth day after publication."),
    ("3140010","2026/114/1370","44","2027-01-01","The amendment expressly fixes a future commencement."),
]


def primary_reviews():
    rows={}
    for ids,eli,articles,day in REPEALED_EDITIONS:
        for ident in ids.split():
            rows[ident]={"finding":"successor_repeals_cited_edition","source":ELI_BASE+eli,
                         "articles":articles,"date":day,"scope":"Previous base statute as amended or corrected. Transitional applications require separate examination."}
    for ident,eli,articles,day,scope in COMMENCEMENTS:
        rows[ident]={"finding":"own_commencement_clause","source":ELI_BASE+eli,"articles":articles,"date":day,"scope":scope}
    fishery=rows["3112496"]
    fishery["additional_sources"]=[ELI_BASE+"2026/98/1189"]
    fishery["scope"]+=" The September 2026 fishing restriction explicitly invokes the statute as amended through NN 14/2024."
    return rows


def note_evidence(meta):
    result=[]
    for label in ("Napomene", "Napomena"):
        items=meta.get(label,[])
        dated={item["note_number"]:item for item in temporal_evidence(items)}
        for num,item in enumerate(items,1):
            value=(item.get("val") or "").strip()
            if num in dated:
                entry=dated[num]
            elif OPERATIVE_NOTE.search(value):
                entry={"note_number":num,"role":"operative_note","dates":[],"single_unqualified_date":False}
            else:
                continue
            if entry["role"]=="other" and OPERATIVE_NOTE.search(value):
                entry["role"]="operative_note"
            entry["label"]=label
            if not entry["single_unqualified_date"]:
                entry["wording"]=value
            result.append(entry)
    return result


def describe_status(labels, evidence, cutoff):
    starts=[d for e in evidence if e["role"]=="commencement" and e["single_unqualified_date"] for d in e["dates"] if not d.startswith("invalid:")]
    ends=[d for e in evidence if e["role"]=="cessation" and e["single_unqualified_date"] for d in e["dates"] if not d.startswith("invalid:")]
    qualified=[e for e in evidence if e["role"] in ("commencement","cessation","application","operative_note") and not e["single_unqualified_date"]]
    if labels==["NE VAŽI!"]:
        if ends and max(ends)<=cutoff:
            return "catalogue_inactive_with_cessation_date"
        return "catalogue_inactive_check_cessation_evidence"
    if starts and min(starts)>cutoff and not any(e["role"]=="commencement" for e in qualified):
        return "catalogue_future_commencement"
    if labels==["VAŽEĆI PROPIS"]:
        if ends and min(ends)<=cutoff:
            return "active_label_conflicts_with_cessation_date"
        if qualified or ends or not starts:
            return "catalogue_active_review_dates"
        return "catalogue_active_with_commencement_date"
    return "catalogue_status_unspecified_or_mixed"


def version_records(cache, links, annual, evidence, date_string):
    reviews=primary_reviews()
    grouped=defaultdict(list)
    for link in links:
        grouped[link["target_id"]].append(link)
    for ident,relations in sorted(grouped.items()):
        path=cache/"details"/(ident+".json")
        if not path.exists():
            raise ValueError(f"Missing detail for {ident}")
        record=json.loads(path.read_bytes())
        if record["id"]!=ident:
            raise ValueError(f"Wrong catalogue ID for {ident}")
        original=relations[0]
        row={"id":ident,"as_of":date_string,"record_url":BASE+"/"+ident,
             "title":record.get("title") or original["title"],
             "cited_by":[{"id":r["parent_id"],"relation":r["relation"]} for r in relations]}
        cited_titles=sorted({r["title"] for r in relations})
        if cited_titles!=[row["title"]]:
            row["cited_titles"]=cited_titles
        elis={r["eli"] for r in relations if r["eli"]}
        if ident in evidence and evidence[ident].get("eli"):
            elis.add(evidence[ident]["eli"])
        if len(elis)>1:
            raise ValueError(f"Different relation source ELIs for {ident}: {elis}")
        row["eli"]=next(iter(elis),None)
        if row["eli"]:
            row["gazette_publication"]=annual[2].get(row["eli"])
        if ident in reviews:
            row["primary_status_review"]=reviews[ident]
        if record.get("cache_entry_kind")=="http_error":
            row.update(retrieval_status=record["http_status"],status_evidence="detail_unavailable_http_404",
                       response_date=record.get("response_date",record.get("date")),
                       record_status=[],source_file=None,record_sha256=None,temporal_evidence=[])
            yield row
            continue
        row["record_sha256"]=hashlib.sha256(json.dumps({k:record.get(k) for k in ("id","title","meta","public-file")},
                                                 ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        fields={m["label"]:m["data"] for m in record["meta"]}
        row["record_type"]=[i["val"] for i in fields.get("Vrsta propisa",fields.get("Vrsta akta",[]))]
        row["record_status"]=[i["val"] for i in fields.get("Status propisa",[])]
        row["source_file"]=record.get("public-file")
        row["temporal_evidence"]=note_evidence(fields)
        row["status_evidence"]=describe_status(row["record_status"],row["temporal_evidence"],date_string)
        row["catalogue_relations"]={label:[{"id":i.get("ri"),"title":i["val"]} for i in items] for label,items in fields.items()
                                    if re.search(r"izmjen|dopun|pročišćen|isprav|osnovni dokument|temeljni propis|vidi i|stavlja|prestaje",label,re.I)}
        loc=LOCATOR.search(original["title"])
        if loc and loc[1]=="NN":
            filename=filename_eli(row["source_file"],int(loc[3]),int(loc[2]))
            if filename and row["eli"] and filename!=row["eli"]:
                row["source_conflict"]={"record_filename_eli":filename,"record_filename_title":annual[0].get(filename),
                                        "linked_issue_title_eli":row["eli"],"linked_issue_title":annual[0].get(row["eli"])}
        yield row


def emit(path, raw, check):
    if path.suffix==".gz":
        if check:
            if gzip.decompress(path.read_bytes())!=raw:
                raise ValueError(f"Stale {path.name}")
            return
        raw=gzip.compress(raw,mtime=0)
    if check:
        if path.read_bytes()!=raw:
            raise ValueError(f"Stale {path.name}")
    else:
        atomic_write(path,raw)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir",type=Path,required=True)
    parser.add_argument("--snapshot-date",type=date.fromisoformat,required=True)
    parser.add_argument("--reuse-dir",type=Path,action="append",default=[],help="Same-day verified raw detail cache")
    parser.add_argument("--annual-dir",type=Path,help="Directory with official annual Gazette TSV exports")
    parser.add_argument("--identities-only",action="store_true",help="Process non-title matches before the rest of the records")
    parser.add_argument("--check",action="store_true",help="Compare regenerated outputs with the delivered artifacts")
    parser.add_argument("--fetch",action="store_true")
    args=parser.parse_args()
    links=get_links()
    want=[r for r in links if not r["eli"] or r["method"]!="exact_issue_title"]
    acquire(args,want if args.identities_only else links)
    annual=index_annual(args.annual_dir or args.cache_dir.parent/"annual")
    if not annual[0]:
        raise ValueError("An official annual gazette cache is required to verify identities")
    reviewed={k:ELI_BASE+tail for k,tail in REVIEWED_FILENAMES.items()}
    evidence=identity_results(args.cache_dir,links,annual,reviewed)
    if set(evidence)!={r["target_id"] for r in want}:
        raise ValueError("One or more identity records were missing from the cache")
    emit(NATIONAL/"version-identity.json",(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n").encode(),args.check)
    if not args.identities_only:
        rows=list(version_records(args.cache_dir,links,annual,evidence,args.snapshot_date.isoformat()))
        data="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows).encode()
        emit(NATIONAL/"version-records.jsonl.gz",data,args.check)
        print(f"Verified {len(links)} relations to {len(rows)} distinct catalogue records.",flush=True)


if __name__=="__main__":
    main()
