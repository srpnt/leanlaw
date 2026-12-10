"""Generate searchable Lean editions from the published national inventory."""

import gzip
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def numeric_encoding(articles):
    counts = {}
    lettered = []
    for row in articles:
        key, paras = row["number"], row["paragraphs"]
        if paras != [str(i + 1) for i in range(len(paras))]:
            raise ValueError(f"{key} paragraphs cannot use consecutive encoding")
        if key.isascii() and key.isdecimal() and str(int(key)) == key and int(key) > 0:
            if int(key) in counts:
                raise ValueError(f"duplicate article {key}")
            counts[int(key)] = len(paras)
        elif re.fullmatch(r"[1-9][0-9]*[a-z]", key):
            lettered.append((key, len(paras)))
        else:
            raise ValueError(f"unrecognized article {key}")
    if len({k for k, _ in lettered}) != len(lettered):
        raise ValueError("duplicate lettered article")
    return ",".join(str(counts.get(n, "")) for n in range(1, max(counts, default=0)+1)), lettered


def lit(value):
    return json.dumps(value, ensure_ascii=False)


def edition_literal(ident,title,url,status,articles):
    vector, extras = numeric_encoding(articles)
    values = [ident,title,url,status,vector]
    pairs = ", ".join(f"({lit(k)}, {v})" for k,v in extras)
    return "  ⟨" + ", ".join(map(lit,values)) + ", [" + pairs + "]⟩,"


def render_national():
    dataset = ROOT / "data/statutes"
    records = json.loads((dataset / "manifest.json").read_bytes())["records"]
    with gzip.open(dataset / "articles.jsonl.gz", "rt", encoding="utf-8") as stream:
        indexes = {r["id"]: r["articles"] for r in map(json.loads, stream)}
    out = {}
    groups = []
    for start in range(0, len(records), 40):
        group = f"Batch{start // 40:02}"
        groups.append(group)
        lines = ["import CroatianLaw.NationalModel", "", f"namespace CroatianLaw.National.{group}", "",
                 "def editions : List Edition := ["]
        batch = records[start:start + 40]
        for rec in batch:
            arts = indexes.get(rec["id"], [])
            if len(arts) != rec.get("article_count", 0):
                raise ValueError(f'wrong article count {rec["id"]}')
            source = rec.get("eli") or rec.get("source_url") or rec["record_url"]
            lines.append(edition_literal(rec["id"],rec["title"],source,rec["index_status"],arts))
        lines[-1] = lines[-1].removesuffix(",") + "]"
        lines += ["", f"theorem edition_count : editions.length = {len(batch)} := by decide", "",
                  f"end CroatianLaw.National.{group}", ""]
        out[ROOT / "CroatianLaw/National" / (group + ".lean")] = "\n".join(lines)
    lines = [f"import CroatianLaw.National.{g}" for g in groups]
    lines += ["", "namespace CroatianLaw.National", "", "def editions : List Edition :=",
              "  "+ " ++\n  ".join(g + ".editions" for g in groups), "",
              "def lookup (catalogueId : String) : Option Edition :=",
              "  editions.find? (fun edition => edition.id == catalogueId)", "",
              "end CroatianLaw.National", ""]
    out[ROOT / "CroatianLaw/National.lean"] = "\n".join(lines)
    with gzip.open(ROOT/"data/national/referenced-editions.jsonl.gz","rt",encoding="utf-8") as stream:
        referenced=list(map(json.loads,stream))
    lines=["import CroatianLaw.NationalModel","","namespace CroatianLaw.Referenced","",
           "open CroatianLaw.National","","def editions : List Edition := ["]
    for r in referenced:
        lines.append(edition_literal(r["eli"],r["title"],r["eli"],r["index_status"],r["articles"]))
    lines[-1]=lines[-1].removesuffix(",")+"]"
    lines += ["",f"theorem edition_count : editions.length = {len(referenced)} := by decide","",
              "def lookup (eli : String) : Option Edition := editions.find? (fun row => row.id == eli)","",
              "end CroatianLaw.Referenced",""]
    out[ROOT/"CroatianLaw/Referenced.lean"]="\n".join(lines)
    table = (ROOT / "data/national/publication-census.tsv").read_bytes()
    count = len(table.decode("utf-8-sig").splitlines()) - 1
    digest = hashlib.sha256(table).hexdigest()
    out[ROOT / "CroatianLaw/CensusReceipt.lean"] = (
        "namespace CroatianLaw.Cutoff\n\n"
        f"def expectedRows : Nat := {count}\n"
        f'def tableSha256 : String := "{digest}"\n\n'
        "end CroatianLaw.Cutoff\n")
    return out
