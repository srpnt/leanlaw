import CroatianLaw.Gazette

namespace CroatianLaw.Scan.P2024_14_254

def citations1 : List Citation := [
    Citation.mk "nn-2024-14-254-a8-b2-c16" ⟨"8", some "2"⟩ ⟨"8", some "1"⟩,
    Citation.mk "nn-2024-14-254-a8-b5-c46" ⟨"8", some "3"⟩ ⟨"8", some "1"⟩,
    Citation.mk "nn-2024-14-254-a14-b2-c15" ⟨"14", some "2"⟩ ⟨"14", some "1"⟩,
    Citation.mk "nn-2024-14-254-a14-b3-c15" ⟨"14", some "3"⟩ ⟨"14", some "1"⟩,
    Citation.mk "nn-2024-14-254-a14-b4-c48" ⟨"14", some "4"⟩ ⟨"14", some "3"⟩,
    Citation.mk "nn-2024-14-254-a18-b3-c88" ⟨"18", some "1"⟩ ⟨"11", none⟩,
    Citation.mk "nn-2024-14-254-a18-b3-c190" ⟨"18", some "1"⟩ ⟨"11", none⟩,
    Citation.mk "nn-2024-14-254-a18-b4-c208" ⟨"18", some "2"⟩ ⟨"18", some "1"⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2024-14-254-a19-b1-c99" ⟨"19", some "1"⟩ ⟨"17", some "1"⟩,
    Citation.mk "nn-2024-14-254-a20-b7-c42" ⟨"20", some "2"⟩ ⟨"20", some "1"⟩,
    Citation.mk "nn-2024-14-254-a20-b8-c16" ⟨"20", some "3"⟩ ⟨"20", some "1"⟩,
    Citation.mk "nn-2024-14-254-a20-b8-c295" ⟨"20", some "3"⟩ ⟨"20", some "1"⟩,
    Citation.mk "nn-2024-14-254-a22-b13-c16" ⟨"22", some "2"⟩ ⟨"22", some "1"⟩,
    Citation.mk "nn-2024-14-254-a23-b1-c16" ⟨"23", some "1"⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a23-b3-c18" ⟨"23", some "1"⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a23-b6-c50" ⟨"23", some "1"⟩ ⟨"22", none⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations2 = [] := by decide

def citations3 : List Citation := [
    Citation.mk "nn-2024-14-254-a23-b8-c39" ⟨"23", some "2"⟩ ⟨"23", some "1"⟩,
    Citation.mk "nn-2024-14-254-a23-b9-c16" ⟨"23", some "3"⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a23-b9-c223" ⟨"23", some "3"⟩ ⟨"23", some "1"⟩,
    Citation.mk "nn-2024-14-254-a24-b1-c115" ⟨"24", none⟩ ⟨"11", none⟩,
    Citation.mk "nn-2024-14-254-a24-b1-c421" ⟨"24", none⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a26-b7-c152" ⟨"26", some "5"⟩ ⟨"19", some "1"⟩,
    Citation.mk "nn-2024-14-254-a26-b8-c78" ⟨"26", some "6"⟩ ⟨"19", some "2"⟩,
    Citation.mk "nn-2024-14-254-a26-b9-c11" ⟨"26", some "7"⟩ ⟨"26", some "6"⟩
  ]

theorem citations3Checked :
    (citations3.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations3 = [] := by decide

def citations4 : List Citation := [
    Citation.mk "nn-2024-14-254-a26-b9-c227" ⟨"26", some "7"⟩ ⟨"19", some "2"⟩,
    Citation.mk "nn-2024-14-254-a28-b5-c30" ⟨"28", some "2"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a30-b4-c122" ⟨"30", some "1"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2024-14-254-a30-b13-c106" ⟨"30", some "3"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a31-b1-c225" ⟨"31", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a31-b2-c29" ⟨"31", some "2"⟩ ⟨"31", some "1"⟩,
    Citation.mk "nn-2024-14-254-a32-b5-c15" ⟨"32", some "3"⟩ ⟨"32", some "2"⟩,
    Citation.mk "nn-2024-14-254-a33-b2-c15" ⟨"33", some "2"⟩ ⟨"33", some "1"⟩
  ]

theorem citations4Checked :
    (citations4.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations4 = [] := by decide

def citations5 : List Citation := [
    Citation.mk "nn-2024-14-254-a33-b6-c15" ⟨"33", some "3"⟩ ⟨"33", some "1"⟩,
    Citation.mk "nn-2024-14-254-a34-b2-c95" ⟨"34", some "2"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-14-254-a34-b3-c40" ⟨"34", some "3"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-14-254-a34-b5-c16" ⟨"34", some "5"⟩ ⟨"32", some "4"⟩,
    Citation.mk "nn-2024-14-254-a34-b6-c15" ⟨"34", some "6"⟩ ⟨"34", some "5"⟩,
    Citation.mk "nn-2024-14-254-a34-b6-c343" ⟨"34", some "6"⟩ ⟨"32", some "4"⟩,
    Citation.mk "nn-2024-14-254-a35-b3-c250" ⟨"35", some "3"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a35-b5-c14" ⟨"35", some "5"⟩ ⟨"35", some "3"⟩
  ]

theorem citations5Checked :
    (citations5.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations5 = [] := by decide

def citations6 : List Citation := [
    Citation.mk "nn-2024-14-254-a35-b5-c47" ⟨"35", some "5"⟩ ⟨"35", some "4"⟩,
    Citation.mk "nn-2024-14-254-a36-b1-c187" ⟨"36", none⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a37-b5-c52" ⟨"37", some "3"⟩ ⟨"37", some "1"⟩,
    Citation.mk "nn-2024-14-254-a37-b6-c72" ⟨"37", some "4"⟩ ⟨"37", some "1"⟩,
    Citation.mk "nn-2024-14-254-a37-b6-c143" ⟨"37", some "4"⟩ ⟨"19", some "1"⟩,
    Citation.mk "nn-2024-14-254-a38-b3-c149" ⟨"38", some "3"⟩ ⟨"19", some "1"⟩,
    Citation.mk "nn-2024-14-254-a43-b2-c51" ⟨"43", some "2"⟩ ⟨"43", some "1"⟩,
    Citation.mk "nn-2024-14-254-a44-b1-c649" ⟨"44", none⟩ ⟨"24", none⟩
  ]

theorem citations6Checked :
    (citations6.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations6 = [] := by decide

def citations7 : List Citation := [
    Citation.mk "nn-2024-14-254-a47-b3-c78" ⟨"47", some "3"⟩ ⟨"47", some "2"⟩,
    Citation.mk "nn-2024-14-254-a47-b4-c146" ⟨"47", some "4"⟩ ⟨"46", none⟩,
    Citation.mk "nn-2024-14-254-a48-b2-c21" ⟨"48", some "2"⟩ ⟨"48", some "1"⟩,
    Citation.mk "nn-2024-14-254-a48-b6-c107" ⟨"48", some "4"⟩ ⟨"48", some "1"⟩,
    Citation.mk "nn-2024-14-254-a48-b6-c192" ⟨"48", some "4"⟩ ⟨"48", some "2"⟩,
    Citation.mk "nn-2024-14-254-a48-b7-c115" ⟨"48", some "5"⟩ ⟨"47", some "4"⟩,
    Citation.mk "nn-2024-14-254-a50-b4-c93" ⟨"50", some "2"⟩ ⟨"50", some "1"⟩,
    Citation.mk "nn-2024-14-254-a50-b4-c140" ⟨"50", some "2"⟩ ⟨"24", none⟩
  ]

theorem citations7Checked :
    (citations7.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations7 = [] := by decide

def citations8 : List Citation := [
    Citation.mk "nn-2024-14-254-a51-b3-c165" ⟨"51", some "3"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a51-b5-c87" ⟨"51", some "5"⟩ ⟨"25", none⟩,
    Citation.mk "nn-2024-14-254-a52-b1-c37" ⟨"52", some "1"⟩ ⟨"51", some "2"⟩,
    Citation.mk "nn-2024-14-254-a52-b5-c37" ⟨"52", some "2"⟩ ⟨"51", some "2"⟩,
    Citation.mk "nn-2024-14-254-a52-b8-c29" ⟨"52", some "3"⟩ ⟨"52", some "2"⟩,
    Citation.mk "nn-2024-14-254-a52-b9-c255" ⟨"52", some "4"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a53-b2-c28" ⟨"53", some "2"⟩ ⟨"53", some "1"⟩,
    Citation.mk "nn-2024-14-254-a53-b3-c28" ⟨"53", some "3"⟩ ⟨"53", some "2"⟩
  ]

theorem citations8Checked :
    (citations8.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations8 = [] := by decide

def citations9 : List Citation := [
    Citation.mk "nn-2024-14-254-a53-b3-c81" ⟨"53", some "3"⟩ ⟨"53", some "1"⟩,
    Citation.mk "nn-2024-14-254-a53-b4-c17" ⟨"53", some "4"⟩ ⟨"53", some "3"⟩,
    Citation.mk "nn-2024-14-254-a53-b5-c18" ⟨"53", some "5"⟩ ⟨"53", some "4"⟩,
    Citation.mk "nn-2024-14-254-a53-b6-c129" ⟨"53", some "6"⟩ ⟨"53", some "3"⟩,
    Citation.mk "nn-2024-14-254-a54-b7-c39" ⟨"54", some "7"⟩ ⟨"54", some "4"⟩,
    Citation.mk "nn-2024-14-254-a54-b8-c80" ⟨"54", some "8"⟩ ⟨"54", some "7"⟩,
    Citation.mk "nn-2024-14-254-a54-b8-c242" ⟨"54", some "8"⟩ ⟨"54", some "7"⟩,
    Citation.mk "nn-2024-14-254-a55-b2-c35" ⟨"55", some "2"⟩ ⟨"55", some "1"⟩
  ]

theorem citations9Checked :
    (citations9.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations9 = [] := by decide

def citations10 : List Citation := [
    Citation.mk "nn-2024-14-254-a55-b5-c98" ⟨"55", some "3"⟩ ⟨"55", some "1"⟩,
    Citation.mk "nn-2024-14-254-a55-b6-c72" ⟨"55", some "4"⟩ ⟨"55", some "1"⟩,
    Citation.mk "nn-2024-14-254-a55-b7-c127" ⟨"55", some "5"⟩ ⟨"55", some "1"⟩,
    Citation.mk "nn-2024-14-254-a56-b3-c29" ⟨"56", some "3"⟩ ⟨"56", some "2"⟩,
    Citation.mk "nn-2024-14-254-a56-b7-c141" ⟨"56", some "3"⟩ ⟨"58", none⟩,
    Citation.mk "nn-2024-14-254-a56-b11-c41" ⟨"56", some "4"⟩ ⟨"56", some "2"⟩,
    Citation.mk "nn-2024-14-254-a56-b14-c143" ⟨"56", some "5"⟩ ⟨"56", some "2"⟩,
    Citation.mk "nn-2024-14-254-a57-b3-c568" ⟨"57", some "3"⟩ ⟨"53", none⟩
  ]

theorem citations10Checked :
    (citations10.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations10 = [] := by decide

def citations11 : List Citation := [
    Citation.mk "nn-2024-14-254-a57-b5-c110" ⟨"57", some "5"⟩ ⟨"57", some "2"⟩,
    Citation.mk "nn-2024-14-254-a57-b6-c99" ⟨"57", some "6"⟩ ⟨"57", some "2"⟩,
    Citation.mk "nn-2024-14-254-a57-b7-c151" ⟨"57", some "7"⟩ ⟨"57", some "2"⟩,
    Citation.mk "nn-2024-14-254-a59-b3-c135" ⟨"59", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a59-b10-c76" ⟨"59", some "2"⟩ ⟨"59", some "1"⟩,
    Citation.mk "nn-2024-14-254-a59-b12-c33" ⟨"59", some "4"⟩ ⟨"59", some "3"⟩,
    Citation.mk "nn-2024-14-254-a60-b2-c52" ⟨"60", some "1"⟩ ⟨"25", none⟩,
    Citation.mk "nn-2024-14-254-a60-b2-c107" ⟨"60", some "1"⟩ ⟨"24", none⟩
  ]

theorem citations11Checked :
    (citations11.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations11 = [] := by decide

def citations12 : List Citation := [
    Citation.mk "nn-2024-14-254-a61-b1-c70" ⟨"61", some "1"⟩ ⟨"59", none⟩,
    Citation.mk "nn-2024-14-254-a61-b6-c101" ⟨"61", some "1"⟩ ⟨"53", none⟩,
    Citation.mk "nn-2024-14-254-a64-b2-c148" ⟨"64", some "2"⟩ ⟨"8", none⟩,
    Citation.mk "nn-2024-14-254-a64-b3-c13" ⟨"64", some "3"⟩ ⟨"64", some "2"⟩,
    Citation.mk "nn-2024-14-254-a64-b3-c360" ⟨"64", some "3"⟩ ⟨"8", none⟩,
    Citation.mk "nn-2024-14-254-a65-b8-c18" ⟨"65", some "4"⟩ ⟨"65", some "3"⟩,
    Citation.mk "nn-2024-14-254-a65-b8-c184" ⟨"65", some "4"⟩ ⟨"65", some "1"⟩,
    Citation.mk "nn-2024-14-254-a66-b8-c165" ⟨"66", some "1"⟩ ⟨"39", none⟩
  ]

theorem citations12Checked :
    (citations12.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations12 = [] := by decide

def citations13 : List Citation := [
    Citation.mk "nn-2024-14-254-a66-b13-c239" ⟨"66", some "1"⟩ ⟨"53", none⟩,
    Citation.mk "nn-2024-14-254-a66-b14-c316" ⟨"66", some "1"⟩ ⟨"54", none⟩,
    Citation.mk "nn-2024-14-254-a66-b19-c29" ⟨"66", some "2"⟩ ⟨"66", some "1"⟩,
    Citation.mk "nn-2024-14-254-a67-b2-c18" ⟨"67", some "2"⟩ ⟨"67", some "1"⟩,
    Citation.mk "nn-2024-14-254-a67-b3-c183" ⟨"67", some "3"⟩ ⟨"67", some "1"⟩,
    Citation.mk "nn-2024-14-254-a73-b2-c30" ⟨"73", some "2"⟩ ⟨"73", some "1"⟩,
    Citation.mk "nn-2024-14-254-a74-b1-c218" ⟨"74", some "1"⟩ ⟨"25", none⟩,
    Citation.mk "nn-2024-14-254-a74-b2-c21" ⟨"74", some "2"⟩ ⟨"74", some "1"⟩
  ]

theorem citations13Checked :
    (citations13.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations13 = [] := by decide

def citations14 : List Citation := [
    Citation.mk "nn-2024-14-254-a75-b2-c78" ⟨"75", some "2"⟩ ⟨"75", some "1"⟩,
    Citation.mk "nn-2024-14-254-a75-b3-c48" ⟨"75", some "3"⟩ ⟨"75", some "1"⟩,
    Citation.mk "nn-2024-14-254-a75-b4-c72" ⟨"75", some "4"⟩ ⟨"75", some "1"⟩,
    Citation.mk "nn-2024-14-254-a76-b2-c72" ⟨"76", some "2"⟩ ⟨"76", some "1"⟩,
    Citation.mk "nn-2024-14-254-a77-b5-c15" ⟨"77", some "3"⟩ ⟨"77", some "2"⟩,
    Citation.mk "nn-2024-14-254-a79-b6-c119" ⟨"79", some "1"⟩ ⟨"32", none⟩,
    Citation.mk "nn-2024-14-254-a79-b6-c219" ⟨"79", some "1"⟩ ⟨"30", none⟩,
    Citation.mk "nn-2024-14-254-a80-b3-c15" ⟨"80", some "3"⟩ ⟨"80", some "2"⟩
  ]

theorem citations14Checked :
    (citations14.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations14 = [] := by decide

def citations15 : List Citation := [
    Citation.mk "nn-2024-14-254-a81-b1-c28" ⟨"81", some "1"⟩ ⟨"79", none⟩,
    Citation.mk "nn-2024-14-254-a81-b2-c163" ⟨"81", some "1"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-14-254-a81-b3-c437" ⟨"81", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a81-b4-c71" ⟨"81", some "2"⟩ ⟨"81", some "1"⟩,
    Citation.mk "nn-2024-14-254-a81-b4-c109" ⟨"81", some "2"⟩ ⟨"34", some "7"⟩,
    Citation.mk "nn-2024-14-254-a81-b5-c230" ⟨"81", some "3"⟩ ⟨"79", some "3"⟩,
    Citation.mk "nn-2024-14-254-a82-b2-c57" ⟨"82", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a82-b3-c125" ⟨"82", some "1"⟩ ⟨"24", none⟩
  ]

theorem citations15Checked :
    (citations15.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations15 = [] := by decide

def citations16 : List Citation := [
    Citation.mk "nn-2024-14-254-a82-b4-c87" ⟨"82", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a82-b7-c62" ⟨"82", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a82-b8-c22" ⟨"82", some "2"⟩ ⟨"82", some "1"⟩,
    Citation.mk "nn-2024-14-254-a82-b10-c15" ⟨"82", some "4"⟩ ⟨"82", some "3"⟩,
    Citation.mk "nn-2024-14-254-a83-b1-c30" ⟨"83", some "1"⟩ ⟨"82", none⟩,
    Citation.mk "nn-2024-14-254-a83-b2-c27" ⟨"83", some "2"⟩ ⟨"83", some "1"⟩,
    Citation.mk "nn-2024-14-254-a84-b1-c79" ⟨"84", some "1"⟩ ⟨"82", none⟩,
    Citation.mk "nn-2024-14-254-a84-b3-c126" ⟨"84", some "1"⟩ ⟨"29", none⟩
  ]

theorem citations16Checked :
    (citations16.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations16 = [] := by decide

def citations17 : List Citation := [
    Citation.mk "nn-2024-14-254-a84-b4-c13" ⟨"84", some "2"⟩ ⟨"84", some "1"⟩,
    Citation.mk "nn-2024-14-254-a84-b4-c129" ⟨"84", some "2"⟩ ⟨"82", none⟩,
    Citation.mk "nn-2024-14-254-a84-b5-c13" ⟨"84", some "3"⟩ ⟨"84", some "1"⟩,
    Citation.mk "nn-2024-14-254-a85-b1-c131" ⟨"85", some "1"⟩ ⟨"84", none⟩,
    Citation.mk "nn-2024-14-254-a85-b9-c27" ⟨"85", some "1"⟩ ⟨"29", none⟩,
    Citation.mk "nn-2024-14-254-a85-b14-c214" ⟨"85", some "2"⟩ ⟨"83", none⟩,
    Citation.mk "nn-2024-14-254-a85-b15-c192" ⟨"85", some "2"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a86-b1-c78" ⟨"86", some "1"⟩ ⟨"84", none⟩
  ]

theorem citations17Checked :
    (citations17.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations17 = [] := by decide

def citations18 : List Citation := [
    Citation.mk "nn-2024-14-254-a86-b2-c15" ⟨"86", some "2"⟩ ⟨"86", some "1"⟩,
    Citation.mk "nn-2024-14-254-a88-b3-c15" ⟨"88", some "3"⟩ ⟨"88", some "2"⟩,
    Citation.mk "nn-2024-14-254-a89-b3-c56" ⟨"89", some "3"⟩ ⟨"89", some "2"⟩,
    Citation.mk "nn-2024-14-254-a89-b4-c47" ⟨"89", some "4"⟩ ⟨"89", some "3"⟩,
    Citation.mk "nn-2024-14-254-a90-b1-c56" ⟨"90", none⟩ ⟨"89", none⟩,
    Citation.mk "nn-2024-14-254-a91-b1-c184" ⟨"91", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a92-b2-c18" ⟨"92", some "2"⟩ ⟨"92", some "1"⟩,
    Citation.mk "nn-2024-14-254-a93-b1-c73" ⟨"93", none⟩ ⟨"24", none⟩
  ]

theorem citations18Checked :
    (citations18.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations18 = [] := by decide

def citations19 : List Citation := [
    Citation.mk "nn-2024-14-254-a95-b1-c22" ⟨"95", some "1"⟩ ⟨"94", none⟩,
    Citation.mk "nn-2024-14-254-a95-b10-c102" ⟨"95", some "4"⟩ ⟨"95", some "3"⟩,
    Citation.mk "nn-2024-14-254-a95-b11-c17" ⟨"95", some "5"⟩ ⟨"95", some "4"⟩,
    Citation.mk "nn-2024-14-254-a95-b12-c136" ⟨"95", some "6"⟩ ⟨"14", some "3"⟩,
    Citation.mk "nn-2024-14-254-a97-b1-c29" ⟨"97", some "1"⟩ ⟨"49", none⟩,
    Citation.mk "nn-2024-14-254-a97-b6-c15" ⟨"97", some "4"⟩ ⟨"97", some "2"⟩,
    Citation.mk "nn-2024-14-254-a98-b4-c22" ⟨"98", some "2"⟩ ⟨"98", some "1"⟩,
    Citation.mk "nn-2024-14-254-a99-b1-c79" ⟨"99", some "1"⟩ ⟨"98", none⟩
  ]

theorem citations19Checked :
    (citations19.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations19 = [] := by decide

def citations20 : List Citation := [
    Citation.mk "nn-2024-14-254-a99-b2-c13" ⟨"99", some "2"⟩ ⟨"99", some "1"⟩,
    Citation.mk "nn-2024-14-254-a99-b2-c126" ⟨"99", some "2"⟩ ⟨"98", none⟩,
    Citation.mk "nn-2024-14-254-a101-b2-c127" ⟨"101", some "1"⟩ ⟨"26", none⟩,
    Citation.mk "nn-2024-14-254-a101-b3-c197" ⟨"101", some "1"⟩ ⟨"28", none⟩,
    Citation.mk "nn-2024-14-254-a101-b4-c388" ⟨"101", some "1"⟩ ⟨"29", none⟩,
    Citation.mk "nn-2024-14-254-a101-b5-c111" ⟨"101", some "1"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2024-14-254-a101-b6-c228" ⟨"101", some "1"⟩ ⟨"38", none⟩,
    Citation.mk "nn-2024-14-254-a101-b7-c83" ⟨"101", some "1"⟩ ⟨"34", none⟩
  ]

theorem citations20Checked :
    (citations20.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations20 = [] := by decide

def citations21 : List Citation := [
    Citation.mk "nn-2024-14-254-a101-b8-c154" ⟨"101", some "1"⟩ ⟨"34", none⟩,
    Citation.mk "nn-2024-14-254-a101-b9-c145" ⟨"101", some "1"⟩ ⟨"34", none⟩,
    Citation.mk "nn-2024-14-254-a101-b10-c119" ⟨"101", some "1"⟩ ⟨"68", none⟩,
    Citation.mk "nn-2024-14-254-a101-b12-c157" ⟨"101", some "1"⟩ ⟨"78", none⟩,
    Citation.mk "nn-2024-14-254-a101-b14-c19" ⟨"101", some "2"⟩ ⟨"101", some "1"⟩,
    Citation.mk "nn-2024-14-254-a101-b14-c88" ⟨"101", some "2"⟩ ⟨"29", none⟩,
    Citation.mk "nn-2024-14-254-a101-b15-c127" ⟨"101", some "3"⟩ ⟨"85", none⟩,
    Citation.mk "nn-2024-14-254-a102-b2-c127" ⟨"102", some "1"⟩ ⟨"26", none⟩
  ]

theorem citations21Checked :
    (citations21.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations21 = [] := by decide

def citations22 : List Citation := [
    Citation.mk "nn-2024-14-254-a102-b3-c197" ⟨"102", some "1"⟩ ⟨"28", none⟩,
    Citation.mk "nn-2024-14-254-a102-b4-c388" ⟨"102", some "1"⟩ ⟨"29", none⟩,
    Citation.mk "nn-2024-14-254-a102-b5-c111" ⟨"102", some "1"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2024-14-254-a102-b6-c228" ⟨"102", some "1"⟩ ⟨"38", none⟩,
    Citation.mk "nn-2024-14-254-a102-b7-c87" ⟨"102", some "1"⟩ ⟨"35", none⟩,
    Citation.mk "nn-2024-14-254-a102-b8-c149" ⟨"102", some "1"⟩ ⟨"35", none⟩,
    Citation.mk "nn-2024-14-254-a102-b9-c153" ⟨"102", some "1"⟩ ⟨"34", none⟩,
    Citation.mk "nn-2024-14-254-a102-b10-c118" ⟨"102", some "1"⟩ ⟨"68", none⟩
  ]

theorem citations22Checked :
    (citations22.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations22 = [] := by decide

def citations23 : List Citation := [
    Citation.mk "nn-2024-14-254-a102-b12-c157" ⟨"102", some "1"⟩ ⟨"78", none⟩,
    Citation.mk "nn-2024-14-254-a102-b13-c134" ⟨"102", some "1"⟩ ⟨"82", none⟩,
    Citation.mk "nn-2024-14-254-a102-b14-c19" ⟨"102", some "2"⟩ ⟨"102", some "1"⟩,
    Citation.mk "nn-2024-14-254-a102-b14-c88" ⟨"102", some "2"⟩ ⟨"29", none⟩,
    Citation.mk "nn-2024-14-254-a102-b15-c127" ⟨"102", some "3"⟩ ⟨"85", none⟩,
    Citation.mk "nn-2024-14-254-a103-b2-c240" ⟨"103", some "1"⟩ ⟨"20", none⟩,
    Citation.mk "nn-2024-14-254-a103-b3-c5" ⟨"103", some "1"⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a103-b3-c177" ⟨"103", some "1"⟩ ⟨"23", none⟩
  ]

theorem citations23Checked :
    (citations23.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations23 = [] := by decide

def citations24 : List Citation := [
    Citation.mk "nn-2024-14-254-a103-b4-c19" ⟨"103", some "2"⟩ ⟨"103", some "1"⟩,
    Citation.mk "nn-2024-14-254-a103-b4-c85" ⟨"103", some "2"⟩ ⟨"103", some "1"⟩,
    Citation.mk "nn-2024-14-254-a104-b3-c15" ⟨"104", some "3"⟩ ⟨"104", some "2"⟩,
    Citation.mk "nn-2024-14-254-a104-b4-c15" ⟨"104", some "4"⟩ ⟨"104", some "2"⟩,
    Citation.mk "nn-2024-14-254-a106-b1-c523" ⟨"106", some "1"⟩ ⟨"19", some "1"⟩,
    Citation.mk "nn-2024-14-254-a106-b2-c733" ⟨"106", some "2"⟩ ⟨"19", some "1"⟩,
    Citation.mk "nn-2024-14-254-a108-b1-c208" ⟨"108", none⟩ ⟨"47", some "2"⟩,
    Citation.mk "nn-2024-14-254-a110-b2-c121" ⟨"110", some "2"⟩ ⟨"110", some "1"⟩
  ]

theorem citations24Checked :
    (citations24.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations24 = [] := by decide

def citations25 : List Citation := [
    Citation.mk "nn-2024-14-254-a111-b1-c95" ⟨"111", none⟩ ⟨"22", none⟩,
    Citation.mk "nn-2024-14-254-a112-b1-c55" ⟨"112", none⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-14-254-a112-b1-c158" ⟨"112", none⟩ ⟨"75", some "1"⟩,
    Citation.mk "nn-2024-14-254-a112-b1-c254" ⟨"112", none⟩ ⟨"26", some "5"⟩,
    Citation.mk "nn-2024-14-254-a113-b1-c23" ⟨"113", some "1"⟩ ⟨"24", none⟩,
    Citation.mk "nn-2024-14-254-a113-b2-c55" ⟨"113", some "2"⟩ ⟨"55", none⟩,
    Citation.mk "nn-2024-14-254-a113-b3-c69" ⟨"113", some "3"⟩ ⟨"56", none⟩,
    Citation.mk "nn-2024-14-254-a113-b4-c61" ⟨"113", some "4"⟩ ⟨"58", none⟩
  ]

theorem citations25Checked :
    (citations25.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations25 = [] := by decide

def citations26 : List Citation := [
    Citation.mk "nn-2024-14-254-a113-b5-c60" ⟨"113", some "5"⟩ ⟨"33", some "1"⟩,
    Citation.mk "nn-2024-14-254-a113-b5-c163" ⟨"113", some "5"⟩ ⟨"113", some "1"⟩,
    Citation.mk "nn-2024-14-254-a114-b2-c143" ⟨"114", some "2"⟩ ⟨"114", some "1"⟩,
    Citation.mk "nn-2024-14-254-a114-b4-c133" ⟨"114", some "4"⟩ ⟨"114", some "3"⟩,
    Citation.mk "nn-2024-14-254-a114-b6-c153" ⟨"114", some "6"⟩ ⟨"114", some "5"⟩,
    Citation.mk "nn-2024-14-254-a115-b7-c347" ⟨"115", some "2"⟩ ⟨"113", some "1"⟩
  ]

theorem citations26Checked :
    (citations26.all fun c => resolves CroatianLaw.Gazette.P2024_14_254.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_14_254.articles citations26 = [] := by decide

end CroatianLaw.Scan.P2024_14_254
