"""Discover NN-MU statutes and cache their official publications."""

import argparse
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
import zipfile

from import_gazette import write_atomic

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/ratifications"
NN = "https://narodne-novine.nn.hr"
FIRST, LAST = 1992, 2026
CUTOFF = date(2026, 12, 10)
BASE = "search.aspx?sortiraj=4&kategorija=2&godina={}&rpp=200&qtype=1&pretraga=da"
ITEM = re.compile(r'<a href="(/clanci/medunarodni/[^"]*?\.html)"[^>]*>\s*(.*?)\s*<span class="score"', re.S)
INFO = re.compile(r'<div class="official-number-and-date">(.*?)</div>', re.S)
INFORMATION = re.compile(r"NN (\d+)/(\d{4}),\s*\(([^)]+)\),\s*međunarodni ugovori,\s*(.*?),\s*(\d+)\.\s*(\d+)\.\s*(\d{4})\.", re.I)


def text(html):
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", html)).split())


_last_request_start = 0.0


def get(url, dst):
    global _last_request_start
    if dst.exists():
        return dst.read_bytes()
    # One sequential request at a time; space the starts even when responses are fast.
    time.sleep(max(0, _last_request_start + 1.3 - time.monotonic()))
    _last_request_start = time.monotonic()
    req = Request(url, headers={"User-Agent": "Croatian-law-pilot/0.1 (public gazette inventory)"})
    with urlopen(req, timeout=30) as reply:
        raw = reply.read()
    write_atomic(dst, raw)
    return raw


def parse(html):
    total = re.search(r'class="strong-and-black">\s*(\d+)\s+dokumen', html, re.I)
    if total is None:
        raise ValueError("no annual total")
    all_rows = []
    for block in html.split('class="searchListItem"')[1:]:
        link, meta = ITEM.search(block), INFO.search(block)
        if not (link and meta):
            raise ValueError("search result layout changed")
        title = text(link[2]); info = INFORMATION.fullmatch(text(meta[1]))
        if not info:
            raise ValueError(f"unrecognised result {text(meta[1])}")
        issue, year, item, kind, day, month, date_year = info.groups()
        published = date(int(date_year), int(month), int(day))
        token = re.sub(r"[\s\u00ad]+", " ", title).strip()
        statute = bool(re.search(
            r"^(?:(?:ustavni\s+)?zakon(?:a)?\b|odluk[au]\s+[o0]\s+proglašenju\s+(?:ustavnog\s+)?zakona\b|"
            r"(?:\d+\s+\d+\.\d+\.\d{4}\s+|od|odluku o progl)zakon\b|zakono\s+potvrđivanju\b)", token, re.I))
        typed = kind.casefold() == "zakon"
        marker = bool(re.search(r"\bzakon[a-zčćžšđ]*\b", token, re.I))
        other_candidate = token.casefold() == "odluku zakon" or bool(re.match(r"odluk[au]\s+o potvrđivanju", token, re.I))
        all_rows.append(dict(year=int(year), issue=int(issue), item=item, title=title, gazette_type=kind,
                             publication_date=published.isoformat(), url=NN+link[1],
                             title_is_statute=statute, type_is_statute=typed, mentions_statute=marker,
                             ambiguous_title=other_candidate))
    return int(total[1]), all_rows


def discover(cache, first, last, fetch):
    years = []
    cohort = []
    review = []
    for year in range(first, last+1):
        source = NN + "/" + BASE.format(year)
        p = cache / f"year-{year}.html"
        raw = get(source,p) if fetch else p.read_bytes()
        count, rows = parse(raw.decode("utf-8-sig"))
        for i in range(1, (count+199)//200):
            path = cache / f"year-{year}-page-{i+1}.html"
            body = get(source+f"&pn={i}",path) if fetch else path.read_bytes()
            n, more = parse(body.decode("utf-8-sig"))
            if n != count:
                raise ValueError(f"{year}: inconsistent result count")
            rows.extend(more)
        if count != len(rows) or len({(r["issue"],r["item"],r["url"],r["title"]) for r in rows}) != count or any(r["year"] != year for r in rows):
            raise ValueError(f"{year}: result count or year differs, announced {count}, parsed {len(rows)}")
        chosen = [r for r in rows if (r["title_is_statute"] or r["type_is_statute"] or r["ambiguous_title"]) and date.fromisoformat(r["publication_date"]) <= CUTOFF]
        review.extend(r for r in rows if r["mentions_statute"] and not (r["title_is_statute"] or r["type_is_statute"] or r["ambiguous_title"]))
        cohort.extend(chosen)
        years.append(dict(year=year, source=source, announced=count, retrieved=len(rows), issue_numbers=sorted({r["issue"] for r in rows}), candidate_publications=len(chosen)))
    return years, cohort, review


def title_kind(title):
    head = title.casefold().split()[0]
    return {"objava":"notice", "ispravak":"correction", "odluka":"decision", "odluku":"decision",
            "uredba":"regulation", "uredbu":"regulation"}.get(head,"unclassified")


def additional_source_candidates(cache, catalogue):
    """Audit untitled results, title references and documents indexed by treaty name."""
    seen={r["url"] for r in catalogue}
    out=[]
    for path in sorted(cache.glob("year-*.html")):
        for r in parse(path.read_text("utf8"))[1]:
            if r["url"] in seen or date.fromisoformat(r["publication_date"])>CUTOFF:
                continue
            t=r["title"].casefold()
            if r["mentions_statute"]:
                reason="title_mentions_statute"
            elif t.startswith("naslov nije"):
                reason="title_missing"
            elif re.match(r"^(?:o objavi|uma\s|opće |konvencij|konzularne |ugovor\b|sporazum\b|protokol\b|"
                          r"bečk[ai] |europski |ženevske |povelja |ustav |statut |deklaracija |madridski )",t):
                reason="treaty_only_or_truncated_title"
            else:
                continue
            out.append(r|{"additional_review_reason":reason})
    return out


def continuation_pages(cache,row,raw,fetch):
    if not raw:return [],[]
    html=raw.decode("utf-8-sig")
    pattern=r'href=["\'](/clanci/medunarodni/(\d+)/dio/(\d+)\.html)["\']'
    todo={m[1]:(m[2],int(m[3])) for m in re.finditer(pattern,html,re.I)}
    done={}
    while todo:
        link=min(todo,key=todo.get)
        document,part=todo.pop(link)
        if link in done:continue
        path=cache/"parts"/f"{document}-dio-{part}.html"
        path.parent.mkdir(exist_ok=True)
        data=get(NN+link,path) if fetch else path.read_bytes()
        piece=data.decode("utf-8-sig")
        heading=re.search(r"<p\b[^>]*>(.*?)</p>",piece,re.I|re.S)
        title=text(heading[1]) if heading else None
        issue_labels=re.findall(r'data-title="([^"]+)"',piece,re.I)
        same_edition=any(re.search(rf"\bNN\s+{row['issue']}/{row['year']}(?!\d)",s,re.I) for s in issue_labels)
        details={"url":NN+link,"part":part,"title":title,"cache_path":"parts/"+path.name,
                 "edition_labels":issue_labels,"edition_matches":same_edition,"bytes":len(data),"sha256":sha256(data).hexdigest()}
        done[link]=(part,details,piece)
        for nxt in re.finditer(pattern,piece,re.I):
            if nxt[2]!=document:raise ValueError("continuation points to another publication")
            if nxt[1] not in done:todo[nxt[1]]=(document,int(nxt[3]))
    ordered=sorted(done.values(),key=lambda d:d[0])
    return [d[1] for d in ordered],[d[2] for d in ordered if d[1]["edition_matches"]]


def inspect(row, raw, alternate=None, continuations=()):
    html = raw.decode("utf-8-sig") if raw else ""
    # Source pages for the older MU series often expose ELI only as a footer hyperlink.
    links = set(re.findall(r"(?:https://narodne-novine.nn.hr)?(/eli/medunarodni/\d+/\d+/\d+)\b", html))
    expected = f"/eli/medunarodni/{row['year']}/{row['issue']}/{row['item']}"
    if raw is not None and expected not in links:
        raise ValueError("publication ELI differs or missing")
    if raw is None and not alternate:
        raise ValueError("original_gazette_html_unavailable")
    if alternate:
        html = alternate.decode("utf-8-sig")
    section = html.split('id="html-content-frame"',1)[-1].split('id="sticky-anchor2"',1)[0]
    if continuations:
        section+=" "+" ".join(continuations)
    section = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>|<!--.*?-->", "", section, flags=re.I|re.S)
    body = text(section).replace("\u00ad","")
    # Only phrases where the statute itself is grammatical subject, avoiding treaty clauses.
    clauses = list(re.finditer(r"\bovaj\s+(?:će\s+)?zakon\s+(?:(?:objavit|objaviti)\s+će\s+se.{0,95}?(?:a|i)\s+)?stupa\s+na\s+snagu\b", body, re.I))
    evidence = []
    for m in clauses:
        sample = body[m.end():m.end()+280].strip()
        rule = re.match(r"(?:(?:osmog[a]?\s+dana?|osam\s+dana)\s+(?:od|nakon)\s+(?:dana\s+)?(?:njegove\s+)?(?:obja\s?ve|objavljivanja)|danom\s+objave|na\s+dan\s+objave|prvoga?\s+dana\s+(?:nakon|od)\s+(?:dana\s+)?objave)",sample,re.I)
        if rule is None or not re.match(r"\s+u\s+[»“\"'„«ť]*\s*narod-?nim\s+novinama(?:\b|Ť)",
                                        sample[rule.end():],re.I):
            evidence.append(("review_commencement_wording",None,m.start()))
            continue
        token = rule[0].casefold()
        offset = 8 if token.startswith(("osmog","osam")) else 1 if token.startswith("prv") else 0
        when = date.fromisoformat(row["publication_date"])+timedelta(days=offset)
        evidence.append((f"publication_plus_{offset}_days",when.isoformat(),m.start()))
    rule,when = ("no_explicit_statute_clause_recognized",None) if not evidence else ("multiple_statute_clauses_review",None) if len(evidence)>1 else evidence[0][:2]
    promulgations = len(re.findall(r"\bproglašavam\s+zakon\b",body,re.I))
    repeated=False
    if len(evidence)>1 and promulgations==1 and all(e[:2]==evidence[0][:2] for e in evidence) and evidence[0][1]:
        signatures=[]
        for _,_,at in evidence:
            heading=re.search(r"članak\s+(\d+)\s*\.?\s*$",body[:at],re.I)
            signed=re.match(r"(.{5,220}?\bKlasa:\s*\S+\s+Zagreb,\s*.{4,70}?(?:SABORA|SABOR)\b)",body[at:at+420],re.I)
            if heading and signed:
                signatures.append((heading[1],signed[1]))
        if len(signatures)==len(evidence) and len(set(signatures))==1:
            rule,when=evidence[0][:2]; repeated=True
    if promulgations > 1:
        rule, when = "multi_enactment_page_review", None
    category = title_kind(row["title"])
    source_kind = ("statute" if row["title_is_statute"] or (row["ambiguous_title"] and (promulgations or evidence))
                   else "contradictory_title_and_text_review" if promulgations or evidence else category)
    promulgated_title=None
    treaty_denunciation=None
    if row.get("additional_review_reason"):
        recovered=re.search(r"\bproglašavam\s+(Zakon\s+o\s+.{12,750}?),\s*koj(?:ega|i)\s+je\s+donio\s+Hrvatski\s+sabor",body,re.I)
        if recovered and promulgations==1 and evidence:
            source_kind="statute"
            promulgated_title=recovered[1]
        elif row["additional_review_reason"]=="title_missing" and re.search(
                r"Ministarstvo vanjskih poslova(?: Republike Hrvatske)?\.?\s+objavljuje\b",body,re.I):
            source_kind="notice"
            termination=re.search(r"objavljuje\s+da je otkaz\s+(.+?),\s*sastavljene\b.{2,240}?\b(br\.\s*\d+/\d+)\.,\s*stupio na snagu u odnosu na Republiku Hrvatsku dana\s+(\d+\.\s+\w+\s+\d{4}\.)",body,re.I)
            if termination:
                treaty_denunciation={"treaty_as_described":termination[1],"referenced_gazette":termination[2],
                                     "effective_date_as_printed":termination[3],"offset":termination.start()}
    repeal_markers = [m.start() for m in re.finditer(r"\b(?:prestaj(?:e|u)\s+važiti|stavlja\s+se\s+izvan\s+snage)\s+zakon\b",body,re.I)]
    preceding = body[:evidence[0][2]] if len(evidence)==1 or repeated else ""
    marker = re.search(r"(?:Članak|Član)\s+(\d+)\s*\.?\s*$",preceding,re.I)
    role=("implementing_statute" if promulgated_title and promulgated_title.casefold().startswith("zakon o provedbi") else
          "amending_statute" if re.match(r"^zakon o (?:izmjen|dopun)",row["title"],re.I)
          else "ratification_or_accession" if source_kind=="statute" else None)
    flags=[]
    if re.search(r"Greška u prikazu\.|Sadržaj je nedostupan\.|Sadržaj u HTML obliku trenutno je nedostupan",body,re.I):
        flags.append("publisher_text_unavailable")
    if repeated:
        flags.append("identical_signed_commencement_repeated")
    if "\x00"*80 in body:
        flags.append("corrupt_nul_run")
    if (re.search(r'href\s*=\s*["\'][^"\']+\.pdf["\']',section,re.I)
        and not re.search(r"\bčlan(?:ak)?\s+1\s*\.",body,re.I) and not evidence):
        flags.append("body_linked_as_pdf")
    if promulgations>1:
        flags.append("multiple_enactments_in_source_page")
    amended_edition_references=[]
    if role=="amending_statute":
        lead=re.search(r"\bčlanak\s+1\s*\.?\s*(U zakonu.{5,1250}?)\b(?:članak|iza članka|u članku|riječi|dodaje)",body,re.I)
        if lead:
            for ref in re.finditer(r"\b(\d{1,3})\s*/\s*(\d{4}|\d{2})(?!\d)",lead[1]):
                yr=int(ref[2])
                amended_edition_references.append({"year":yr if yr>99 else (1900+yr if yr>=90 else 2000+yr),
                                                   "issue":int(ref[1]),"offset":lead.start(1)+ref.start()})
    return dict(eli=NN+expected,eli_identity="verified_in_gazette_html" if raw else "constructed_from_gazette_listing",
                html_sha256=sha256(raw).hexdigest() if raw else None, bytes=len(raw) if raw else None,source_kind=source_kind,
                body_text_present=bool(len(body)>500 and not set(flags)&{"publisher_text_unavailable","body_linked_as_pdf"}),
                source_body_flags=flags,
                statute_role=role,promulgated_title=promulgated_title,amended_edition_references=amended_edition_references,
                treaty_denunciation=treaty_denunciation,
                domestic_commencement_rule=rule, domestic_commencement_date=when,
                commencement_article=marker[1] if marker else None,
                commencement_offsets=[e[2] for e in evidence], domestic_repeal_marker_offsets=repeal_markers,
                status_at_cutoff=("outside_base_statute_cohort" if source_kind in ("notice","correction","regulation","decision")
                                  else "commencement_evidence_only" if when and when<=CUTOFF.isoformat() else "review"))


def termination_notices(cache, cohort):
    """Exact title correspondences are leads about treaty events, separate from domestic repeal."""
    tidy=lambda s:" ".join(re.findall(r"\w+",s.lower().replace("\u00ad","")))
    ratifications={}
    for row in cohort:
        title=tidy(row["title"])
        match=re.search(r"\b(?:potvrđivanju|ratifikaciji)\s+(?:ratifikaciji\s+)?(.+)",title)
        if match:
            ratifications.setdefault(match[1],[]).append(row["url"])
    events=[]
    for path in sorted(cache.glob("year-*.html")):
        for r in parse(path.read_text("utf8"))[1]:
            title=tidy(r["title"])
            m=re.match(r"objav[au]\s+(?:(?:podatka |podataka )?o )?(?:prestanku|otkazivanju|raskidu|isteku) "
                       r"(?:(?:važenja|primjene|valjanosti) )?(.+)",title)
            if m and date.fromisoformat(r["publication_date"])<=CUTOFF:
                events.append({k:r[k] for k in ("year","issue","item","title","publication_date","url")}
                              | {"exact_treaty_title_candidates":ratifications.get(m[1],[])})
    return events


def amendment_links(cohort):
    # Article 1 of each amending act cites an NN-MU issue and names the earlier
    # act. Reviewed item numbers disambiguate its other issue publications.
    pairs=[((2001,5,41),(1994,14,58)),((2008,4,70),(1997,14,95)),((2010,3,50),(2009,9,112)),
           ((2021,7,58),(1999,4,113)),((2024,6,38),(1997,18,120))]
    by={(r["year"],r["issue"],int(r["item"])):r for r in cohort if r["item"].isdigit()}
    out=[]
    for source,target in pairs:
        law=by[source]; earlier=by[target]
        refs=law.get("amended_edition_references",[])
        if (law.get("statute_role")!="amending_statute" or earlier.get("source_kind")!="statute"
            or not any((ref["year"],ref["issue"])==target[:2] for ref in refs)):
            raise ValueError(f"{source}: amended edition reference differs")
        out.append({"amendment_eli":law["eli"],"amendment_article":1,
                    "original_eli":earlier["eli"],"original_title":earlier["title"],"evidence":refs})
    return out


def write_source_archive(cache, cohort, output, media_archive=None):
    media=set()
    media_records=json.loads((DATA/"media.json").read_bytes())["publications"]
    for r in media_records:
        for resource in r["resources"]:
            if resource.get("cache_path"):
                media.add(cache/resource["cache_path"])
            elif "http_status" in resource or "acquisition_error" in resource:
                url=resource["url"]
                name=sha256(url.encode()).hexdigest()[:16]+"-"+url.rsplit("/",1)[1]+".error.json"
                media.add(cache/"media"/name)
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        sources = list(sorted(cache.glob("year-*.html"))) + [cache / "sitemap.xml"]
        conditions=json.loads((DATA/"conditional-commencement.json").read_bytes())
        sources.extend(cache/c["source_file"] for c in conditions.values())
        mirrors=json.loads((DATA/"source-mirrors.json").read_bytes())
        sources.extend(cache/"alternate"/name for name in sorted(mirrors))
        pdfs=json.loads((DATA/"supplemental-pdf.json").read_bytes())
        sources.extend(cache/"alternate"/c["source_file"] for c in pdfs.values())
        sources.extend(sorted((cache / "register").glob("*.json")))
        sources.extend(sorted((cache / "details").glob("*.json")))
        sources.extend(sorted((cache / "parts").glob("*.html")))
        sources.extend(sorted((cache / "register-evidence").glob("*.pdf")))
        sources.extend(sorted((cache / "later-evidence").glob("*")))
        if not media_archive:
            sources.extend(sorted(media))
        sources.extend(sorted(cache.glob("register-*.json")))
        for r in cohort:
            file = cache / "texts" / r["url"].rsplit("/",1)[1]
            if file.is_file():
                sources.append(file)
            pdf = file.with_suffix(".pdf")
            if pdf.is_file():
                sources.append(pdf)
        for path in sources:
            z.write(path,path.relative_to(cache))
    if media_archive:
        with zipfile.ZipFile(media_archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for path in sorted(media):
                z.write(path,path.relative_to(cache))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--check",action="store_true")
    p.add_argument("--through",type=int,default=LAST)
    p.add_argument("--acquire-only",action="store_true")
    p.add_argument("--catalog-only",action="store_true",help="verify the inclusive annual catalogue independently of source downloads")
    p.add_argument("--additional",action="store_true",help="acquire and inspect untitled, reference and treaty-titled publications")
    p.add_argument("--archive",type=Path,help="write an offline source ZIP after the full run")
    p.add_argument("--media-archive",type=Path,help="place the consulted PDF resources in a separate offline ZIP")
    args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    pages=args.cache/"texts"; pages.mkdir(exist_ok=True)
    years,cohort,review=discover(args.cache,FIRST,args.through,args.fetch)
    print(f"{len(years)} annual lists, {len(cohort)} candidate statutes",flush=True)
    if args.through==LAST:
        path=args.cache / "sitemap.xml"
        sitemap=get(NN+"/sitemap.xml", path) if args.fetch else path.read_bytes()
        expected={(int(y),int(i)) for y,i in re.findall(r"sitemap_2_(\d+)_(\d+)\.xml",sitemap.decode("utf-8-sig")) if FIRST<=int(y)<=LAST}
        seen={(r["year"],i) for r in years for i in r["issue_numbers"]}
        if expected != seen:
            raise ValueError(f"{len(expected-seen)} sitemap issues missing; {len(seen-expected)} extra")
    if args.catalog_only:
        if args.through != LAST:
            raise ValueError("the published catalogue must cover the entire year range")
        DATA.mkdir(parents=True,exist_ok=True)
        path=DATA/"catalogue.json"
        out={"cutoff":CUTOFF.isoformat(),"series":"NN-MU","years":years,"candidate_publications":cohort,
             "other_titles_mentioning_statutes":review,"treaty_termination_notice_titles":termination_notices(args.cache,cohort)}
        encoded=json.dumps(out,ensure_ascii=False,indent=2)+"\n"
        if args.check:
            if path.read_text("utf8") != encoded:
                raise ValueError("catalogue differs")
        else:
            write_atomic(path,encoded.encode())
        return
    if args.additional:
        cohort=additional_source_candidates(args.cache,cohort)
        print(f"{len(cohort)} additional publications for source review",flush=True)
    errors=[]
    mirrors=json.loads((DATA/"source-mirrors.json").read_text("utf8"))
    conditions=json.loads((DATA/"conditional-commencement.json").read_bytes())
    reviewed_pdfs=json.loads((DATA/"supplemental-pdf.json").read_bytes())
    for i,row in enumerate(cohort,1):
        cache=pages/row["url"].rsplit("/",1)[1]
        try:
            mirror=mirrors.get(cache.name)
            try:
                raw=get(row["url"],cache) if args.fetch else cache.read_bytes()
            except (OSError,URLError):
                raw=None
            if not raw and cache.name in reviewed_pdfs:
                record=reviewed_pdfs[cache.name]
                path=args.cache/"alternate"/record["source_file"]
                supporting=get(record["source"],path) if args.fetch else path.read_bytes()
                if sha256(supporting).hexdigest()!=record["sha256"] or not supporting.startswith(b"%PDF-"):
                    raise ValueError("the reviewed archive PDF differs")
                row.update(eli=f"{NN}/eli/medunarodni/{row['year']}/{row['issue']}/{row['item']}",
                           eli_identity="constructed_from_gazette_listing",source_kind=record["source_kind"],
                           alternate_publication=record,html_sha256=None,bytes=None,body_text_present=False,
                           source_body_flags=["archived_pdf"],domestic_commencement_date=None,
                           domestic_commencement_rule="outside_statute_cohort",status_at_cutoff="outside_base_statute_cohort")
                continue
            alternate=None
            if mirror:
                store=args.cache/"alternate"
                store.mkdir(exist_ok=True)
                path=store/cache.name
                alternate=get(mirror["source"],path) if args.fetch else path.read_bytes()
                if sha256(alternate).hexdigest()!=mirror["sha256"]:
                    raise ValueError("archived source differs from the verified copy")
                row["alternate_publication"]=mirror
            details,parts=continuation_pages(args.cache,row,raw,args.fetch)
            if details:row["linked_html_parts"]=details
            row.update(inspect(row,raw,alternate,parts))
            if condition:=conditions.get(cache.name):
                path=args.cache/condition["source_file"]
                supporting=get(condition["source"],path) if args.fetch else path.read_bytes()
                if sha256(supporting).hexdigest()!=condition["sha256"]:
                    raise ValueError("the conditional commencement source differs")
                if (row["commencement_article"]!=condition["domestic_article"]
                    or condition["domestic_condition_anchor"] not in text((alternate or raw).decode("utf-8-sig"))):
                    raise ValueError("domestic commencement condition differs")
                effective=date.fromisoformat(condition["decision_publication_date"])+timedelta(days=condition["days_after_decision_publication"])
                row.update(domestic_commencement_date=str(effective),domestic_commencement_rule="effective_on_ecb_decision",
                           conditional_source=condition["decision_eli"],status_at_cutoff="commencement_evidence_only")
        except (URLError,OSError,ValueError) as e:
            errors.append((row["url"],str(e)))
            row["source_error"]=str(e)
        if i%50==0:
            print(f"{i}/{len(cohort)}; {len(errors)} source issues",flush=True)
    if args.acquire_only:
        return
    if args.through!=LAST:
        raise ValueError("use --acquire-only for a partial range")
    result={"cutoff":CUTOFF.isoformat(),"series":"NN-MU","years":years,"publications":cohort,"other_titles_mentioning_statutes":review}
    if not args.additional:
        result["reviewed_amendment_links"]=amendment_links(cohort)
    encoded=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    DATA.mkdir(parents=True,exist_ok=True)
    final=DATA/("additional-publications.json" if args.additional else "publications.json")
    if args.check:
        if final.read_text("utf8") != encoded:
            raise ValueError("ratification records differ")
    else:
        write_atomic(final,encoded.encode())
    print(Counter(r.get("domestic_commencement_rule","source_error") for r in cohort))
    print(f"Source issues: {len(errors)}")
    if args.archive:
        catalogue=json.loads((DATA/"catalogue.json").read_bytes())["candidate_publications"]
        write_source_archive(args.cache,catalogue+additional_source_candidates(args.cache,catalogue),args.archive,args.media_archive)


if __name__=="__main__":
    main()
