import React from 'react';
import { useParams, Navigate, Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { ArrowRight, MapPin, Phone, Plus } from 'lucide-react';
import SERVICE_AREAS, { type CityData } from '../data/serviceAreas';
import { alternates } from '../lang';
import Picture from '../components/Picture';
import { MagneticLink } from '../effects';
import Fit from '../road/Fit';
import Place from '../road/Place';
import Roads from '../road/Roads';
import Ride, { Lane, Overpass, paintLines, Turnoffs } from '../road/Ride';
import Scene from '../road/Scene';

/* ─── Constants ──────────────────────────────────────────────────────────── */

const PHONE       = '(971) 222-7994';
const PHONE_HREF  = 'tel:9712227994';
const SITE_URL    = 'https://www.towguysgresham.com';

const NAP = {
  name:    'Tow Guys LLC',
  street:  '28901 SE Dodge Park Blvd',
  city:    'Gresham',
  state:   'OR',
  zip:     '97080',
  country: 'US',
  phone:   '+1-971-222-7994',
};

/* ─── JSON-LD builders ───────────────────────────────────────────────────── */

// The business itself is described once, site-wide, in index.html
// (@id .../#business). Each city page describes the local service and points
// back to that entity instead of declaring a second business.
function buildServiceJsonLd(city: CityData) {
  const pageUrl = `${SITE_URL}/towing/${city.slug}`;
  const services = [
    ['Emergency Towing', `24/7 emergency tow dispatch to ${city.name} and surrounding areas along the ${city.highway} corridor.`],
    ['Flatbed Towing', 'Flatbed tow truck service for AWD, luxury, classic, and lowered vehicles.'],
    ['Roadside Assistance', `Jump starts, lockout service, tire changes, and fuel delivery across ${city.name} and the ${city.highway} corridor.`],
    ['Accident Recovery', `Accident vehicle towing and recovery in ${city.name}, with secure vehicle storage.`],
  ];
  return {
    '@context': 'https://schema.org',
    '@type': 'Service',
    '@id': `${pageUrl}#service`,
    name: `Towing & Roadside Assistance in ${city.name}, OR`,
    serviceType: 'Towing',
    url: pageUrl,
    provider: { '@id': `${SITE_URL}/#business` },
    areaServed: {
      '@type': 'City',
      name: city.name,
      sameAs: city.wiki,
      geo: {
        '@type': 'GeoCircle',
        geoMidpoint: { '@type': 'GeoCoordinates', latitude: city.lat, longitude: city.lng },
        geoRadius: `${city.radiusMi} mi`,
      },
    },
    hoursAvailable: {
      '@type': 'OpeningHoursSpecification',
      dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
      opens: '00:00',
      closes: '23:59',
    },
    availableChannel: {
      '@type': 'ServiceChannel',
      servicePhone: NAP.phone,
    },
    hasOfferCatalog: {
      '@type': 'OfferCatalog',
      name: `Towing services in ${city.name}`,
      itemListElement: services.map(([name, description]) => ({
        '@type': 'Offer',
        itemOffered: { '@type': 'Service', name, description },
      })),
    },
  };
}

function buildBreadcrumbJsonLd(city: CityData) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: `Towing in ${city.name}, OR`, item: `${SITE_URL}/towing/${city.slug}` },
    ],
  };
}

function buildFAQJsonLd(city: CityData) {
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: city.faqs.map((faq) => ({
      '@type': 'Question',
      name: faq.question,
      acceptedAnswer: {
        '@type': 'Answer',
        text: faq.answer,
      },
    })),
  };
}

/* ─── Component ──────────────────────────────────────────────────────────── */

export default function ServiceArea() {
  const { city: citySlug } = useParams<{ city: string }>();
  const city = SERVICE_AREAS.find((c) => c.slug === citySlug);

  if (!city) {
    return <Navigate to="/" replace />;
  }

  const serviceJsonLd = buildServiceJsonLd(city);
  const faqJsonLd = buildFAQJsonLd(city);
  const nearbyData = SERVICE_AREAS.filter((c) => city.nearbyAreas.includes(c.slug));
  const primaryImage = city.galleryImages[0];

  const services = [
    { title: 'Emergency Towing', desc: `Fast dispatch to ${city.name}: breakdowns, accidents, and disabled vehicles. No voicemail. No wait.`, to: '/services/emergency-towing' },
    { title: 'Flatbed Towing', desc: `Zero-scratch flatbed transport for AWD, lowered, and luxury vehicles in the ${city.name} area.`, to: '/services/flatbed-towing' },
    { title: 'Roadside Assistance', desc: `Jump starts, lockouts, tire changes, and fuel delivery across ${city.name} and surrounding corridors.`, to: '/services/roadside-assistance' },
    { title: 'Accident Recovery', desc: `Professional accident towing and secure storage. We coordinate with law enforcement in ${city.name}.`, to: '/services/accident-recovery' },
  ];

  const [cover, ...more] = city.galleryImages;

  return (
    <Ride load="car">
      <Helmet>
        <title>{city.metaTitle}</title>
        <meta name="description" content={city.metaDescription} />
        <meta property="og:title" content={city.metaTitle} />
        <meta property="og:description" content={city.metaDescription} />
        <meta property="og:type" content="website" />
        <meta property="og:url" content={`${SITE_URL}/towing/${city.slug}`} />
        {primaryImage && <meta property="og:image" content={`${SITE_URL}${primaryImage.src}`} />}
        <link rel="canonical" href={`${SITE_URL}/towing/${city.slug}`} />
        {alternates(`/towing/${city.slug}`)}
        <script type="application/ld+json">{JSON.stringify(serviceJsonLd)}</script>
        <script type="application/ld+json">{JSON.stringify(faqJsonLd)}</script>
        <script type="application/ld+json">{JSON.stringify(buildBreadcrumbJsonLd(city))}</script>
      </Helmet>

      <Lane className="ptop ptop-town" trees={[['l', 48, 1], ['r', 4, 2], ['l', -14, 2], ['r', 58, 1]]}>
        <nav aria-label="Breadcrumb" className="crumb"><Link to="/">Home</Link> <span aria-hidden="true">/</span> <span>{city.name}</span></nav>
        {/* The town's own name, painted in the lane. The H1 below says it in full. */}
        <p className="paint town" aria-hidden="true"><Fit lines={city.name.split(' ')} /></p>
        <h1 className="town-h1">24/7 Emergency Towing &amp; Roadside Assistance in {city.name}, OR</h1>
        <p className="ptop-lead"><Roads text={city.tagline} /></p>
        <div className="ptop-go">
          <MagneticLink href={PHONE_HREF} data-spot="hero" id={`cta-call-${city.slug}`} className="btn btn-call btn-big">
            <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}</small></span>
          </MagneticLink>
          <a href={`https://maps.google.com/?q=${NAP.street},+${NAP.city},+${NAP.state}+${NAP.zip}`} target="_blank" rel="noopener noreferrer" id={`cta-directions-${city.slug}`} className="btn btn-line">
            <MapPin className="w-5 h-5" /> Directions to the yard
          </a>
        </div>
      </Lane>

      <Place slug={city.slug} title={`${city.highway} Coverage Area`} where={`Open 24/7 in ${city.name}, OR. ${city.highway} corridor, ${city.exitRef}.`} names={city.landmarks} />

      <Lane className="services" aria-label={`Services in ${city.name}`} trees={[['r', 8, 1], ['l', 26, 2], ['r', 52, 2], ['l', 74, 1]]}>
        <ul>
          {services.map((s) => (
            <li key={s.to}>
              <Link to={s.to}>
                <h2 className="paint"><Fit lines={s.title.split(' ')} /></h2>
                <Scene slug={s.to.replace('/services/', '')} />
                <p>{s.desc} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></p>
              </Link>
            </li>
          ))}
        </ul>
      </Lane>

      <Overpass photo={cover} title={<h2 className="paint"><Fit lines={['Trusted', 'Towing in', ...city.name.split(' ')]} /></h2>}>
        {city.seoContent.map((block) => (
          <article key={block.headline}>
            <h3>{block.headline}</h3>
            <p>{block.body}</p>
          </article>
        ))}
        {more.map((img) => (
          <Picture key={img.src} src={img.src} alt={img.alt} sizes="(min-width: 900px) 46vw, 100vw" className="over-loose" width={1600} height={1200} />
        ))}
      </Overpass>

      {nearbyData.length > 0 && (
        <Lane className="ahead" trees={[['l', 14, 2], ['r', 40, 1], ['l', 70, 1]]}>
          <h2 className="sign">Nearby Service Areas</h2>
          <p className="ahead-lead">
            Tow Guys provides towing and roadside assistance along the <strong><Roads text={city.highway} /></strong> corridor
            near <strong><Roads text={city.exitRef} /></strong>. Our Gresham-based trucks serve {city.name} and the surrounding communities
            of {nearbyData.map((c) => c.name).join(', ')}.
          </p>
          <Turnoffs items={nearbyData.map((n) => ({ to: `/towing/${n.slug}`, name: n.name, note: n.highway, more: n.tagline }))} />
        </Lane>
      )}

      <Overpass pale title={<h2 className="paint"><Fit lines={['Towing FAQs:', `${city.name}, OR`]} /></h2>}>
        <div className="faq">
          {city.faqs.map((faq) => (
            <details key={faq.question}>
              <summary><span>{faq.question}</span><Plus className="w-6 h-6" aria-hidden="true" /></summary>
              <p>{faq.answer}</p>
            </details>
          ))}
        </div>
        <ul className="trust">
          <li><h3>Open 24/7</h3><p>Every call answered live. No voicemail, no hold music, no chatbots.</p></li>
          <li><h3>Licensed &amp; Insured</h3><p>Fully licensed Oregon towing operator with comprehensive insurance coverage.</p></li>
          <li><h3>4.9★ Google Rating</h3><p>50+ verified reviews from real customers across the service area.</p></li>
        </ul>
      </Overpass>

      <Lane className="finish" trees={[['l', 40, 1], ['r', 20, 1]]}>
        <h2 className="paint"><Fit lines={['Need a tow', ...paintLines(`in ${city.name}?`, 5.4)]} /></h2>
        <a href={PHONE_HREF} data-spot="bottom" id={`cta-bottom-call-${city.slug}`} className="btn btn-call btn-big">
          <Phone className="w-7 h-7" /> <span><b>Call now</b><small>{PHONE}</small></span>
        </a>
        <p>Don't wait on hold with a national chain. Call Tow Guys, your local, licensed, 24/7 towing company serving {city.name} and the {city.highway} corridor.</p>
        <p>{NAP.street}, {NAP.city}, {NAP.state} {NAP.zip}</p>
        <nav aria-label="All service areas" className="last-areas">
          {SERVICE_AREAS.map((c) => <Link key={c.slug} to={`/towing/${c.slug}`} aria-current={c.slug === city.slug ? 'page' : undefined}>{c.name}</Link>)}
        </nav>
      </Lane>
    </Ride>
  );
}
