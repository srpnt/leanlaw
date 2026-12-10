import raw from '../data/site.json';
import { STRUCTURE, LATER, FAMILY } from './labels';

/** Typed access to pipeline output. Every section may be null ("data in preparation"). */
export type Finding = {
  id: string; law: string; eli: string; source: string; target: string; structure: string; later: string;
  reason: string; candidate: string | null; evidence: { url: string; provision: string; note: string }[]; cohort: string;
};
type Site = {
  meta: { sha: string; commitDate: string; cutoff: string; builtAt: string; blob: string; warnings: string[] };
  census: null | { records: number; classes: { name: string; n: number }[]; timeline: { y: number; b: number; c: number; i: number }[] };
  mostAmended: null | { ledgerSize: number; items: { title: string; year: string; n: number; disposition: string; url: string }[] };
  references: null | { internal: { present: number; flagged: number; deferred: number; layoutOnly: number } };
  findings: null | Finding[];
  lean: null | { theorems: number; files: number; toolchain: string };
  counts: null | any;
  textFindings: null | TextFinding[];
  ceased: null | { summary: any; verdicts: Record<string, number>; stale: any[] };
};
export type TextFinding = {
  id: string; family: 'date' | 'wording' | 'deadline'; tier: Tier; law: string; eli: string; documentType: string;
  cohort: string; published: string; article: string; match: string; context: string; reason: string;
};
export type Tier = 'proved' | 'mechanical' | 'reading';
export type Family = 'reference' | 'date' | 'wording' | 'deadline';

/** One row in the unified findings register. `confirmed` = counted as an error; others are reviewed context. */
export type Item = {
  id: string; family: Family; tier: Tier; confirmed: boolean; law: string; eli: string;
  refs: string[]; meta: string; tag: { hr: string; en: string; tone: 'open' | 'fixed' | 'gone' };
  reason: string; context?: string; evidence: { url: string; label: string; note: string }[];
};
export const D = raw as unknown as Site;

export const isMissing = (f: Finding) => (STRUCTURE[f.structure]?.severity ?? 0) === 1;
export const missing = (D.findings ?? []).filter(isMissing);
export const missingResolved = missing.filter((f) => LATER[f.later]?.tone !== 'open').length;

export const funnel = (() => {
  const r = D.references?.internal;
  if (!r || !D.findings) return null;
  const checked = r.present + r.flagged;
  return { found: checked + r.deferred, deferred: r.deferred, checked, present: r.present, flagged: r.flagged,
           layout: r.layoutOnly, reviewed: D.findings.length, missing: missing.length, resolved: missingResolved };
})();

/** Link to a file in the source repo, pinned to the commit the data was built from. */
export const repoFile = (path: string) => D.meta.blob + path;

const evLabel = (e: { url: string; provision: string }) => {
  const m = e.url.match(/eli\/\w+\/(\d{4})\/(\d+)\//);
  const nn = m ? `NN ${m[2]}/${m[1]}` : '';
  return e.provision?.startsWith('NN') ? e.provision : [nn, e.provision].filter(Boolean).join(', ') || 'izvor';
};

/** Croatian wording for the (English) text-check verdict reasons in results/text/judgments.tsv. */
const REASON_HR: Record<string, string> = {
  'the published text contains a date that does not exist': 'Objavljeni tekst sadrži datum koji ne postoji.',
  'same word twice in running text': 'Ista riječ dvaput zaredom.',
  'signature date; corrected by Ispravak NN 22/1994 (eli/sluzbeni/1994/22/394)': 'Datum potpisa; ispravljen Ispravkom u NN 22/1994.',
  'misprint: deadline 31 May 1992 in a law published 31 Dec 1992; corrected by Ispravak NN 14/1993 (in čl. 6 "1992." should read "1993.")':
    'Tiskarska pogreška: rok 31. svibnja 1992. u zakonu objavljenom 31. prosinca 1992. Ispravljeno Ispravkom u NN 14/1993 (u čl. 6. umjesto „1992.” treba stajati „1993.”).',
  'new statute adopted by the Sabor on 3 July 2015 and published 17 July 2015, with a duty due 1 July 2015; no earlier act carries the deadline':
    'Sabor je zakon donio 3. srpnja 2015., a objavljen je 17. srpnja 2015. Obveza je dospijevala 1. srpnja 2015. Nijedan raniji propis ne sadrži taj rok.',
  'amendment adopted 30 June 2017 and published 14 July 2017, rewriting čl. 19 so the minister adopts the regulations by 1 July 2017; no earlier act carries the deadline':
    'Izmjene su donesene 30. lipnja 2017. i objavljene 14. srpnja 2017. Novi čl. 19. nalaže ministru da pravilnike donese do 1. srpnja 2017. Nijedan raniji propis ne sadrži taj rok.',
};

export const items = (lang: 'hr' | 'en'): Item[] => {
  const out: Item[] = [];
  for (const f of D.findings ?? []) {
    const st = STRUCTURE[f.structure], lt = LATER[f.later];
    const tone = isMissing(f) && lt?.tone === 'open' ? 'open' : lt?.tone === 'fixed' ? 'fixed' : 'gone';
    out.push({ id: f.id, family: 'reference', tier: 'proved', confirmed: isMissing(f), law: f.law, eli: f.eli,
      refs: [f.source, f.target], meta: (st?.[lang] ?? f.structure) + (f.candidate ? ` · ${lang === 'hr' ? 'vjerojatno' : 'likely'} ${f.candidate}` : ''),
      tag: lt ? { hr: lt.hr, en: lt.en, tone } : { hr: f.later, en: f.later, tone }, reason: f.reason,
      evidence: f.evidence.map((e) => ({ url: e.url, label: evLabel(e), note: e.note })) });
  }
  for (const f of D.textFindings ?? []) {
    const fam = FAMILY[f.family];
    out.push({ id: f.id, family: f.family, tier: f.tier, confirmed: true, law: f.law, eli: f.eli,
      refs: [f.article ? `čl. ${f.article}.` : '', f.match].filter(Boolean),
      meta: `${f.published ? f.published.slice(0, 4) : ''}${f.cohort === 'other' ? ' · ' + f.documentType : ''}`,
      tag: { hr: fam.hr, en: fam.en, tone: 'open' }, reason: lang === 'hr' ? (REASON_HR[f.reason] ?? f.reason) : f.reason, context: f.context, evidence: [] });
  }
  return out;
};
export const confirmedCount = () => items('hr').filter((i) => i.confirmed).length;
