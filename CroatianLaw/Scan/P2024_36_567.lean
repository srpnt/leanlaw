import CroatianLaw.Gazette

namespace CroatianLaw.Scan.P2024_36_567

def citations1 : List Citation := [
    Citation.mk "nn-2024-36-567-a9-b1-c78" ⟨"9", some "1"⟩ ⟨"8", none⟩,
    Citation.mk "nn-2024-36-567-a10-b1-c37" ⟨"10", some "1"⟩ ⟨"9", some "1"⟩,
    Citation.mk "nn-2024-36-567-a10-b2-c18" ⟨"10", some "2"⟩ ⟨"10", some "1"⟩,
    Citation.mk "nn-2024-36-567-a12-b13-c42" ⟨"12", some "9"⟩ ⟨"12", some "8"⟩,
    Citation.mk "nn-2024-36-567-a13-b4-c34" ⟨"13", some "4"⟩ ⟨"13", some "1"⟩,
    Citation.mk "nn-2024-36-567-a14-b2-c97" ⟨"14", some "2"⟩ ⟨"11", some "5"⟩,
    Citation.mk "nn-2024-36-567-a15-b2-c63" ⟨"15", none⟩ ⟨"12", none⟩,
    Citation.mk "nn-2024-36-567-a15-b3-c61" ⟨"15", none⟩ ⟨"22", none⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Gazette.P2024_36_567.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_36_567.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2024-36-567-a17-b3-c101" ⟨"17", some "1"⟩ ⟨"12", none⟩,
    Citation.mk "nn-2024-36-567-a17-b8-c57" ⟨"17", some "1"⟩ ⟨"12", some "8"⟩,
    Citation.mk "nn-2024-36-567-a18-b2-c188" ⟨"18", some "2"⟩ ⟨"11", some "5"⟩,
    Citation.mk "nn-2024-36-567-a18-b3-c185" ⟨"18", some "3"⟩ ⟨"11", some "5"⟩,
    Citation.mk "nn-2024-36-567-a18-b4-c78" ⟨"18", some "4"⟩ ⟨"12", some "6"⟩,
    Citation.mk "nn-2024-36-567-a20-b2-c51" ⟨"20", some "2"⟩ ⟨"20", some "1"⟩,
    Citation.mk "nn-2024-36-567-a20-b3-c22" ⟨"20", some "3"⟩ ⟨"20", some "1"⟩,
    Citation.mk "nn-2024-36-567-a20-b3-c75" ⟨"20", some "3"⟩ ⟨"11", some "5"⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Gazette.P2024_36_567.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_36_567.articles citations2 = [] := by decide

def citations3 : List Citation := [
    Citation.mk "nn-2024-36-567-a21-b4-c46" ⟨"21", some "4"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2024-36-567-a21-b5-c25" ⟨"21", some "5"⟩ ⟨"21", some "1"⟩,
    Citation.mk "nn-2024-36-567-a23-b3-c13" ⟨"23", some "3"⟩ ⟨"23", some "2"⟩,
    Citation.mk "nn-2024-36-567-a23-b5-c35" ⟨"23", some "5"⟩ ⟨"23", some "1"⟩,
    Citation.mk "nn-2024-36-567-a24-b2-c292" ⟨"24", some "2"⟩ ⟨"20", some "5"⟩,
    Citation.mk "nn-2024-36-567-a24-b2-c408" ⟨"24", some "2"⟩ ⟨"21", some "2"⟩,
    Citation.mk "nn-2024-36-567-a24-b3-c88" ⟨"24", some "3"⟩ ⟨"24", some "2"⟩,
    Citation.mk "nn-2024-36-567-a24-b5-c292" ⟨"24", some "5"⟩ ⟨"20", some "5"⟩
  ]

theorem citations3Checked :
    (citations3.all fun c => resolves CroatianLaw.Gazette.P2024_36_567.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_36_567.articles citations3 = [] := by decide

def citations4 : List Citation := [
    Citation.mk "nn-2024-36-567-a24-b5-c408" ⟨"24", some "5"⟩ ⟨"21", some "2"⟩,
    Citation.mk "nn-2024-36-567-a26-b3-c112" ⟨"26", some "3"⟩ ⟨"22", some "1"⟩,
    Citation.mk "nn-2024-36-567-a26-b5-c41" ⟨"26", some "5"⟩ ⟨"22", some "2"⟩,
    Citation.mk "nn-2024-36-567-a29-b1-c17" ⟨"29", some "1"⟩ ⟨"11", some "5"⟩,
    Citation.mk "nn-2024-36-567-a29-b3-c301" ⟨"29", some "3"⟩ ⟨"29", some "2"⟩
  ]

theorem citations4Checked :
    (citations4.all fun c => resolves CroatianLaw.Gazette.P2024_36_567.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_36_567.articles citations4 = [] := by decide

end CroatianLaw.Scan.P2024_36_567
