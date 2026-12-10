---
eyebrow: Project
title: About
description: Who is behind the project, how to use it and how to help.
---

**Croatian Law in Lean** is an open-source project that links Croatian statutes with their amendments published in Narodne novine, the official gazette, and automatically checks whether references in the law lead to articles and paragraphs that actually exist.

The check is done in [Lean](https://lean-lang.org), a tool for the computer verification of mathematical proofs, which is also used to verify software, hardware and other systems against rules set in advance.

Statutes change often and refer to one another. A wrong reference, to a paragraph that does not exist or to a statute no longer in force, is rare, but it can make a provision harder to understand and apply. Because it is rare, it is hard to spot by reading. A computer can go through every provision quickly and flag suspicious places for a person to check.

Over time, the aim is to also write parts of the law as clear, structured rules that a computer can check.

## Authors

🙂

## How to help

- **Lawyers:** the legal review queue holds open questions about the continuing force and scope of particular provisions. Each question gives its source and what needs checking.
- **Report an error:** if you find an incorrect finding, open an issue on GitHub with a link to the official publication.
- **Developers:** code and data are public; the check runs with one command.

## Licences

Official texts of legislation are not subject to copyright.

## Disclaimer

This is an informational view. It is not legal advice and not an official consolidated text. The legally binding text is the one published in Narodne novine.
