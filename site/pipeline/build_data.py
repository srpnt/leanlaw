#!/usr/bin/env python3
"""Turn a lean-croatian-law checkout into the JSON the website renders.

    python3 pipeline/build_data.py --repo ../lean-croatian-law

Writes:
    src/data/site.json      aggregates rendered at build time (charts, KPIs, findings)
    public/data/search.json compact rows for client-side search

Each section is built on its own. If the source layout changes and a section fails, it is
written as null with a warning, and the site shows "data in preparation" for it instead of
failing the build. Use --strict in CI once the data is final.
"""
import argparse, csv, gzip, json, pathlib, re, subprocess, sys, traceback
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument('--repo', required=True, type=pathlib.Path)
ap.add_argument('--strict', action='store_true', help='fail on any section error')
args = ap.parse_args()
REPO = args.repo.resolve()

def tsv(p): return list(csv.DictReader(open(REPO / p, encoding='utf-8-sig'), delimiter='\t'))
def jl(p): return [json.loads(l) for l in gzip.open(REPO / p, 'rt', encoding='utf-8')]
def js(p): return json.load(open(REPO / p, encoding='utf-8'))

def git(*a):
    return subprocess.run(['git', '-C', str(REPO), *a], capture_output=True, text=True).stdout.strip()

sections, warnings = {}, []
def section(name):
    def deco(fn):
        try:
            sections[name] = fn()
        except Exception as e:  # noqa: BLE001 - keep the site buildable
            if args.strict: raise
            sections[name] = None
            warnings.append(f'{name}: {type(e).__name__}: {e}')
            traceback.print_exc(limit=1)
        return fn
    return deco

# ---------------------------------------------------------------- census / status
YEAR = re.compile(r'/eli/\w+/(\d{4})/')
CHANGE_TITLE = re.compile(r'izmjen|dopun|ispravak|pročišćen', re.I)

def kind(r):
    """Heuristic publication type. Labelled as inferred on the site."""
    if r['series'] == 'NN-MU': return 'i'      # international treaty ratification
    if r['cutoff_evidence_class'].startswith('Change publication') or CHANGE_TITLE.search(r['title']): return 'c'
    return 'b'                                  # base statute

status_rows = []

@section('census')
def _():
    global status_rows
    status_rows = tsv('data/national/status-at-cutoff.tsv')
    classes = [c for c, _ in Counter(r['cutoff_evidence_class'] for r in status_rows).most_common()]
    counts = Counter(r['cutoff_evidence_class'] for r in status_rows)
    per_year = defaultdict(lambda: {'b': 0, 'c': 0, 'i': 0})
    for r in status_rows:
        m = YEAR.search(r['publication_or_source'])
        if m: per_year[int(m.group(1))][kind(r)] += 1
    return {
        'records': len(status_rows),
        'classes': [{'name': c, 'n': counts[c]} for c in classes],
        'timeline': [{'y': y, **per_year[y]} for y in sorted(per_year) if 1990 <= y],
        'series': Counter(r['series'] for r in status_rows).most_common(),
    }

@section('mostAmended')
def _():
    ledger = tsv('data/national/cutoff-ledger.tsv')
    top = sorted(ledger, key=lambda x: -int(x['amendment_relations'] or 0))[:20]
    return {'ledgerSize': len(ledger),
            'items': [{'title': x['title'], 'year': x['year'], 'n': int(x['amendment_relations']),
                       'disposition': x['disposition'], 'url': x['catalogue_url']} for x in top]}

@section('references')
def _():
    nat = Counter(o['status'] for e in jl('results/national-references.jsonl.gz') for o in e['occurrences'])
    leg = tsv('results/legacy-reference-review.tsv')
    leg_layout = sum(1 for x in leg if not x['target_paragraph_labels'])
    # Present count for the older-layout scan is stated in results/legacy-reference-notes.md.
    notes = (REPO / 'results/legacy-reference-notes.md').read_text(encoding='utf-8')
    num = lambda s: int(s.replace('.', ''))
    m = re.search(r'Od ([\d.]+) upućivanja.*?, ([\d.]+) imaju izričito označeno odredište', notes)
    leg_total, leg_present = (num(m.group(1)), num(m.group(2))) if m else (len(leg) + 16722, 16722)
    m = re.search(r'Za ([\d.]+) prepoznatih izraza potrebno je ručno', notes)
    leg_deferred = num(m.group(1)) if m else 27877
    cross = Counter(i['finding'] for i in jl('results/cross-statute-references.jsonl.gz'))
    return {
        'internal': {'present': nat['present'] + leg_present, 'flagged': nat['missing_paragraph'] + len(leg),
                     'deferred': nat['review'] + leg_deferred, 'layoutOnly': leg_layout},
        'cohorts': {'modern': dict(nat), 'legacy': {'total': leg_total, 'present': leg_present,
                    'flagged': len(leg), 'layoutOnly': leg_layout, 'deferred': leg_deferred}},
        'crossStatute': dict(cross),
    }

LEGACY_FOUR = [  # results/legacy-reference-notes.md, "Četiri upućivanja izvan izričito označenog niza"
    ('Zakon o stambenoj štednji i državnom poticanju stambene štednje', 'https://narodne-novine.nn.hr/eli/sluzbeni/1997/109/1660',
     'čl. 27. st. 1. t. 3.', 'čl. 15. st. 3.', 'Članak 15. ima dva stavka.', 'izričito_promijenjena_uputa',
     [('https://narodne-novine.nn.hr/clanci/sluzbeni/full/1997_11_117_1748.html', 'Ispravak NN 117/1997', 'Uputa promijenjena u čl. 16. st. 3.')]),
    ('Zakon o kaznenom postupku', 'https://narodne-novine.nn.hr/eli/sluzbeni/1997/110/1669',
     'čl. 399. st. 2.', 'čl. 457. st. 5.', 'Članak 457. ima tri stavka.', 'izvorna_odredba_brisana',
     [('https://narodne-novine.nn.hr/eli/sluzbeni/2002/58/1059', 'NN 58/2002, čl. 155.', 'Čl. 399. st. 2. brisan.')]),
    ('Zakon o dobrovoljnim mirovinskim fondovima', 'https://narodne-novine.nn.hr/eli/sluzbeni/2014/19/362',
     'čl. 21. st. 4.', 'čl. 21. st. 5.', 'Članak 21. završava stavkom 4.', 'izričito_promijenjena_uputa',
     [('https://narodne-novine.nn.hr/eli/sluzbeni/2018/115/2238', 'NN 115/2018, čl. 15.', 'Broj 5 zamijenjen brojem 1.')]),
    ('Zakon o vodama', 'https://narodne-novine.nn.hr/eli/sluzbeni/2019/66/1285',
     'čl. 211. st. 1. t. 3.', 'čl. 210. st. 8.', 'Članak 210. završava stavkom 7.', 'bez_utvrđene_izravne_promjene_u_pregledanim_objavama',
     [('https://narodne-novine.nn.hr/eli/sluzbeni/2021/84/1560', 'NN 84/2021', 'Pregledano — ispravak nije pronađen.'),
      ('https://narodne-novine.nn.hr/eli/sluzbeni/2023/47/808', 'NN 47/2023', 'Čl. 14. mijenja čl. 210. st. 3.; uputa nije ispravljena.')]),
]

@section('findings')
def _():
    fu = js('data/national/reference-followup.json')
    titles = {r['izvor']: r['zakon'] for r in tsv('results/provjera-nacionalnih-uputa.tsv')}
    out = []
    for n in fu['nalazi']:
        out.append({
            'id': n['oznaka'], 'law': titles.get(n['eli'], ''), 'eli': n['eli'],
            'source': f"čl. {n['izvorni_članak']}." + (f" st. {n['izvorni_stavak']}." if n['izvorni_stavak'] else ''),
            'target': f"čl. {n['ciljni_članak']}. st. {n['ciljni_stavak']}.",
            'structure': n['struktura_izvornika'], 'later': n['kasniji_nalaz'],
            'reason': n['obrazloženje'], 'candidate': n.get('moguće_odredište'),
            'evidence': [{'url': e['eli'], 'provision': e.get('odredba', ''), 'note': e.get('nalaz', '')}
                         for e in n['dokazi_kasnijeg_nalaza']],
            'cohort': 'modern', 'family': 'reference', 'tier': 'proved'})
    for i, (law, eli, src, tgt, why, later, ev) in enumerate(LEGACY_FOUR):
        out.append({'id': f'legacy-{i}', 'law': law, 'eli': eli, 'source': src, 'target': tgt,
                    'structure': 'broj_izvan_niza_označenih_stavaka', 'later': later, 'reason': why,
                    'candidate': None, 'evidence': [{'url': u, 'provision': p, 'note': f} for u, p, f in ev],
                    'cohort': 'legacy', 'family': 'reference', 'tier': 'proved'})
    return out

def opt_csv(path, delimiter=','):
    f = REPO / path
    return list(csv.DictReader(open(f, encoding='utf-8'), delimiter=delimiter)) if f.exists() else None

@section('counts')
def _():
    f = REPO / 'results/counts.json'
    return json.loads(f.read_text()) if f.exists() else None

@section('textFindings')
def _():
    """Text checks (impossible dates, repeated words, passed deadlines): only rows judged `yes`."""
    judg = {r['id']: r for r in (opt_csv('results/text/judgments.tsv', '\t') or [])}
    out = []
    for cls, family, tier in (('impossible_date', 'date', 'proved'), ('repeated_word', 'wording', 'mechanical'),
                              ('deadline_passed', 'deadline', 'reading')):
        for r in opt_csv(f'results/text/{cls}.csv') or []:
            j = judg.get(r['id'])
            if not j or j['verdict'] != 'yes':
                continue
            out.append({'id': r['id'], 'family': family, 'tier': tier, 'law': r['title'], 'eli': r['eli'],
                        'documentType': r['document_type'], 'cohort': r['cohort'], 'published': r['published'],
                        'article': r['article'], 'match': ' '.join(r['match'].split()), 'context': r['context'],
                        'reason': j['reason']})
    return out

@section('ceased')
def _():
    rows = opt_csv('results/cites-ceased.csv')
    if rows is None:
        return None
    judg = {r['id']: r for r in opt_csv('results/cites-ceased-judgments.tsv', '\t') or []}
    summary = json.loads((REPO / 'results/cites-ceased.json').read_text())
    verdicts = Counter(judg[r['id']]['verdict'] for r in rows if r['id'] in judg)
    stale = [{'id': r['id'], 'law': r['source_title'], 'eli': r['source'], 'article': r['source_article'],
              'target': r['target_title'], 'targetEli': r['target'], 'ceased': r['target_ceased'],
              'years': r['years_broken'], 'reason': judg[r['id']]['reason']}
             for r in rows if judg.get(r['id'], {}).get('verdict') == 'stale_candidate']
    return {'summary': summary, 'verdicts': dict(verdicts), 'stale': stale}

@section('lean')
def _():
    files = [p for p in REPO.rglob('*.lean') if '.lake' not in p.parts]
    return {'theorems': sum(len(re.findall(r'^theorem ', p.read_text(encoding='utf-8'), re.M)) for p in files),
            'files': len(files),
            'toolchain': (REPO / 'lean-toolchain').read_text().strip()}

# ---------------------------------------------------------------- write
sha = git('rev-parse', 'HEAD')
site = {
    'meta': {'sha': sha, 'commitDate': git('log', '-1', '--format=%cI'),
             'cutoff': '2026-12-10',  # TODO: read from the repo once it exposes the cutoff in a data file
             'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
             'blob': f'https://github.com/sime443/lean-croatian-law/blob/{sha}/', 'warnings': warnings},
    **sections,
}
(ROOT / 'src/data').mkdir(parents=True, exist_ok=True)
(ROOT / 'src/data/site.json').write_text(json.dumps(site, ensure_ascii=False, indent=1), encoding='utf-8')

if status_rows:
    classes = [c['name'] for c in sections['census']['classes']]
    idx = {c: i for i, c in enumerate(classes)}
    rows = []
    for r in status_rows:
        m = YEAR.search(r['publication_or_source'])
        rows.append([r['title'], int(m.group(1)) if m else None, idx[r['cutoff_evidence_class']],
                     r['publication_or_source'], kind(r)])
    (ROOT / 'public/data').mkdir(parents=True, exist_ok=True)
    (ROOT / 'public/data/search.json').write_text(
        json.dumps({'classes': classes, 'rows': rows}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# ---------------------------------------------------------------- downloads
flat = []
for f in sections.get('findings') or []:
    flat.append({'id': f['id'], 'family': 'reference', 'tier': 'proved', 'law': f['law'], 'eli': f['eli'],
                 'where': f['source'], 'what': f"{f['source']} -> {f['target']}", 'structure': f['structure'],
                 'later': f['later'], 'reason': f['reason']})
for f in sections.get('textFindings') or []:
    flat.append({'id': f['id'], 'family': f['family'], 'tier': f['tier'], 'law': f['law'], 'eli': f['eli'],
                 'where': f"čl. {f['article']}" if f['article'] else '', 'what': f['match'], 'structure': '',
                 'later': '', 'reason': f['reason']})
if flat:
    (ROOT / 'public/data').mkdir(parents=True, exist_ok=True)
    (ROOT / 'public/data/findings.json').write_text(json.dumps(flat, ensure_ascii=False, indent=1), encoding='utf-8')
    with open(ROOT / 'public/data/findings.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat[0].keys()))
        w.writeheader(); w.writerows(flat)
corr = REPO / 'CORRECTIONS.md'
(ROOT / 'src/data/corrections.md').write_text(corr.read_text(encoding='utf-8') if corr.exists() else '', encoding='utf-8')

print(f'site.json written from {sha[:7]}; sections: ' +
      ', '.join(f"{k}={'ok' if v is not None else 'MISSING'}" for k, v in sections.items()))
for w in warnings: print('WARN', w, file=sys.stderr)
