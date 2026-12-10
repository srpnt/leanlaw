# Corrections

Every change to a published number is listed here, old and new side by side, with the reason.
The numbers come from [`results/counts.json`](results/counts.json) (written by `tools/build_counts.py`).

## 2026-12-10: kernel-checked citations, text checks, Lean 4.36

- **Toolchain.** Old: Lean 4.8.0. New: Lean 4.36.0. Since the 4.2x releases the kernel no longer
  evaluates `String.splitOn`/`String.toNat?`, so one `decide` example in `NationalModel.lean` became a
  `#guard`, and `List.get?` became `[i]?`. No result changed.
- **Citation checks.** Old: 57,219 checks replayed by the `CheckNational`/`CheckCross` programs (the
  program runs; nothing is proved). New: the same 57,219 checks are also stated as 789 theorems
  (`CroatianLaw/K/`) that give the exact fault list per edition, closed by `decide +kernel` with no
  axioms. Counts unchanged: 55,398 + 1,442 internal, 351 + 28 cross-statute.
- **Named theorems.** Old: 97. New: 1,025 (789 citation blocks, 49 date checks for the text classes,
  90 date checks for citations of ceased statutes, plus the original 97).
- **Axiom audit.** Old: every theorem axiom-free. New: the kernel model stays axiom-free; the 72 early
  pilot theorems over strings (Pilot, Gazette, Scan) now use Lean's three standard axioms, because
  `String` equality in Lean 4.36 goes through them. `tools/verify.py` allows exactly that and nothing
  else.
- **New classes**, kept out of the citation counts: impossible dates, repeated words, passed
  deadlines (`results/text/`), and in-force statutes citing a statute no longer in force
  (`results/cites-ceased.csv`). Each candidate was judged once by an AI assistant against the
  official text; the judgments are published with their reasons and are not a legal opinion.
