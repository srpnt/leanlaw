"""Complete official HTML coverage for the ordinary-series statutory publication screens."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from import_gazette import write_atomic
from import_statute_texts import GazetteClient, ROOT


def selection():
    data = ROOT / "data"
    selected = {}
    for name in ("gazette-crosswalk", "other-gazette-headings"):
        with gzip.open(data / "national" / (name + ".jsonl.gz"), "rt", encoding="utf-8") as stream:
            selected.update((r["eli"], r["title"]) for r in map(json.loads, stream))
    with gzip.open(data / "annual/publications.jsonl.gz", "rt", encoding="utf-8") as stream:
        selected.update((r["eli"], r["title"]) for r in map(json.loads, stream) if r["kind"] == "ustav")
    previous = {}
    for r in json.loads((data / "statutes/manifest.json").read_bytes())["records"]:
        if r.get("eli") and r.get("html_sha256"):
            previous[r["eli"]] = dict(collection="original",sha256=r["html_sha256"],
                                       member="documents/"+r["html_sha256"]+".html")
    for r in json.loads((data / "national/amendment-sources.json").read_bytes()):
        if r.get("eli") and r["status"] == "archived":
            previous[r["eli"]] = dict(collection="amendment",sha256=r["sha256"],
                                       member="publications/"+r["filename"])
    return selected, previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--reuse", action="append", type=Path, default=[])
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    selected, previous = selection()
    args.cache.mkdir(parents=True, exist_ok=True)
    client = GazetteClient()
    for folder in [args.cache] + args.reuse:
        for path in folder.glob("*.url"):
            client.learn(path.read_text("utf-8").strip())
    records = []
    errors = []
    added = []
    for n, (eli, title) in enumerate(sorted(selected.items()),1):
        if eli in previous:
            records.append(dict(eli=eli,title=title,**previous[eli]))
            continue
        filename = eli.split("/sluzbeni/")[1].replace("/","-")+".html"
        path = args.cache / filename
        if not path.exists():
            earlier = next((d/filename for d in args.reuse if (d/filename).exists()),None)
            if earlier:
                body = earlier.read_bytes()
            elif args.fetch:
                try:
                    url = client.url(eli) if len(eli.split("/sluzbeni/")[1].split("/")) == 3 else eli
                    actual, body = client.get(url)
                    client.learn(actual)
                    write_atomic(path.with_suffix(".url"), actual.encode())
                except (ValueError,OSError) as exc:
                    errors.append((eli,str(exc)))
                    continue
            else:
                raise ValueError(f"{eli} missing from cache")
            if eli.encode() not in body or len(body) < 400:
                errors.append((eli,"unexpected publication"))
                continue
            write_atomic(path,body)
        body = path.read_bytes()
        if eli.encode() not in body or len(body) < 400:
            raise ValueError(f"{eli} source mismatch")
        member = "publications/"+filename
        records.append(dict(eli=eli,title=title,collection="ordinary_supplement",member=member,
                            sha256=hashlib.sha256(body).hexdigest()))
        added.append((path,member))
        if n%120 == 0:
            print(n,"of",len(selected),"indexed",flush=True)
    if errors:
        raise ValueError(str(errors))
    raw = "".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in records).encode()
    manifest = ROOT / "data/national/ordinary-source-manifest.jsonl.gz"
    if args.check:
        if gzip.decompress(manifest.read_bytes()) != raw:
            raise ValueError("Ordinary-series source manifest differs")
    else:
        write_atomic(manifest,gzip.compress(raw,mtime=0))
    if args.archive:
        tmp = args.archive.with_suffix(".tmp")
        with ZipFile(tmp,"w",ZIP_DEFLATED) as z:
            z.writestr(manifest.name, gzip.compress(raw,mtime=0))
            for path,member in added:
                z.write(path,member)
        tmp.replace(args.archive)
    print(len(records),"publications",Counter(r["collection"] for r in records))


if __name__ == "__main__":
    main()
