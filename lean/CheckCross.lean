import CroatianLaw.National
import CroatianLaw.Referenced

open CroatianLaw CroatianLaw.National

private def address (a p : String) : Address := ⟨a, if p.isEmpty then none else some p⟩

/-- Replay explicit cross-statute references against two independently identified original editions. -/
def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected cross-statute TSV")
  let text ← IO.FS.readFile path
  let mut found := 0
  let mut absent := 0
  for line in text.splitOn "\n" do
    if line.isEmpty then continue
    let [s, sa, sp, t, ta, tp, finding] := line.splitOn "\t" | throw (IO.userError "invalid cross-statute row")
    let some src := lookup s | throw (IO.userError ("unknown source " ++ s))
    let some dst := (lookup t <|> CroatianLaw.Referenced.lookup t) | throw (IO.userError ("unknown target " ++ t))
    unless s != t && src.hasIndexedAddress (address sa sp) do throw (IO.userError "invalid cross-statute source")
    if dst.hasIndexedAddress (address ta tp) && finding == "address_in_cited_original" then
      found := found + 1
    else if !dst.hasIndexedAddress (address ta tp) && finding == "address_absent_from_explicit_original_index" then
      absent := absent + 1
    else throw (IO.userError "cross-statute target disagrees with catalogue")
  if found == 0 then throw (IO.userError "no cross-statute targets verified")
  IO.println s!"Cross-statute replay: {found} targets indexed and {absent} absent from the explicit original-edition index."
