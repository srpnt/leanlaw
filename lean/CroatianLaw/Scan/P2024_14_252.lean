import CroatianLaw.Pilot

namespace CroatianLaw.Scan.P2024_14_252

def citations1 : List Citation := [
    Citation.mk "nn-2024-14-252-a2-b3-c27" ⟨"2", some "3"⟩ ⟨"2", some "2"⟩,
    Citation.mk "nn-2024-14-252-a8-b3-c15" ⟨"8", some "3"⟩ ⟨"8", some "2"⟩,
    Citation.mk "nn-2024-14-252-a10-b1-c14" ⟨"10", some "1"⟩ ⟨"8", some "2"⟩,
    Citation.mk "nn-2024-14-252-a10-b2-c15" ⟨"10", some "2"⟩ ⟨"10", some "1"⟩,
    Citation.mk "nn-2024-14-252-a10-b4-c239" ⟨"10", some "4"⟩ ⟨"17", none⟩,
    Citation.mk "nn-2024-14-252-a10-b5-c154" ⟨"10", some "5"⟩ ⟨"10", some "4"⟩,
    Citation.mk "nn-2024-14-252-a10-b5-c388" ⟨"10", some "5"⟩ ⟨"17", none⟩,
    Citation.mk "nn-2024-14-252-a10-b6-c139" ⟨"10", some "6"⟩ ⟨"10", some "5"⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Pilot.articles c.source) = true ∧
    missingTargets CroatianLaw.Pilot.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2024-14-252-a17-b15-c38" ⟨"17", some "5"⟩ ⟨"17", some "4"⟩,
    Citation.mk "nn-2024-14-252-a18-b6-c47" ⟨"18", none⟩ ⟨"16", none⟩,
    Citation.mk "nn-2024-14-252-a19-b1-c23" ⟨"19", some "1"⟩ ⟨"17", none⟩,
    Citation.mk "nn-2024-14-252-a19-b2-c32" ⟨"19", some "2"⟩ ⟨"16", none⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Pilot.articles c.source) = true ∧
    missingTargets CroatianLaw.Pilot.articles citations2 = [] := by decide

end CroatianLaw.Scan.P2024_14_252
