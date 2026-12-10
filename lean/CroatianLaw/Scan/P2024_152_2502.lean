import CroatianLaw.Gazette

namespace CroatianLaw.Scan.P2024_152_2502

def citations1 : List Citation := [
    Citation.mk "nn-2024-152-2502-a6-b2-c60" ⟨"6", some "2"⟩ ⟨"6", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a6-b3-c72" ⟨"6", some "3"⟩ ⟨"6", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a8-b2-c123" ⟨"8", some "2"⟩ ⟨"16", none⟩,
    Citation.mk "nn-2024-152-2502-a10-b4-c18" ⟨"10", some "4"⟩ ⟨"10", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a10-b5-c23" ⟨"10", some "5"⟩ ⟨"10", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a12-b5-c18" ⟨"12", some "5"⟩ ⟨"12", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a12-b6-c74" ⟨"12", some "6"⟩ ⟨"12", some "5"⟩,
    Citation.mk "nn-2024-152-2502-a13-b2-c17" ⟨"13", some "2"⟩ ⟨"13", some "1"⟩
  ]

theorem citations1Checked :
    (citations1.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations1 = [] := by decide

def citations2 : List Citation := [
    Citation.mk "nn-2024-152-2502-a14-b4-c15" ⟨"14", some "4"⟩ ⟨"14", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a16-b4-c17" ⟨"16", some "2"⟩ ⟨"16", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a17-b2-c36" ⟨"17", some "2"⟩ ⟨"17", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a17-b3-c14" ⟨"17", some "3"⟩ ⟨"17", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a20-b3-c15" ⟨"20", some "3"⟩ ⟨"20", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a20-b5-c15" ⟨"20", some "5"⟩ ⟨"20", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a21-b9-c18" ⟨"21", some "4"⟩ ⟨"21", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a22-b11-c18" ⟨"22", some "6"⟩ ⟨"22", some "5"⟩
  ]

theorem citations2Checked :
    (citations2.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations2 = [] := by decide

def citations3 : List Citation := [
    Citation.mk "nn-2024-152-2502-a25-b17-c17" ⟨"25", some "7"⟩ ⟨"25", some "6"⟩,
    Citation.mk "nn-2024-152-2502-a26-b6-c34" ⟨"26", some "3"⟩ ⟨"26", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a26-b8-c27" ⟨"26", some "5"⟩ ⟨"26", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a26-b10-c49" ⟨"26", some "7"⟩ ⟨"26", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a26-b11-c56" ⟨"26", some "8"⟩ ⟨"26", some "7"⟩,
    Citation.mk "nn-2024-152-2502-a26-b12-c456" ⟨"26", some "9"⟩ ⟨"26", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a26-b12-c572" ⟨"26", some "9"⟩ ⟨"26", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a26-b13-c18" ⟨"26", some "10"⟩ ⟨"26", some "9"⟩
  ]

theorem citations3Checked :
    (citations3.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations3 = [] := by decide

def citations4 : List Citation := [
    Citation.mk "nn-2024-152-2502-a26-b14-c45" ⟨"26", some "11"⟩ ⟨"26", some "10"⟩,
    Citation.mk "nn-2024-152-2502-a28-b10-c12" ⟨"28", some "8"⟩ ⟨"28", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a28-b12-c276" ⟨"28", some "10"⟩ ⟨"28", some "9"⟩,
    Citation.mk "nn-2024-152-2502-a29-b2-c16" ⟨"29", some "2"⟩ ⟨"29", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a29-b4-c222" ⟨"29", some "4"⟩ ⟨"29", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a29-b5-c166" ⟨"29", some "5"⟩ ⟨"29", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a29-b5-c311" ⟨"29", some "5"⟩ ⟨"29", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a32-b3-c58" ⟨"32", some "3"⟩ ⟨"32", some "1"⟩
  ]

theorem citations4Checked :
    (citations4.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations4 = [] := by decide

def citations5 : List Citation := [
    Citation.mk "nn-2024-152-2502-a32-b5-c17" ⟨"32", some "5"⟩ ⟨"32", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a32-b6-c52" ⟨"32", some "6"⟩ ⟨"32", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a32-b8-c48" ⟨"32", some "8"⟩ ⟨"32", some "7"⟩,
    Citation.mk "nn-2024-152-2502-a32-b9-c15" ⟨"32", some "9"⟩ ⟨"32", some "7"⟩,
    Citation.mk "nn-2024-152-2502-a32-b10-c33" ⟨"32", some "10"⟩ ⟨"32", some "8"⟩,
    Citation.mk "nn-2024-152-2502-a32-b11-c16" ⟨"32", some "11"⟩ ⟨"32", some "9"⟩,
    Citation.mk "nn-2024-152-2502-a32-b12-c16" ⟨"32", some "12"⟩ ⟨"32", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a32-b13-c16" ⟨"32", some "13"⟩ ⟨"32", some "3"⟩
  ]

theorem citations5Checked :
    (citations5.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations5 = [] := by decide

def citations6 : List Citation := [
    Citation.mk "nn-2024-152-2502-a33-b2-c24" ⟨"33", some "2"⟩ ⟨"33", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a33-b3-c34" ⟨"33", some "3"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a33-b4-c18" ⟨"33", some "4"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a33-b4-c121" ⟨"33", some "4"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a33-b5-c26" ⟨"33", some "5"⟩ ⟨"33", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a33-b6-c18" ⟨"33", some "6"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a34-b2-c41" ⟨"34", some "2"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a34-b3-c116" ⟨"34", some "3"⟩ ⟨"34", some "1"⟩
  ]

theorem citations6Checked :
    (citations6.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations6 = [] := by decide

def citations7 : List Citation := [
    Citation.mk "nn-2024-152-2502-a34-b4-c34" ⟨"34", some "4"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a34-b5-c18" ⟨"34", some "5"⟩ ⟨"34", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a34-b5-c121" ⟨"34", some "5"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a34-b6-c26" ⟨"34", some "6"⟩ ⟨"34", some "5"⟩,
    Citation.mk "nn-2024-152-2502-a34-b7-c18" ⟨"34", some "7"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a35-b2-c128" ⟨"35", some "2"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a35-b3-c34" ⟨"35", some "3"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a35-b4-c18" ⟨"35", some "4"⟩ ⟨"35", some "3"⟩
  ]

theorem citations7Checked :
    (citations7.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations7 = [] := by decide

def citations8 : List Citation := [
    Citation.mk "nn-2024-152-2502-a35-b4-c121" ⟨"35", some "4"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a35-b5-c26" ⟨"35", some "5"⟩ ⟨"35", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a35-b6-c18" ⟨"35", some "6"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a39-b2-c14" ⟨"39", some "2"⟩ ⟨"39", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a39-b29-c16" ⟨"39", some "4"⟩ ⟨"27", none⟩,
    Citation.mk "nn-2024-152-2502-a39-b34-c80" ⟨"39", some "5"⟩ ⟨"26", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a39-b35-c15" ⟨"39", some "6"⟩ ⟨"39", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a39-b36-c15" ⟨"39", some "7"⟩ ⟨"39", some "1"⟩
  ]

theorem citations8Checked :
    (citations8.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations8 = [] := by decide

def citations9 : List Citation := [
    Citation.mk "nn-2024-152-2502-a40-b1-c146" ⟨"40", some "1"⟩ ⟨"37", none⟩,
    Citation.mk "nn-2024-152-2502-a40-b2-c40" ⟨"40", some "2"⟩ ⟨"40", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a40-b3-c81" ⟨"40", some "3"⟩ ⟨"40", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a42-b2-c72" ⟨"42", some "2"⟩ ⟨"42", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a42-b3-c47" ⟨"42", some "3"⟩ ⟨"42", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a42-b18-c76" ⟨"42", some "8"⟩ ⟨"42", some "7"⟩,
    Citation.mk "nn-2024-152-2502-a42-b22-c87" ⟨"42", some "12"⟩ ⟨"42", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a43-b7-c83" ⟨"43", some "4"⟩ ⟨"43", some "3"⟩
  ]

theorem citations9Checked :
    (citations9.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations9 = [] := by decide

def citations10 : List Citation := [
    Citation.mk "nn-2024-152-2502-a43-b8-c64" ⟨"43", some "5"⟩ ⟨"43", some "4"⟩,
    Citation.mk "nn-2024-152-2502-a44-b4-c68" ⟨"44", some "4"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a44-b4-c206" ⟨"44", some "4"⟩ ⟨"44", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a44-b4-c273" ⟨"44", some "4"⟩ ⟨"44", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a44-b15-c79" ⟨"44", some "6"⟩ ⟨"43", none⟩,
    Citation.mk "nn-2024-152-2502-a47-b3-c14" ⟨"47", some "3"⟩ ⟨"47", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a50-b2-c33" ⟨"50", some "2"⟩ ⟨"50", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a50-b3-c29" ⟨"50", some "3"⟩ ⟨"50", some "2"⟩
  ]

theorem citations10Checked :
    (citations10.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations10 = [] := by decide

def citations11 : List Citation := [
    Citation.mk "nn-2024-152-2502-a50-b4-c143" ⟨"50", some "4"⟩ ⟨"50", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a50-b7-c54" ⟨"50", some "7"⟩ ⟨"50", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a50-b8-c23" ⟨"50", some "8"⟩ ⟨"50", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a50-b10-c77" ⟨"50", some "10"⟩ ⟨"49", none⟩,
    Citation.mk "nn-2024-152-2502-a52-b29-c29" ⟨"52", some "2"⟩ ⟨"52", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a53-b1-c22" ⟨"53", some "1"⟩ ⟨"52", none⟩,
    Citation.mk "nn-2024-152-2502-a57-b22-c97" ⟨"57", some "1"⟩ ⟨"67", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a57-b25-c65" ⟨"57", some "2"⟩ ⟨"57", some "1"⟩
  ]

theorem citations11Checked :
    (citations11.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations11 = [] := by decide

def citations12 : List Citation := [
    Citation.mk "nn-2024-152-2502-a57-b27-c28" ⟨"57", some "4"⟩ ⟨"57", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a58-b4-c20" ⟨"58", some "2"⟩ ⟨"58", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a58-b9-c20" ⟨"58", some "4"⟩ ⟨"58", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a58-b11-c160" ⟨"58", some "6"⟩ ⟨"33", some "3"⟩,
    Citation.mk "nn-2024-152-2502-a58-b12-c159" ⟨"58", some "7"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a58-b13-c162" ⟨"58", some "8"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a58-b14-c159" ⟨"58", some "9"⟩ ⟨"34", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a58-b15-c177" ⟨"58", some "10"⟩ ⟨"35", some "1"⟩
  ]

theorem citations12Checked :
    (citations12.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations12 = [] := by decide

def citations13 : List Citation := [
    Citation.mk "nn-2024-152-2502-a58-b16-c160" ⟨"58", some "11"⟩ ⟨"35", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a59-b6-c106" ⟨"59", some "2"⟩ ⟨"59", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a59-b7-c20" ⟨"59", some "3"⟩ ⟨"59", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a61-b2-c214" ⟨"61", some "2"⟩ ⟨"61", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a61-b4-c76" ⟨"61", some "4"⟩ ⟨"61", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a63-b1-c117" ⟨"63", some "1"⟩ ⟨"33", some "2"⟩,
    Citation.mk "nn-2024-152-2502-a63-b2-c132" ⟨"63", some "2"⟩ ⟨"34", none⟩,
    Citation.mk "nn-2024-152-2502-a63-b3-c148" ⟨"63", some "3"⟩ ⟨"35", none⟩
  ]

theorem citations13Checked :
    (citations13.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations13 = [] := by decide

def citations14 : List Citation := [
    Citation.mk "nn-2024-152-2502-a64-b5-c61" ⟨"64", some "5"⟩ ⟨"64", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a66-b2-c26" ⟨"66", some "2"⟩ ⟨"66", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a66-b5-c141" ⟨"66", some "5"⟩ ⟨"10", some "1"⟩,
    Citation.mk "nn-2024-152-2502-a66-b5-c226" ⟨"66", some "5"⟩ ⟨"12", some "1"⟩
  ]

theorem citations14Checked :
    (citations14.all fun c => resolves CroatianLaw.Gazette.P2024_152_2502.articles c.source) = true ∧
    missingTargets CroatianLaw.Gazette.P2024_152_2502.articles citations14 = [] := by decide

end CroatianLaw.Scan.P2024_152_2502
