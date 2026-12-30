import React from 'react';
import { useParams, Navigate, Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { ArrowRight, Phone, Plus } from 'lucide-react';
import SERVICES, { type ServiceData } from '../data/services';
import SERVICE_AREAS from '../data/serviceAreas';
import { alternates } from '../lang';
import Picture from '../components/Picture';
import { MagneticLink } from '../effects';
import JunkQuote from '../components/JunkQuote';
import SendLocation from '../components/SendLocation';
import Fit from '../road/Fit';
import Ride, { Lane, Night, Overpass, Painted, paintLines, Swap, Turnoffs } from '../road/Ride';
import Scene from '../road/Scene';
import { type AnyLoad } from '../road/Truck';

const PHONE      = '(971) 222-7994';
const PHONE_HREF = 'tel:9712227994';
const SITE_URL   = 'https://www.towguysgresham.com';

/** What Truck 22 carries. (Flatbed starts with this and changes as you go, roadside is on its way out empty, impound has its own truck.) */
const ON_THE_DECK: Record<string, AnyLoad | undefined> = {
  'emergency-towing': 'car',
  'flatbed-towing': 'suv',
  'accident-recovery': 'pickup',
  'junk-car-removal': 'junk',
};

function buildServiceJsonLd(service: ServiceData) {
  const pageUrl = `${SITE_URL}/services/${service.slug}`;
  return {
    '@context': 'https://schema.org',
    '@type': 'Service',
    '@id': `${pageUrl}#service`,
    name: service.name,
    serviceType: service.serviceType,
    description: service.metaDescription,
    url: pageUrl,
    image: `${SITE_URL}${service.images[0].src}`,
    provider: { '@id': `${SITE_URL}/#business` },
    areaServed: SERVICE_AREAS.map((c) => ({ '@type': 'City', name: c.name, sameAs: c.wiki })),
    availableChannel: { '@type': 'ServiceChannel', servicePhone: '+1-971-222-7994' },
  };
}

function buildFAQJsonLd(service: ServiceData) {
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: service.faqs.map((faq) => ({
      '@type': 'Question',
      name: faq.question,
      acceptedAnswer: { '@type': 'Answer', text: faq.answer },
    })),
  };
}

function buildBreadcrumbJsonLd(service: ServiceData) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: service.name, item: `${SITE_URL}/services/${service.slug}` },
    ],
  };
}

/** What's parked beside each line of "What we handle". */
const AT_THE_ROADSIDE: Record<string, (string | undefined)[]> = {
  'emergency-towing': ['emergency-towing', 'boxtruck', 'classic'],
  'roadside-assistance': ['jump', 'lockout', 'flat', 'fuel', 'ditch'],
  'accident-recovery': ['wreck', 'ditch', 'police', 'store'],
  'junk-car-removal': ['junk-car-removal', 'wreck'],
  'private-property-impound': ['abandoned', 'reserved', 'firelane'],
};
/** The flatbed page changes what's on the deck instead. */
const DECKS: AnyLoad[] = ['suv', 'classic', 'low', 'bike', 'digger', 'pickup'];

const Stop: React.FC<{ text: string; scene?: string }> = ({ text, scene }) => (
  <li>
    <div className="stop-words"><Painted text={text} /></div>
    {scene && <Scene slug={scene} />}
  </li>
);

const PICKUP = [
  ['Valid photo ID', 'License or passport'],
  ['Proof of ownership', 'Title or registration'],
  ['Proof of insurance', ''],
  ['Cash', 'The only payment we take at pickup'],
];

export default function ServicePage() {
  const { service: slug } = useParams<{ service: string }>();
  const service = SERVICES.find((s) => s.slug === slug);

  if (!service) {
    return <Navigate to="/" replace />;
  }

  const pageUrl = `${SITE_URL}/services/${service.slug}`;
  const otherServices = SERVICES.filter((s) => s.slug !== service.slug);

  const slugIs = (x: string) => service.slug === x;
  const flatbed = slugIs('flatbed-towing');
  const night = slugIs('emergency-towing');
  const scenes = AT_THE_ROADSIDE[service.slug] ?? [];
  // On the emergency page the last line, and how to send your location, happen after dark
  const stops = night ? service.includes.slice(0, -1) : service.includes;
  const blocks = night ? service.content.slice(0, -1) : service.content;
  const pin = service.content[service.content.length - 1];
  const [first, ...others] = blocks;
  const photos = service.images;
  const inText = night ? [photos[0], photos[2]] : photos;

  return (
    <Ride load={ON_THE_DECK[service.slug]} wrecker={slugIs('private-property-impound')}>
      <Helmet>
        <title>{service.metaTitle}</title>
        <meta name="description" content={service.metaDescription} />
        <meta property="og:title" content={service.metaTitle} />
        <meta property="og:description" content={service.metaDescription} />
        <meta property="og:type" content="website" />
        <meta property="og:url" content={pageUrl} />
        <meta property="og:image" content={`${SITE_URL}${service.images[0].src}`} />
        <link rel="canonical" href={pageUrl} />
        {alternates(`/services/${service.slug}`)}
        <script type="application/ld+json">{JSON.stringify(buildServiceJsonLd(service))}</script>
        <script type="application/ld+json">{JSON.stringify(buildFAQJsonLd(service))}</script>
        <script type="application/ld+json">{JSON.stringify(buildBreadcrumbJsonLd(service))}</script>
      </Helmet>

      <Lane className="ptop" trees={[['l', 48, 1], ['r', 4, 2], ['l', -14, 2], ['r', 58, 1]]}>
        <nav aria-label="Breadcrumb" className="crumb">
          <Link to="/">Home</Link> <span aria-hidden="true">/</span> <span>{service.name}</span>
        </nav>
        <h1 className="paint" style={{ '--lines': service.headline.length } as React.CSSProperties}><Fit lines={service.headline} /></h1>
        <p className="ptop-lead">{service.intro}</p>
        <MagneticLink href={PHONE_HREF} data-spot="hero" className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}, open 24/7</small></span>
        </MagneticLink>
      </Lane>

      <Lane className={flatbed ? 'stops stops-swap' : 'stops'} trees={flatbed ? [['r', 6, 1], ['r', 34, 2], ['r', 62, 1]] : [['r', 6, 1], ['l', 22, 2], ['r', 44, 2], ['l', 62, 1], ['r', 82, 1]]}>
        <h2 className="sign">What we handle</h2>
        <ul>
          {flatbed
            ? stops.map((t, i) => <li key={t}>{i > 0 && <Swap load={DECKS[i]} />}<div className="stop-words"><Painted text={t} /></div></li>)
            : stops.map((t, i) => <Stop key={t} text={t} scene={scenes[i]} />)}
        </ul>
      </Lane>

      {night && (
        <Night id="after-dark">
          <div><Painted text={service.includes[service.includes.length - 1]} /></div>
          <Picture src={photos[1].src} alt={photos[1].alt} sizes="(min-width: 700px) 44em, 58vw" className="night-photo" width={1600} height={1200} />
          <div className="night-pin">
            <h2>{pin.headline}</h2>
            <p>{pin.body}</p>
            <SendLocation className="btn-call" label="Text my location" />
          </div>
        </Night>
      )}

      {slugIs('junk-car-removal') && (
        <Lane className="quote" id="quote" trees={[['r', 60, 1], ['l', 30, 2]]}>
          <h2 className="paint"><Fit lines={['Text three', 'photos']} /></h2>
          <Scene slug="photos" />
          <JunkQuote />
        </Lane>
      )}

      <Overpass
        photo={inText[0]}
        title={<h2 className="paint"><Fit lines={paintLines(first.headline, 6.6)} /></h2>}
        lead={<p>{first.body}</p>}
      >
        {others.map((block, i) => (
          <article key={block.headline}>
            {inText[i + 1] && <Picture src={inText[i + 1].src} alt={inText[i + 1].alt} sizes="(min-width: 900px) 46vw, 100vw" width={1600} height={1200} />}
            <h2>{block.headline}</h2>
            <p>{block.body}</p>
          </article>
        ))}
        {/* any photo left over */}
        {inText.slice(others.length + 1).map((img) => (
          <Picture key={img.src} src={img.src} alt={img.alt} sizes="(min-width: 900px) 46vw, 100vw" className="over-loose" width={1600} height={1200} />
        ))}
      </Overpass>

      {slugIs('accident-recovery') && (
        <Lane className="collect" trees={[['r', 30, 1], ['l', 60, 2]]}>
          <h2 className="paint"><Fit lines={['Bring', 'these']} /></h2>
          <ul className="bring">{PICKUP.map(([what, note]) => <li key={what} className={what === 'Cash' ? 'bring-cash' : undefined}>{what} {note && <small>{note}</small>}</li>)}</ul>
        </Lane>
      )}

      {service.audience && (
        <Lane className="stalls" trees={[['r', 20, 1], ['l', 70, 2]]}>
          <h2 className="sign">{service.audience.heading}</h2>
          <ul>{service.audience.items.map((x) => <li key={x} className="paint"><Fit lines={paintLines(x, 5)} /></li>)}</ul>
        </Lane>
      )}

      {service.steps && (
        <Lane className="steps" trees={[['l', 10, 1], ['r', 56, 2]]}>
          <h2 className="sign">{service.steps.heading}</h2>
          <ol>{service.steps.items.map((x, i) => <li key={x}><b className="paint" aria-hidden="true">{i + 1}</b><span>{x}</span></li>)}</ol>
        </Lane>
      )}

      {!service.steps && !service.audience && !slugIs('accident-recovery') && (
        <Lane className="now" id="stuck" trees={[['r', 20, 2]]}>
          <h2 className="paint"><Fit lines={['Stuck', 'right now?']} /></h2>
          <SendLocation className="btn-call" label="Text my location" />
          <p>Opens a text to us with your map pin in it. Just press Send.</p>
        </Lane>
      )}

      <Overpass pale title={<h2 className="paint"><Fit lines={paintLines(`${service.name} FAQs`, 6)} /></h2>}>
        <div className="faq">
          {service.faqs.map((faq) => (
            <details key={faq.question}>
              <summary><span>{faq.question}</span><Plus className="w-6 h-6" aria-hidden="true" /></summary>
              <p>{faq.answer}</p>
            </details>
          ))}
        </div>
      </Overpass>

      <Lane className="ahead" trees={[['l', 8, 2], ['r', 30, 1], ['l', 52, 1], ['r', 78, 2]]}>
        <h2 className="sign">Areas we serve</h2>
        <Turnoffs items={SERVICE_AREAS.map((c) => ({ to: `/towing/${c.slug}`, name: c.name, note: c.highway }))} />
        <h2 className="sign">Other services</h2>
        <ul className="also">
          {otherServices.map((s) => (
            <li key={s.slug}><Link to={`/services/${s.slug}`}><b>{s.name} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></b><span>{s.summary}</span></Link></li>
          ))}
        </ul>
      </Lane>

      <Lane className="finish" trees={[['l', 40, 1], ['r', 20, 1]]}>
        <h2 className="paint"><Fit lines={paintLines(`Need ${service.name.toLowerCase()}?`, 5.2)} /></h2>
        <a href={PHONE_HREF} data-spot="bottom" className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}</small></span>
        </a>
        <p>28901 SE Dodge Park Blvd, Gresham, OR 97080. Open 24/7.</p>
      </Lane>
    </Ride>
  );
}
