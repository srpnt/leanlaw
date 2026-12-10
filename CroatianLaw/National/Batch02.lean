import CroatianLaw.NationalModel

namespace CroatianLaw.National.Batch02

def editions : List Edition := [
  ⟨"2602907", "Zakon o prestanku važenja Zakona o financijskom poslovanju", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/76/1559", "indexed_article_sequence", "0,0", []⟩,
  ⟨"2602908", "Zakon o tehničkoj kulturi", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/76/1549", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2602909", "Zakon o ustanovama", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/76/1548", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2602915", "Zakon o javnom bilježništvu", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/78/1599", "partial_article_sequence", "0,3,3,2,0,3,0,0,0,0,2,0,2,10,4,4,11,7,3,2,5,0,3,7,2,2,3,2,4,5,2,3,5,4,0,4,5,3,6,4,3,3,3,3,6,2,2,3,2,4,3,3,3,7,2,3,0,0,4,2,3,3,2,0,,,2,5,2,2,2,0,0,7,2,3,7,2,2,2,2,2,4,0,3,0,0,0,3,3,2,0,2,2,2,4,3,0,2,2,3,2,0,2,3,0,2,3,5,3,2,0,2,2,0,3,6,5,0,0,0,7,6,0,2,6,2,5,6,4,7,4,8,3,4,0,0,0,0,8,5,0,7,3,5,2,5,0,3,3,0,5,4,6,4,0,3,2,0,0,0,2,0,0,2,3,0,0,5,5,2,2,2,2,0,0", []⟩,
  ⟨"2602981", "Zakon o posebnoj pristojbi na uvezenu robu", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/94/1806", "indexed_article_sequence", "0,0,0,0,0,0", []⟩,
  ⟨"2602982", "Zakon o prihvaćanju članstva Republike Hrvatske u Inter-američkoj banci za razvoj", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/94/1805", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2602985", "Zakon o dodjeljivanju stalnih novčanih nadoknada zaslužnim osobama", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/96/1882", "indexed_article_sequence", "0,0,0,0,0,0,0,0", []⟩,
  ⟨"2602988", "Zakon o državnim maticama", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/96/1878", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2602989", "Zakon o isplati mirovina korisnicima koji su mirovinu ostvarili u republikama bivše Socijalističke Federativne Republike Jugoslavije", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/96/1886", "indexed_article_sequence", "0,0,0,0,0,0,0", []⟩,
  ⟨"2602992", "Zakon o statusu prognanika i izbjeglica", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/96/1879", "partial_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603034", "Zakon o načinu i uvjetima podmirivanja obveza po kreditima međunarodnih financijskih organizacija odobrenim korisnicima iz Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/106/2031", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603035", "Zakon o načinu likvidacije poslovanja glavnih filijala Jugobanke d.d. Beograd koje su poslovale na teritoriju Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/106/2032", "indexed_article_sequence", "0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603037", "Zakon o prekidu prekršajnog postupka u predmetima po propisima o deviznom poslovanju koje je preuzela Republika Hrvatska", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/106/2034", "indexed_article_sequence", "0,0,0,0", []⟩,
  ⟨"2603038", "Zakon o pretvaranju deviznih depozita građana u javni dug Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/106/2028", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603085", "Zakon o trgovačkim društvima", "https://narodne-novine.nn.hr/eli/sluzbeni/1993/111/2133", "article_sequence_needs_review", "", []⟩,
  ⟨"2603157", "Zakon o Hrvatskom autoklubu", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/2/12", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603205", "Zakon o ništavnosti određenih vrsta ugovora o osiguranju i ugovora o kreditu", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/9/160", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603206", "Zakon o odvjetništvu", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/9/157", "indexed_article_sequence", "0,0,0,2,5,0,2,0,3,2,2,0,2,0,0,0,6,2,3,2,0,3,4,0,4,0,2,2,2,2,3,5,0,0,0,2,2,2,4,2,3,3,3,11,0,2,0,0,3,0,2,3,2,3,3,0,2,2,0,4,3,2,2,3,3,2,0,2,6,2,5,4,0,0,0,0,0,2,3,0,0,0,0,2,3,0,0,0", []⟩,
  ⟨"2603227", "Zakon o Hrvatskom domovinskom fondu", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/11/202", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603353", "Zakon o zabrani raspolaganja i preuzimanju sredstava određenih pravnih osoba na teritoriju Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/29/509", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603678", "Zakon o javnobilježničkim pristojbama", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/72/1249", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603679", "Zakon o prestanku važenja Zakona o radu organa koji postupaju po predstavkama i prijedlozima", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/72/1252", "indexed_article_sequence", "0,0", []⟩,
  ⟨"2603684", "Zakon o čeku", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/74/1288", "indexed_article_sequence", "0,1,1,1,1,0,1,1,0,1,1,1,0,1,1,1,1,1,1,1,1,1,0,0,1,1,1,0,1,0", []⟩,
  ⟨"2603687", "Zakon o mjenici", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/74/1287", "indexed_some_paragraphs_omitted", "0,4,3,0,3,2,0,0,0,4,3,2,2,2,2,2,3,2,2,0,4,3,2,2,2,2,0,2,2,4,3,2,0,2,5,4,2,3,3,5,0,0,6,7,3,4,2,0,2,0,3,3,6,4,3,0,2,3,2,0,2,3,3,2,2,3,3,0,0,4,3,0,3,0,0,3,2,3,0,0,0,2,0,0,3,5,2,2,0,6,2,3,0,2,2,0,2,2,2,0,0,3,0,3,2,3,0,0,0,4,3,2,2,2,0", []⟩,
  ⟨"2603829", "Zakon o Nacionalnoj klasifikaciji djelatnosti", "https://narodne-novine.nn.hr/eli/sluzbeni/1994/98/1719", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2603833", "Zakon o sudskom registru", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/1/1", "partial_article_sequence", "0,12,8,6,0,2,2,2,3,0,0,3,2,2,3,5,3,4,2,2,0,2,2,3,2,0,0,0,0,0,2,0,0,3,0,2,0,0,4,6,4,0,3,2,5,3,0,2,4,0,4,2,0,2,7,0,,2,3,3,0,2,5,1,0,4,0,2,2,3,3,0,1,2,,0,3,3,0,0,4,2,0,0,0,1,0,0,0,0", []⟩,
  ⟨"2603875", "Zakon o zaštiti poduzeća i drugih pravnih osoba sa privremeno zaposjednutih područja Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/9/124", "indexed_article_sequence", "0,0,0,0,0", []⟩,
  ⟨"2603937", "Zakon o odlikovanjima i priznanjima Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/20/377", "partial_article_sequence", "0,0,0,,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604028", "Zakon o državnom pečatu Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/33/646", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604032", "Zakon o pečatima i žigovima s grbom Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/33/647", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604175", "Zakon o sanaciji određenih poduzeća", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/56/1077", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604214", "Zakon o raspuštanju Zastupničkog doma Sabora Republike Hrvatske", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/68/1195", "no_article_headings", "", []⟩,
  ⟨"2604216", "Zakon o izbornim jedinicama za izbor članova predstavničkih tijela novoustrojenih jedinica lokalne samouprave i uprave na području Zagrebačke županije", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/69/1202", "indexed_article_sequence", "0,0,0,0,0,0", []⟩,
  ⟨"2604430", "Zakon o hrvatskim državnim nagradama za znanost", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/108/1779", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604438", "Zakon o zapaljivim tekućinama i plinovima", "https://narodne-novine.nn.hr/eli/sluzbeni/1995/108/1778", "indexed_article_sequence", "0,0,0,2,6,3,5,3,8,2,8,0,3,0,2,0,0,4,2,2,2,3,2,0,2,0,0,0", []⟩,
  ⟨"2604501", "Zakon o Jadroliniji, Rijeka", "https://narodne-novine.nn.hr/eli/sluzbeni/1996/11/155", "indexed_article_sequence", "6,2,3,0,3,2,0,4,5,3,3,9,6,3,8,2,6,3,2,3,2,0,0,0,0", []⟩,
  ⟨"2604581", "Zakon o istražnim povjerenstvima", "https://narodne-novine.nn.hr/eli/sluzbeni/1996/24/430", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604583", "Zakon o obnovi", "https://narodne-novine.nn.hr/eli/sluzbeni/1996/24/428", "indexed_some_paragraphs_omitted", "0,2,3,3,0,0,0,0,2,2,0,3,2,2,3,6,5,0,2,4,0,3,3,2,2,0,2,2,0,2,0,0,2,2,0,2,2,3,6,3,4,2,3,4,3,0,5,2,2,3,0,0,0,0,3,2,0,3,3,5,0,0,3,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604619", "Zakon o sklapanju i izvršavanju međunarodnih ugovora", "https://narodne-novine.nn.hr/eli/sluzbeni/1996/28/542", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩,
  ⟨"2604646", "Ustavni zakon o suradnji Republike Hrvatske s Međunarodnim kaznenim sudom", "https://narodne-novine.nn.hr/eli/sluzbeni/1996/32/654", "indexed_article_sequence", "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", []⟩]

theorem edition_count : editions.length = 40 := by decide

end CroatianLaw.National.Batch02
