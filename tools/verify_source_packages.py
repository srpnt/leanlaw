"""Verify the downloadable source archives against the project's publication receipts."""

import argparse
from contextlib import ExitStack
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from link_versions import ROOT
from import_statute_texts import FILE_SUFFIX


def verify(archive,name,sha):
    with archive.open(name) as f:
        digest=hashlib.sha256()
        for chunk in iter(lambda:f.read(1024*1024),b""):
            digest.update(chunk)
    if digest.hexdigest()!=sha:
        raise ValueError(f"{archive.filename}: {name} has unexpected bytes")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archives",type=Path,required=True)
    args=p.parse_args()
    files={"original":"croatian-statute-sources.zip","amendment":"croatian-amendment-sources.zip",
           "ordinary_supplement":"croatian-ordinary-supplement.zip","register":"croatian-register-evidence.zip",
           "international":"croatian-ratification-sources.zip","attachments":"croatian-ratification-attachments.zip"}
    with ExitStack() as stack:
        zips={k:stack.enter_context(ZipFile(args.archives/v)) for k,v in files.items()}
        for k,z in zips.items():
            members=z.namelist()
            if len(members)!=len(set(members)):
                raise ValueError(f"{k}: duplicate member")
            failure=z.testzip()
            if failure:
                raise ValueError(f"{k}: damaged member {failure}")
        z=zips["original"]
        archived=json.loads(z.read("manifest.json"))
        member_set=set()
        for r in archived["records"]:
            files=r.pop("files")
            expected={k:"documents/"+r[k+"_sha256"]+ext for k,ext in FILE_SUFFIX.items() if r.get(k+"_sha256")}
            if files!=expected:
                raise ValueError(f"{r['id']}: original member links differ")
            member_set.update(files.values())
        if set(z.namelist())!=member_set|{"manifest.json","README.txt"}:
            raise ValueError("Original archive member inventory differs")
        if archived!=json.loads((ROOT/"data/statutes/manifest.json").read_bytes()):
            raise ValueError("Original archive and project receipts differ")
        for name in z.namelist():
            if name.startswith("documents/"):
                verify(z,name,Path(name).name.split(".")[0])
        z=zips["amendment"]
        amendments=json.loads(z.read("manifest.json"))
        if amendments!=json.loads((ROOT/"data/national/amendment-sources.json").read_bytes()):
            raise ValueError("Amendment archive and project receipts differ")
        for r in amendments:
            if r["status"]!="archived":
                raise ValueError(f"Unarchived change: {r['url']}")
            verify(z,"publications/"+r["filename"],r["sha256"])
        manifest="ordinary-source-manifest.jsonl.gz"
        raw=gzip.decompress((ROOT/"data/national"/manifest).read_bytes())
        if gzip.decompress(zips["ordinary_supplement"].read(manifest))!=raw:
            raise ValueError("Supplement archive and project receipts differ")
        for r in map(json.loads,raw.splitlines()):
            verify(zips[r["collection"]],r["member"],r["sha256"])
        z=zips["register"]
        receipts=json.loads(z.read("source-hashes.json"))
        if set(z.namelist())!=set(receipts)|{"source-hashes.json"}:
            raise ValueError("Unregistered source in evidence archive")
        for name,digest in receipts.items():
            verify(z,name,digest)
        delivered=set(receipts.values())
        delivered.update(r["sha256"] for r in amendments)
        delivered.update(r["sha256"] for r in map(json.loads,raw.splitlines()))
        delivered.update(Path(name).name.split(".")[0] for name in member_set)
        data=ROOT/"data/ratifications"
        def treaty_file(name):
            return json.loads((data/(name+".json")).read_bytes())
        z=zips["international"]
        html_count=0
        for collection in ("publications","additional-publications"):
            for r in treaty_file(collection)["publications"]:
                if r.get("html_sha256"):
                    verify(z,"texts/"+r["url"].rsplit("/",1)[1],r["html_sha256"])
                    delivered.add(r["html_sha256"])
                    html_count+=1
        for name,r in treaty_file("source-mirrors").items():
            verify(z,"alternate/"+name,r["sha256"])
        for r in treaty_file("supplemental-pdf").values():
            verify(z,"alternate/"+r["source_file"],r["sha256"])
        z=zips["attachments"]
        checked=set()
        for pub in treaty_file("media")["publications"]:
            for r in pub["resources"]:
                if r.get("sha256"):
                    name=r["cache_path"]
                    verify(z,name,r["sha256"])
                else:
                    url=r["url"]
                    name="media/"+hashlib.sha256(url.encode()).hexdigest()[:16]+"-"+url.rsplit("/",1)[1]+".error.json"
                    error=json.loads(z.read(name))
                    if error.get("url")!=url or not (error.get("http_status") or error.get("acquisition_error")):
                        raise ValueError(f"{name}: invalid retrieval error receipt")
                checked.add(name)
        if checked!=set(z.namelist()):
            raise ValueError("Treaty attachment members and receipts differ")
        national=ROOT/"data/national"
        def require_source(digest, url):
            if digest not in delivered:
                raise ValueError(f"{url}: cited source hash {digest} absent from source archives")
        for name in ("expanded-cessation-review","primary-status-followup"):
            for record in json.loads((national/(name+".json")).read_bytes())["records"]:
                for e in record["evidence"]:
                    require_source(e["html_sha256"],e["source"])
        for record in json.loads((national/"adopted-predecessor-status.json").read_bytes())["named_instruments"]:
            for e in record["provision_evidence"]:
                require_source(e["source_sha256"],e["source"])
        court=json.loads((national/"constitutional-court-effects.json").read_bytes())
        for e in court["effects"]+court["reviewed_2026"]:
            require_source(e["sha256"],e["source"])
        for e in json.loads((national/"alternate-texts.json").read_bytes())["short_or_empty_gazette_bodies"]:
            if e.get("sha256"):
                require_source(e["sha256"],e["source"])
        for e in json.loads((national/"alternate-cessation-review.json").read_bytes())["records"]:
            require_source(e["sha256"],e["alternate_source"])
        triage=json.loads((national/"court-membership-triage.json").read_bytes())
        if triage!=json.loads(zips["register"].read("court-lead-triage/membership-triage.json")) or triage["source_file_sha256"]!=hashlib.sha256((national/"constitutional-court-effects.json").read_bytes()).hexdigest():
            raise ValueError("Court triage differs from the reviewed decisions or archived receipt")
        print(f"Verified six archives, {len(receipts)} register-evidence hashes, {html_count} international HTML hashes, and {len(checked)} treaty attachment or error receipts.")


if __name__=="__main__":
    main()
