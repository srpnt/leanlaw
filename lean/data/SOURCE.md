# Source record

**Zakon o hrvatskom jeziku** was published in the official section of Narodne novine on 7 February 2024, issue 14/2024, item 252. The publication date identifies this edition. The catalogue covers the text from Article 1 to Article 20. The promulgation decision above the act has its own citation to the Constitution and lies outside that boundary. [Published HTML](https://narodne-novine.nn.hr/clanci/sluzbeni/2024_02_14_252.html) · [ELI for this publication](https://narodne-novine.nn.hr/eli/sluzbeni/2024/14/252)

## How to check the transcription

1. Open the published HTML. Starting at the heading for Article 1, match each *Članak* heading and each parenthesised paragraph number against `pilot.json`. An empty paragraph list means the article has no explicitly numbered paragraphs in this edition. Article 18, for example, contains lettered points. The pilot indexes their containing article.
2. Within each listed source paragraph, locate the exact Croatian fragment in `quote`. The first citation uses its source article as context. The second explicitly names an article and paragraph. The third names an entire article.
3. Check each resulting target in the same edition. Further citations, lettered points, lists, changes from later publications and applicability on a particular date remain outside this sample. The three selected citations await legal review.

Run `python tools/audit_source.py --fetch` from the project directory to compare the inventory and the three fragments with the published HTML. To use a saved copy, replace `--fetch` with its file path. Add `--candidates` to print the source locations where a simple pattern found a numbered article or paragraph citation. A location can contain multiple references. A reviewer determines each intended target.

## Obtaining more publications

Narodne novine provides issue sitemaps and an API for act metadata. An ELI identifies the publication and the HTML carries the wording needed to catalogue provisions and references. When automating requests, observe the publisher’s maximum of three queries per second. [Data access](https://narodne-novine.nn.hr/data_access.aspx) · [NN API](https://narodne-novine.nn.hr/nn_api.aspx)
