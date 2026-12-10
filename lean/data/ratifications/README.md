# Parliamentary statutes in the international gazette series

The Croatian Parliament also publishes laws in *Narodne novine – Međunarodni ugovori* (NN-MU). Parliament’s law ratifying a treaty and the treaty itself can take effect on different dates. This collection records evidence about the domestic statute separately. [Narodne novine data access](https://narodne-novine.nn.hr/data_access_hr.aspx)

The inventory identifies **1,054 distinct statutes**. Of these, 1,051 have a located gazette item and three have an independently corroborated issue reference only. The domestic catalogue marked 1,016 *Važeći*. A later gazette provision expressly repeals one of those records, leaving **1,015 catalogue-supported current statutes**, **one express repeal** and **38 with commencement established and status at the cutoff unresolved**. Three of the 1,015 lack a verified exact commencement day. The catalogue snapshot and subsequent legal findings can be joined using the target ELI. [Catalogue snapshot](cutoff-status.json) · [Express statutory repeals](domestic-repeals.json)

## Finding publications

Article 141 of the Constitution in the NN 85/2010 consolidation concerns the place of treaties in domestic law. Articles 40–41 of the Treaties Act govern cessation and denunciation of a treaty. The Constitutional Court distinguishes the ratification statute from the treaty in paragraph 6 of its 7 July 2010 order. A later notice about the treaty therefore leaves a separate question about repeal of the domestic statute. In the Egypt case, the Croatian legislature expressly answered that question in Article 5 of the new statute. [Constitution](https://narodne-novine.nn.hr/eli/sluzbeni/2010/85/2422) · [Treaties Act](https://narodne-novine.nn.hr/eli/sluzbeni/1996/28/542) · [Court order](https://narodne-novine.nn.hr/eli/sluzbeni/2010/91/2586) · [Egypt ratification statute](https://narodne-novine.nn.hr/eli/medunarodni/2023/12/56/pdf)

The 35 annual NN results for 1992–2026 returned 3,620 documents through the 10 December 2026 cutoff. Each year’s parsed row count equals its announced total. Each fit on one 200-result page. The 409 distinct year-and-issue pairs exactly match the international issues in the publisher’s sitemap index. These checks cover what NN exposed online. In some early volumes document numbers skip values; the published rows establish which documents are present. [Discovery records, annual search URLs and counts](catalogue.json) · [NN sitemap](https://narodne-novine.nn.hr/sitemap.xml)

The discovery list includes 1,182 candidates. It combines titles identifying an act or its promulgation (1,048), the NN document-type label *zakon* (645, overlapping) and two ambiguous titles. Title matching includes cases with historical capitalization, genitive *Zakona* and observed OCR errors. Document-type metadata alone would omit many statutes and include regulations, corrections and treaty notices. The catalogue also keeps otherwise excluded titles referring to statutes for review.

The catalogue identifies 80 published notices with titles announcing termination, cancellation or expiry of a treaty. Sixteen have the same normalized treaty title as one or more ratification candidates. Such a match identifies two publications to read together. A termination notice is evidence about the treaty; a change to the domestic act requires evidence concerning that act.

The supplemental source review covers all 32 publications with a missing title, 112 publications indexed under the treaty name or a truncated heading, and 31 other title references to statutes. The 175 entries have separate source records. Five statutes with their own amending provisions carry the role `amending_statute`. Where article 1 names the amended gazette edition, the importer records the edition reference and its normalized text offset.

All 32 untitled items are Ministry of Foreign Affairs treaty notices. The supplemental review recovered a parliamentary implementing statute whose search title begins with the fragment *uma*. Item 138 identifies the act through its presidential promulgation and parliamentary signature. Its closing provision gives 5 January 2002 as the domestic commencement date when read with the issue publication date. [NN-MU 15/2001, item 138](https://narodne-novine.nn.hr/clanci/medunarodni/2001_12_15_138.html)

Two untitled notices establish that Croatia’s denunciation of the oil-pollution compensation fund and civil-liability conventions took effect on 30 July 1999. Both notices cite NN-MU 6/1998. They are additional to the 80 treaty-termination titles and carry separate evidence about the treaty event. [NN-MU 14/1999, item 224](https://narodne-novine.nn.hr/clanci/medunarodni/1999_12_14_224.html) · [NN-MU 14/1999, item 225](https://narodne-novine.nn.hr/clanci/medunarodni/1999_12_14_225.html)

## Reading the evidence

Each retrieved publication is identified by its official URL, ELI, issue, item, date and SHA-256 hash. The extractor looks for an explicit clause whose subject is the statute itself. For supported clauses, it records the number of days from gazette publication to domestic commencement. Source records that contain multiple enactments, unclear wording or an unrecognised clause need review. The normalized passage offset is an aid to locating evidence within the cached source. A later repeal, amendment, transitional rule or independent treaty event requires a separate determination.

The government’s *Međunarodni ugovori* collection returned 2,891 top-level records on the cutoff date. The validity filter partitioned these into 2,538 current and 353 noncurrent records. Many top-level titles identify treaties and give the domestic statute in parentheses. The importer follows the catalogue’s explicit *Vidi* link to the domestic record. It records that record’s own title, issue, year, document type, *Status propisa*, commencement notes and source file. Each link has the source record ID and hash. One example is the Croatia–Slovenia readmission agreement. The government records the treaty as *Nevažeći* and the statute ratifying it as *Važeći*, with domestic commencement on 6 June 1994. [Treaty record](https://sredisnjikatalogrh.gov.hr/api/search/2584387?catalog=1) · [Domestic statute record](https://sredisnjikatalogrh.gov.hr/api/search/2584386?catalog=1)

The joined inventory retains independent gazette and catalogue commencement dates, including disagreements. A listed-current finding is evidence from the domestic catalogue record as observed on 10 December 2026. A commencement-only finding records evidence that the act took effect, with its subsequent status open. The register identity queue preserves ambiguous titles, unexpected government file links and catalogue records absent from the source cohort. Source files whose primary gazette HTML could not be retrieved carry a distinct ELI identity field when the ELI was constructed from the official year, issue and item.

One statutory date depended on a later EU decision. Article 7 of NN-MU 1/2020, item 1 ties domestic commencement to the entry into force of the ECB decision establishing close cooperation with the Croatian National Bank. Article 6 of Decision (EU) 2020/1016 sets a fourteen-day interval after its publication on 13 July 2020, giving a domestic commencement date of 27 July 2020. [Domestic enactment](https://narodne-novine.nn.hr/clanci/medunarodni/2020_03_1_1.html) · [ECB decision in the Official Journal](https://eur-lex.europa.eu/eli/dec/2020/1016/oj)

## Later domestic evidence

Article 5 of the 2023 Egypt tax convention ratification act expressly repealed the earlier domestic ratifying statute from NN-MU 3/2006. Article 6 of the new act brought it into force on 28 December 2023. The 2006 act's government record still displayed *Važeći* on the cutoff date. [2023 Act, articles 5 and 6](https://narodne-novine.nn.hr/clanci/medunarodni/2023_12_12_56.html) · [2006 Act](https://narodne-novine.nn.hr/clanci/medunarodni/2006_03_3_32.html) · [Domestic catalogue record](https://sredisnjikatalogrh.gov.hr/api/search/2587388?catalog=1)

The follow-up on the 38 commencement-only statutes searched 98,419 ordinary gazette titles, 3,620 international gazette titles, 1,348 international HTML bodies and 2,242 later ordinary HTML bodies. Seventeen later notices match the full treaty title. The 2024 amendment in NN-MU 6/2024, item 38 changes article 4 of the original 1997 human-rights convention ratification act. The 38 rows retain individual matches and the sources behind each additional finding. [Later domestic evidence](later-domestic-evidence.json) · [2024 amending statute](https://narodne-novine.nn.hr/eli/medunarodni/2024/6/38)

The express-repeal screen covered 1,349 primary international HTML files, nine mirrors, 14 continuations, a print response, 16,756 PDF resource pages and 2,654 ordinary HTML editions. Five candidate passages received an individual disposition. One repeals a domestic ratification law. The others refer to an earlier convention, an ordinary domestic law, an EU directive or Spanish patent legislation. The lexical search and source limits remain relevant for any negative finding. [Screen coverage and reviewed candidates](domestic-repeal-screen.json)

- The Croatian government invoked article 5 of the 2001 Stabilisation and Association implementation act when publishing decisions in 2003 and 2005. [2003 decision](https://narodne-novine.nn.hr/clanci/medunarodni/2003_04_8_47.html) · [2005 decision](https://narodne-novine.nn.hr/clanci/medunarodni/2005_12_12_131.html)
- The 2023 Swiss Framework Agreement correction changed the parliamentary adoption date in the promulgation decision to 5 May 2023. The 2025 budget execution report documents subsequent use of the programme. Its explanatory text gives 17 May 2023 as commencement. That was the gazette publication date. Article 6 sets an eight-day interval, giving 25 May 2023. [Correction, printed p. 20](https://narodne-novine.nn.hr/eli/medunarodni/2023/7/35/pdf) · [Statute](https://narodne-novine.nn.hr/eli/medunarodni/2023/6/23) · [Budget explanation, PDF p. 65](https://sabor.hr/sites/default/files/uploads/sabor/2026-05-22/084818/4_OBRAZLOZENJE_POSEBNOG_DIJELA_DPRH_2025.pdf#page=65)
- The Finance Ministry names the 2023 European Stability Mechanism ratification act as an authority for its competence. A project implementation unit invoked the 2024 land administration loan ratification statute when announcing a contract award in November 2026. Each is evidence of administrative use. [Finance Ministry](https://mfin.gov.hr/istaknute-teme/medjunarodne-financijske-institucije/110?big=0) · [NN advertising issue 134/2026, printed p. 2](https://narodne-novine.nn.hr/eli/oglasni/2026/134/pdf#page=2)

## Reproduce

The importer reads the annual NN search pages and the sitemap index, then retrieves candidate source pages sequentially. The separate `croatian-ratification-sources.zip` contains the official annual lists, gazette HTML, government catalogue captures and independent evidence. The `croatian-ratification-attachments.zip` contains PDF attachments, print variants and failed responses. Extract both archives to the same cache directory for offline checks. The repeal screen uses `pypdfium2`. The two later-evidence checks take the ordinary gazette source ZIPs and the annual CSV cache as indicated.

```sh
python tools/import_ratifications.py --cache PATH_TO_CACHE --fetch --catalog-only
python tools/import_ratifications.py --cache PATH_TO_CACHE --fetch
python tools/import_ratifications.py --cache PATH_TO_CACHE --fetch --additional
python tools/reconcile_ratifications.py --cache PATH_TO_CACHE --fetch
python tools/ratification_parents.py --cache PATH_TO_CACHE --fetch
python tools/ratification_media.py --cache PATH_TO_CACHE --fetch
python tools/report_ratification_status.py
python tools/import_ratifications.py --cache PATH_TO_CACHE --catalog-only --check
python tools/import_ratifications.py --cache PATH_TO_CACHE --check
python tools/import_ratifications.py --cache PATH_TO_CACHE --additional --check
python tools/reconcile_ratifications.py --cache PATH_TO_CACHE --check
python tools/ratification_parents.py --cache PATH_TO_CACHE --check
python tools/ratification_media.py --cache PATH_TO_CACHE --check
python tools/report_ratification_status.py --check
python tools/ratification_followup.py --cache PATH_TO_CACHE --annual PATH_TO_ANNUAL_CSV --ordinary-archives croatian-statute-sources.zip croatian-amendment-sources.zip --check
python tools/ratification_repeals.py --cache PATH_TO_CACHE --ordinary-archives croatian-statute-sources.zip croatian-amendment-sources.zip --check
```

The historical register acquisitions require responses dated 10 December 2026. To reproduce them on a later date, unpack the source archive and run the offline checks. The PDF attachment pass uses Python with `pypdf`. Supplying `--reparse-pdf` requests a fresh extraction of every PDF page.
