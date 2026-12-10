"""Generate the kernel-checked citation theorems (CroatianLaw/K/**) from the article index.

    python3 tools/generate_kernel.py          # write CroatianLaw/K/, results/kernel-faults.csv.gz, results/counts.json
    python3 tools/generate_kernel.py --check  # fail if anything on disk differs

Inputs are the same as the CheckNational / CheckCross replays: the article index
(data/statutes/articles.jsonl.gz, data/national/referenced-editions.jsonl.gz) and the citation
tables exported by scan_national_references, scan_legacy_references, check_cross_statute and
check_historical_cross_references (their --lean-input mode).

For every edition, each block of at most BLOCK citations gets one theorem:

    sourcesIndexed e refs = true ∧ faults e refs = [(idx, reason), …]

closed by `decide +kernel`. The fault list is exact: one missing or extra entry fails the build.
Before writing, this script re-derives every expected result itself and checks it against the
status the exporters recorded, so the Lean statement, the published table and the exporters agree.
"""

import argparse
import csv
import gzip
import io
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCK = 400
EDITIONS_PER_MODULE = 40
BAD_PAR = 1_000_000


def akey(label):
    if re.fullmatch(r"[1-9][0-9]*", label):
        return int(label) * 100
    if re.fullmatch(r"[1-9][0-9]*[a-z]", label):
        return int(label[:-1]) * 100 + ord(label[-1]) - 96
    return 0


def pkey(label):
    if label == "":
        return 0
    if re.fullmatch(r"[1-9][0-9]*", label):
        return int(label)
    return BAD_PAR


def index_of(articles):
    """article key -> count of explicitly numbered paragraphs; mirrors generate_national.numeric_encoding."""
    out = {}
    for row in articles:
        key, paras = row["number"], row["paragraphs"]
        if paras != [str(i + 1) for i in range(len(paras))]:
            raise ValueError(f"{key}: paragraphs are not consecutive")
        k = akey(key)
        if k == 0:
            raise ValueError(f"unrecognized article {key}")
        if k in out:
            raise ValueError(f"duplicate article {key}")
        out[k] = len(paras)
    return out


def check(idx, art, par):
    if art not in idx:
        return "noArticle"
    if par == 0 or par <= idx[art]:
        return "present"
    return "noParagraph"


def tree(items):
    if not items:
        return ".leaf"
    m = len(items) // 2
    k, v = items[m]
    return f"(.node {tree(items[:m])} {k} {v} {tree(items[m + 1:])})"


def load_editions():
    eds = OrderedDict()
    with gzip.open(ROOT / "data/statutes/articles.jsonl.gz", "rt", encoding="utf-8") as f:
        for r in map(json.loads, f):
            eds[r["id"]] = index_of(r["articles"])
    with gzip.open(ROOT / "data/national/referenced-editions.jsonl.gz", "rt", encoding="utf-8") as f:
        for r in map(json.loads, f):
            eds.setdefault(r["eli"], index_of(r["articles"]))
    return eds


def export(tool):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "t.tsv"
        subprocess.run([sys.executable, "-B", f"tools/{tool}.py", "--lean-input", str(out)], cwd=ROOT, check=True)
        return [line.split("\t") for line in out.read_text(encoding="utf-8").splitlines() if line]


def name_of(ident, names):
    if ident not in names:
        names[ident] = f"e{len(names):04}"
    return names[ident]


def build():
    eds = load_editions()
    internal, cross = [], []
    for tool in ("scan_national_references", "scan_legacy_references"):
        for row in export(tool):
            ed, occ, sa, sp, ta, tp, status = row
            internal.append(dict(cohort=tool.removeprefix("scan_").removesuffix("_references"), edition=ed,
                                 occurrence=occ, sa=sa, sp=sp, ta=ta, tp=tp, status=status))
    for tool in ("check_cross_statute", "check_historical_cross_references"):
        for row in export(tool):
            s, sa, sp, t, ta, tp, finding = row
            cross.append(dict(cohort=tool, edition=s, target=t, sa=sa, sp=sp, ta=ta, tp=tp, status=finding))

    want = {"present": "present", "missing_paragraph": "noParagraph", "missing_article": "noArticle"}
    rows = []
    for i, r in enumerate(internal):
        idx = eds[r["edition"]]
        if check(idx, akey(r["sa"]), pkey(r["sp"])) != "present":
            raise SystemExit(f"source not indexed: {r['occurrence']}")
        res = check(idx, akey(r["ta"]), pkey(r["tp"]))
        if res != want[r["status"]]:
            raise SystemExit(f"{r['occurrence']}: exporter says {r['status']}, index says {res}")
        rows.append({**r, "idx": i, "kind": "internal", "result": res})
    base = len(rows)
    for j, r in enumerate(cross):
        src, dst = eds[r["edition"]], eds[r["target"]]
        if r["edition"] == r["target"] or check(src, akey(r["sa"]), pkey(r["sp"])) != "present":
            raise SystemExit(f"invalid cross-statute source row {j}")
        res = check(dst, akey(r["ta"]), pkey(r["tp"]))
        ok = r["status"] == "address_in_cited_original"
        if ok != (res == "present") or r["status"] not in ("address_in_cited_original",
                                                             "address_absent_from_explicit_original_index"):
            raise SystemExit(f"cross row {j}: exporter says {r['status']}, index says {res}")
        rows.append({**r, "idx": base + j, "kind": "cross", "occurrence": f"x{j:04}", "result": res})

    # ---- Lean modules
    names = OrderedDict()
    used = []
    for r in rows:
        for ident in ([r["edition"]] + ([r["target"]] if r["kind"] == "cross" else [])):
            if ident not in names:
                name_of(ident, names)
                used.append(ident)
    files = {}
    data_mod = {}
    groups = [used[i:i + EDITIONS_PER_MODULE] for i in range(0, len(used), EDITIONS_PER_MODULE)]
    for g, idents in enumerate(groups):
        mod = f"CroatianLaw.K.Data.D{g:02}"
        lines = ["-- Generated by tools/generate_kernel.py. Do not edit.", "import CroatianLaw.Kernel", "",
                 f"namespace CroatianLaw.K.Data", "open CroatianLaw.Kernel", ""]
        for ident in idents:
            data_mod[ident] = mod
            lines.append(f"/-- {ident} -/")
            lines.append(f"def {names[ident]} : T := {tree(sorted(eds[ident].items()))}")
        lines += ["", "end CroatianLaw.K.Data", ""]
        files[f"CroatianLaw/K/Data/D{g:02}.lean"] = "\n".join(lines)

    by_ed = OrderedDict()
    for r in rows:
        if r["kind"] == "internal":
            by_ed.setdefault(r["edition"], []).append(r)
    blocks = []
    for ed, rs in by_ed.items():
        for k in range(0, len(rs), BLOCK):
            blocks.append((ed, k // BLOCK, rs[k:k + BLOCK]))
    theorems = []
    check_mods = []
    per_mod = OrderedDict()
    for ed, b, rs in blocks:
        per_mod.setdefault(data_mod[ed], []).append((ed, b, rs))
    fmt_res = lambda res: "." + res
    for n, (dmod, items) in enumerate(per_mod.items()):
        mod = f"CroatianLaw.K.Check.C{n:02}"
        check_mods.append(mod)
        lines = ["-- Generated by tools/generate_kernel.py. Do not edit.", f"import {dmod}", "",
                 "namespace CroatianLaw.K.Check", "open CroatianLaw.Kernel CroatianLaw.K.Data", ""]
        for ed, b, rs in items:
            nm = f"{names[ed]}_{b}"
            refs = ", ".join(f"⟨{r['idx']}, {akey(r['sa'])}, {pkey(r['sp'])}, {akey(r['ta'])}, {pkey(r['tp'])}⟩" for r in rs)
            fl = ", ".join(f"({r['idx']}, {fmt_res(r['result'])})" for r in rs if r["result"] != "present")
            lines.append(f"/-- {ed}: citations {rs[0]['idx']}–{rs[-1]['idx']} ({len(rs)}). -/")
            lines.append(f"theorem {nm} :\n    let refs : List Ref := [{refs}]\n"
                         f"    sourcesIndexed {names[ed]} refs = true ∧ faults {names[ed]} refs = [{fl}] := by\n  decide +kernel")
            theorems.append((f"CroatianLaw.K.Check.{nm}", len(rs), sum(r["result"] != "present" for r in rs)))
        lines += ["", "end CroatianLaw.K.Check", ""]
        files[f"CroatianLaw/K/Check/C{n:02}.lean"] = "\n".join(lines)

    xs = [r for r in rows if r["kind"] == "cross"]
    xmods = sorted({data_mod[r["edition"]] for r in xs} | {data_mod[r["target"]] for r in xs})
    lines = ["-- Generated by tools/generate_kernel.py. Do not edit.", *[f"import {m}" for m in xmods], "",
             "namespace CroatianLaw.K.Check", "open CroatianLaw.Kernel CroatianLaw.K.Data", ""]
    for k in range(0, len(xs), BLOCK):
        rs = xs[k:k + BLOCK]
        nm = f"cross_{k // BLOCK}"
        refs = ", ".join(f"⟨{r['idx']}, {names[r['edition']]}, {names[r['target']]}, {akey(r['sa'])}, {pkey(r['sp'])}, "
                         f"{akey(r['ta'])}, {pkey(r['tp'])}⟩" for r in rs)
        fl = ", ".join(f"({r['idx']}, {fmt_res(r['result'])})" for r in rs if r["result"] != "present")
        lines.append(f"/-- Cross-statute citations {rs[0]['idx']}–{rs[-1]['idx']} ({len(rs)}). -/")
        lines.append(f"theorem {nm} :\n    let refs : List XRef := [{refs}]\n"
                     f"    xSourcesIndexed refs = true ∧ xFaults refs = [{fl}] := by\n  decide +kernel")
        theorems.append((f"CroatianLaw.K.Check.{nm}", len(rs), sum(r["result"] != "present" for r in rs)))
    lines += ["", "end CroatianLaw.K.Check", ""]
    files["CroatianLaw/K/Check/Cross.lean"] = "\n".join(lines)
    check_mods.append("CroatianLaw.K.Check.Cross")
    files["CroatianLaw/K.lean"] = "\n".join(["-- Generated by tools/generate_kernel.py. Do not edit.",
                                             *[f"import {m}" for m in check_mods], ""])

    # ---- published tables
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["idx", "kind", "cohort", "edition", "target", "occurrence", "source_article", "source_paragraph",
                "target_article", "target_paragraph", "exporter_status", "kernel_result", "theorem"])
    thm_of = {}
    for (ed, b, rs) in blocks:
        for r in rs:
            thm_of[r["idx"]] = f"CroatianLaw.K.Check.{names[ed]}_{b}"
    for k in range(0, len(xs), BLOCK):
        for r in xs[k:k + BLOCK]:
            thm_of[r["idx"]] = f"CroatianLaw.K.Check.cross_{k // BLOCK}"
    for r in rows:
        if r["result"] == "present":
            continue
        w.writerow([r["idx"], r["kind"], r["cohort"], r["edition"], r.get("target", r["edition"]), r["occurrence"],
                    r["sa"], r["sp"], r["ta"], r["tp"], r["status"], r["result"], thm_of[r["idx"]]])
    files["results/kernel-faults.csv.gz"] = buf.getvalue()

    c = Counter((r["kind"], r["result"]) for r in rows)
    counts = {
        "kernel": {
            "theorems": len(theorems), "editions": len(names), "citations": len(rows),
            "internal": {"checked": sum(v for (k, _), v in c.items() if k == "internal"),
                         "present": c[("internal", "present")], "noArticle": c[("internal", "noArticle")],
                         "noParagraph": c[("internal", "noParagraph")]},
            "cross": {"checked": sum(v for (k, _), v in c.items() if k == "cross"),
                      "present": c[("cross", "present")], "noArticle": c[("cross", "noArticle")],
                      "noParagraph": c[("cross", "noParagraph")]},
            "block": BLOCK,
        }
    }
    return files, counts, theorems


def write_or_check(files, counts, check_only):
    counts_path = ROOT / "results/counts.json"
    merged = json.loads(counts_path.read_text()) if counts_path.exists() else {}
    merged.update(counts)
    files = {**files, "results/counts.json": json.dumps(merged, indent=2, ensure_ascii=False) + "\n"}
    stale = []
    for rel, text in files.items():
        p = ROOT / rel
        if rel.endswith(".gz"):
            old = gzip.decompress(p.read_bytes()).decode() if p.exists() else None
            if old != text:
                stale.append(rel)
                if not check_only:
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(gzip.compress(text.encode(), mtime=0))
        else:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                stale.append(rel)
                if not check_only:
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(text, encoding="utf-8")
    expected = {str(Path(r)) for r in files if r.startswith("CroatianLaw/K")}
    extra = [str(p.relative_to(ROOT)) for p in (ROOT / "CroatianLaw/K").rglob("*.lean")
             if str(p.relative_to(ROOT)) not in expected and p.name not in ("Text.lean", "Ceased.lean")]  # written by text_lints.py / cites_ceased.py if (ROOT / "CroatianLaw/K").exists() else []
    if check_only and (stale or extra):
        raise SystemExit("Kernel files out of date: " + ", ".join(stale + extra))
    for e in extra:
        (ROOT / e).unlink()
    return stale


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files, counts, theorems = build()
    stale = write_or_check(files, counts, a.check)
    k = counts["kernel"]
    print(f"{k['theorems']} theorems over {k['editions']} editions, {k['citations']} citations "
          f"(internal {k['internal']}, cross {k['cross']}); {'checked' if a.check else f'{len(stale)} files written'}")
