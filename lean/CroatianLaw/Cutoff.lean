import CroatianLaw.CensusReceipt

namespace CroatianLaw.Cutoff

/-- One source-index entry for the dated corpus. Findings retain their source-specific meanings. -/
structure Record where
  series : String
  title : String
  source : String
  roles : List String
  findings : List String
  catalogueIds : List String
  evidence : List String
  key : String
  deriving Repr

private def items (text separator : String) : List String :=
  if text.isEmpty then [] else text.splitOn separator

private def parse (line : String) : Option Record :=
  match line.splitOn "\t" with
  | [series, title, source, roles, findings, ids, evidence, key] =>
    some ⟨series, title, source, items roles ", ", items findings ", ", items ids ", ",
          items evidence " | ", key⟩
  | _ => none

private def table := include_str "../data/national/publication-census.tsv"

def records : List Record := ((table.splitOn "\n").drop 1).filterMap parse

/-- Most keys are public identifiers. Historical designations also have stable bibliographic keys. -/
def lookup (key : String) : Option Record := records.find? (fun row => row.key == key)

def byCatalogueId (id : String) : List Record := records.filter (fun row => row.catalogueIds.contains id)

end CroatianLaw.Cutoff
