# leanlaw: Croatian law, checked in Lean

Private working repository. Three parts:

| Folder | What it is |
|---|---|
| [`lean/`](lean/) | The Lean 4.36 project: the corpus of Croatian legislation at the 10 December 2026 cutoff, the citation index, kernel-checked theorems (exact list of broken references per edition, no axioms), text checks over the full Official Gazette, and the judgments with reasons. Based on [sime443/lean-croatian-law](https://github.com/sime443/lean-croatian-law), history kept. Start with [`lean/README.md`](lean/README.md). |
| [`site/`](site/) | The public website (Astro, HR/EN): data, findings register, search, method, FAQ, corrections, downloads. Start with [`site/README.md`](site/README.md). |

## Quick start

```sh
# Lean: verify everything (needs elan; ~15 min)
cd lean && python3 tools/verify.py

# Site: rebuild data from lean/, then preview (Node 24)
cd site && python3 pipeline/build_data.py --repo ../lean --strict && npm ci && npm run dev
```

Not in the repository: the gazette database used by the text checks
(`narodne-novine.sqlite`, a snapshot of the Narodne novine official and international parts, built from
the gazette's public sources up to the 10 December 2026 cutoff). The result files built from it are
committed under `lean/results/`.

## What is proved, and what is not

Lean proves the reference findings and the date findings, given the extracted text. Whether the
extraction matches the official publication, whether a repeated word is a slip, and whether a sentence
sets a duty are decided by rules and by reading, and each finding is labelled accordingly. The
judgments are a first reading by an AI assistant, not a legal opinion.

## Open before release

- Double reading of `lean/sample/sample-200.csv` by two people (`lean/sample/INSTRUCTIONS.md`).
- Legal review of the judgments, especially those marked uncertain.
- 12 status conflicts in `lean/results/cites-ceased-judgments.tsv` (a same-name older statute was matched).
- Name, domain, licences, authors; `site/src/config.ts` repository links still point to the upstream repo.
