"""Verify general commencement in the 2026 official-part amending statutes."""

import argparse
from collections import Counter
from datetime import date, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

from audit_2026 import read_article_blocks


HERE=Path(__file__).resolve().parent
MONTHS="siječnja veljače ožujka travnja svibnja lipnja srpnja kolovoza rujna listopada studenoga prosinca".split()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",required=True,type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    with gzip.open(HERE.parent/"national/gazette-crosswalk.jsonl.gz","rt",encoding="utf-8") as f:
        expected={r["eli"]:r for r in map(json.loads,f) if "/2026/" in r["eli"] and
                  r["title_role"] in {"amendment_candidate","correction"}}
    out=[]
    with ZipFile(args.archive) as z:
        inventory={r["eli"]:r for r in json.loads(z.read("manifest.json")) if r.get("eli")}
        for eli,publication in sorted(expected.items()):
            entry=inventory[eli]
            body=z.read("publications/"+entry["filename"])
            day,arts=read_article_blocks(body,eli)
            row=dict(eli=eli,title=publication["title"],published=day,source_sha256=hashlib.sha256(body).hexdigest())
            out.append(row)
            if publication["title_role"]=="correction":
                row["finding"]="published_correction"
                continue
            num,blocks=list(arts.items())[-1]
            clause=" ".join(blocks)
            if not clause.startswith("Ovaj Zakon") or "stupa na snagu" not in clause:
                raise ValueError(f"{eli} final commencement clause requires review")
            phrase=clause.split("stupa na snagu",1)[1].strip()
            delta=re.match(r"(osmoga|osmog|prvoga|prvog) dana od dana objave",phrase)
            explicit=re.match(r"(\d{1,2})\.\s+("+"|".join(MONTHS)+r")\s+(\d{4})\.",phrase)
            if delta:
                onset=date.fromisoformat(day)+timedelta(days=8 if delta[1].startswith("os") else 1)
            elif explicit:
                onset=date(int(explicit[3]),MONTHS.index(explicit[2])+1,int(explicit[1]))
            else:
                raise ValueError(f"{eli} unsupported commencement: {phrase}")
            row.update(article=num,clause=clause,general_commencement=onset.isoformat(),
                       provision_exception="osim" in clause.casefold(),
                       finding="general_commencement_by_cutoff" if onset<=date(2026,12,10) else "general_commencement_after_cutoff")
    payload=(json.dumps(out,ensure_ascii=False,indent=1)+"\n").encode()
    path=HERE/"amendments-2026.json"
    if args.check:
        if path.read_bytes()!=payload:
            raise SystemExit("2026 amendment findings differ")
    else:
        path.write_bytes(payload)
    print(Counter(r["finding"] for r in out))


if __name__=="__main__":
    main()
