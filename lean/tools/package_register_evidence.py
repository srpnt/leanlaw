"""Package only public gazette and government source responses for offline reproduction."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


PATTERNS = [
    "annual/[0-9][0-9][0-9][0-9].csv",
    "register/status-page-??.json", "register/all-active-???.json", "register/title-query-??.json",
    "register/capture-date.txt", "register/details/[0-9]*.json",
    "register-history/p[0-9]*.json", "register-history/details/[0-9]*.json",
    "historical-changes/details/[0-9]*.json", "historical-changes/capture-date.txt",
    "historical-children/details/[0-9]*.json", "historical-children/capture-date.txt",
    "historical-children/texts/[0-9]*.json", "historical-children/texts/[0-9]*.html",
    "historical-children/texts/[0-9]*.pdf", "historical-children/support/[0-9]*.json",
    "historical-children/support/[0-9]*.html",
    "version-register/details/[0-9]*.json", "version-register/capture-date.txt",
    "adoptions/[0-9]*.html", "independent-originals/*.pdf",
    "old-issue-queries/search-*.json", "primary-status-followup/[0-9]*.html",
    "status-witnesses/[0-9]*.html", "status-witnesses/land-register-bill.pdf", "status-witnesses/receipts.json",
    "status-witnesses/federal-106-1947.pdf", "status-witnesses/mk-1947.json",
    "public-index/government-*.json",
    "expanded-cessation/[0-9]*.html",
    "adoption-effects/federal-*.pdf", "adoption-effects/nn54-1974-weapons.pdf", "constitutional-court/sources/[0-9]*.html",
    "adoption-effects/mk-[0-9]*.json", "adoption-effects/[0-9]*.html", "constitutional-court/sources/[0-9]*.json",
    "constitutional-court/media/[0-9]*.pdf", "constitutional-court/media/[0-9]*.json",
    "constitutional-court/cohort.json", "constitutional-court/whole-screen.json", "constitutional-court/verification.json",
    "constitutional-court/acquire.py", "constitutional-court/build_effects.py", "constitutional-court/operative.py",
    "constitutional-court/verify.py", "constitutional-court/whole_screen.py", "early-issues/sl-1947-111.pdf",
    "early-issues/osijek-2026.html", "early-issues/vsrh-2025.html",
    "court-lead-triage/build.py", "court-lead-triage/preview.py", "court-lead-triage/membership-triage.json",
    "park-originals/*.pdf", "park-designations/protected-*.json", "park-designations/protected-*.url",
    "park-designations/all-direct.json", "park-designations/seven-documents.json",
    "ordinary-alternates/[0-9]*.html", "ordinary-alternates/[0-9]*.pdf",
    "constitutional-sources/[0-9]*.html", "constitutional-sources/[0-9]*.pdf",
    "constitutional-sources/[0-9]*.url", "cross-statutes/[0-9]*.html",
    "membership-gaps/[0-9]*.html", "membership-gaps/[0-9]*.json", "supersession/[0-9]*.html",
    "gazette-cache/[0-9]*.html", "gazette-cache/[0-9]*.pdf", "gazette-cache/[0-9]*.json",
    "gazette-cache/[0-9]*.url", "nn-2024-14-252.html",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-root", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    files = sorted({f for pattern in PATTERNS for f in args.cache_root.glob(pattern) if f.is_file()})
    manifest = {}
    tmp = args.archive.with_suffix(".tmp")
    with ZipFile(tmp, "w", ZIP_DEFLATED) as z:
        for f in files:
            name = f.relative_to(args.cache_root).as_posix()
            raw = f.read_bytes()
            z.writestr(name, raw)
            manifest[name] = hashlib.sha256(raw).hexdigest()
        z.writestr("source-hashes.json", json.dumps(manifest, indent=1) + "\n")
    with ZipFile(tmp) as z:
        for name, digest in manifest.items():
            if hashlib.sha256(z.read(name)).hexdigest() != digest:
                raise ValueError(f"{name}: damaged archive entry")
    tmp.replace(args.archive)
    print(len(manifest), "public source files")


if __name__ == "__main__":
    main()
