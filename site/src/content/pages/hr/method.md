---
eyebrow: Metodologija
title: Kako radi provjera.legal
description: Od službene objave do provjere u Leanu — svaki korak, što dokazuje i gdje su granice.
---

Projekt ima jednostavan cilj: za svaki zakon objavljen u Narodnim novinama od 1990. znati **odakle potječe, vrijedi li danas i upućuje li na odredbe koje stvarno postoje** — i to tako da svatko može ponoviti provjeru.

> Brojevi na ovoj stranici namjerno su izostavljeni. Aktualne vrijednosti nalaze se na stranici [Podaci](../podaci/) i izračunavaju se iz istog izdanja podataka.

## 1. Izvori

- **Narodne novine** — godišnja kazala službenog dijela, međunarodni ugovori i izvorni HTML ili PDF svake objave.
- **Središnji katalog službenih dokumenata RH** — državni zapis o statusu propisa (važeći, prestao važiti) i vezama „Izmjene/dopune“.
- **Povijesni izvori** — službeni listovi bivše države za zakone preuzete 1991.

Svaka preuzeta datoteka pohranjena je sa SHA-256 sažetkom, pa se može dokazati da je provjera provedena na upravo tim bajtovima.

## 2. Popis zapisa

Popis spaja kazala, katalog i povijesne izvore u jedan zapis po objavi: zakone, izmjene, ispravke, odluke Ustavnog suda i povijesna izdanja. Više zapisa može se odnositi na isti zakon.

## 3. Status na dan presjeka

Za svaki zapis bilježi se dokaz o statusu na dan presjeka: oznaka iz kataloga, odredba o stupanju na snagu ili prestanku, odluka Ustavnog suda. Gdje dokaz nije jednoznačan, zapis ide u **red za pravni pregled** s pitanjem koje treba razriješiti.

## 4. Indeks članaka i stavaka

Iz izvorne objave izvlači se popis članaka i izričito označenih stavaka — „(1)“, „(2)“ i tako dalje. Stariji zakoni često nemaju brojeve stavaka, pa se njihovi stavci ne mogu automatski prebrojati.

## 5. Prepoznavanje upućivanja

Pravila prepoznaju izraze poput „iz stavka 2. ovoga članka“ ili „članka 14. ovoga Zakona“. Jednoznačna upućivanja idu na provjeru. Rasponi, upućivanja na druge propise i izrazi nejasnog odredišta **ostavljaju se po strani**: ne nagađa se kamo vode.

## 6. Provjera u Leanu

[Lean](https://lean-lang.org) je dokazni sustav: program koji provjerava matematičke dokaze. Ovdje dobiva indeks članaka i stavaka te popis upućivanja i za svako upućivanje provjerava postoji li cilj. Lean je strog: provjera prolazi samo ako je svaka tvrdnja točna, bez iznimaka i bez „otprilike“.

Za svako izdanje zakona jedan teorem navodi **točan popis** upućivanja čiji cilj nije u indeksu. Ako popisu nedostaje jedno upućivanje ili je jedno suvišno, projekt se ne može izgraditi. Teoreme provjerava sama jezgra Leana (`decide +kernel`), bez prečaca i bez dodatnih aksioma, a to se provjerava pri svakoj promjeni.

## 7. Provjere teksta

Uz upućivanja, cijeli tekst prolazi kroz jednostavne strojne provjere:

- **nemogući datumi** („31. travnja“, „29. veljače 2023.“) u svim objavama službenog dijela;
- **ponovljene riječi** („na na“) u zakonima;
- **rokovi koji su istekli prije objave**: zakon nekome nalaže obvezu do datuma koji je već prošao kad je zakon objavljen;
- **važeći zakoni koji citiraju zakon koji više ne važi**, s datumom prestanka.

Svaki je kandidat pročitan i ocijenjen, uz obrazloženje. Objavljuju se samo potvrđeni nalazi. Kalendar i usporedba datuma dokazani su teoremom; propisuje li rečenica doista obvezu, utvrđuje se čitanjem. Zato svaki nalaz nosi oznaku kako je utvrđen: **dokazano u Leanu**, **strojno pronađeno** ili **potvrđeno čitanjem**.

## 8. Ručni pregled

Mjesta na kojima cilj nije pronađen pregledavaju se uz izvorni tekst i kasnije izmjene. Bilježi se struktura izvornika, vjerojatno odredište i je li zakonodavac poslije ispravio uputu.

## 9. Granice

Lean provjerava ono što dobije. **Ne provjerava** je li indeks točno izvučen iz HTML-a ili skeniranog PDF-a, kako su prepoznata upućivanja niti je li zakon na snazi — za to služe skripte i dokumentirane pravne ocjene. Pregled u nastavku točno navodi što je dokazano.

## 10. Što slijedi

- **Provjereno izvlačenje:** indeks članaka i stavaka izveden ili provjeren u Leanu izravno iz izvorne objave.
- **Verzije kroz vrijeme:** strojno provjerljiv odgovor na pitanje „koji je tekst vrijedio na dan D“.
- **Sadržaj odabranih zakona:** formalni zapis pravila (rokovi, uvjeti) za uži skup propisa.
- **Procjena ukupne učestalosti:** dva čitatelja neovisno čitaju isti slučajni uzorak od 200 stavaka. Udio stavaka s pogreškom, s intervalom pouzdanosti, pokazuje koliko pogrešaka strojne provjere propuštaju.
