// Node ESM on Vercel needs the extension; TypeScript maps .js to the .ts source.
import SERVICE_AREAS from '../src/data/serviceAreas.js';
import SERVICES from '../src/data/services.js';
import ES_PAGES from '../src/data/es.js';

const SITE_URL = 'https://www.towguysgresham.com';

type Entry = { loc: string; changefreq: string; priority: string };

const escapeXml = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export default function handler(_req: any, res: any) {
  const entries: Entry[] = [
    { loc: `${SITE_URL}/`, changefreq: 'monthly', priority: '1.0' },
    ...SERVICES.map((s) => ({
      loc: `${SITE_URL}/services/${s.slug}`,
      changefreq: 'monthly',
      priority: '0.9',
    })),
    ...SERVICE_AREAS.map((c) => ({
      loc: `${SITE_URL}/towing/${c.slug}`,
      changefreq: 'monthly',
      priority: '0.9',
    })),
    ...ES_PAGES.map((p) => ({ loc: `${SITE_URL}${p.path}`, changefreq: 'monthly', priority: '0.9' })),
    { loc: `${SITE_URL}/privacy`, changefreq: 'yearly', priority: '0.2' },
  ];

  const urls = entries
    .map(
      (e) =>
        `  <url>\n    <loc>${escapeXml(e.loc)}</loc>\n` +
        `    <changefreq>${e.changefreq}</changefreq>\n    <priority>${e.priority}</priority>\n  </url>`,
    )
    .join('\n');

  res.setHeader('Content-Type', 'application/xml; charset=utf-8');
  res.setHeader('Cache-Control', 'public, s-maxage=3600, stale-while-revalidate=86400');
  res.status(200).send(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`,
  );
}
