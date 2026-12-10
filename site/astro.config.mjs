import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import vercel from '@astrojs/vercel';

// SITE_URL / SITE_BASE come from CI. GitHub Pages project sites need base "/<repo>/";
// a custom domain needs base "/".
export default defineConfig({
  site: process.env.SITE_URL || 'https://example.org',
  base: process.env.SITE_BASE || '/',
  trailingSlash: 'always',
  integrations: [sitemap()],
  build: { format: 'directory' },
  adapter: vercel({
    webAnalytics: { enabled: true },
  }),
});
