import CroatianLaw.Gazette

namespace CroatianLaw.Scan.P2022_46_572

def citations1 : List Citation := [
    Citation.mk "nn-2022-46-572-a4-b17-c16" ⟨"4", some "3"⟩ ⟨"4", some "2"⟩,
    Citation.mk "nn-2022-46-572-a6-b2-c113" ⟨"6", none⟩ ⟨"4", none⟩,
    Citation.mk "nn-2022-46-572-a10-b2-c12" ⟨"10", some "2"⟩ ⟨"10", some "1"⟩,
    Citation.mk "nn-2022-46-572-a12-b2-c118" ⟨"12", some "2"⟩ ⟨"12", some "1"⟩,
    Citation.mk "nn-2022-46-572-a14-b2-c15" ⟨"14", some "2"⟩ ⟨"14", some "1"⟩,
    Citation.mk "nn-2022-46-572-a14-b2-c90" ⟨"14", some "2"⟩ ⟨"14", some "1"⟩,
    Citation.mk "nn-2022-46-572-a14-b3-c54" ⟨"14", some "3"⟩ ⟨"14", some "2"⟩,
    Citation.mk "nn-2022-46-572-a14-b4-c12" ⟨"14", some "4"⟩ ⟨"14", some "1"⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Gazette.P2022_46_572.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2022_46_572.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2022-46-572-a18-b7-c139" ⟨"18", some "5"⟩ ⟨"17", some "2"⟩,
    Citation.mk "nn-2022-46-572-a18-b11-c140" ⟨"18", some "7"⟩ ⟨"18", some "3"⟩,
    Citation.mk "nn-2022-46-572-a18-b11-c187" ⟨"18", some "7"⟩ ⟨"18", some "4"⟩,
    Citation.mk "nn-2022-46-572-a18-b11-c237" ⟨"18", some "7"⟩ ⟨"18", some "6"⟩,
    Citation.mk "nn-2022-46-572-a19-b3-c15" ⟨"19", some "3"⟩ ⟨"19", some "2"⟩,
    Citation.mk "nn-2022-46-572-a20-b2-c24" ⟨"20", some "1"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a20-b3-c77" ⟨"20", some "1"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a20-b8-c65" ⟨"20", some "1"⟩ ⟨"18", none⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Gazette.P2022_46_572.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2022_46_572.articles citations2 = [] := by decide

def citations3 : List Citation := [
    Citation.mk "nn-2022-46-572-a21-b3-c13" ⟨"21", some "3"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a21-b4-c11" ⟨"21", some "4"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a23-b6-c13" ⟨"23", some "4"⟩ ⟨"23", some "3"⟩,
    Citation.mk "nn-2022-46-572-a24-b16-c82" ⟨"24", some "2"⟩ ⟨"16", none⟩,
    Citation.mk "nn-2022-46-572-a25-b4-c244" ⟨"25", some "4"⟩ ⟨"25", some "5"⟩,
    Citation.mk "nn-2022-46-572-a26-b3-c209" ⟨"26", some "2"⟩ ⟨"25", some "5"⟩,
    Citation.mk "nn-2022-46-572-a29-b2-c14" ⟨"29", some "2"⟩ ⟨"29", some "1"⟩,
    Citation.mk "nn-2022-46-572-a29-b7-c16" ⟨"29", some "3"⟩ ⟨"29", some "2"⟩
  ]

theorem citations3Checked :
    (citations3.all fun c => resolves CroatianLaw.Gazette.P2022_46_572.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2022_46_572.articles citations3 = [] := by decide

def citations4 : List Citation := [
    Citation.mk "nn-2022-46-572-a30-b1-c32" ⟨"30", some "1"⟩ ⟨"29", some "1"⟩,
    Citation.mk "nn-2022-46-572-a30-b2-c46" ⟨"30", some "2"⟩ ⟨"30", some "1"⟩,
    Citation.mk "nn-2022-46-572-a31-b2-c21" ⟨"31", some "2"⟩ ⟨"31", some "1"⟩,
    Citation.mk "nn-2022-46-572-a35-b2-c20" ⟨"35", some "1"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a35-b3-c15" ⟨"35", some "1"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a35-b9-c20" ⟨"35", some "2"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2022-46-572-a35-b10-c20" ⟨"35", some "3"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2022-46-572-a36-b8-c20" ⟨"36", some "2"⟩ ⟨"36", some "1"⟩
  ]

theorem citations4Checked :
    (citations4.all fun c => resolves CroatianLaw.Gazette.P2022_46_572.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2022_46_572.articles citations4 = [] := by decide

def citations5 : List Citation := [
    Citation.mk "nn-2022-46-572-a36-b9-c20" ⟨"36", some "3"⟩ ⟨"36", some "1"⟩,
    Citation.mk "nn-2022-46-572-a41-b2-c40" ⟨"41", some "2"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a41-b3-c100" ⟨"41", some "3"⟩ ⟨"20", none⟩,
    Citation.mk "nn-2022-46-572-a41-b4-c98" ⟨"41", some "4"⟩ ⟨"4", some "3"⟩,
    Citation.mk "nn-2022-46-572-a41-b6-c100" ⟨"41", some "6"⟩ ⟨"40", some "2"⟩,
    Citation.mk "nn-2022-46-572-a42-b1-c26" ⟨"42", some "1"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2022-46-572-a42-b2-c58" ⟨"42", some "2"⟩ ⟨"20", none⟩
  ]

theorem citations5Checked :
    (citations5.all fun c => resolves CroatianLaw.Gazette.P2022_46_572.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2022_46_572.articles citations5 = [] := by decide

end CroatianLaw.Scan.P2022_46_572
