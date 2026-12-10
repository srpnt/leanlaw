import CroatianLaw.Model

namespace CroatianLaw.National

/-- Structural evidence from one as-published edition. The source and extraction status
    identify the evidence for the lookup. A blank numeric slot denotes an unindexed article. -/
structure Edition where
  id : String
  title : String
  source : String
  extraction : String
  paragraphCounts : String
  lettered : List (String × Nat)
  deriving Repr

/-- Counts cover explicitly numbered, sequential paragraphs only. Zero still records an
    article heading. A failed lookup supplies no positive evidence for that address. -/
def Edition.numberedParagraphCount (e : Edition) (article : String) : Option Nat :=
  match article.toNat? with
  | some n => do
      if n == 0 || toString n != article then none else
        let token ← (e.paragraphCounts.splitOn ",")[n - 1]?
        token.toNat?
  | none => (e.lettered.find? (fun row => row.1 == article)).map Prod.snd

def Edition.hasIndexedAddress (e : Edition) (address : CroatianLaw.Address) : Bool :=
  match e.numberedParagraphCount address.article with
  | none => false
  | some count =>
    match address.paragraph with
    | none => true
    | some label =>
      match label.toNat? with
      | some n => toString n == label && n > 0 && n <= count
      | none => false

private def exampleEdition : Edition := ⟨"", "", "", "", "2,,0", [("3a", 1)]⟩

-- Since Lean 4.2x the kernel no longer unfolds `String.splitOn`/`String.toNat?`, so this
-- sanity check runs in the compiler. The kernel-checked theorems use `CroatianLaw.Kernel`.
#guard (exampleEdition.hasIndexedAddress ⟨"1", some "2"⟩ &&
  exampleEdition.hasIndexedAddress ⟨"3", none⟩ &&
  exampleEdition.hasIndexedAddress ⟨"3a", some "1"⟩ &&
  !exampleEdition.hasIndexedAddress ⟨"2", none⟩ &&
  !exampleEdition.hasIndexedAddress ⟨"03", none⟩ &&
  !exampleEdition.hasIndexedAddress ⟨"3", some "1"⟩) = true

end CroatianLaw.National
