"""Verify the checked-in corpus, axiom dependencies and citation replays in a clean build."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]


def named_theorems(project):
    """Read the explicit theorem declarations in this corpus's generated Lean namespaces."""
    names = []
    for path in sorted((project / "CroatianLaw").rglob("*.lean")):
        scopes = []
        for line in path.read_text(encoding="utf-8").splitlines():
            words = line.split()
            if not words:
                continue
            if words[0] == "namespace":
                scopes.append(words[1])
            elif words[0] == "section":
                scopes.append("")
            elif words[0] == "end" and scopes:
                scopes.pop()
            elif words[0] == "theorem":
                ident = re.match(r"[\w.']+", words[1])
                if not ident:
                    raise ValueError(f"Unrecognized theorem declaration in {path}: {line}")
                names.append(".".join([s for s in scopes if s] + [ident.group()]))
    if not names or len(set(names)) != len(names):
        raise ValueError("The named theorem inventory is empty or contains duplicate names")
    return names


def audit_axioms(project):
    names = named_theorems(project)
    audit = project / "AuditCorpusAxioms.lean"
    audit.write_text("import CroatianLaw\n" + "".join(f"#print axioms {n}\n" for n in names), encoding="utf-8")
    result = subprocess.run(["lake", "env", "lean", audit.name], cwd=project, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    print(result.stdout, end="", flush=True)
    result.check_returncode()
    # Since Lean 4.2x, `decide` over `String` equality goes through instances that use Lean's
    # three standard axioms. The early pilot theorems (Pilot, Gazette, Scan) state facts about
    # strings and may use exactly those three. Everything in the kernel model (CroatianLaw.K.*)
    # and the census counts must use none at all.
    standard = "[propext, Classical.choice, Quot.sound]"
    lines = set(result.stdout.splitlines())
    legacy = ("CroatianLaw.Pilot.", "CroatianLaw.Gazette.", "CroatianLaw.Scan.")
    bad = []
    for name in names:
        if f"'{name}' does not depend on any axioms" in lines:
            continue
        if name.startswith(legacy) and f"'{name}' depends on axioms: {standard}" in lines:
            continue
        bad.append(name)
    if bad:
        raise SystemExit("Theorems with unexpected axioms:\n" + "\n".join(sorted(bad)))
    strict = sum(not n.startswith(legacy) for n in names)
    print(f"Axiom audit: {strict} theorems use no axioms; {len(names) - strict} pilot string theorems use "
          f"only Lean's standard three.", flush=True)


def replay(project, checker, exporters, scratch):
    combined = scratch / f"{checker}.tsv"
    with combined.open("wb") as target:
        for tool in exporters:
            part = scratch / f"{tool}.tsv"
            subprocess.run([sys.executable, "-B", f"tools/{tool}.py", "--lean-input", str(part)],
                           cwd=project, check=True)
            with part.open("rb") as source:
                shutil.copyfileobj(source, target)
    subprocess.run(["lake", "env", "lean", "--run", f"{checker}.lean", str(combined)], cwd=project, check=True)


def verify(project, scratch):
    pinned = (project / "lean-toolchain").read_text(encoding="utf-8").strip()
    wanted = pinned.removeprefix("leanprover/lean4:v")
    version = subprocess.check_output(["lake", "env", "lean", "--version"], cwd=project, text=True).strip()
    if f"version {wanted}," not in version:
        raise SystemExit(f"Expected {pinned}. Active compiler: {version}")
    print(version, flush=True)
    checks = [
        ("build_national_ledger", "--check"),
        ("verify_adopted_predecessors",),
        ("build_publication_census", "--check"),
        ("build_status_index", "--check"),
        ("build_review_queue", "--check"),
        ("generate", "--check"),
        ("generate_kernel", "--check"),
        ("check_lean_source",),
        ("build_counts", "--check"),
    ]
    for tool, *args in checks:
        subprocess.run([sys.executable, "-B", f"tools/{tool}.py", *args], cwd=project, check=True)

    # Building the generated batches individually bounds peak memory on small machines.
    for group in ("Scan", "National", "K/Check"):
        for path in sorted((project / "CroatianLaw" / group).glob("*.lean")):
            module = f"CroatianLaw.{group.replace('/', '.')}.{path.stem}"
            subprocess.run(["lake", "build", f"+{module}"], cwd=project, check=True)
    subprocess.run(["lake", "build"], cwd=project, check=True)
    audit_axioms(project)
    replay(project, "CheckNational", ("scan_national_references", "scan_legacy_references"), scratch)
    replay(project, "CheckCross", ("check_cross_statute", "check_historical_cross_references"), scratch)


if __name__ == "__main__":
    os.environ.setdefault("LEAN_NUM_THREADS", "1")
    with TemporaryDirectory(prefix="lean-croatian-law-") as directory:
        scratch = Path(directory).resolve()
        project = scratch / "project"
        shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns(".git", ".lake", "__pycache__", "*.pyc"))
        verify(project, scratch)
