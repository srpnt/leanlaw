import type { Lang } from '../i18n';
import { t } from '../i18n';
import type { funnel as F } from './data';

export const funnelSteps = (f: NonNullable<typeof F>, lang: Lang) => {
  const l = t(lang).data.funnel;
  return [
    { n: f.found, label: l.found, level: 0, color: '#3d4350' },
    { n: f.deferred, label: l.deferred, level: 1, color: '#b8bcc4' },
    { n: f.checked, label: l.checked, level: 1, color: 'var(--c-blue)' },
    { n: f.present, label: l.present, level: 2, color: 'var(--c-green)' },
    { n: f.flagged, label: l.flagged, level: 2, color: 'var(--c-amber)' },
    { n: f.layout, label: l.layout, level: 3, color: '#d8c69a' },
    { n: f.reviewed, label: l.reviewed, level: 3, color: '#8a6d3b' },
    { n: f.missing, label: l.missing, level: 4, color: 'var(--c-red)', strong: true },
    { n: f.resolved, label: l.resolved, level: 5, color: 'var(--c-green)' },
  ];
};
