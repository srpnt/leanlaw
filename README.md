# Croatian Law in Lean — public website

Static, bilingual (HR default, EN under `/en/`) site for
[lean-croatian-law](https://github.com/sime443/lean-croatian-law). Astro, no client framework.
Charts are SVG rendered at build time. The only client JS is search and the findings filter.

```
data repo ──► pipeline/build_data.py ──► src/data/site.json + public/data/search.json ──► astro build ──► dist/
```

## Run locally

```sh
git clone --depth 1 https://github.com/sime443/lean-croatian-law ../lean-croatian-law
python3 pipeline/build_data.py --repo ../lean-croatian-law   # regenerate data
npm install
npm run dev        # http://localhost:4321
npm run build      # → dist/
```

Node ≥ 22.23.4 (Astro 7); `.nvmrc` pins 24. The generated `src/data/site.json` and
`public/data/search.json` are committed, so the site builds without the data repo.

## Where things are

| Path | What |
|---|---|
| `src/config.ts` | Project name, repo links, contact, licences — **all launch TODOs are here** |
| `pipeline/build_data.py` | **The only file that knows the data repo's layout.** One `@section` per dataset |
| `src/lib/data.ts` | Typed view of `site.json` + derived numbers (funnel, "missing paragraph" count) |
| `src/lib/labels.ts` | Category → public group/colour, HR names, finding structure/outcome labels |
| `src/i18n/hr.ts`, `en.ts` | All UI copy. `en.ts` is typed against `hr.ts`, so an editor or `tsc` flags missing keys |
| `src/content/pages/{hr,en}/` | Long-form pages in Markdown (method, about) |
| `src/content/faq/{hr,en}/NN-slug.md` | One FAQ entry per file; `q:` in front-matter, answer in the body; order = filename |
| `src/views/` | Page bodies, shared by the HR and EN routes in `src/pages/` |
| `src/components/charts/` | Timeline, Donut, HBars, Funnel (build-time SVG) |
| `src/components/Badge.astro` | Provenance badge: `lean` / `review` / `script` / `heuristic` |

## When the final data lands

1. Run the pipeline against the final ref with `--strict`. A section whose source files moved fails
   loudly. Without `--strict` it becomes `null` and the page shows "Data in preparation" (`Section ready={…}`).
2. Fix the paths in that section of `build_data.py`. Nothing else should need to change.
3. Remove hard-coded fallbacks: `cutoff` (read it from the repo once it is exposed) and `LEGACY_FOUR`
   (four findings transcribed from `results/legacy-reference-notes.md`. Ask for them in JSON).
4. **Confirm with the authors** the "missing paragraph" split in `labels.ts → STRUCTURE.severity`.
   The headline number comes from it.

## Findings model

`src/lib/data.ts → items()` merges every finding into one register: references (from
`reference-followup.json` + `LEGACY_FOUR`) and text findings (`results/text/*.csv`, only rows judged
`yes` in `judgments.tsv`). Each item has a `family` (reference / date / wording / deadline) and a
`tier`, which says how it is known: `proved` (a Lean theorem decides it), `mechanical` (a text rule,
every candidate read) or `reading` (it depends on reading). A reading never becomes `proved`. Rows kept
out of the counts are listed on the Data page ("Što se ne broji kao pogreška"). The pipeline also writes
`public/data/findings.{csv,json}` (Downloads) and copies `CORRECTIONS.md` (Corrections).

## Adding things

- **New chart:** add a `@section` in the pipeline → a type in `data.ts` → a component in `charts/` → a `<Section>` in a view.
- **New page:** a route key in `src/i18n/index.ts` (`ROUTES`, optionally `NAV`), a view, and two thin files in `src/pages/` and `src/pages/en/`.
- **New FAQ:** drop `NN-slug.md` into both `faq/hr/` and `faq/en/`.

## Deploy

`.github/workflows/deploy.yml` checks out the data repo, runs the pipeline with `--strict`, builds,
and publishes to GitHub Pages. Set `LAW_REPO`, `SITE_URL` and `SITE_BASE` at the top of the workflow
(`SITE_BASE: /` for a custom domain, plus `public/CNAME`). The data repo can trigger a rebuild after
a release with a `repository_dispatch` (`law-data-updated`). The command is in the workflow header.

## Launch checklist

- [ ] Project name, domain, contact, licences (`src/config.ts`, about pages, FAQ 11)
- [ ] Authors section (about pages)
- [ ] Method page "What comes next" matches the authors' roadmap
- [ ] Croatian copy read by a native legal reader (terminology: *upućivanje*, *stavak*, *presjek*)
- [ ] `og:image` and final favicon
- [ ] `STRUCTURE.severity` split confirmed (see above)
- [ ] Privacy-friendly analytics, if any (none included)
