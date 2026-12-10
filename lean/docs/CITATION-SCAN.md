# Citation scan of six original publications

The scanner visited 1,951 body paragraphs and list blocks across 335 articles in six original gazette publications. From 809 expressions and instrument markers it recognized 461 explicitly directed references to articles or paragraphs in the same edition. Every one of those 461 targets occurs in the edition’s inventory. The other 348 candidates have a source location and a reason for review. The 461 include the eight previously selected examples. [Occurrence records](../results/reference-scan.json) · [Review queue](../results/reference-scan-review.tsv)

| Publication | Articles visited | Body blocks | Located targets | Review markers |
|---|---:|---:|---:|---:|
| [Libraries, NN 17/2019](https://narodne-novine.nn.hr/eli/sluzbeni/2019/17/356) | 55 | 258 | 67 | 26 |
| [Whistleblower protection, NN 46/2022](https://narodne-novine.nn.hr/eli/sluzbeni/2022/46/572) | 45 | 256 | 39 | 50 |
| [Croatian language, NN 14/2024](https://narodne-novine.nn.hr/eli/sluzbeni/2024/14/252) | 20 | 90 | 12 | 4 |
| [Cybersecurity, NN 14/2024](https://narodne-novine.nn.hr/eli/sluzbeni/2024/14/254) | 116 | 646 | 206 | 183 |
| [Lobbying, NN 36/2024](https://narodne-novine.nn.hr/eli/sluzbeni/2024/36/567) | 30 | 139 | 29 | 29 |
| [Building management, NN 152/2024](https://narodne-novine.nn.hr/eli/sluzbeni/2024/152/2502) | 69 | 562 | 108 | 56 |

## What the counts measure

The scan starts at the first numbered article, reads the editions’ substantive body paragraphs, and stops at the closing signature. It compares all encountered article and numbered paragraph labels with the saved inventories. Each occurrence records the source article and numbered paragraph, where present. The block number counts substantive HTML paragraphs within the article, starting at one. Start and end are Unicode character offsets in the whitespace-normalized block, starting at zero and excluding the end. The saved HTML hash identifies the exact retrieval.

A target is assigned when a singular numbered expression explicitly names this act or names a paragraph of this article. The lookup checks paragraph numbers within their own article. One coordinated expression can describe several targets and contributes one review marker. A named external instrument can contribute an additional marker next to the provision expression. Review-marker counts therefore measure work items.

| Reason for review | Markers |
|---|---:|
| Subdivision beyond an indexed article or paragraph | 105 |
| Coordinated targets or range | 95 |
| Named instrument or gazette marker | 95 |
| Owner of the provision unspecified | 41 |
| Other instrument named after the locator | 9 |
| Conflicting or unsupported owner | 3 |

The scanner looks for numbered locators and certain named instruments. Descriptive references without these markers, references in annexes, and spelling or layout variants may escape detection. A target’s existence alone cannot establish the intended legal meaning. The dates and targets belong to the original publications. Amendments, repeals and commencement provisions need separate evidence to determine the law on a later date. [Example for legal review](NEJASNO.md)

## Reproduce and inspect

From the project directory, point to the downloaded original HTML files. The gazette cache uses filenames such as `2019-17-356.html`. Provide the language-law pilot HTML separately. Repeating the scan requires Python’s standard library.

```sh
python tools/scan_references.py --cache-dir PATH_TO_CACHE --pilot-html PATH_TO_LANGUAGE_LAW_HTML --check
```

Omit `--check` to regenerate the two reports. To see the highlighted passage behind a review row, replace `--check` with `--show OCCURRENCE_ID` and use the identifier in the last column of the queue.
