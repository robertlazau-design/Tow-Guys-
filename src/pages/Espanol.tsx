import React from 'react';
import { Link, Navigate, useLocation } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { ArrowRight, MapPin, Phone, Plus } from 'lucide-react';
import ES_PAGES, { SPANISH_HOURS, type EsPage } from '../data/es';
import Picture from '../components/Picture';
import { MagneticLink } from '../effects';
import JunkQuote from '../components/JunkQuote';
import SendLocation from '../components/SendLocation';
import { alternates } from '../lang';
import Fit from '../road/Fit';
import Place from '../road/Place';
import Ride, { Lane, Overpass, Painted, paintLines } from '../road/Ride';
import Roads from '../road/Roads';
import Scene from '../road/Scene';

const PHONE = '(971) 222-7994';
const PHONE_HREF = 'tel:9712227994';
const SITE_URL = 'https://www.towguysgresham.com';
const MAPS = 'https://maps.google.com/?q=28901+SE+Dodge+Park+Blvd,+Gresham,+OR+97080';

function buildJsonLd(page: EsPage) {
  const url = `${SITE_URL}${page.path}`;
  const about = [
    {
      '@type': 'Service',
      '@id': `${url}#service`,
      name: page.name,
      serviceType: page.serviceType,
      description: page.metaDescription,
      url,
      image: `${SITE_URL}${page.images[0].src}`,
      provider: { '@id': `${SITE_URL}/#business` },
      areaServed: page.areas.map((name) => ({ '@type': 'City', name: `${name}, OR` })),
      availableChannel: { '@type': 'ServiceChannel', servicePhone: '+1-971-222-7994' },
    },
    {
      '@type': 'FAQPage',
      inLanguage: 'es',
      mainEntity: page.faqs.map((f) => ({ '@type': 'Question', name: f.question, acceptedAnswer: { '@type': 'Answer', text: f.answer } })),
    },
  ];
  const crumbs = {
    '@type': 'BreadcrumbList',
    itemListElement: [ES_PAGES[0], page].map((p, i) => ({ '@type': 'ListItem', position: i + 1, name: i ? p.name : 'Inicio', item: `${SITE_URL}${p.path}` })),
  };
  return { '@context': 'https://schema.org', '@graph': page.path === '/es' ? about : [...about, crumbs] };
}

const BRING = [
  ['Identificación con foto vigente', 'Licencia o pasaporte'],
  ['Prueba de que el carro es suyo', 'Título o registro'],
  ['Seguro vigente', ''],
  ['Efectivo', 'Es el único pago que aceptamos al recogerlo'],
];

const STEPS = [
  'Mande 3 fotos (frente, lado e interior) con el año, la marca y el modelo al (971) 222-7994.',
  'Le contestamos con una oferta en efectivo.',
  'Si acepta, acordamos una hora y nos llevamos el carro.',
];

/** The Spanish pages (/es, /es/<slug>), built from the same road as the English ones. Words are in data/es.ts. */
export default function Espanol() {
  const { pathname } = useLocation();
  const page = ES_PAGES.find((p) => p.path === pathname);
  if (!page) return <Navigate to="/es" replace />;

  const home = page.path === '/es';
  const junk = page.path === '/es/compro-carros';
  const url = `${SITE_URL}${page.path}`;
  const [first, ...others] = page.content;

  return (
    <Ride load={page.load}>
      <Helmet>
        <html lang="es" />
        <title>{page.metaTitle}</title>
        <meta name="description" content={page.metaDescription} />
        <meta property="og:title" content={page.metaTitle} />
        <meta property="og:description" content={page.metaDescription} />
        <meta property="og:type" content="website" />
        <meta property="og:url" content={url} />
        <meta property="og:image" content={`${SITE_URL}${page.images[0].src}`} />
        <link rel="canonical" href={url} />
        {alternates(page.path)}
        <script type="application/ld+json">{JSON.stringify(buildJsonLd(page))}</script>
      </Helmet>

      <Lane className="ptop" trees={[['l', 48, 1], ['r', 4, 2], ['l', -14, 2], ['r', 58, 1]]}>
        {!home && (
          <nav aria-label="Ruta" className="crumb">
            <Link to="/es">Inicio</Link> <span aria-hidden="true">/</span> <span>{page.name}</span>
          </nav>
        )}
        <h1 className="paint" style={{ '--lines': page.headline.length } as React.CSSProperties}><Fit lines={page.headline} /></h1>
        <p className="ptop-lead"><Roads text={page.intro} /></p>
        <div className="ptop-go ptop-es">
          <MagneticLink href={PHONE_HREF} data-spot="hero" className="btn btn-call btn-big">
            <Phone className="w-7 h-7" /> <span><b>Llamar</b><small><span className="whitespace-nowrap">{PHONE},</span> 24 horas</small></span>
          </MagneticLink>
          <p className="ptop-speak">{SPANISH_HOURS}</p>
        </div>
      </Lane>

      {junk ? (
        <Lane className="quote" id="oferta" trees={[['r', 60, 1], ['l', 30, 2]]}>
          <h2 className="paint"><Fit lines={['Mande', 'tres fotos']} /></h2>
          <Scene slug="photos" />
          <JunkQuote />
        </Lane>
      ) : (
        <Lane className="now" id="ubicacion" trees={[['r', 20, 2]]}>
          <h2 className="paint"><Fit lines={['¿Se quedó', 'tirado?']} /></h2>
          <SendLocation className="btn-call" label="Enviar mi ubicación" />
          <p>Se abre un mensaje de texto, en español y en inglés, con su ubicación en el mapa. Solo presione Enviar.</p>
        </Lane>
      )}

      <Lane className="stops" trees={[['r', 6, 1], ['l', 22, 2], ['r', 44, 2], ['l', 62, 1], ['r', 82, 1]]}>
        <h2 className="sign">{junk ? 'Qué carros compramos' : 'En qué le ayudamos'}</h2>
        <ul>
          {page.stops.map((s) => (
            <li key={s.text}>
              <div className="stop-words"><Painted text={s.text} /></div>
              {s.scene && <Scene slug={s.scene} />}
            </li>
          ))}
        </ul>
      </Lane>

      {page.path === '/es/grua-portland' && (
        <Place slug="portland" title="Este de Portland" where="Abierto las 24 horas. I-84, I-205 e I-5." names={['Gateway', 'Lloyd District', 'Hollywood', 'I-205']} />
      )}

      <Overpass
        photo={page.images[0]}
        title={<h2 className="paint"><Fit lines={paintLines(first.headline, 6.6)} /></h2>}
        lead={<p><Roads text={first.body} /></p>}
      >
        {others.map((block, i) => (
          <article key={block.headline}>
            {page.images[i + 1] && <Picture src={page.images[i + 1].src} alt={page.images[i + 1].alt} sizes="(min-width: 900px) 46vw, 100vw" width={1600} height={1200} />}
            <h2>{block.headline}</h2>
            <p><Roads text={block.body} /></p>
          </article>
        ))}
      </Overpass>

      {junk && (
        <Lane className="steps" trees={[['l', 10, 1], ['r', 56, 2]]}>
          <h2 className="sign">Cómo funciona</h2>
          <ol>{STEPS.map((x, i) => <li key={x}><b className="paint" aria-hidden="true">{i + 1}</b><span>{x}</span></li>)}</ol>
        </Lane>
      )}

      {home && (
        <Lane className="collect" id="corralon" trees={[['r', 30, 1], ['l', 60, 2]]}>
          <h2 className="paint"><Fit lines={['¿Se llevaron', 'su carro?']} /></h2>
          <p className="collect-lead">Si Tow Guys se lo llevó, está en 28901 SE Dodge Park Blvd, Gresham, OR 97080. Llame antes de venir para tenerlo listo, y traiga:</p>
          <ul className="bring">{BRING.map(([what, note]) => <li key={what} className={what === 'Efectivo' ? 'bring-cash' : undefined}>{what} {note && <small>{note}</small>}</li>)}</ul>
          <a href={MAPS} target="_blank" rel="noopener noreferrer" className="btn btn-line collect-go"><MapPin className="w-5 h-5" /> Cómo llegar</a>
        </Lane>
      )}

      <Overpass pale title={<h2 className="paint"><Fit lines={['Preguntas', 'frecuentes']} /></h2>}>
        <div className="faq">
          {page.faqs.map((faq) => (
            <details key={faq.question}>
              <summary><span>{faq.question}</span><Plus className="w-6 h-6" aria-hidden="true" /></summary>
              <p>{faq.answer}</p>
            </details>
          ))}
        </div>
      </Overpass>

      <Lane className="ahead" trees={[['l', 8, 2], ['r', 50, 1]]}>
        <h2 className="sign">También en español</h2>
        <ul className="also">
          {ES_PAGES.filter((p) => p !== page).map((p) => (
            <li key={p.path}><Link to={p.path}><b>{p.name} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></b><span>{p.summary}</span></Link></li>
          ))}
        </ul>
      </Lane>

      <Lane className="finish" trees={[['l', 40, 1], ['r', 20, 1]]}>
        <h2 className="paint"><Fit lines={page.finish} /></h2>
        <a href={PHONE_HREF} data-spot="bottom" className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Llamar</b><small>{PHONE}</small></span>
        </a>
        <p>28901 SE Dodge Park Blvd, Gresham, OR 97080. Abierto las 24 horas.</p>
      </Lane>
    </Ride>
  );
}
