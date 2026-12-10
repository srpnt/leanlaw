# Croatian law in Lean 4

This project indexes Croatian national legislation as of **10 December 2026** and checks article and paragraph references against identified editions. Look up a statute in the dated index to find its original publication, status evidence and later changes. Its 7,112 records include statutes, amendments, court decisions and historical editions. Several records can concern one law. The review queue contains 86 questions about continuing force or the scope of particular provisions. [Dated status index](data/national/status-at-cutoff.tsv) · [Coverage](data/national/README.md) · [Alphabetical census](data/national/publication-census.tsv)

**Za pravnike.** Pronađite zakon u [kazalu za 10. prosinca 2026.](data/national/status-at-cutoff.tsv) ili otvorite [pitanja za pravni pregled](data/national/questions-for-review.tsv). Uz svako pitanje navedeni su izvor, utvrđena činjenica i ono što još treba provjeriti. [Primjeri provjere uputa](docs/PREGLED-UPUCIVANJA.md)

## What the repository contains

| Collection | Coverage | What it establishes |
| --- | --- | --- |
| Official-part annual indexes | 37 years from 1990 through the cutoff, including 4,627 rows classified as *zakon* | Publication identity and gazette classification. Includes amendments, corrections and historical acts. |
| Central Catalogue | All 935 records returned by its active legislative-act filter on the capture day | Government status evidence for the original instrument, checked against the individual records and identified commencement and repeal clauses. |
| Source publications | All 935 catalogue candidates, including 38 historical originals in government archives | Source identity, hashes, 54,133 article addresses and 143,237 explicitly numbered paragraph addresses. |
| International series | 1,054 domestic statutes, including three traced through the register and independent official sources | 1,016 have current domestic register records. The 2006 Egypt tax ratification was expressly repealed in 2023 despite its register label. Another 38 have commencement evidence. [Register observations](data/ratifications/cutoff-status.json) · [Domestic repeals](data/ratifications/domestic-repeals.json) |
| Internal citations | 798 distinct original editions across two source layouts | Lean checked 56,840 source/target pairs. It found 55,398 explicit targets and 1,442 absent from the numbered index. |
| Citations between statutes | 815 original editions screened for an explicit article, named law and gazette issue in the same passage | Lean checked 379 pairs against identified target editions, including older publications outside the main register. It found 351 explicit targets and 28 absent from the original index. |

The first internal scan covered 344 editions and included the six original pilot editions. A second scan covered 454 more. Together the scans deferred 71,695 expressions for reasons including unclear ownership, compound targets and subdivisions beyond the index. Many flagged paragraph references lead into older articles printed as unnumbered prose. The evidence files identify the source wording, target labels and later corrections. [First cohort](results/national-reference-coverage.json) · [Older layouts](results/legacy-reference-coverage.json) · [Cross-statute coverage](results/cross-statute-coverage.json)

## Verify the proof project

With Python 3 and the Lean 4.8.0 toolchain installed, run the same command used by GitHub Actions from the repository root.

```sh
python3 tools/verify.py
```

The verifier uses the checked-in data, checks the generated files, and builds in a temporary directory. It audits the axiom dependencies of each of the 97 named theorems. Two Lean programs then replay 57,219 citation checks and validate the dated census. Each replay tests the indexed address in the selected edition. The dated status of a law is a separate, sourced legal assessment. The recorded build includes SHA-256 hashes of the Lean sources and citation datasets. [Build log](results/lean-build.txt) · [Internal checker](CheckNational.lean) · [Cross-statute checker](CheckCross.lean)

## Reproduce the source checks

The six companion archives preserve the original gazette downloads and government catalogue captures. Their SHA-256 checksums identify the exact bytes used for source auditing. The Git checkout contains the indexed data and source receipts used by the verifier. [Source archive checksums](data/source-archives.sha256) · [Reproduction steps for the national data](data/national/README.md)

For the pilot source audit, use an empty cache to download missing gazette publications or use an existing cache offline. Save the [language-law HTML](https://narodne-novine.nn.hr/clanci/sluzbeni/2024_02_14_252.html) to `pilot.html` before running the final two commands.

```sh
python tools/import_gazette.py --cache-dir gazette-cache --fetch --check
python tools/audit_selected.py --cache-dir gazette-cache
python tools/audit_source.py pilot.html
python tools/scan_references.py --cache-dir gazette-cache --pilot-html pilot.html --check
```

Changing a transcription or citation rule may change the generated outputs. Inspect the source addresses and review the differences before running the generator and rebuilding Lean. [Original pilot data](data/pilot.json) · [Five manually selected citations](data/selected-references.json)

## For the legal review meeting

For statute membership at the cutoff, the [legal review questions](data/national/questions-for-review.tsv) give each source, open issue and exact article where available. To reproduce an individual citation finding or submit a correction with official evidence, follow the [worked example and contribution guide](docs/REVIEWING.md).

The Croatian review guide follows the 30 flags in the first cohort through later gazette publications. The older-layout review identifies four references whose targets exceeded positively numbered paragraph sequences. The worksheets give the surrounding text for each occurrence. [Croatian guide](docs/PREGLED-UPUCIVANJA.md) · [Older-layout findings](results/legacy-reference-notes.md) · [Building-management question](docs/NEJASNO.md)

## From one edition to a corpus

The Canadian, U.S. and Italian projects use different source editions and record different kinds of evidence for a finding. The [comparison of national projects](docs/COMPARISON.md) shows those differences and traces one Croatian citation through two editions.

The Dutch project starts with a dated corpus and cross-references already tagged in official BWB XML. Its generator emits Lean data and exact lists of unresolved targets. Croatia's gazette documents issue indexes and ELI identifiers for finding publications, structured metadata about the acts, and HTML or PDF for the text. Here, selected citation targets are transcribed from the Croatian wording. [Dutch reference implementation](https://github.com/degrootruben/lean-dutch-law/tree/dd815581d799ddf934276f546d05bf74c836448b) · [Narodne novine data access](https://narodne-novine.nn.hr/data_access_hr.aspx)

The national lookup uses the stable government catalogue ID. It returns an original edition with a source URL, an extraction status and the observed article and paragraph labels. It accepts a missing paragraph argument for an article-level query.

```lean
import CroatianLaw

#eval (CroatianLaw.National.lookup "2632755").map
  (fun edition => edition.hasIndexedAddress ⟨"169", some "2"⟩)

#eval (CroatianLaw.Cutoff.lookup "https://narodne-novine.nn.hr/eli/sluzbeni/2013/159/3328").map
  (fun entry => entry.findings)
```

For the 10 December legal question, consult the cutoff ledger and applicable change texts. A later statute can alter the citation itself. For instance, Article 60 of NN 84/2021 corrected the paragraph number in Article 169(2) of the 2017 veterans’ law. [Cutoff ledger](data/national/cutoff-ledger.tsv) · [Amending statute](https://narodne-novine.nn.hr/eli/sluzbeni/2021/84/1556)
