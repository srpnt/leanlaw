"""Join NN and Central Catalogue evidence while retaining temporal inconsistencies."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
import re
from pathlib import Path

from import_gazette import write_atomic
from import_ratifications import CUTOFF, DATA


def register_dates(rec):
    dates=set()
    unparsed=[]
    for note in rec["notes"]:
        if not re.match(r"Datum stupanja na snagu",note,re.I):continue
        m=re.fullmatch(r"Datum stupanja na snagu:\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})\.?\s*",note,re.I)
        if m:
            try:
                dates.add(date(int(m[3]),int(m[2]),int(m[1])).isoformat())
                continue
            except ValueError:
                pass
        unparsed.append(note)
    return {"domestic_commencement_dates":sorted(dates),"unparsed_commencement_notes":unparsed}


def assess(r, candidates, media):
    recs=[{"id":s["id"],"api":s["api"],"record_title":s["title"],"document_types":s["document_types"],
           "domestic_status":s["domestic_status"],**register_dates(s),
           "join":match} for s,match in candidates]
    dates={d for reg in recs for d in reg["domestic_commencement_dates"]}
    pdf_evidence=[]
    for source in media:
        for clause in source.get("verified_domestic_clauses",[]):
            effective=date.fromisoformat(r["publication_date"])+timedelta(days=clause["days_after_publication"])
            pdf_evidence.append({"source":source["url"],"sha256":source["sha256"],
                                 "page":clause["page"],"article":clause["article"],"date":str(effective)})
    gazette_dates={c["date"] for c in pdf_evidence}
    if r.get("domestic_commencement_date"):gazette_dates.add(r["domestic_commencement_date"])
    gazette=next(iter(gazette_dates)) if len(gazette_dates)==1 else None
    dates.update(gazette_dates)
    if len(recs)>1:
        status="conflicting_register_identity"
    elif len(recs)==1:
        reg=recs[0]
        if reg["domestic_status"]==["Važeći"]:
            status=("current_record_future_commencement_review" if any(d>str(CUTOFF) for d in dates)
                    else "listed_current_commenced" if dates else "listed_current_date_unverified")
        elif reg["domestic_status"] in (["Nevažeći"],["Nevažeće"]):
            status="listed_noncurrent"
        else:
            status="register_status_unspecified_or_unrecognized"
    else:
        status="commencement_only" if gazette else "unresolved"
    return {"url":r["url"],"eli":r.get("eli"),"title":r.get("promulgated_title") or r["title"],"year":r["year"],"issue":r["issue"],"item":r["item"],
            "publication_date":r["publication_date"],"statute_role":r.get("statute_role"),
            "gazette_commencement_date":gazette,"gazette_html_commencement_date":r.get("domestic_commencement_date"),
            "gazette_pdf_commencement":pdf_evidence,"register_records":recs,
            "commencement_date_conflict":len(dates)>1,"status_at_cutoff":status}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    sources=[r for name in ("publications.json","additional-publications.json")
             for r in json.loads((DATA/name).read_bytes())["publications"]]
    media={r["url"]:r["resources"] for r in json.loads((DATA/"media.json").read_bytes())["publications"]}
    lookup={r["url"]:r for r in sources}
    by=defaultdict(list)
    unresolved=[]
    confirmed_register_only=[]
    reviews=json.loads((DATA/"register-identity-reviews.json").read_bytes())
    for rec in json.loads((DATA/"domestic-register.json").read_bytes())["parent_records"]:
        exact=rec["gazette_exact_matches"]
        folded=rec["gazette_folded_title_matches"]
        files=rec["gazette_file_identity_candidates"]
        reviewed=reviews.get(rec["id"])
        if reviewed:
            if reviewed["edition"]!=[rec["year"],rec["issue"]]:raise ValueError("reviewed edition differs")
            if reviewed["classification"]=="register_only":
                if exact or folded:raise ValueError("new Gazette match for a register-only statute")
                source={"url":rec["api"],"eli":None,"title":rec["title"],"year":rec["year"],"issue":rec["issue"],
                        "item":None,"publication_date":None,"statute_role":"ratification_or_accession"}
                entry=assess(source,[(rec,"domestic_register_with_independent_edition_citation")],[])
                entry["additional_evidence"]=reviewed
                confirmed_register_only.append(entry)
                continue
            if reviewed["classification"]=="matched":
                url=reviewed["gazette_url"]
                if url not in lookup or [lookup[url]["year"],lookup[url]["issue"]]!=reviewed["edition"]:
                    raise ValueError(f"{rec['id']}: reviewed publication differs")
                by[url].append((rec,"reviewed_official_identity_evidence"))
                continue
        # If the two identity signals disagree, neither can settle the records alone.
        if len(exact)==1 and (not files or any(f["url"]==exact[0] for f in files)):
            by[exact[0]].append((rec,"exact_gazette_title_year_issue"))
        elif len(exact)>1 and len(files)==1 and files[0]["url"] in exact:
            by[files[0]["url"]].append((rec,"same_title_disambiguated_by_official_file_identity"))
        elif not exact and len(folded)==1 and (not files or any(f["url"]==folded[0] for f in files)):
            by[folded[0]].append((rec,"unique_folded_title_or_promulgation_year_issue"))
        elif not exact and len(files)==1 and (files[0]["parent_title_in_publication"] or files[0]["normalized_title_similarity"]>=0.9) and (lookup[files[0]["url"]].get("source_kind")=="statute" or files[0]["parent_title_in_publication"]):
            by[files[0]["url"]].append((rec,"exact_official_file_identity_and_corroborating_title"))
        else:
            unresolved.append({"id":rec["id"],"api":rec["api"],"title":rec["title"],
                               "exact_title_urls":exact,"folded_title_urls":folded,"file_identity_candidates":files})
    statuses=[]
    for r in sources:
        if r.get("source_kind")=="statute" or r["url"] in by:
            statuses.append(assess(r,by[r["url"]],media.get(r["url"],[])))
    obj={"as_of":str(CUTOFF),"current_threshold":"Only the matched domestic parent record supplies a current status. Dates remain independently sourced. Record and edition identity disagreements are held for review.",
         "counts":dict(sorted(Counter(r["status_at_cutoff"] for r in statuses+confirmed_register_only).items())),
         "publications":statuses,"register_only_statutes":confirmed_register_only,"unresolved_register_identities":unresolved}
    payload=(json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
    dst=DATA/"cutoff-status.json"
    if args.check:
        if dst.read_bytes()!=payload:
            raise ValueError("ratification cutoff findings differ")
    else:
        write_atomic(dst,payload)
    print(obj["counts"],"commencement date differences",sum(r["commencement_date_conflict"] for r in statuses),
          "unresolved register identities",len(unresolved))


if __name__=="__main__":
    main()
