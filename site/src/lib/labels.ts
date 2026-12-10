import type { Lang } from '../i18n';

/** Five public groups for the ~29 evidence classes. Display simplification — say so on the page. */
export const GROUPS = {
  inforce: { color: 'var(--c-green)', hr: 'Važeći', en: 'In force' },
  open:    { color: 'var(--c-amber)', hr: 'Djelomično / otvoreno', en: 'Partial / open' },
  ceased:  { color: 'var(--c-grey)',  hr: 'Prestali važiti', en: 'No longer in force' },
  change:  { color: 'var(--c-sky)',   hr: 'Izmjene i izdanja', en: 'Amendments & editions' },
  other:   { color: 'var(--c-sand)',  hr: 'Ostalo', en: 'Other' },
} as const;
export type Group = keyof typeof GROUPS;
export const GROUP_ORDER: Group[] = ['inforce', 'open', 'ceased', 'change', 'other'];

// English names are the source repo's own; Croatian is ours.
const CLASSES: Record<string, [Group, string]> = {
  'Catalogue cessation or inactive status': ['ceased', 'Katalog: prestanak ili neaktivan status'],
  'Change publication; consult its own provisions': ['change', 'Objava izmjena — vidjeti njezine odredbe'],
  'Listed current with commencement or adoption evidence': ['inforce', 'Važeći, s dokazom stupanja na snagu'],
  'Partial or conditional scope': ['open', 'Djelomična ili uvjetna primjena'],
  'Edition, correction or publication pointer': ['change', 'Izdanje, ispravak ili uputa na objavu'],
  'Documented repeal or expiry': ['ceased', 'Dokumentirano ukidanje ili istek'],
  'Transitional or historical application': ['open', 'Prijelazna ili povijesna primjena'],
  'Court record or parliamentary standing orders': ['other', 'Sudski zapis ili poslovnik Sabora'],
  'Commencement evidenced; continuing force open': ['open', 'Stupio na snagu; daljnje važenje otvoreno'],
  'Interpretation, correction or edition': ['change', 'Tumačenje, ispravak ili izdanje'],
  'Related document': ['change', 'Povezani dokument'],
  'Statutory adoption repealed or narrowed': ['ceased', 'Preuzimanje ukinuto ili suženo'],
  'Individual status requires review': ['open', 'Status traži pojedinačni pregled'],
  'Earlier budget; identified later or case-specific effects': ['open', 'Raniji proračun; kasniji ili pojedinačni učinci'],
  'Publication annulled by Constitutional Court': ['ceased', 'Ukinuo Ustavni sud'],
  'Other type of instrument': ['other', 'Druga vrsta akta'],
  'Future or unfulfilled commencement': ['open', 'Buduće ili neispunjeno stupanje na snagu'],
  'Separate provision in a change to an older statute': ['change', 'Zasebna odredba u izmjeni starijeg zakona'],
  'Constitutional amendment or founding instrument': ['inforce', 'Promjena Ustava ili temeljni akt'],
  'Documented repeal or supersession': ['ceased', 'Dokumentirano ukidanje ili zamjena'],
  'Listed current; verify commencement': ['inforce', 'Važeći; provjeriti stupanje na snagu'],
  'Historical constitutional transition': ['ceased', 'Povijesni ustavni prijelaz'],
  'In force at cutoff; later repeal scheduled': ['inforce', 'Važeći; kasnije ukidanje zakazano'],
  'Commencement barred and uncommenced statute deleted': ['ceased', 'Nije stupio na snagu i brisan'],
  'Constitution': ['inforce', 'Ustav'],
  'In force as amended': ['inforce', 'Važeći u izmijenjenom obliku'],
  'Levy period ended; formal status open': ['open', 'Razdoblje naplate završilo; formalni status otvoren'],
  "Recorded cessation date is the amendment's commencement": ['change', 'Datum prestanka = početak izmjene'],
  'Statutory repeal following interim suspension': ['ceased', 'Ukinut nakon privremene obustave'],
};
export const classGroup = (c: string): Group => CLASSES[c]?.[0] ?? 'other';
export const className = (c: string, lang: Lang) => (lang === 'hr' ? CLASSES[c]?.[1] : undefined) ?? c;
export const CLASS_TABLE = CLASSES; // shipped to the search page

/** severity 1 = cites a paragraph missing from the original publication (our split — confirm with authors). */
export const STRUCTURE: Record<string, { hr: string; en: string; severity: 0 | 1 }> = {
  jedini_stavak_bez_broja: { hr: 'Cilj ima samo jedan, neoznačen stavak', en: 'Target has a single, unnumbered paragraph', severity: 0 },
  više_neoznačenih_odlomaka: { hr: 'Cilj ima više neoznačenih odlomaka', en: 'Target has several unnumbered paragraphs', severity: 0 },
  naveden_stavak_postoji_točka: { hr: 'Navedeni „stavak“ zapravo je točka', en: 'The cited “paragraph” is actually a point', severity: 0 },
  naveden_drugi_postoji_samo_jedan_stavak: { hr: 'Naveden 2. stavak, a postoji samo jedan', en: 'Cites paragraph 2; only one exists', severity: 1 },
  broj_izvan_niza_označenih_stavaka: { hr: 'Broj veći od zadnjeg označenog stavka', en: 'Number exceeds the last numbered paragraph', severity: 1 },
};
export const LATER: Record<string, { hr: string; en: string; tone: 'fixed' | 'gone' | 'open' }> = {
  izričito_promijenjena_uputa: { hr: 'Zakonodavac kasnije ispravio uputu', en: 'Legislator later corrected it', tone: 'fixed' },
  izvorna_odredba_brisana: { hr: 'Odredba s uputom kasnije brisana', en: 'Citing provision later deleted', tone: 'gone' },
  prestao_važiti_osnovni_zakon: { hr: 'Zakon prestao važiti', en: 'Law no longer in force', tone: 'gone' },
  ciljni_stavak_dodan_pa_ponovno_izmijenjen: { hr: 'Ciljni stavak dodan naknadno', en: 'Target paragraph added later', tone: 'fixed' },
  bez_utvrđene_izravne_promjene_u_pregledanim_objavama: { hr: 'Nije ispravljeno u pregledanim izmjenama', en: 'Not corrected in reviewed amendments', tone: 'open' },
};
export const DISPOSITION: Record<string, { hr: string; en: string }> = {
  catalogue_indicates_active: { hr: 'važeći', en: 'in force' },
  published_partial_cessation_clause: { hr: 'dio odredaba prestao', en: 'some provisions ceased' },
  excluded_repealed: { hr: 'ukinut', en: 'repealed' },
  partial_application_supported: { hr: 'djelomična primjena', en: 'partial application' },
};

export const FAMILY = {
  reference: { hr: 'Upućivanje na nepostojeći stavak', en: 'Reference to a missing paragraph', short: { hr: 'Upućivanja', en: 'References' } },
  date: { hr: 'Nemoguć datum', en: 'Impossible date', short: { hr: 'Datumi', en: 'Dates' } },
  wording: { hr: 'Ponovljena riječ', en: 'Repeated word', short: { hr: 'Riječi', en: 'Wording' } },
  deadline: { hr: 'Rok istekao prije objave', en: 'Deadline past at publication', short: { hr: 'Rokovi', en: 'Deadlines' } },
} as const;

/** How a finding is known (after lean-us-law): proved by a Lean theorem, found mechanically, or by reading. */
export const TIER = {
  proved: { hr: 'Dokazano u Leanu', en: 'Proved in Lean', color: 'var(--c-green)',
    hrLong: 'Nalaz utvrđuje teorem u Leanu, na temelju indeksa ili kalendara.', enLong: 'A Lean theorem decides the finding from the index or the calendar.' },
  mechanical: { hr: 'Strojno pronađeno', en: 'Found mechanically', color: 'var(--c-amber)',
    hrLong: 'Pronađeno strojnim pravilom; svaki je kandidat pročitan.', enLong: 'Found by a text rule; every candidate read.' },
  reading: { hr: 'Potvrđeno čitanjem', en: 'Confirmed by reading', color: 'var(--c-blue)',
    hrLong: 'Ključni dio nalaza ovisi o čitanju odredbe.', enLong: 'The key part of the finding depends on reading the provision.' },
} as const;
