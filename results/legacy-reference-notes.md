# Upute u starijim izvornim objavama

Provjera obuhvaća 454 izdanja od 473 koja su ostala za pregled nakon prve provjere formata. Za svako uključeno izdanje provjereni su identifikator ELI, SHA-256 pohranjene datoteke, potpuni redoslijed članaka i izričito označenih stavaka, završna odredba o stupanju na snagu te potpis Sabora. Popis s razlogom za svako od 19 izostavljenih izdanja nalazi se u [pregledu obuhvata](legacy-reference-coverage.json).

Od 18.134 upućivanja koja navode ovaj zakon ili ovaj članak, 16.722 imaju izričito označeno odredište. Za preostalih 1.412 dostupan je [radni list s mjestom upućivanja i početkom ciljnog članka](legacy-reference-review.tsv). U 1.408 slučajeva članak postoji, ali u izvornom HTML-u nema oznaka stavaka u obliku (1), (2) i tako dalje. Stavke tada treba brojiti u izvornoj objavi. Jedan prikazani blok može biti naslov sljedećeg članka, redak popisa ili dio duljeg stavka.

## Četiri upućivanja izvan izričito označenog niza

| Izvorna odredba | Što piše u izvornoj objavi | Provjerena naknadna objava |
|---|---|---|
| Zakon o stambenoj štednji i državnom poticanju stambene štednje, čl. 27. st. 1. t. 3. | Uputa glasi na čl. 15. st. 3., a taj članak ima dva stavka. | Službenim je ispravkom uputa promijenjena u čl. 16. st. 3. [Izvorna objava NN 109/1997](https://narodne-novine.nn.hr/eli/sluzbeni/1997/109/1660) · [Ispravak NN 117/1997](https://narodne-novine.nn.hr/clanci/sluzbeni/full/1997_11_117_1748.html) |
| Zakon o kaznenom postupku, čl. 399. st. 2. | Uputa glasi na čl. 457. st. 5., a taj članak ima tri stavka. | Člankom 155. izmjena iz 2002. brisan je čl. 399. st. 2. Uputa se odnosi na izdanje ZKP-a iz 1997. [Izvorna objava NN 110/1997](https://narodne-novine.nn.hr/eli/sluzbeni/1997/110/1669) · [Izmjene NN 58/2002](https://narodne-novine.nn.hr/eli/sluzbeni/2002/58/1059) |
| Zakon o dobrovoljnim mirovinskim fondovima, čl. 21. st. 4. | Uputa glasi na st. 5. istog članka, koji završava st. 4. | Člankom 15. izmjena iz 2018. broj 5 zamijenjen je brojem 1. [Izvorna objava NN 19/2014](https://narodne-novine.nn.hr/eli/sluzbeni/2014/19/362) · [Izmjene NN 115/2018](https://narodne-novine.nn.hr/eli/sluzbeni/2018/115/2238) |
| Zakon o vodama, čl. 211. st. 1. t. 3. | Uputa glasi na čl. 210. st. 8., a taj članak završava st. 7. Odredba se odnosi na ukidanje rješenja o ispunjenju posebnih uvjeta. | U pregledanim povezanim izmjenama iz 2021. i 2023. nije pronađen ispravak ove upute. Čl. 14. izmjena iz 2023. mijenja čl. 210. st. 3. Za daljnju stručnu provjeru ostaju ciljana odredba i primjena u konkretnom predmetu. [Izvorna objava NN 66/2019](https://narodne-novine.nn.hr/eli/sluzbeni/2019/66/1285) · [NN 84/2021](https://narodne-novine.nn.hr/eli/sluzbeni/2021/84/1560) · [NN 47/2023](https://narodne-novine.nn.hr/eli/sluzbeni/2023/47/808) |

## Granice provjere

Za 27.877 prepoznatih izraza potrebno je ručno odrediti opseg ili izvor. Tu pripadaju nizovi članaka, upućivanja na druge propise ili njihove dijelove, citati i tekst s nejasnim navodnicima. Pretraženi obrasci obuhvaćaju ograničen skup hrvatskih gramatičkih oblika. Dio starijih oblika poput „člana” i „stava” ne ulazi u rezultate. Prilozi nakon potpisa i izmjene poslije izvorne objave zasebne su cjeline. Za zaključak o primjeni odredbe na određeni dan treba provjeriti odgovarajuće verzije i prijelazne odredbe.

Ponovljiva provjera iz mape projekta uz arhivu izvornih objava u nadređenoj mapi:

```sh
python tools/scan_legacy_references.py --archive ../croatian-statute-sources.zip --check
python tools/scan_legacy_references.py --lean-input legacy-input.tsv
```
