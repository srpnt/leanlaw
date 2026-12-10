"""Reproduce the Lean module and citation report from the reviewed data format."""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "pilot.json"


def object_fields(value, keys, location):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{location}: expected fields {', '.join(keys)}")
    return value


def rows(value, location):
    if not isinstance(value, list):
        raise ValueError(f"{location}: expected a list")
    return value


def label(value, location):
    if not isinstance(value, str) or not value.strip() or value != value.strip() or not value.isprintable():
        raise ValueError(f"{location}: expected a nonempty printable label without surrounding spaces")
    return value


def address(value, location):
    object_fields(value, ["article", "paragraph"], location)
    article = label(value["article"], f"{location}.article")
    paragraph = value["paragraph"]
    if paragraph is not None:
        paragraph = label(paragraph, f"{location}.paragraph")
    return article, paragraph


def resolve(index, addr):
    article, paragraph = addr
    if article not in index:
        return "missing_article"
    if paragraph is not None and paragraph not in index[article]:
        return "missing_paragraph"
    return "present"


def validate(data):
    object_fields(data, ["publication", "articles", "references"], "pilot")
    publication = object_fields(data["publication"], ["title", "issue", "date", "eli", "url", "scope"], "publication")
    for key, value in publication.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"publication.{key}: expected text")

    index = {}
    for article in rows(data["articles"], "articles"):
        object_fields(article, ["number", "paragraphs"], "article")
        number = label(article["number"], "article.number")
        if number in index:
            raise ValueError(f"duplicate article: {number}")
        paragraphs = set()
        for value in rows(article["paragraphs"], f"article {number}.paragraphs"):
            p = label(value, f"article {number} paragraph")
            if p in paragraphs:
                raise ValueError(f"duplicate paragraph: article {number} paragraph {p}")
            paragraphs.add(p)
        index[number] = paragraphs

    seen = set()
    findings = []
    for ref in rows(data["references"], "references"):
        object_fields(ref, ["id", "source", "quote", "target", "note"], "reference")
        rid = label(ref["id"], "reference.id")
        if rid in seen:
            raise ValueError(f"duplicate reference ID: {rid}")
        seen.add(rid)
        if not isinstance(ref["quote"], str) or not ref["quote"].strip() or not isinstance(ref["note"], str):
            raise ValueError(f"{rid}: expected a citation fragment and a text note")
        if resolve(index, address(ref["source"], f"{rid}.source")) != "present":
            raise ValueError(f"{rid}: source address absent from this edition")
        status = resolve(index, address(ref["target"], f"{rid}.target"))
        findings.append(dict(id=rid, source=ref["source"], target=ref["target"], status=status))
    return findings


def lean_string(value):
    # Only printable labels enter the Lean source. Normal string literals do not interpolate.
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def lean_list(items):
    return "[" + ", ".join(items) + "]"


def lean_address(addr):
    p = addr["paragraph"]
    option = "none" if p is None else "some " + lean_string(p)
    return f"⟨{lean_string(addr['article'])}, {option}⟩"


def large_list(items):
    return "[\n    " + ",\n    ".join(items) + "\n  ]" if items else "[]"


def article_inventory(articles):
    # Lean 4.8 elaborates large nested literals expensively. Keep each closed
    # definition small and concatenate the batches in publication order.
    if len(articles) <= 16:
        return "def articles : List Article :=\n  " + large_list(articles)
    batches = []
    names = []
    for start in range(0, len(articles), 12):
        name = f"articleBatch{len(names) + 1}"
        names.append(name)
        batches.append(f"private def {name} : List Article :=\n  " + large_list(articles[start:start + 12]))
    batches.append("def articles : List Article :=\n  " + " ++ ".join(names))
    return "\n\n".join(batches)


def render_lean(data, findings, namespace):
    articles = [
        f"Article.mk {lean_string(a['number'])} {lean_list(map(lean_string, a['paragraphs']))}"
        for a in data["articles"]
    ]
    citations = [
        f"⟨{lean_string(r['id'])}, {lean_address(r['source'])}, {lean_address(r['target'])}⟩"
        for r in data["references"]
    ]
    missing = [r["id"] for r in findings if r["status"] != "present"]
    header = f"""namespace {namespace}

{article_inventory(articles)}
"""
    proofs = f"""

def citations : List Citation :=
  {large_list(citations)}

theorem sourcesExist : (citations.all fun c => resolves articles c.source) = true := by decide

theorem missingTargetsExact :
    missingTargets articles citations = {lean_list(map(lean_string, missing))} := by decide
"""
    return header + (proofs if citations else "") + f"\nend {namespace}\n"


def module_header(source):
    return f"-- Generated by tools/generate.py from {source}.\nimport CroatianLaw.Model\n\n"


def render(data, findings):
    missing = [r["id"] for r in findings if r["status"] != "present"]
    report = {
        "publication": data["publication"],
        "article_count": len(data["articles"]),
        "selected_reference_count": len(findings),
        "missing_target_ids": missing,
        "findings": findings,
    }
    return {
        ROOT / "CroatianLaw" / "Pilot.lean": module_header("data/pilot.json") + render_lean(data, findings, "CroatianLaw.Pilot"),
        ROOT / "results" / "pilot.json": json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    }


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)


def render_gazette():
    publications = load_json(ROOT / "data/gazette/inventory.json")["publications"]
    grouped = {}
    seen_refs = set()
    for row in load_json(ROOT / "data/selected-references.json"):
        publication_id = row["publication_id"]
        if row["id"] in seen_refs:
            raise ValueError(f"duplicate gazette reference id: {row['id']}")
        seen_refs.add(row["id"])
        grouped.setdefault(publication_id, []).append({k: v for k, v in row.items() if k != "publication_id"})

    modules = []
    reports = []
    seen_publications = set()
    for pub in publications:
        key = pub["id"]
        if not re.fullmatch(r"[0-9]{4}-[0-9]+-[0-9]+", key) or key in seen_publications:
            raise ValueError(f"invalid or duplicate publication id: {key}")
        seen_publications.add(key)
        refs = grouped.pop(key, [])
        if pub["paragraph_scope"] != "explicitly_numbered" and any(
            r[side]["paragraph"] is not None for r in refs for side in ("source", "target")
        ):
            raise ValueError(f"{key}: paragraph-level citation in a publication indexed only by article")
        edition = {
            "publication": {"title": pub["title"], "issue": key, "date": pub["publication_date"],
                            "eli": pub["eli"], "url": pub["url"], "scope": "As published"},
            "articles": pub["articles"],
            "references": refs,
        }
        findings = validate(edition)
        namespace = "CroatianLaw.Gazette.P" + key.replace("-", "_")
        modules.append(render_lean(edition, findings, namespace))
        reports.append({"id": key, "title": pub["title"], "eli": pub["eli"], "kind": pub["kind"],
                        "article_count": len(pub["articles"]), "findings": findings})
    if grouped:
        raise ValueError("references to a publication outside the inventory: " + ", ".join(grouped))
    return {
        ROOT / "CroatianLaw/Gazette.lean": module_header("the gazette inventory and selected references")
            + "\n".join(modules),
        ROOT / "results/gazette.json": json.dumps({"publications": reports}, ensure_ascii=False, indent=2) + "\n",
    }


def render_scan():
    """Make each addressable occurrence part of one bounded kernel check."""
    inventory = {p["id"]: p for p in load_json(ROOT / "data/gazette/inventory.json")["publications"]}
    pilot = load_json(DATA)
    pilot_id = pilot["publication"]["eli"].split("sluzbeni/")[1].replace("/", "-")
    inventory[pilot_id] = {"articles": pilot["articles"], "eli": pilot["publication"]["eli"]}
    outputs = {}
    imports = []
    seen = set()
    for edition in load_json(ROOT / "results/reference-scan.json")["publications"]:
        key = edition["publication_id"]
        pub = inventory[key]
        if edition["eli"] != pub["eli"] or edition["article_count"] != len(pub["articles"]):
            raise ValueError(f"{key}: scan belongs to a different publication")
        suffix = "P" + key.replace("-", "_")
        module = "CroatianLaw.Scan." + suffix
        if module in imports:
            raise ValueError(f"duplicate publication in scan: {key}")
        imports.append(module)
        library = "CroatianLaw.Pilot" if key == pilot_id else "CroatianLaw.Gazette"
        article_name = library + ("" if key == pilot_id else "." + suffix) + ".articles"
        lines = [f"import {library}", "", f"namespace {module}", ""]
        index = {a["number"]: set(a["paragraphs"]) for a in pub["articles"]}
        refs = []
        for ref in edition["occurrences"]:
            rid = label(ref["id"], "scan id")
            if rid in seen:
                raise ValueError(f"{rid}: duplicate occurrence")
            seen.add(rid)
            if ref["status"] == "review" and ref["target"] is None:
                continue
            if resolve(index, address(ref["source"], rid)) != "present":
                raise ValueError(f"{rid}: unknown source")
            if resolve(index, address(ref["target"], rid)) != ref["status"]:
                raise ValueError(f"{rid}: inconsistent target finding")
            refs.append(ref)
        for start in range(0, len(refs), 8):
            batch = refs[start:start + 8]
            name = f"citations{start // 8 + 1}"
            values = [f"Citation.mk {lean_string(r['id'])} {lean_address(r['source'])} {lean_address(r['target'])}"
                      for r in batch]
            missing = lean_list(lean_string(r["id"]) for r in batch if r["status"] != "present")
            lines.extend([f"def {name} : List Citation := {large_list(values)}", "",
                          f"theorem {name}Checked :",
                          f"    ({name}.all fun c => resolves {article_name} c.source) = true ∧",
                          f"    missingTargets {article_name} {name} = {missing} := by decide", ""])
        lines.extend([f"end {module}", ""])
        outputs[ROOT / "CroatianLaw/Scan" / f"{suffix}.lean"] = "\n".join(lines)
    outputs[ROOT / "CroatianLaw/Scan.lean"] = "".join(f"import {mod}\n" for mod in imports)
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check for stale or missing output without writing")
    args = parser.parse_args()
    data = load_json(DATA)
    findings = validate(data)
    stale = []
    from generate_national import render_national
    outputs = {**render(data, findings), **render_gazette(), **render_scan(), **render_national()}
    for path, content in outputs.items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode("utf-8"))
    if stale:
        raise ValueError("regenerate stale or missing files: " + ", ".join(stale))
    print("Validated the pilot and gazette data and checked generated files." if args.check
          else "Generated Lean modules and reports for the pilot and gazette publications.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
