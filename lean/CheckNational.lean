import CroatianLaw.National
import CroatianLaw.Cutoff

open CroatianLaw CroatianLaw.National

def citedAddress (article paragraph : String) : Address :=
  ⟨article, if paragraph.isEmpty then none else some paragraph⟩

/-- Replay exported source and target addresses against the compiled publication index. -/
def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected one TSV path")
  let text ← IO.FS.readFile path
  let mut last : Option Edition := none
  let mut present := 0
  let mut absent := 0
  for line in text.splitOn "\n" do
    if line.isEmpty then continue
    let [id, occurrence, sourceArt, sourcePar, targetArt, targetPar, status] := line.splitOn "\t"
      | throw (IO.userError "invalid citation row")
    let some ed := (match last with
      | some cached => if cached.id == id then some cached else lookup id
      | none => lookup id) | throw (IO.userError ("unknown record " ++ id))
    last := some ed
    if !ed.hasIndexedAddress (citedAddress sourceArt sourcePar) then
      throw (IO.userError ("source absent " ++ occurrence))
    let found := ed.hasIndexedAddress (citedAddress targetArt targetPar)
    if status == "present" && found then
      present := present + 1
    else if status == "missing_paragraph" && !found && !targetPar.isEmpty &&
         ed.hasIndexedAddress (citedAddress targetArt "") then
      absent := absent + 1
    else if status == "missing_article" && !found && !ed.hasIndexedAddress (citedAddress targetArt "") then
      absent := absent + 1
    else throw (IO.userError ("unexpected target result " ++ occurrence))
  if present + absent == 0 then throw (IO.userError "empty input")
  IO.println s!"National original-edition citation replay: {present} indexed targets and {absent} targets absent from the explicit index."
  let census := CroatianLaw.Cutoff.records
  if census.length != CroatianLaw.Cutoff.expectedRows then throw (IO.userError "incomplete publication census")
  let oldCredit := "https://narodne-novine.nn.hr/eli/sluzbeni/2013/159/3328"
  unless census.any (fun r => r.key == oldCredit && r.findings.contains "excluded_repealed") do
    throw (IO.userError "missing repeal evidence for the 2013 Credit Institutions Act")
  unless census.any (fun r => r.series == "NN-MU" && r.findings.contains "listed_current_commenced") do
    throw (IO.userError "missing domestic treaty-statute status evidence")
  unless census.any (fun r => r.key == "https://narodne-novine.nn.hr/eli/sluzbeni/2017/46/1071" &&
                             r.findings.contains "court_annulled_whole_publication") do
    throw (IO.userError "missing annulment of the 2017 broadcasting amendment")
  unless census.any (fun r => r.key == "https://narodne-novine.nn.hr/eli/medunarodni/2006/3/32" &&
                             r.findings.contains "expressly_repealed" && r.findings.contains "listed_current_commenced") do
    throw (IO.userError "missing reconciliation of the earlier Egypt tax statute")
  IO.println s!"Cutoff evidence index: {census.length} records parsed, including domestic repeal and NN-MU checks."
