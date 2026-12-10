# Reviewing a citation or statute status

For a citation, start with its occurrence ID and the edition in which it was printed. For a statute-status question, start with the row’s title, source and provision. The date for this corpus is **10 December 2026**. [Citation worksheet](../results/provjera-nacionalnih-uputa.tsv) · [Questions for legal review](../data/national/questions-for-review.tsv)

## Worked example — Article 169(2) of the veterans’ law

Occurrence `nn-2017-121-2758-a169-b12-c74` belongs to *Zakon o hrvatskim braniteljima iz Domovinskog rata i članovima njihovih obitelji*, NN 121/2017. Article 169(2) refers to programmes and projects in paragraph 5 of that article. The published article has three numbered paragraphs. Its paragraph 1 describes the programmes and projects. [Original act, Article 169](https://narodne-novine.nn.hr/eli/sluzbeni/2017/121/2758)

The recorded result is `missing_paragraph`. Lean checks that the original index contains Article 169(2) and Article 169, and that paragraph 5 is absent from that article’s index. To replay this single row from the repository root in a POSIX shell, run

```sh
lake build
mkdir -p .lake/review
python3 tools/scan_national_references.py --lean-input .lake/review/national.tsv
grep -F 'nn-2017-121-2758-a169-b12-c74' .lake/review/national.tsv > .lake/review/example.tsv
lake env lean --run CheckNational.lean .lake/review/example.tsv
```

The citation replay should report **0 indexed targets and 1 target absent**. The checker also validates the cutoff census. [Lean checker](../CheckNational.lean)

The legal follow-up comes from a second publication. Article 60 of NN 84/2021 changed the reference in Article 169(2) from paragraph 5 to paragraph 1. It also added a new paragraph 5 on a different subject. A lawyer assessing a particular event must establish which wording applied on its date, including commencement and any transitional rules. Both the original observation and the later change are recorded under the occurrence ID. [Amendment, Article 60](https://narodne-novine.nn.hr/eli/sluzbeni/2021/84/1556) · [Recorded follow-up](../data/national/reference-followup.json)

## Submitting a correction / Prijava ispravka

On GitHub, choose **Issues → New issue → Ispravak / Corpus correction**. Give the occurrence ID or statute title, the exact provision and edition, and a public source supporting your reading. For a change over time, identify the later act, its effective date if known, and any relevant saving clause. Separate what the sources establish from what still needs review. Croatian and English submissions are welcome. [Upute i primjeri na hrvatskom](PREGLED-UPUCIVANJA.md)
