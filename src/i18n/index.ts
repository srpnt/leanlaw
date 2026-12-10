import hr from './hr';
import en from './en';

export const LANGS = ['hr', 'en'] as const;
export type Lang = (typeof LANGS)[number];
export const DEFAULT_LANG: Lang = 'hr';

const DICT = { hr, en } as const;
export const t = (lang: Lang) => DICT[lang];

/** One key per page. Paths are localized; the language switch maps page → page. */
export const ROUTES = {
  home:     { hr: '/',              en: '/en/' },
  data:     { hr: '/podaci/',       en: '/en/data/' },
  findings: { hr: '/nalazi/',       en: '/en/findings/' },
  search:   { hr: '/pretraga/',     en: '/en/search/' },
  method:   { hr: '/metodologija/', en: '/en/method/' },
  faq:      { hr: '/pitanja/',      en: '/en/faq/' },
  about:    { hr: '/o-projektu/',   en: '/en/about/' },
  corrections: { hr: '/ispravci/', en: '/en/corrections/' },
  downloads: { hr: '/preuzimanja/', en: '/en/downloads/' },
} as const;
export type RouteKey = keyof typeof ROUTES;
export const NAV: RouteKey[] = ['data', 'findings', 'search', 'method', 'faq', 'about'];
export const FOOTER_NAV: RouteKey[] = [...NAV, 'corrections', 'downloads'];

/** Prefix the deploy base (GitHub Pages project sites live under /<repo>/). */
export const url = (path: string) => (import.meta.env.BASE_URL.replace(/\/$/, '') + path).replace(/\/\//g, '/');
export const route = (key: RouteKey, lang: Lang) => url(ROUTES[key][lang]);

export const fmt = (n: number, lang: Lang) => n.toLocaleString(lang === 'hr' ? 'hr-HR' : 'en-GB');
export const fmtDate = (iso: string, lang: Lang) =>
  new Date(iso).toLocaleDateString(lang === 'hr' ? 'hr-HR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
