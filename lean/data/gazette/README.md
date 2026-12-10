# Narodne novine publication inventory

This inventory records eight original acts and fourteen amending acts retrieved on 10 December 2026. Each of the 22 records describes one publication. The 812 article headings and 1,832 explicitly numbered paragraphs cover the selected publications as issued. Publication dates identify the editions. Establishing applicable wording on a particular date requires a review of the base act and subsequent changes. [Machine-readable inventory](inventory.json) · [NN data access](https://narodne-novine.nn.hr/data_access_hr.aspx)

## Issue coverage

The official section of NN 36/2024, published on 25 March 2024, lists 20 documents (items 564–583). Sixteen carry the document type *zakon* (items 564–579). All sixteen are indexed here, with 521 article headings and 976 explicitly numbered paragraphs. The other four entries comprise a strategy, two government regulations and a court decision. The six records from other issues were selected individually. [Official issue index](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36) · [Issue audit counts](issues.json)

| Publication | Published | Articles | Numbered paragraphs indexed |
|---|---|---:|---:|
| [Zakon o knjižnicama i knjižničnoj djelatnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2019/17/356) | 2019-02-20 | 55 | 143 |
| [Zakon o izmjenama Zakona o knjižnicama i knjižničnoj djelatnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2019/98/1945) | 2019-10-16 | 3 | Article headings only |
| [Zakon o zaštiti prijavitelja nepravilnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2022/46/572) | 2022-04-15 | 45 | 111 |
| [Zakon o izmjenama Zakona o knjižnicama i knjižničnoj djelatnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2022/114/1721) | 2022-10-03 | 3 | Article headings only |
| [Zakon o kibernetičkoj sigurnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2024/14/254) | 2024-02-07 | 116 | 288 |
| [Zakon o upravnim sporovima](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/564) | 2024-03-25 | 172 | 558 |
| [Zakon o dostavi sudskih pismena](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/565) | 2024-03-25 | 22 | 47 |
| [Zakon o načinu izvršenja presuda Europskog suda za ljudska prava u skupini predmeta Statileo protiv Hrvatske (broj zahtjeva: 12027/10 i dr.) i Odluke Ustavnog suda Republike Hrvatske broj: U-I-3242/2018 i dr.](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/566) | 2024-03-25 | 62 | 271 |
| [Zakon o lobiranju](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/567) | 2024-03-25 | 30 | 100 |
| [Zakon o izmjenama i dopunama Zakona o sudovima](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/568) | 2024-03-25 | 30 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o kaznenom postupku](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/569) | 2024-03-25 | 30 | Article headings only |
| [Zakon o izmjenama i dopunama Kaznenog zakona](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/570) | 2024-03-25 | 35 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o zaštiti od nasilja u obitelji](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/571) | 2024-03-25 | 10 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o sprječavanju sukoba interesa](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/572) | 2024-03-25 | 11 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o arhivskom gradivu i arhivima](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/573) | 2024-03-25 | 14 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o muzejima](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/574) | 2024-03-25 | 11 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o knjižnicama i knjižničnoj djelatnosti](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/575) | 2024-03-25 | 13 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o šumama](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/576) | 2024-03-25 | 42 | Article headings only |
| [Zakon o izmjenama i dopuni Zakona o financiranju vodnoga gospodarstva](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/577) | 2024-03-25 | 8 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o carinskoj službi](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/578) | 2024-03-25 | 17 | Article headings only |
| [Zakon o izmjenama i dopunama Zakona o zdravstvenoj zaštiti](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/579) | 2024-03-25 | 14 | Article headings only |
| [Zakon o upravljanju i održavanju zgrada](https://narodne-novine.nn.hr/eli/sluzbeni/2024/152/2502) | 2024-12-24 | 69 | 314 |

Narodne novine identifies the 2019 library act as the object of the `amends` relation for each of the three amendments. The importer keeps their own article headings. Paragraph numbering inside quoted replacement text belongs to the law being amended. The `paragraph_scope` field identifies which publications support paragraph lookup. The inventory excludes annexes, lettered and numbered points, and the promulgation decision above each statute.

## Reproduce the inventory

From the project directory, choose a local directory for the HTML cache. An empty directory gives a fresh download. Existing pages are reused.

```sh
python tools/import_gazette.py --cache-dir PATH_TO_CACHE --fetch --check
```

The importer fetches missing law pages and the issue index sequentially, with a pause of at least one second between requests. It compares all issue entries tagged as *zakon* with the imported publication identifiers and checks the total item count against the recorded issue boundary. Omit `--fetch` to repeat the check offline. To index a further edition with the same layout, add the official HTML filename stem, publication kind and independently checked final article number to [sources.json](sources.json), then run the import with `--fetch` and omit `--check`. The current parser supports the continuous numeric article sequences and signature layout used by these publications.

The importer checks the official ELI and document type, reads the Croatian title and publication date from ELI metadata, and checks the order of article and paragraph numbers. The snapshot records the SHA-256 hash of the downloaded HTML and a second hash of the whitespace-normalized HTML paragraph text from Article 1 through the last article, before the signature. `--check` reports a change to the full HTML bytes and fails if the second hash, metadata or inventory differs. The article inventories from this batch also matched a separate extraction using the publisher's article-heading and body paragraph styles.
