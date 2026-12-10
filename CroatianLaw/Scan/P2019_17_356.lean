import CroatianLaw.Gazette

namespace CroatianLaw.Scan.P2019_17_356

def citations1 : List Citation := [
    Citation.mk "nn-2019-17-356-a6-b12-c215" ⟨"6", some "2"⟩ ⟨"12", some "2"⟩,
    Citation.mk "nn-2019-17-356-a6-b13-c258" ⟨"6", some "3"⟩ ⟨"12", some "2"⟩,
    Citation.mk "nn-2019-17-356-a9-b3-c21" ⟨"9", some "3"⟩ ⟨"9", some "1"⟩,
    Citation.mk "nn-2019-17-356-a9-b3-c110" ⟨"9", some "3"⟩ ⟨"9", some "2"⟩,
    Citation.mk "nn-2019-17-356-a10-b1-c335" ⟨"10", some "1"⟩ ⟨"12", some "2"⟩,
    Citation.mk "nn-2019-17-356-a10-b4-c311" ⟨"10", some "4"⟩ ⟨"12", some "2"⟩,
    Citation.mk "nn-2019-17-356-a11-b7-c25" ⟨"11", some "2"⟩ ⟨"11", some "1"⟩,
    Citation.mk "nn-2019-17-356-a11-b8-c52" ⟨"11", some "3"⟩ ⟨"11", some "2"⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2019-17-356-a11-b9-c23" ⟨"11", some "4"⟩ ⟨"11", some "2"⟩,
    Citation.mk "nn-2019-17-356-a12-b2-c17" ⟨"12", some "2"⟩ ⟨"12", some "1"⟩,
    Citation.mk "nn-2019-17-356-a13-b2-c24" ⟨"13", some "2"⟩ ⟨"13", some "1"⟩,
    Citation.mk "nn-2019-17-356-a14-b3-c59" ⟨"14", some "3"⟩ ⟨"14", some "2"⟩,
    Citation.mk "nn-2019-17-356-a17-b3-c32" ⟨"17", some "3"⟩ ⟨"17", some "2"⟩,
    Citation.mk "nn-2019-17-356-a17-b4-c97" ⟨"17", some "4"⟩ ⟨"17", some "2"⟩,
    Citation.mk "nn-2019-17-356-a17-b4-c370" ⟨"17", some "4"⟩ ⟨"17", some "2"⟩,
    Citation.mk "nn-2019-17-356-a18-b9-c23" ⟨"18", some "2"⟩ ⟨"18", some "1"⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations2 = [] := by decide

def citations3 : List Citation := [
    Citation.mk "nn-2019-17-356-a19-b3-c76" ⟨"19", some "3"⟩ ⟨"18", none⟩,
    Citation.mk "nn-2019-17-356-a20-b5-c49" ⟨"20", some "5"⟩ ⟨"20", some "3"⟩,
    Citation.mk "nn-2019-17-356-a20-b7-c52" ⟨"20", some "7"⟩ ⟨"20", some "6"⟩,
    Citation.mk "nn-2019-17-356-a20-b10-c16" ⟨"20", some "10"⟩ ⟨"20", some "9"⟩,
    Citation.mk "nn-2019-17-356-a20-b11-c50" ⟨"20", some "11"⟩ ⟨"20", some "9"⟩,
    Citation.mk "nn-2019-17-356-a20-b12-c143" ⟨"20", some "12"⟩ ⟨"20", some "10"⟩,
    Citation.mk "nn-2019-17-356-a22-b1-c426" ⟨"22", some "1"⟩ ⟨"20", some "10"⟩,
    Citation.mk "nn-2019-17-356-a22-b2-c73" ⟨"22", some "2"⟩ ⟨"22", some "1"⟩
  ]

theorem citations3Checked :
    (citations3.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations3 = [] := by decide

def citations4 : List Citation := [
    Citation.mk "nn-2019-17-356-a24-b1-c71" ⟨"24", none⟩ ⟨"6", none⟩,
    Citation.mk "nn-2019-17-356-a26-b2-c22" ⟨"26", some "2"⟩ ⟨"26", some "1"⟩,
    Citation.mk "nn-2019-17-356-a26-b2-c71" ⟨"26", some "2"⟩ ⟨"18", some "1"⟩,
    Citation.mk "nn-2019-17-356-a28-b2-c17" ⟨"28", some "2"⟩ ⟨"28", some "1"⟩,
    Citation.mk "nn-2019-17-356-a31-b2-c145" ⟨"31", some "2"⟩ ⟨"31", some "4"⟩,
    Citation.mk "nn-2019-17-356-a31-b3-c23" ⟨"31", some "3"⟩ ⟨"31", some "2"⟩,
    Citation.mk "nn-2019-17-356-a32-b1-c181" ⟨"32", none⟩ ⟨"31", some "4"⟩,
    Citation.mk "nn-2019-17-356-a33-b2-c17" ⟨"33", some "2"⟩ ⟨"33", some "1"⟩
  ]

theorem citations4Checked :
    (citations4.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations4 = [] := by decide

def citations5 : List Citation := [
    Citation.mk "nn-2019-17-356-a39-b1-c188" ⟨"39", some "1"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2019-17-356-a39-b2-c15" ⟨"39", some "2"⟩ ⟨"39", some "1"⟩,
    Citation.mk "nn-2019-17-356-a39-b2-c176" ⟨"39", some "2"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2019-17-356-a39-b2-c283" ⟨"39", some "2"⟩ ⟨"39", some "7"⟩,
    Citation.mk "nn-2019-17-356-a39-b5-c39" ⟨"39", some "5"⟩ ⟨"39", some "1"⟩,
    Citation.mk "nn-2019-17-356-a40-b1-c320" ⟨"40", some "1"⟩ ⟨"39", some "7"⟩,
    Citation.mk "nn-2019-17-356-a40-b2-c25" ⟨"40", some "2"⟩ ⟨"40", some "1"⟩,
    Citation.mk "nn-2019-17-356-a41-b3-c102" ⟨"41", some "3"⟩ ⟨"39", some "7"⟩
  ]

theorem citations5Checked :
    (citations5.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations5 = [] := by decide

def citations6 : List Citation := [
    Citation.mk "nn-2019-17-356-a42-b2-c52" ⟨"42", some "2"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2019-17-356-a42-b3-c51" ⟨"42", some "3"⟩ ⟨"42", some "1"⟩,
    Citation.mk "nn-2019-17-356-a42-b5-c89" ⟨"42", some "5"⟩ ⟨"7", none⟩,
    Citation.mk "nn-2019-17-356-a43-b4-c17" ⟨"43", some "4"⟩ ⟨"43", some "1"⟩,
    Citation.mk "nn-2019-17-356-a43-b5-c25" ⟨"43", some "5"⟩ ⟨"43", some "2"⟩,
    Citation.mk "nn-2019-17-356-a45-b1-c27" ⟨"45", some "1"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2019-17-356-a45-b2-c90" ⟨"45", some "2"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2019-17-356-a45-b3-c38" ⟨"45", some "3"⟩ ⟨"45", some "2"⟩
  ]

theorem citations6Checked :
    (citations6.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations6 = [] := by decide

def citations7 : List Citation := [
    Citation.mk "nn-2019-17-356-a45-b3-c105" ⟨"45", some "3"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2019-17-356-a45-b4-c27" ⟨"45", some "4"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2019-17-356-a45-b5-c28" ⟨"45", some "5"⟩ ⟨"45", some "4"⟩,
    Citation.mk "nn-2019-17-356-a45-b5-c118" ⟨"45", some "5"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2019-17-356-a45-b6-c56" ⟨"45", some "6"⟩ ⟨"45", some "5"⟩,
    Citation.mk "nn-2019-17-356-a45-b7-c23" ⟨"45", some "7"⟩ ⟨"45", some "6"⟩,
    Citation.mk "nn-2019-17-356-a46-b2-c183" ⟨"46", some "1"⟩ ⟨"6", some "3"⟩,
    Citation.mk "nn-2019-17-356-a46-b3-c134" ⟨"46", some "1"⟩ ⟨"7", none⟩
  ]

theorem citations7Checked :
    (citations7.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations7 = [] := by decide

def citations8 : List Citation := [
    Citation.mk "nn-2019-17-356-a46-b4-c110" ⟨"46", some "1"⟩ ⟨"11", some "2"⟩,
    Citation.mk "nn-2019-17-356-a46-b6-c78" ⟨"46", some "2"⟩ ⟨"46", some "1"⟩,
    Citation.mk "nn-2019-17-356-a47-b2-c430" ⟨"47", some "1"⟩ ⟨"39", some "1"⟩,
    Citation.mk "nn-2019-17-356-a47-b3-c159" ⟨"47", some "1"⟩ ⟨"40", some "1"⟩,
    Citation.mk "nn-2019-17-356-a47-b4-c199" ⟨"47", some "1"⟩ ⟨"39", some "5"⟩,
    Citation.mk "nn-2019-17-356-a47-b5-c246" ⟨"47", some "1"⟩ ⟨"39", some "5"⟩,
    Citation.mk "nn-2019-17-356-a47-b6-c78" ⟨"47", some "2"⟩ ⟨"47", some "1"⟩,
    Citation.mk "nn-2019-17-356-a47-b7-c76" ⟨"47", some "3"⟩ ⟨"47", some "1"⟩
  ]

theorem citations8Checked :
    (citations8.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations8 = [] := by decide

def citations9 : List Citation := [
    Citation.mk "nn-2019-17-356-a49-b2-c184" ⟨"49", some "2"⟩ ⟨"36", some "2"⟩,
    Citation.mk "nn-2019-17-356-a51-b2-c104" ⟨"51", some "2"⟩ ⟨"51", some "1"⟩,
    Citation.mk "nn-2019-17-356-a52-b1-c142" ⟨"52", none⟩ ⟨"12", some "3"⟩
  ]

theorem citations9Checked :
    (citations9.all fun c => resolves CroatianLaw.Gazette.P2019_17_356.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2019_17_356.articles citations9 = [] := by decide

end CroatianLaw.Scan.P2019_17_356
