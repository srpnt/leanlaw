namespace CroatianLaw

/-- Article labels and explicitly numbered paragraphs in a single publication. -/
structure Article where
  number : String
  paragraphs : List String
  deriving Repr

structure Address where
  article : String
  paragraph : Option String
  deriving Repr

/-- Each record represents one selected citation occurrence and one target. -/
structure Citation where
  id : String
  source : Address
  target : Address
  deriving Repr

def resolves (articles : List Article) (address : Address) : Bool :=
  articles.any fun art =>
    art.number == address.article &&
      match address.paragraph with
      | none => true
      | some p => art.paragraphs.contains p

/-- Preserve occurrence IDs in input order, including repeated mentions of a target. -/
def missingTargets (articles : List Article) (citations : List Citation) : List String :=
  (citations.filter fun c => !(resolves articles c.target)).map Citation.id

-- A paragraph in article 2 cannot satisfy a reference to that paragraph in article 1.
private def fixture : List Article := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩]

private def checkTarget (id article : String) (paragraph : Option String) : Citation :=
  ⟨id, ⟨"1", none⟩, ⟨article, paragraph⟩⟩

example : missingTargets fixture
    [checkTarget "whole article" "1" none, checkTarget "existing paragraph" "2" (some "2"),
     checkTarget "absent article" "3" none, checkTarget "absent paragraph" "1" (some "2")]
    = ["absent article", "absent paragraph"] := by decide

end CroatianLaw
