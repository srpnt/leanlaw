import raw from '../data/site.json';
import { STRUCTURE, LATER } from './labels';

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
