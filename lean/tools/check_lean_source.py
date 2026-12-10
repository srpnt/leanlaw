"""Fail if any Lean source uses an escape hatch: sorry, admit, native_decide, or a new axiom.

The kernel-checked theorems are only as strong as this rule. `native_decide` trusts the compiler
instead of the kernel; `sorry`/`admit` skip a proof; an `axiom` adds an unproved assumption.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANNED = re.compile(r"\b(sorry|admit|native_decide|axiom|unsafe|implemented_by|extern)\b")


def strip_comments(text):
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    return re.sub(r"--[^\n]*", "", text)


def main():
    bad = []
    files = [p for p in ROOT.rglob("*.lean") if ".lake" not in p.parts]
    for path in files:
        for n, line in enumerate(strip_comments(path.read_text(encoding="utf-8")).splitlines(), 1):
            m = BANNED.search(line)
            if m:
                bad.append(f"{path.relative_to(ROOT)}:{n}: {m.group(1)}")
    if bad:
        sys.exit("Banned constructs:\n" + "\n".join(bad))
    print(f"{len(files)} Lean files: no sorry, admit, native_decide, axiom, unsafe or extern.")


if __name__ == "__main__":
    main()
