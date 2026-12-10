---
eyebrow: Methodology
title: How provjera.legal works
description: From the official publication to a Lean check — every step, what it proves and where the limits are.
---

The project has a simple goal: for every statute published in the Official Gazette (*Narodne novine*) since 1990, know **where it comes from, whether it applies today, and whether it refers to provisions that actually exist** — in a way anyone can re-check.

> Numbers are deliberately left out of this page. Current values are on the [Data](../data/) page and are computed from the same data release.

## 1. Sources

- **Narodne novine** — annual indexes of the official part, international treaties, and the original HTML or PDF of each publication.
- **Central Catalogue of Official Documents of Croatia** — the government record of a regulation’s status (in force, ceased) and its “Amendments/supplements” links.
- **Historical sources** — gazettes of the former federation for statutes adopted in 1991.

Every downloaded file is stored with a SHA-256 hash, so it can be shown that a check ran on exactly those bytes.

## 2. The record census

The census merges indexes, catalogue and historical sources into one record per publication: statutes, amendments, corrections, Constitutional Court decisions and historical editions. Several records can concern the same law.

## 3. Status at the cutoff

Each record carries evidence of its status at the cutoff date: a catalogue label, a commencement or cessation clause, a Constitutional Court decision. Where the evidence is not conclusive, the record goes to a **legal review queue** with the question that needs answering.

## 4. Article and paragraph index

The list of articles and explicitly numbered paragraphs — “(1)”, “(2)” and so on — is extracted from the original publication. Older statutes often have unnumbered paragraphs, which cannot be counted automatically.

## 5. Recognising references

Rules recognise phrases such as “from paragraph 2 of this Article” or “Article 14 of this Act”. Unambiguous references go to the check. Ranges, references to other regulations and phrases with an unclear target are **deferred**, not guessed.

## 6. The Lean check

[Lean](https://lean-lang.org) is a proof assistant: a program that checks mathematical proofs. Here it receives the article/paragraph index and the list of references, and checks for each reference whether its target exists. Lean is strict: the check passes only if every claim is exactly true — no exceptions, no “roughly”.

For every edition of a statute, one theorem states the **exact list** of references whose target is not in the index. If the list misses one reference or holds one too many, the project fails to build. Lean’s kernel checks the theorems itself (`decide +kernel`), with no shortcuts and no extra axioms, and this is checked on every change.

## 7. Text checks

Besides references, the full text goes through simple mechanical checks:

- **impossible dates** (“31 April”, “29 February 2023”) in every official-part publication;
- **repeated words** (“the the”) in statutes;
- **deadlines already past at publication**: a statute imposes a duty by a date that had passed when it was published;
- **statutes in force that cite a statute no longer in force**, with the date it ceased.

Every candidate was read and given a verdict with a reason. Only confirmed findings are published. The calendar and the date comparison have a theorem; whether a sentence really sets a duty is decided by reading. That is why every finding says how it is known: **proved in Lean**, **found mechanically**, or **confirmed by reading**.

## 8. Review by hand

Places where the target was not found are reviewed against the original text and later amendments. The review records the structure of the original, the likely target, and whether the legislator later corrected the reference.

## 9. Limits

Lean checks what it is given. It **does not check** whether the index was extracted correctly from HTML or a scanned PDF, how references were recognised, or whether a law is in force — those are scripts and documented legal assessments. The panel below states exactly what is proven.

## 10. What comes next

<!-- TODO: align with the authors' plan -->
- **Verified extraction:** the article/paragraph index derived or checked in Lean directly from the original publication.
- **Versions over time:** a machine-checkable answer to “which text applied on date D”.
- **Content of selected statutes:** formal rules (deadlines, conditions) for a narrow set of regulations.
- **Estimating the overall rate:** two readers independently read the same random sample of 200 paragraphs. The share with an error, with a confidence interval, shows how much the mechanical checks miss.
