# Croatia on 10 December 2026

The [dated status index](status-at-cutoff.tsv) groups the sources by what their evidence establishes. The [publication census](publication-census.tsv) presents the same entries alphabetically. Both include statutes, treaty statutes, amending and repealing instruments, historical editions, official consolidations and linked documents. The record key is usually a publication URL. Historical protected-area entries have bibliographic keys so that two acts supported by the same later source remain distinct. Several entries can belong to one statute.

The [legal review questions](questions-for-review.tsv) give statute titles, provision numbers and source links for outstanding questions that can change the cutoff assessment. N-Lex describes the predecessor collection as covering legislation in force in 2007 when digitisation began. Its historical coverage and the conflicting entries below limit any claim of an exhaustive in-force register. [Government catalogue](https://sredisnjikatalogrh.gov.hr/sredisnji-katalog/pravni-propisi?collection=true) · [N-Lex description](https://n-lex.europa.eu/n-lex/info/info-hr/index?lang=hr)

## Find the applicable law

1. Look up the statute in the [ordinary-series cutoff ledger](cutoff-ledger.tsv). Its 944 rows cover the 935 records in the government’s active legislative-act search, two additional future statutes in the final issue, and seven 1991 adoption instruments found in a separate review. The [machine-readable ledger](cutoff-ledger.jsonl.gz) includes the source notes, locators, dates and competing catalogue findings.
2. Read the original and the changes identified for its record ID. The [change links](version-links.jsonl.gz) preserve the government’s relationship labels. Each individually retrieved [linked record](version-records.jsonl.gz) carries its own status evidence. Some change documents apply to several statutes. Some amending acts have their own transitional provisions. The corpus preserves them as separate publications.
3. For a law that ratifies a treaty, consult the [domestic statute findings](../ratifications/cutoff-status.json). The treaty and the parliamentary act have distinct records and may have different dates and statuses. The international-series findings give the source for each.
4. For a provision-level conclusion, check the exact amending instructions, commencement provisions, applicable transitional clauses and any Constitutional Court decisions. The article index describes the original publication. The sources and findings in this project do not form a consolidated text of every statute on the cutoff date.

## What was counted

| Source | Coverage through the cutoff |
| --- | --- |
| Official part of Narodne novine | 37 annual exports for 1990–2026. They contain 98,419 rows across document types, including 4,627 labelled *zakon*. The last ordinary issue available on the cutoff was NN 142/2026, dated 9 December. [Annual evidence](../annual/sources.json) |
| Government catalogue, PPRH | All 2,013 top-level records in its legislative-act category. The active facet contained 935. A separate pass over all 13,855 records in the active facet across all types found no further statute-form titles under the documented title rule. Nested statutes have separate IDs, some absent from either root search. [Register documentation](../register/README.md) |
| Original source files | All 935 candidates have a validated source. The separate original-source ZIP contains 937 source files, including supplementary representations. The 38 predecessor originals include publications of the former Yugoslav gazettes. [Manifest](../statutes/manifest.json) · [OCR with page references](../predecessor-ocr/README.md) |
| Ordinary-series text archive | The [source manifest](ordinary-source-manifest.jsonl.gz) locates every one of the 4,894 selected ordinary-series publications across the original, amendment and supplementary ZIPs. [Short-body checks and alternate formats](alternate-texts.json) |
| Other gazette headings | 259 statute-form or promulgation headings under other document types. One July 1990 constitutional implementation act has immediate institutional effects and an adjustment deadline. Its residual formal status remains open. [Other headings](other-gazette-headings.jsonl.gz) · [1990 constitutional implementation act](https://narodne-novine.nn.hr/eli/sluzbeni/1990/31/611) |
| International series | All 35 years published in the online series, 1992–2026. The 3,620 publication rows cover the same 409 issues as the publisher's sitemap. [Sources and selection](../ratifications/README.md) |

Of the 1,078 top-level legislative records outside the active search, all carry an explicit inactive label. For 754, the individual record also has an unqualified cessation date on or before the cutoff. The other 324 include 300 with no structured cessation note and 24 with a qualified or nonstandard date field. The [individual evidence](inactive-evidence.jsonl.gz) retains the catalogue wording. Separate [residual-provision findings](historical-residual-review.json) cover the ten records with express exceptions in this group and the earlier Family Act, for which two later amendments changed the exception deadline. For example, Article 34 of the 1994 Croatian Railways Act preserved Articles 28 and 29 of its predecessor. [Croatian Railways Act](https://narodne-novine.nn.hr/eli/sluzbeni/1994/53/952)

## Checks that changed the working register

- The 59 entries with dated cessation information or a qualified cessation note received individual checks against the published clauses. These established 34 whole-act repeals, 24 partial cessations and one ending of a specific power to prescribe a pay supplement. The evidence records the provision, date and source hash, including protection for contracts or pending proceedings. [Primary-source findings](primary-status-followup.json)

- The new hospitality act took effect on 1 January 2027, after the cutoff, with a later start for some provisions. The older hospitality statute was still relevant on 10 December. [Article 92](https://narodne-novine.nn.hr/eli/sluzbeni/2026/142/1782)
- The 2013 Credit Institutions Act ceased in March 2026. The 2001 public-service pay law and the 2009 public-service salary base law both ceased on 1 March 2024. The government's active search still returned all three. [Credit Institutions Act, Articles 389–390](https://narodne-novine.nn.hr/eli/sluzbeni/2026/22/254) · [Public-service pay, Article 53](https://narodne-novine.nn.hr/eli/sluzbeni/2023/155/2359)
- The no-deal Brexit act made its commencement conditional on the UK leaving without a withdrawal agreement. The agreement took effect on withdrawal. [Croatian act, Article 4](https://narodne-novine.nn.hr/eli/sluzbeni/2019/70/1445) · [Council Decision 2020/266](https://eur-lex.europa.eu/eli/dec/2020/266/oj)
- The 1991 act adopting the federal Civil Procedure Act has its own active record under the incorporated statute. It is absent from the top-level active search. Eight publications initially resembling missing base acts proved to be official consolidations. [Adoption act](https://narodne-novine.nn.hr/eli/sluzbeni/1991/53/1297) · [28 reviewed publications](unmatched-review.json) · [Parliament's drafting rules, Articles 63–64](https://narodne-novine.nn.hr/eli/sluzbeni/2015/74/1410)

Additional reviews record the effective date, affected provision and scope of legislative and judicial changes. The Constitutional Court annulled the entire 2017 broadcasting amendment. The underlying broadcasting statute has a separate entry. [Additional cessation findings](expanded-cessation-review.json) · [Court decisions and operative points](constitutional-court-effects.json) · [Broadcasting decision, point I](https://narodne-novine.nn.hr/eli/sluzbeni/2018/94/1838)

## Reading status fields

`catalogue_indicates_active` means the official detail has an active status and an unqualified past commencement date. The working ledger applies separately documented corrections where available. `commencement_confirmed` and `commencement_only` record a start date. Continuing force requires checking later events. A partial-cessation finding records a change to specified provisions. A residual-provision finding identifies a saving clause, condition or scope question. A repeal may preserve the old rules for pending proceedings.

The [2026 audit](../cutoff-audit/README.md) reads the commencement clauses for all 29 base statutes in that year’s ordinary *zakon* rows. Other findings come from individual government records, primary-source repeal clauses, amendments and the crosswalk to earlier editions. [Primary review](../register/primary-review.json) · [Reviewed cessation provisions](reviewed-clause-effects.json) · [Supersession and temporary measures](reviewed-events.json)

## What the public cross-checks added

- The eight historical protected-area statutes missing from the main register have original printed pages from the Ministry’s protected-area register. The working file gives the original commencement clause and later instruments for each area. Article 234 of the 2013 Nature Protection Act continues existing designations. Whether every provision of a particular original remains operative is a separate question. [Source receipts](park-source-receipts.json) · [Historical designations](omitted-predecessors.json) · [Article 234](https://narodne-novine.nn.hr/eli/sluzbeni/2013/80/1658)
- The government’s 1,882 links from the main cohort point to 1,827 distinct records. A further 1,542 statute-form links from historical parents point to 1,499 additional records. Of these, 132 have an active flag of their own. Each has an individual provision review. They include 22 repeal-only publications, 11 consolidated editions, and provisions about pending cases or independent duties. [Main-cohort records](version-records.jsonl.gz) · [Historical linked records](historical-child-status.jsonl.gz) · [Provision reviews](historical-child-effects.json)
- The 17 earlier annual budget-execution laws have date-specific findings. Six have identifiable loan or guarantee effects addressed in 2026. A seventh has a conditionally preserved implementing rule. The other ten have documented effects depending on earlier transactions. [Individual budget findings](budget-effects.json)
- The public Novi informator index supplied 865 titles. Of these, 786 had an exact title match in the active government search. Other reasons for a difference include spelling, a different edition, historical legal rules, and enacted repeals. Article 45 of NN 41/1990 expressly repealed the NN 54/1980 informatics institute law, which still appears in the publisher’s current list. [Review of all 79 differences](independent-title-review.json) · [1990 repeal](https://narodne-novine.nn.hr/eli/sluzbeni/1990/41/789)
- All 38 Croatian publications headed as 1991 adoption instruments were checked. Their text contains 142 named predecessor citation leads, including repetitions and references to other laws. The article-by-article review identifies 128 specifically adopted instruments. The financial adoption statute also contains collective clauses for loans and guarantees. [Individual adoption and later-effect findings](adopted-predecessor-status.json) [Article text and locators](1991-adoptions.jsonl.gz) · [NN 53/1991, item 1288](https://narodne-novine.nn.hr/eli/sluzbeni/1991/53/1288)
- The additional constitutional and parliamentary publication review covers 62 editions, including the founding decisions, the constitutional amendment chronology, the eight rows classified as *ustav*, and 16 authentic parliamentary interpretations. It identifies the source record for the parent law when available. [Constitutional publication findings](constitutional-publications.json)
- The abstract constitutional review search retrieved 760 publications. These comprised 665 docket titles in the modern spelling, 94 in the historical spelling, and one corrected by reference from a later decision. All six 2026 dispositions were read. The [court findings](constitutional-court-effects.json) distinguish whole-statute annulments, partial annulments, a finding about a historical period, and two different sequences involving a bar on commencement or an interim suspension.

## Reproduce the joins

The [historical court follow-up](court-membership-triage.json) classifies all 157 additional passages flagged for possible cessation. Of these, 104 affected statutory provisions. Three concerned parliamentary standing orders, three affected court orders alone, and 47 concerned other instruments or local elections. The follow-up found no further whole-statute change. The general 1998 pension statute provides a separate example of a legislative repeal after a court had annulled most of the earlier statute. [Pension Insurance Act, Articles 194–195](https://narodne-novine.nn.hr/eli/sluzbeni/1998/102/1409)

After extracting the separate register-evidence ZIP into a directory named `evidence`, run these commands from the project root.

```sh
python tools/import_annual.py --cache-dir evidence/annual --check
python tools/import_register.py --cache-dir evidence/register --snapshot-date 2026-12-10 --details --cross-check --check
python tools/check_historical_catalogue.py --cache-dir evidence/register-history --check
python tools/check_inactive_history.py --cache evidence/register-history/details --check
python tools/check_other_headings.py --check
python tools/link_versions.py --check
python tools/link_historical_changes.py --cache evidence/register-history/details --check
python tools/check_historical_change_ids.py --cache-dir evidence/historical-changes --annual-dir evidence/annual --check
python tools/verify_version_records.py --cache-dir evidence/version-register --annual-dir evidence/annual --snapshot-date 2026-12-10 --check
python tools/check_historical_children.py --cache-dir evidence/historical-children --check
python tools/check_adoptions.py --cache evidence/adoptions --check
python tools/verify_adopted_predecessors.py
python tools/build_national_ledger.py --check
python tools/build_publication_census.py --check
python tools/build_status_index.py --check
python tools/build_review_queue.py --check
python tools/verify_source_packages.py --archives PATH_TO_SOURCE_ZIPS
```

The full-text screens produce candidate clauses. Each legal conclusion in the ledger has separate evidence. Use the source ZIP paths in place of the variables below.

The archive audit checked 5,157 distinct ordinary-series pages across the three collections, including related documents beyond the 4,894 selected publications. Eight short landing pages had a separate verified source for the substantive text. Their [provision-by-provision follow-up](alternate-cessation-review.json) found changes to specific 1991 adoption items and a staged repeal of the 1995 Water Act. The whole-edition screen found 288 candidate clauses across the archives. The separate post-1990 predecessor search found 162 candidate links for 60 titles. It confirmed the repeal of the adopted Administrative Disputes Act from 1 January 2012, with a saving clause for pending cases. [Ordinary-series clauses](ordinary-cessation-clauses.jsonl.gz) · [Predecessor matches](predecessor-cessation-leads.jsonl.gz) · [Administrative Disputes Act, Articles 90–92](https://narodne-novine.nn.hr/eli/sluzbeni/2010/20/483)

```sh
python tools/check_ordinary_texts.py --original "$ORIGINAL" --amendment "$AMENDMENT" --ordinary-supplement "$SUPPLEMENT" --cache evidence/ordinary-alternates --check
python tools/check_predecessor_effects.py --original "$ORIGINAL" --amendment "$AMENDMENT" --ordinary-supplement "$SUPPLEMENT" --check
python tools/find_cessation_clauses.py --archive "$ORIGINAL" --changes "$AMENDMENT" --ordinary-supplement "$SUPPLEMENT" --check
```
