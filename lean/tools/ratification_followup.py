"""Check later official publications for the NN-MU statutes with commencement-only evidence."""
import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

from import_gazette import write_atomic
from import_ratifications import CUTOFF, DATA, get, parse, text


NN = "https://narodne-novine.nn.hr"
END = CUTOFF.isoformat()
WITNESSES = {
    "swiss-correction.pdf": ("2023/6/23", NN+"/eli/medunarodni/2023/7/35/pdf",
        "promulgation_correction", "2023-06-21", "NN-MU 7/2023, printed p. 20, item 35",
        "The editor corrects Parliament's date of adoption to 5 May 2023 in the promulgation decision."),
    "esm-ministry.html": ("2023/2/9", "https://mfin.gov.hr/istaknute-teme/medjunarodne-financijske-institucije/110?big=0",
        "ministry_names_statutory_authority", None, "Finance Ministry, Međunarodne financijske institucije",
        "The Finance Ministry cites the domestic law and NN-MU 2/2023 among the authorities for its competence. The page carries no publication date."),
    "land-administration-award.pdf": ("2024/7/43", NN+"/eli/oglasni/2026/134/pdf",
        "procurement_notice_invokes_domestic_statute", "2026-11-16", "NN advertising issue 134/2026, printed p. 2, reference 514-04-04-01-02/04-26-32",
        "The project implementation unit invokes the ratification law by name, loan 9645-HR and NN-MU 7/2024 when announcing the Ministry's digitisation contract award. The date is the notice's reference date."),
    "swiss-budget-2025.pdf": ("2023/6/23", "https://sabor.hr/sites/default/files/uploads/sabor/2026-05-22/084818/4_OBRAZLOZENJE_POSEBNOG_DIJELA_DPRH_2025.pdf",
        "budget_execution_identifies_domestic_law", None, "2025 budget execution explanatory report published in Parliament's May 2026 dossier, PDF p. 65",
        "The explanation describes the second-contribution law as a precondition for allocations and identifies 2024 agreements and 2025 calls. It reports 17 May 2023 as commencement. Article 6 sets an eight-day interval from publication on that date, giving 25 May 2023."),
}
NOTICE = re.compile(r"^objava (?:(?:podatka |podataka )?o )?(stupanju na snagu|prestanku|otkazivanju|raskidu|isteku) (?:vazenja |primjene |valjanosti )?(.+)")


def normalized(s):
    s = unicodedata.normalize("NFKC", s).casefold().replace("\u00ad", "").replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = re.sub(r"[\u0300-\u036f]", "", s)
    s = re.sub(r"\bzakon(?:a|u|om)? (?=o )", "zakon ", s)
    return " ".join(re.findall(r"[a-z0-9]+", s))


def body(raw):
    html = raw.decode("utf-8-sig", errors="replace")
    between = html.split('id="html-content-frame"', 1)
    if len(between) == 1:
        return ""
    result=normalized(text(between[1].split('id="sticky-anchor2"', 1)[0]))
    if "sadrzaj u html obliku trenutno je nedostupan" in result or "greska u prikazu" in result:
        return ""
    return result


def later_matches(document, cases, key, found):
    for r in cases:
        if r["publication_date"] < document["date"] <= END and r["eli"] != document["url"] and key[r["eli"]] in document["text"]:
            value = {k: v for k,v in document.items() if k != "text"}
            value["normalized_offset"] = document["text"].index(key[r["eli"]])
            found[r["eli"]].append(value)


def ordinary_bodies(archives):
    for path in archives:
        with ZipFile(path) as z:
            manifest = json.loads(z.read("manifest.json"))
            if isinstance(manifest, dict):
                docs = [(r.get("eli"),r["files"].get("html"),r.get("publication_date")) for r in manifest["records"]]
            else:
                docs = [(r.get("eli"),"publications/"+r["filename"],None) for r in manifest if r.get("filename","").endswith(".html")]
            for url,entry,day in docs:
                if not (url and entry):
                    continue
                raw = z.read(entry)
                if not day:
                    m = re.search(rb'#date_publication" content="(\d{4}-\d{2}-\d{2})"',raw)
                    if m:
                        day = m[1].decode()
                    else:
                        m=re.search(rb'NN\s+\d+/\d{4}\s*\(\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})\.',raw)
                        if not m:
                            continue
                        day=date(int(m[3]),int(m[2]),int(m[1])).isoformat()
                yield url, day, raw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--annual", type=Path, required=True)
    p.add_argument("--ordinary-archives", type=Path, nargs=2, required=True, metavar=("ORIGINALS","AMENDMENTS"))
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    cases = sorted((r for r in json.loads((DATA/"cutoff-status.json").read_bytes())["publications"]
                    if r["status_at_cutoff"]=="commencement_only"), key=lambda r:(r["year"],r["issue"],int(r["item"])))
    keys = {r["eli"]:normalized(r["title"]) for r in cases}
    out = {r["eli"]:{"eli":r["eli"],"title":r["title"],"gazette_publication_date":r["publication_date"],
           "domestic_title_hits":[],"treaty_notice_title_hits":[],"later_domestic_witnesses":[],
           "addresses_earlier_domestic_statute":[]} for r in cases}
    hits = {r["eli"]:out[r["eli"]]["domestic_title_hits"] for r in cases}
    scope = Counter()
    years = sorted(a.annual.glob("*.csv"))
    assert [int(f.stem) for f in years]==list(range(1990,2027))
    for f in years:
        with f.open(encoding="utf-8-sig",newline="") as stream:
            for row in csv.DictReader(stream,delimiter="\t"):
                scope["ordinary_annual_titles"] += 1
                url=row["Poveznica"]
                label=normalized(row["Naziv dokumenta"])
                for r in cases:
                    if int(f.stem)>=r["year"] and keys[r["eli"]] in label:
                        hits[r["eli"]].append({"url":url,"field":"ordinary_annual_title","title":row["Naziv dokumenta"],"year":int(f.stem)})
    folder=a.cache/"later-evidence"
    folder.mkdir(exist_ok=True)
    for f in sorted(a.cache.glob("year-*.html")):
        for doc in parse(f.read_text("utf8"))[1]:
            day=doc["publication_date"]
            if day>END:
                continue
            scope["international_annual_titles"] += 1
            title=normalized(doc["title"])
            later_matches({"url":doc["url"],"date":day,"text":title,"field":"international_annual_title"},cases,keys,hits)
            for r in cases:
                notice=NOTICE.match(title)
                if notice and day>r["publication_date"] and keys[r["eli"]]=="zakon o potvrdivanju "+notice[2]:
                    out[r["eli"]]["treaty_notice_title_hits"].append({"url":doc["url"],"date":day,"notice_title":doc["title"]})
            name=doc["url"].split("/")[-1]
            source=a.cache/"texts"/name
            council=day>"2002-01-05" and title.startswith("odluka") and any(t in title for t in ("privremenog odbora","stabilizaciju i pridruzivanje"))
            if council and not source.is_file():
                source=folder/name
                if a.fetch:
                    get(doc["url"],source)
            if source.is_file():
                raw=source.read_bytes()
                label=body(raw)
                if label:
                    scope["international_html_bodies"]+=1
                    later_matches({"url":doc["url"],"date":day,"text":label,"field":"international_html_body",
                                   "sha256":sha256(raw).hexdigest()},cases,keys,hits)
            elif council:
                raise FileNotFoundError(source)
    seen=set()
    for url,day,raw in ordinary_bodies(a.ordinary_archives):
        if day<=min(r["publication_date"] for r in cases) or day>END or url in seen:
            continue
        label=body(raw)
        if label:
            seen.add(url)
            scope["later_ordinary_html_bodies"]+=1
            later_matches({"url":url,"date":day,"text":label,"field":"ordinary_html_body","sha256":sha256(raw).hexdigest()},cases,keys,hits)
    for filename,(identifier,url,kind,day,locator,finding) in WITNESSES.items():
        source=(a.cache/"register-evidence" if filename=="swiss-correction.pdf" else folder)/filename
        source.parent.mkdir(parents=True,exist_ok=True)
        raw=get(url,source) if a.fetch else source.read_bytes()
        if filename.endswith(".pdf") and not raw.startswith(b"%PDF-"):
            raise ValueError(f"{filename}: unexpected file format")
        out[NN+"/eli/medunarodni/"+identifier]["later_domestic_witnesses"].append({
            "kind":kind,"date":day,"source":url,"locator":locator,"finding":finding,
            "file":source.relative_to(a.cache).as_posix(),"sha256":sha256(raw).hexdigest()})
    for link in json.loads((DATA/"publications.json").read_bytes())["reviewed_amendment_links"]:
        if link["amendment_eli"] in out:
            out[link["amendment_eli"]]["addresses_earlier_domestic_statute"].append(
                {"effect":"amendment","affected_eli":link["original_eli"],"source_article":link["amendment_article"]})
    for link in json.loads((DATA/"domestic-repeals.json").read_bytes())["overrides"]:
        if link["source_eli"] in out:
            out[link["source_eli"]]["addresses_earlier_domestic_statute"].append(
                {"effect":"express_repeal","affected_eli":link["target_eli"],"source_article":link["source_article"],"effective_date":link["effective_date"]})
    for r in out.values():
        r["domestic_title_hits"].sort(key=lambda h:(h.get("date",""),h["url"],h["field"]))
        r["treaty_notice_title_hits"].sort(key=lambda h:(h["date"],h["url"]))
    data={"as_of":END,"scope":dict(scope),
          "method":"Full normalized domestic-title search in annual titles and the specified archived HTML bodies. Includes inflected Zakon and accent folding. Treaty title leads use exact full title after an entry/termination notice prefix. No inference from absence, treaty status, or a historical application to current domestic status.",
          "limitations":"Body coverage is limited to archived editions with a recognizable HTML body. Ordinary titles give issue/year only. Abbreviations, OCR errors and statutory changes by general language may escape the search. Targeted government sources supplement the full-title screen.",
          "publications":list(out.values())}
    target=DATA/"later-domestic-evidence.json"
    raw=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    if a.check:
        if target.read_bytes()!=raw:
            raise SystemExit("later domestic evidence differs")
    else:
        write_atomic(target,raw)
    print(len(out),"statutes",scope, "title hits",sum(len(v) for v in hits.values()))


if __name__=="__main__":
    main()
