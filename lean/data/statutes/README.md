# Source publications for the national catalogue

The register ID connects each row of the [source manifest](manifest.json) to a [government catalogue record](../register/statutes.json). The catalogue's status filter selects the candidates. Each source file represents the edition identified in that record. Checking what applied on a particular date also requires amendments, corrections, commencement dates, repeal and transitional provisions.

The [review worksheet](pregled-teksta.tsv) lists texts with missing or uncertain structural addresses. Reviewers can annotate a copy with the actual article/paragraph label and its printed page, or record that the publication has a different structure.

## Find a document

1. Find the title or register ID in `manifest.json`. Follow `eli` to Narodne novine or `catalogue_source` to the state archive. The publication date identifies the gazette edition when that date is available in NN HTML.
2. To work offline, open the matching entry in the source ZIP's `manifest.json`. Its `files` object gives paths to the downloaded documents. Filenames are SHA-256 digests of the original bytes. Some recent pages offer an official PDF as well as HTML. Historic PDFs can contain scans of printed pages.
3. Read [articles.jsonl.gz](articles.jsonl.gz) as gzipped UTF-8 JSON Lines. Each row has a register `id` and an `articles` array with article labels and explicitly numbered paragraphs in source order. The manifest gives the extraction status for every candidate, including candidates for which the parser emitted no addresses.

An article index covers the part of the publication from the first detected article heading to the signature. Gazette annexes, unnumbered paragraphs, points, and footnotes need separate handling. A hash identifies the exact retrieved bytes. It does not certify the accuracy of the gazette's HTML transcription or of OCR in an archive PDF.

## How to read the statuses

| Status | Meaning |
|---|---|
| `indexed_article_sequence` | Article labels pass ordering and continuity checks in the extracted text. Every retained list of explicit paragraph numbers starts at 1 and advances consecutively. |
| `indexed_some_paragraphs_omitted` | The article sequence passes. The listed articles contain a paragraph numbering anomaly, so the parser omitted their paragraph lists. |
| `partial_article_sequence` | The parser found a gap or adjacent duplicates. It retains only unambiguous observed headings in order. The labels in `numbering_review` identify where those anomalies occurred. |
| `article_sequence_needs_review` | Repeated or out-of-order labels prevent reliable indexing. The text is available for inspection. |
| `pdf_requires_ocr` / `pdf_text_needs_review` / `pdf_extraction_needs_review` | The archived PDF has no text layer, its text yielded no recognized article headings, or its legal text could not be isolated reliably. |
| `no_article_headings` / `html_body_unavailable` | The retrieved HTML lacks recognized headings or an extractable legal body. |
| `decision_with_numbered_points` | The publication is a decision arranged in Roman-numbered points. Its observed point labels are recorded in the manifest. |
| `source_not_cached` / `source_identity_mismatch` | Source bytes were unavailable or could not be tied to the expected edition. |

An empty paragraph list can mean an article uses unnumbered prose. If the publication's `paragraph_scope` restricts indexing, or if the article has `paragraphs_omitted: true`, consult the source. When an article has several numbered points in continuous prose, those point labels are outside the paragraph inventory.

## Reproduce the snapshot

The national text importer was run on Python 3.12 with the [listed PDF extraction versions](requirements.txt). Install them with `python -m pip install -r data/statutes/requirements.txt` if needed. Run the following from the proof project directory to check the SHA-256 digest of each supplied source and reproduce the manifest and article inventory offline. For NN PDFs sharing printed pages with adjacent acts, the importer reads each column in page order, locates the printed item number and isolates its articles up to the signature.

```sh
python tools/import_statute_texts.py --verify-archive ../croatian-statute-sources.zip
```

For fresh retrieval of the same editions, the following commands use the source mappings in the project's manifest. Set `CACHE` to a directory for the original public source files. The NN client spaces requests, including redirects, and reuses the cache.

```sh
python tools/import_statute_texts.py --cache-dir CACHE --fetch-archives-only
python tools/import_statute_texts.py --cache-dir CACHE --fetch --fetch-pdfs --source-archive ../croatian-statute-sources.zip
```

For a new catalogue snapshot, pass `--annual-dir ANNUAL --details-dir DETAILS` to rematch editions from the annual official-section CSV files and individual government detail records. The importer matches titles within an issue after normalizing case, whitespace and punctuation. It also recognizes the original NN item filename recorded by the government archive. The [mapping review](mapping-review.json) documents the conflict for the nature restoration statute. NN published it as item 828 in issue 69/2026. The catalogue's link names item 838, which is an excise regulation. [Nature restoration statute](https://narodne-novine.nn.hr/eli/sluzbeni/2026/69/828) · [Excise regulation](https://narodne-novine.nn.hr/eli/sluzbeni/2026/69/838)

The source catalogue, Gazette publication and later amendments are independent layers. Where a register note or title marks a repeal, consult the status analysis before using the publication to answer a current-law question. [Narodne novine data access](https://narodne-novine.nn.hr/data_access_hr.aspx) · [Government catalogue](https://sredisnjikatalogrh.gov.hr/)
