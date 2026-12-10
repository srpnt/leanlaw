"""Resolve PDF attachments and fallback print texts for international statutes."""
import argparse
from collections import Counter
from hashlib import sha256
from html import unescape
import json
import logging
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit

from import_gazette import write_atomic
from import_ratifications import DATA, NN, get, inspect, text as html_text
from reconcile_ratifications import key
from ratification_parents import folded


def links_in(html, url):
    s=html.split('id="html-content-frame"',1)[-1].split('id="sticky-anchor2"',1)[0]
    return sorted({urljoin(url,unescape(link)) for link in re.findall(r'<a\b[^>]*?href\s*=\s*["\']([^"\']+\.pdf)["\']',s,re.I)})


def article_links(html,url):
    named={}
    pattern=r'<a\b[^>]*?href\s*=\s*["\']([^"\']+\.pdf)["\'][^>]*>(.*?)</a>'
    for m in re.finditer(pattern,html,re.I|re.S):
        label=html_text(m[2])
        if re.fullmatch(r"(?:članak\s+\d+\.?\s*)+",label,re.I):
            named.setdefault(urljoin(url,unescape(m[1])),set()).update(re.findall(r"\d+",label))
    return named


def verify_article_attachment(meta,raw,articles,issue):
    from io import BytesIO
    from pypdf import PdfReader
    meta["publisher_linked_articles"]=sorted(articles,key=int)
    if not articles or meta.get("verified_domestic_clauses"):return
    matches=[c for c in meta.get("domestic_clause_candidates",[]) if c["article"] in articles]
    if len(matches)!=1:return
    clause=matches[0]
    source=" ".join(PdfReader(BytesIO(raw)).pages[clause["page"]-1].extract_text().split())
    phrase=re.search(r"članak\s+"+clause["article"]+r"\.?\s+ovaj zakon stupa na snagu",source,re.I)
    if phrase and re.search(r"\bbroj\s+"+str(issue)+r"\b",source,re.I):
        tail=folded(source[phrase.start():phrase.start()+1300])
        if "klasa" in tail and ("hrvatskisabor" in tail or "zastupnickidom" in tail):
            meta["verified_domestic_clauses"]=[clause]
            meta["verification_basis"]="publisher_link_named_article_confirmed_in_signed_issue_page"


def obtain(cache,url,fetch):
    # Full URL keys prevent same-named resources on the publisher from colliding.
    if urlsplit(url).netloc not in {"narodne-novine.nn.hr","sredisnjikatalogrh.gov.hr"}:
        raise ValueError(f"unrecognized publisher host {url}")
    fname=sha256(url.encode()).hexdigest()[:16]+"-"+url.rsplit("/",1)[1]
    path=cache/fname
    fail=cache/(fname+".error.json")
    if fail.exists():
        return None,json.loads(fail.read_bytes())
    try:
        raw=get(url,path) if fetch else path.read_bytes()
    except HTTPError as exc:
        err={"url":url,"http_status":exc.code}
        write_atomic(fail,json.dumps(err).encode())
        return None,err
    except OSError as exc:
        if not fetch:raise
        err={"url":url,"acquisition_error":type(exc).__name__}
        write_atomic(fail,json.dumps(err).encode())
        return None,err
    return raw,{"url":url,"cache_path":"media/"+fname,"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def pdf_evidence(raw, row):
    from io import BytesIO
    import pypdf
    from pypdf import PdfReader
    # Optional font diagnostics repeat once per page; exact title and clause
    # checks below retain only intelligible, positive matches.
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    reader=PdfReader(BytesIO(raw))
    pages=len(reader.pages)
    pages_found=[]
    all_promulgations=0
    promulgations=[]
    clauses=[]
    front=[]
    chosen=range(pages)
    for i in chosen:
        text=reader.pages[i].extract_text() or ""
        if i<4:
            front.append(re.sub(r"(?<=\w)-\s*\n\s*(?=\w)","",text))
        if "zakon" not in text.casefold():
            continue
        t=" ".join(text.split())
        for marker in re.finditer(r"\bproglašavam\s+(?=zakon\b)",t,re.I):
            all_promulgations+=1
            printed=re.match(r"(Zakon\s+.{4,1200}?)\s*[,]?\s*\bkoj(?:ega|eg|i)\s+(?:je|su)\s+",t[marker.end():],re.I)
            matches=bool(printed and folded(row["title"])==folded(printed[1]))
            promulgations.append(((i,marker.start()),matches))
        for m in re.finditer(r"\bovaj\s+zakon\s+stupa\s+na\s+snagu\s+(.{2,145})",t,re.I):
            anchor=m[1]
            rule=re.match(r"(?:(osmog[a]?\s+dana\s+(?:od|nakon)\s+(?:dana\s+)?objave)|(danom\s+objave))\s+u\s+[»“\"'„«]*\s*narod-?nim\s+novinama\b",anchor,re.I)
            if rule:
                num=8 if rule[1] else 0
                art=re.search(r"članak\s+(\d+)\s*\.?\s*$",t[:m.start()],re.I)
                record={"page":i+1,"article":art[1] if art else None,"days_after_publication":num}
                pages_found.append(record)
                tail=folded(t[m.start():m.start()+1300])
                signed=("hrvatskisabor" in tail or "zastupnickidom" in tail)
                clauses.append(((i,m.start()),signed,record))
    named=[position for position,match in promulgations if match]
    verified=[]
    if len(named)==1:
        start=named[0]
        end=next((pos for pos,_ in promulgations if pos>start),(pages,0))
        within=[(signed,clause) for pos,signed,clause in clauses if start<pos<end]
        if len(within)==1 and within[0][0] and within[0][1]["article"]:
            verified.append(within[0][1])
    return {"pdf_pages":pages,"page_coverage":"all","pypdf_version":pypdf.__version__,
            "gazette_title_on_first_four_pages":key(row["title"]) in key(" ".join(front)),
            "pages_examined":len(chosen),"promulgations_seen":all_promulgations,"matched_promulgations":len(named),
            "domestic_clause_candidates":pages_found,"verified_domestic_clauses":verified}


def cached_evidence(raw,row,cache,reparse=False):
    import inspect as introspection
    import pypdf
    state="title-bounded-v1:"+sha256(raw).hexdigest()+pypdf.__version__+row["title"]+introspection.getsource(pdf_evidence)
    target=cache/(sha256(state.encode()).hexdigest()+".json")
    if not target.is_file() or reparse:
        result=pdf_evidence(raw,row)
        write_atomic(target,(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
    return json.loads(target.read_bytes())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--check",action="store_true")
    p.add_argument("--reparse-pdf",action="store_true",help="re-extract every PDF page even when a matching parser cache exists")
    args=p.parse_args()
    media=args.cache/"media"; media.mkdir(parents=True,exist_ok=True)
    audit=args.cache/"pdf-audits"; audit.mkdir(exist_ok=True)
    mirrors=json.loads((DATA/"attachment-mirrors.json").read_bytes())
    rows=json.loads((DATA/"publications.json").read_bytes())["publications"]
    out=[]
    for row in rows:
        if row.get("source_kind")!="statute" and not row.get("title_is_statute"):continue
        path=args.cache/"texts"/row["url"].rsplit("/",1)[1]
        raw=path.read_bytes() if path.exists() else None
        html=raw.decode("utf-8-sig") if raw else ""
        all_links=links_in(html,row["url"])
        articles=article_links(html,row["url"])
        external=[l for l in all_links if urlsplit(l).netloc!="narodne-novine.nn.hr"]
        attachments=[l.replace("http://","https://",1) if l.startswith("http://") else l
                     for l in all_links if l not in external]
        corrupt=html.count("\x00")>100
        if not (all_links or corrupt or not row.get("body_text_present")):continue
        eli=row.get("eli",NN+f"/eli/medunarodni/{row['year']}/{row['issue']}/{row['item']}")
        rec={"url":row["url"],"eli":eli,"eli_confirmed_from_primary_html":bool(row.get("eli")),"html_body_contains_nul_run":corrupt,
             "linked_pdf_count":len(attachments),"external_pdf_references":external,"resources":[]}
        if (corrupt or (not row.get("body_text_present") and not attachments)) and not row.get("alternate_publication"):
            print_url=row["url"].rsplit("/",1)[0]+"/full/"+row["url"].rsplit("/",1)[1]
            data,meta=obtain(media,print_url,args.fetch)
            meta["role"]="fallback_print_html"
            if data and raw:
                try:
                    details=inspect(row,raw,data)
                    meta.update({k:details[k] for k in ("body_text_present","domestic_commencement_date","commencement_article")})
                except ValueError:
                    meta["decoding_failed"]=True
            rec["resources"].append(meta)
            attachments.append(eli+"/pdf")
        for url in attachments:
            data,meta=obtain(media,url,args.fetch)
            meta["role"]="linked_pdf" if url!=eli+"/pdf" else "fallback_eli_pdf"
            if (not data or not data.startswith(b"%PDF-")) and url in mirrors:
                rec["resources"].append(meta)
                mirror=mirrors[url]
                data,meta=obtain(media,mirror["source"],args.fetch)
                meta["role"]="government_archive_of_linked_pdf"
                meta["register_id"]=mirror["register_id"]
                if data and sha256(data).hexdigest()!=mirror["sha256"]:
                    raise ValueError(f"{url}: changed archival attachment")
            if data:
                if data.startswith(b"%PDF-"):
                    meta["media_type"]="application/pdf"
                    if not row.get("domestic_commencement_date"):
                        try:
                            meta.update(cached_evidence(data,row,audit,args.reparse_pdf))
                            verify_article_attachment(meta,data,articles.get(url,set()),row["issue"])
                        except Exception as exc:
                            meta["pdf_reader_error"]=str(exc)
                else:
                    meta["media_type"]="not_pdf"
            rec["resources"].append(meta)
        out.append(rec)
    result={"publications":out}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode()
    target=DATA/"media.json"
    if args.check:
        if target.read_bytes()!=encoded:raise ValueError("PDF evidence differs")
    else:
        write_atomic(target,encoded)
    print(len(out),"publications",Counter((v.get("media_type") or v.get("http_status") or v.get("role")) for r in out for v in r["resources"]))


if __name__=="__main__":
    main()
