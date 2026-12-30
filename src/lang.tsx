import React from 'react';
import { useLocation } from 'react-router-dom';

const SITE_URL = 'https://www.towguysgresham.com';

/** Pages that exist in both languages: English, Spanish. Every other English page's switch goes to /es. */
const PAIRS = [
  ['/', '/es'],
  ['/towing/portland', '/es/grua-portland'],
  ['/services/junk-car-removal', '/es/compro-carros'],
];

/** True on the Spanish pages. The header, footer, phone bar and text buttons all go by this. */
export const useEs = () => /^\/es(\/|$)/.test(useLocation().pathname);

/** The link to the same page in the other language. A plain link, so the page's own language loads with it. */
export function LanguageLink({ className, onClick, children }: { className?: string; onClick?: () => void; children?: React.ReactNode }) {
  const { pathname } = useLocation();
  const es = useEs();
  const pair = PAIRS.find((p) => p.includes(pathname));
  const to = es ? 'en' : 'es';
  return (
    <a href={pair ? pair[es ? 0 : 1] : es ? '/' : '/es'} hrefLang={to} lang={to} className={className} onClick={onClick}>
      {es ? 'English' : 'Español'}{children}
    </a>
  );
}

/** Tells Google which page is which language. Goes in a page's <Helmet>; empty when there's no translation. */
export function alternates(path: string) {
  const pair = PAIRS.find((p) => p.includes(path));
  if (!pair) return null;
  return [['en', pair[0]], ['es', pair[1]], ['x-default', pair[0]]].map(([lang, to]) => (
    <link key={lang} rel="alternate" hrefLang={lang} href={`${SITE_URL}${to}`} />
  ));
}
