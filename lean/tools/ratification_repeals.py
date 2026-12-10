"""Screen retrieved international gazette texts for express domestic repeal clauses."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import warnings

from import_gazette import write_atomic
from import_ratifications import DATA, NN, text
from ratification_followup import normalized, ordinary_bodies


VERB = re.compile(r"\b(?:(?:prestaj[eu]|prestat ce) (?:vaziti|vrijediti|da vaz[ei]|(?:se )?primjenjivati|primjena|vazenje)|"
                  r"prestank(?:om|u|a) (?:vazenja|vaznosti)|presta(?:je|ju) (?:biti )?na snazi|"
                  r"ukida(?:ju)? se|(?:stavlja(?:ju)?|stavit ce) (?:se )?(?:izvan|van) snage|"
                  r"izvan snage stavlja se|nece se vise primjenjivati|vise (?:ne vazi|se ne primjenjuje))\b")
FOCUS = re.compile(r"\b(?:zakon o|ovaj zakon|(?:ovoga|ovog) zakona|odredb\w* (?:\w+ ){0,3}zakon|clan\w* (?:\w+ ){0,8}zakon)\b")


def verified_overrides(cache):
    status=json.loads((DATA/"cutoff-status.json").read_bytes())["publications"]
    by_eli={r["eli"].split("medunarodni/")[-1]:r for r in status}
    old,new=by_eli["2006/3/32"],by_eli["2023/12/56"]
    path=cache/"texts"/new["url"].split("/")[-1]
    raw=path.read_bytes()
    passage=normalized(text(raw.decode("utf-8-sig")))
    clause="clanak 5 na dan stupanja na snagu ovoga zakona prestaje vaziti "+normalized(old["title"])
    closing="narodne novine medunarodni ugovori br 3 06 clanak 6 ovaj zakon stupa na snagu osmoga dana od dana objave"
    if clause+" "+closing not in passage or new["gazette_commencement_date"]!="2023-12-28":
        raise ValueError("Egypt repeal, target edition, or commencement did not match the reviewed clause")
    return [{"target_eli":old["eli"],"source_eli":new["eli"],"source_article":5,"commencement_article":6,
             "effective_date":new["gazette_commencement_date"],"status_at_cutoff":"expressly_repealed",
             "target_title":old["title"],"source_url":new["url"],"source_sha256":sha256(raw).hexdigest(),
             "source_edition":"NN-MU 12/2023, item 56","cited_target_edition":"NN-MU 3/2006",
             "register_record_ids":[r["id"] for r in old["register_records"]],"observed_catalogue_status":"Važeći",
             "basis":"Article 5 expressly names the earlier domestic ratifying statute and its gazette edition. Article 6 brings the new act into force eight days after its publication on 20 December 2023."}]


def save(name, value, check):
    dest=DATA/name
    content=(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()
    if check:
        if dest.read_bytes()!=content:
            raise SystemExit(f"{name}: domestic repeal evidence differs")
    else:
        write_atomic(dest,content)


def scan(raw, ctx):
    s=normalized(raw)
    if "zakon" not in s:
        return []
    out=[]
    for m in VERB.finditer(s):
        lead=s[max(0,m.start()-110):m.start()]
        tail=s[m.end():m.end()+200]
        if FOCUS.search(lead+" "+tail):
            out.append(ctx|{"offset":m.start(),"passage":(lead+m[0]+s[m.end():m.end()+420]).strip()})
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--check",action="store_true")
    p.add_argument("--reparse-pdf",action="store_true")
    p.add_argument("--verified-only",action="store_true")
    p.add_argument("--ordinary-archives",type=Path,nargs=2,metavar=("ORIGINALS","AMENDMENTS"))
    p.add_argument("--preview",type=Path)
    a=p.parse_args()
    save("domestic-repeals.json",{"as_of":"2026-12-10","overrides":verified_overrides(a.cache)},a.check)
    if a.verified_only:
        return
    if not a.ordinary_archives:
        p.error("--ordinary-archives is required for the full text screen")
    scope=Counter()
    findings=[]
    records={}
    mirrors=json.loads((DATA/"source-mirrors.json").read_bytes())
    for name in ("publications.json","additional-publications.json"):
        for r in json.loads((DATA/name).read_bytes())["publications"]:
            filename=r["url"].split("/")[-1]
            records[filename]=r
            for kind in ("texts","alternate"):
                if kind=="alternate" and filename not in mirrors:
                    continue
                path=a.cache/kind/filename
                if not path.is_file():
                    continue
                html=path.read_text("utf-8-sig")
                html=html.split('id="html-content-frame"',1)[-1].split('id="sticky-anchor2"',1)[0]
                scope[kind+"_html"]+=1
                findings.extend(scan(text(html),{"url":r["url"],"file":path.relative_to(a.cache).as_posix()}))
    for path in sorted((a.cache/"parts").glob("*.html")):
        scope["html_continuations"]+=1
        findings.extend(scan(text(path.read_text("utf-8-sig")),{"file":path.relative_to(a.cache).as_posix()}))
    if a.preview:
        write_atomic(a.preview,json.dumps({"scope":dict(scope),"hits":findings},ensure_ascii=False,indent=2).encode())
    pdfs={}
    for r in json.loads((DATA/"media.json").read_bytes())["publications"]:
        for resource in r["resources"]:
            if resource.get("content_type")=="application/pdf" or resource.get("cache_path","").endswith(".pdf"):
                pdfs[resource["cache_path"]]=resource["url"]
            elif resource.get("cache_path","").endswith(".html"):
                name=resource["cache_path"]
                raw=(a.cache/name).read_text("utf-8-sig")
                scope["fallback_print_html"]+=1
                findings.extend(scan(text(raw),{"file":name,"url":resource["url"]}))
    for name,info in json.loads((DATA/"supplemental-pdf.json").read_bytes()).items():
        pdfs["alternate/"+info["source_file"]]=records[name]["url"]
    audit=a.cache/"pdf-audits"/"express-repeal"
    audit.mkdir(parents=True,exist_ok=True)
    import inspect
    version=sha256((inspect.getsource(normalized)+inspect.getsource(scan)+VERB.pattern+FOCUS.pattern).encode()).hexdigest()
    for name,url in sorted(pdfs.items()):
        raw=(a.cache/name).read_bytes()
        key=sha256(raw).hexdigest()
        path=audit/(key+"-"+version[:12]+".json")
        if not path.is_file() or a.reparse_pdf:
            import pypdfium2 as pdfium
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                doc=pdfium.PdfDocument(raw)
                hits=[]
                pages_with_text=0
                for i in range(len(doc)):
                    page=doc[i]
                    source=page.get_textpage()
                    words=source.get_text_bounded()
                    if len(words.strip())>25:
                        pages_with_text+=1
                    hits.extend(scan(words,{"page":i+1}))
                    source.close()
                    page.close()
                memo={"pages":len(doc),"pages_with_text":pages_with_text,"hits":hits}
                doc.close()
            write_atomic(path,json.dumps(memo,ensure_ascii=False).encode())
        else:
            memo=json.loads(path.read_bytes())
        scope["retrieved_pdfs"]+=1
        scope["pdf_pages"]+=memo["pages"]
        scope["pdf_pages_with_text"]+=memo["pages_with_text"]
        findings.extend(h|{"url":url,"file":name,"sha256":key} for h in memo["hits"])
    seen=set()
    for url,day,raw in ordinary_bodies(a.ordinary_archives):
        if url in seen or day>"2026-12-10":
            continue
        seen.add(url)
        scope["ordinary_html_editions_screened_for_ratification_repeals"]+=1
        document=raw.decode("utf-8-sig",errors="replace")
        # Prefilter for ratification/accession or the 2001 SAA implementing law.
        if not re.search(r"potvr.{0,3}ivanju|ratifikaciji|stabili.{0,4}aciji",document,re.I):
            continue
        subject=r"zakon o (?:potvrdivanju|ratifikaciji|provedbi sporazuma o stabilizaciji)"
        for h in scan(text(document),{"url":url,"sha256":sha256(raw).hexdigest()}):
            if re.search(subject,h["passage"]):
                findings.append(h)
    if a.preview:
        write_atomic(a.preview,json.dumps({"scope":dict(scope),"hits":findings},ensure_ascii=False,indent=2).encode())
    print(dict(scope),len(findings),"candidate passages")
    reviewed = {
        "texts/1997_10_17_109.html":("citation_of_historical_ordinary_repeal","The loan agreement describes the reorganisation of INA and cites the 1993 law repealing the INA founding law."),
        "texts/2004_05_4_35.html":("earlier_treaty_termination","Article 5 terminates the prior 1969 European archaeological heritage convention for Croatia when the new convention takes effect."),
        "texts/2023_12_12_56.html":("express_domestic_statute_repeal","Article 5 expressly repeals the previous Egyptian tax convention's domestic ratification statute."),
        "texts/2025_05_4_18.html":("eu_directive_repeal_citation","The schedule refers to Directive 84/253/EEC among European audit rules."),
        "media/1aaad9e29a480a86-421007.pdf":("other_jurisdiction","The accession text refers to Spain's patent statute and identifies the Kingdom of Spain as the actor."),
    }
    for h in findings:
        category,reason=reviewed.get(h.get("file"),("needs_review","Read the operative provision and confirm the target jurisdiction and instrument."))
        h.update(review=category,review_note=reason)
    data={"as_of":"2026-12-10","source_coverage":dict(scope),
          "screening_method":"Recognised Croatian repeal terms near an explicit statutory reference in the acquired HTML and extractable PDF text; the operative provision and target edition are verified for every override.",
          "limitations":"Multi-column PDFs, scans, unacquired documents and other legislative wording may omit relevant clauses. A treaty termination and a citation of a prior repeal alone do not establish repeal of a ratification statute.",
          "candidate_passages":findings}
    save("domestic-repeal-screen.json",data,a.check)


if __name__=="__main__":
    main()
