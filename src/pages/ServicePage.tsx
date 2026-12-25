import React from 'react';
import { useParams, Navigate, Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { ArrowRight, Phone, Plus } from 'lucide-react';
import SERVICES, { type ServiceData } from '../data/services';
import SERVICE_AREAS from '../data/serviceAreas';
import Picture from '../components/Picture';
import { MagneticLink } from '../effects';
import JunkQuote from '../components/JunkQuote';
import RoadTop from '../road/RoadTop';
import { type LoadKey } from '../road/Truck';

const PHONE      = '(971) 222-7994';
const PHONE_HREF = 'tel:9712227994';
const SITE_URL   = 'https://www.towguysgresham.com';

/** What's on Truck 22 at the top of each page. */
const ON_THE_DECK: Record<string, LoadKey | 'wrecker' | undefined> = {
  'emergency-towing': 'car',
  'flatbed-towing': 'digger',
  'roadside-assistance': undefined,
  'accident-recovery': 'pickup',
  'junk-car-removal': 'car',
  'private-property-impound': 'wrecker',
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

const List = ({ heading, items, numbered = false }: { heading: string; items: string[]; numbered?: boolean }) => {
  const Tag = numbered ? 'ol' : 'ul';
  return (
    <div>
      <h2 className="slab-h">{heading}</h2>
      <Tag className={numbered ? 'rows rows-n' : 'rows'}>{items.map((item) => <li key={item}>{item}</li>)}</Tag>
    </div>
  );
};

export default function ServicePage() {
  const { service: slug } = useParams<{ service: string }>();
  const service = SERVICES.find((s) => s.slug === slug);

  if (!service) {
    return <Navigate to="/" replace />;
  }

  const pageUrl = `${SITE_URL}/services/${service.slug}`;
  const otherServices = SERVICES.filter((s) => s.slug !== service.slug);

  const deck = ON_THE_DECK[service.slug];

  return (
    <main className="asphalt">
      <Helmet>
        <title>{service.metaTitle}</title>
        <meta name="description" content={service.metaDescription} />
        <meta property="og:title" content={service.metaTitle} />
        <meta property="og:description" content={service.metaDescription} />
        <meta property="og:type" content="website" />
        <meta property="og:url" content={pageUrl} />
        <meta property="og:image" content={`${SITE_URL}${service.images[0].src}`} />
        <link rel="canonical" href={pageUrl} />
        <script type="application/ld+json">{JSON.stringify(buildServiceJsonLd(service))}</script>
        <script type="application/ld+json">{JSON.stringify(buildFAQJsonLd(service))}</script>
        <script type="application/ld+json">{JSON.stringify(buildBreadcrumbJsonLd(service))}</script>
      </Helmet>

      <RoadTop load={deck === 'wrecker' ? undefined : deck} wrecker={deck === 'wrecker'}>
        <nav aria-label="Breadcrumb" className="crumb">
          <Link to="/">Home</Link> <span aria-hidden="true">/</span> <span>{service.name}</span>
        </nav>
        <h1 className="paint">{service.headline}</h1>
        <p className="ptop-lead">{service.intro}</p>
        <MagneticLink href={PHONE_HREF} data-spot="hero" className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}, open 24/7</small></span>
        </MagneticLink>
        {service.slug === 'junk-car-removal' && <JunkQuote />}
      </RoadTop>

      <section className="shots" aria-label="Photos">
        {service.images.map((img, i) => (
          <Picture key={img.src} src={img.src} alt={img.alt} sizes="(min-width: 768px) 33vw, 100vw" loading={i === 0 ? 'eager' : 'lazy'} width={1600} height={1200} />
        ))}
      </section>

      <section className="slab">
        <div className="slab-cols">
          <List heading="What we handle" items={service.includes} />
          {service.audience && <List heading={service.audience.heading} items={service.audience.items} />}
          {service.steps && <List heading={service.steps.heading} items={service.steps.items} numbered />}
        </div>
      </section>

      <section className="talk">
        {service.content.map((block) => (
          <div key={block.headline}>
            <h2 className="paint">{block.headline}</h2>
            <p>{block.body}</p>
          </div>
        ))}
      </section>

      <section className="slab">
        <h2 className="stencil slab-title">{service.name} FAQs</h2>
        <div className="faq">
          {service.faqs.map((faq) => (
            <details key={faq.question}>
              <summary><span>{faq.question}</span><Plus className="w-6 h-6" aria-hidden="true" /></summary>
              <p>{faq.answer}</p>
            </details>
          ))}
        </div>
      </section>

      <section className="more">
        <div>
          <h2>Areas we serve</h2>
          <ul className="more-towns">
            {SERVICE_AREAS.map((c) => <li key={c.slug}><Link to={`/towing/${c.slug}`} className="paint">{c.name}</Link></li>)}
          </ul>
        </div>
        <div>
          <h2>Other services</h2>
          <ul className="more-list">
            {otherServices.map((s) => (
              <li key={s.slug}><Link to={`/services/${s.slug}`}><b>{s.name} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></b><span>{s.summary}</span></Link></li>
            ))}
          </ul>
        </div>
      </section>

      <section className="last">
        <h2>Need {service.name.toLowerCase()}?</h2>
        <a href={PHONE_HREF} data-spot="bottom" className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}</small></span>
        </a>
        <p>28901 SE Dodge Park Blvd, Gresham, OR 97080. Open 24/7.</p>
      </section>
    </main>
  );
}
