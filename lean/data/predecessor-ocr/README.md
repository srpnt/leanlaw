# Prijepisi starijih službenih glasila za pravni pregled

U [kazalu stranica](pages.tsv) pronađite naslov ili identifikator propisa i otvorite poveznicu na odgovarajuću stranicu izvornog PDF-a. Prijepis u mapi [texts](texts) možete pretražiti i kad izvorni PDF nema tekstualni sloj. Svaki je prijepis podijeljen po stvarnim stranicama PDF-a. Objavljene oznake stranica glasila mogu se razlikovati od rednog broja stranice u PDF-u.

Zbirka obuhvaća 174 stranice iz 38 PDF-ova. U državnom je katalogu 21 zapis povezan sa starijim izdanjima Narodnih novina, 15 sa Službenim listom SFRJ, a dva sa Službenim listom FNRJ. [Popis izvornika i prijepisa s kontrolnim sažecima](index.json)

Strojni prijepis obuhvaća sve što je otisnuto na stranici. Novinske stranice često sadržavaju i početak ili završetak drugog propisa. Dvostupačni slog može poremetiti redoslijed odlomaka, a izblijedjele znamenke i dijakritički znakovi mogu biti pogrešno prepoznati. Prije uporabe oznake članka ili navoda provjerite izvornu stranicu. Ocjena OCR-a u kazalu interna je procjena alata. Sadržaj prijepisa nije unesen u provjereni Lean indeks.

## Tri usporedbe s izvornom slikom

| Propis i mjesto | Što se vidi u preslici i prijepisu |
|---|---|
| [Propis o cijepljenju protiv rubeole, PDF str. 1](https://sredisnjikatalogrh.gov.hr/indigo/srce-arhiva/18/18255/www.hidra.hr/hidrarad/pobirac-upload/CD-1947-2000/024782.pdf#page=1) | U desnom stupcu vidljive su oznake prva dva članka. OCR je prvi naslov prenio kao „Clan 1.”, a drugi kao „Član 2.”. Ista stranica sadržava i završetak prethodnog propisa. |
| [Zakon o grobljima boraca, PDF str. 1](https://sredisnjikatalogrh.gov.hr/indigo/srce-arhiva/18/18255/www.hidra.hr/hidrarad/pobirac-upload/CD-1947-2000/024396.pdf#page=1) | U lijevom stupcu ispod prvog članka nalazi se naslov „Član 2.”. Ta se oznaka podudara s prijepisom. Pri vrhu stranice OCR je spojio dijelove redaka iz dvaju stupaca. |
| [Zakon o parničnom postupku, PDF str. 1](https://sredisnjikatalogrh.gov.hr/indigo/srce-arhiva/18/18255/www.hidra.hr/hidrarad/pobirac-upload/CD-1947-2000/024036.pdf#page=1) | U donjem dijelu desnog stupca naslov „OSNOVNE ODREDBE” i oznaka „Član 1.” podudaraju se s prijepisom. U lijevom je stupcu odredba drugog propisa. |

## Reproduction

The source ZIP and [national source manifest](../statutes/manifest.json) identify the original PDF bytes by SHA-256. The renderer uses pypdfium2 5.13.0 and Pillow 13.0.0 to render each physical page in grayscale at up to 200 dpi, limited to 2,700 pixels on the longest side. Tesseract.js 7.0.0 runs one CPU WebAssembly worker with automatic page layout and the Croatian LSTM language model. The program checks the model digest before use. [Pinned Croatian language model](https://github.com/tesseract-ocr/tessdata_fast/blob/87416418657359cb625c412a48b6e1d6d41c29bd/hrv.traineddata)

With the project's archive PDF cache, run these commands from the project directory. Put the model in `MODEL_DIR/hrv.traineddata`. Ensure Node can resolve `tesseract.js`.

```sh
python tools/render_predecessor_scans.py CACHE IMAGE_DIR
node tools/ocr_predecessors.cjs IMAGE_DIR MODEL_DIR DRAFT_DIR
python tools/package_predecessor_ocr.py IMAGE_DIR DRAFT_DIR
```
