# Double reading of a random sample / Dvostruko čitanje slučajnog uzorka

Mechanical checks find only what they are built to find. To estimate how many paragraphs of the law
in force contain an error of any kind, two readers read the same 200 randomly drawn paragraphs
independently ([`sample-200.csv`](sample-200.csv), seed in [`pool.txt`](pool.txt)).

Strojne provjere nalaze samo ono za što su napravljene. Da bi se procijenilo koliko stavaka važećih
zakona sadrži bilo kakvu pogrešku, dva čitatelja neovisno čitaju istih 200 slučajno odabranih stavaka.

## Task / Zadatak

For each paragraph / Za svaki stavak:

1. Read the whole paragraph. Open the statute with the ELI link. / Pročitajte cijeli stavak i otvorite propis preko ELI poveznice.
2. Check every reference: does the cited statute, article and paragraph exist, does it concern the
   same matter, and was it in force on 10 December 2026? / Provjerite svako upućivanje: postoji li
   navedeni propis, članak i stavak, odnosi li se na isti predmet i je li bio na snazi 10. prosinca 2026.?
3. Read the rest of the paragraph for slips: repeated or missing words, impossible dates, wrong
   numbers. / Pročitajte ostatak stavka: ponovljene ili ispuštene riječi, nemogući datumi, pogrešni brojevi.
4. Give one verdict, the most serious one. / Dodijelite jednu ocjenu, najtežu.

Do not look at the other reader's file or at `results/` before you finish. Read in shuffled order.
Ne gledajte datoteku drugog čitatelja ni `results/` dok ne završite. Čitajte nasumičnim redom.

## Verdicts / Ocjene

| verdict | When / Kada |
|---|---|
| `ok` | No problem. / Bez problema. |
| `wrong_reference` | The cited article or paragraph does not exist, or is not the one meant. / Navedeni članak ili stavak ne postoji ili nije onaj na koji se misli. |
| `ceased_reference` | Cites a statute or provision no longer in force, with no saving clause. / Upućuje na propis koji više ne važi, bez prijelazne odredbe koja to rješava. |
| `slip` | Repeated or missing word, impossible date, wrong number. / Ponovljena ili ispuštena riječ, nemoguć datum, pogrešan broj. |
| `database_error` | The text differs from the official publication (transcription). Not an error in the law. / Tekst se razlikuje od službene objave. Nije pogreška u propisu. |
| `unsure` | Cannot decide with the sources. Do not guess. / Ne može se odlučiti. Ne nagađajte. |

## Answer format / Format odgovora

A TSV file with a header and one row per paragraph that is not `ok`:

```
sample_id	verdict	note
s017	wrong_reference	čl. 12. st. 4. — članak 12. ima tri stavka
```

Then: `python3 tools/sample_paragraphs.py estimate sample/reader-a.tsv sample/reader-b.tsv`.
