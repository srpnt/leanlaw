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
      tag: { hr: fam.hr, en: fam.en, tone: 'open' }, reason: f.reason, context: f.context, evidence: [] });
  }
  return out;
};
export const confirmedCount = () => items('hr').filter((i) => i.confirmed).length;
