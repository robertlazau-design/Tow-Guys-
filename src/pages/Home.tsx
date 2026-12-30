import React, { useEffect, useRef, useState } from 'react';
import { ArrowRight, MapPin, Phone } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import Picture from '../components/Picture';
import JunkQuote from '../components/JunkQuote';
import SendLocation from '../components/SendLocation';
import { alternates } from '../lang';
import SERVICES from '../data/services';
import SERVICE_AREAS from '../data/serviceAreas';
import Truck, { COS, LoadPicture, LOADS, NOSE_AT, SIN, SLIDE, type LoadKey } from '../road/Truck';
import { startDrive } from '../road/drive';
import Fit from '../road/Fit';
import { TurnArrow } from '../road/Ride';
import Verge from '../road/Verge';
import Scene from '../road/Scene';

const TEL = 'tel:9712227994';
const MAPS = 'https://maps.google.com/?q=28901+SE+Dodge+Park+Blvd,+Gresham,+OR+97080';
const GOOGLE_REVIEWS = 'https://www.google.com/search?q=Tow+Guys+24HR+Roadside+Gresham';

/** The shop, who we are and the number. The road starts right under it. Both crops are cut from gallery10.jpg. */
const Intro = () => (
  <section className="intro">
    <picture className="intro-photo">
      <source media="(max-width: 899px) and (orientation: portrait)" srcSet="/images/shop-phone.avif" type="image/avif" />
      <source media="(max-width: 899px) and (orientation: portrait)" srcSet="/images/shop-phone.webp" type="image/webp" />
      <source srcSet="/images/shop.avif" type="image/avif" />
      <source srcSet="/images/shop.webp" type="image/webp" />
      <img src="/gallery/gallery10.jpg" alt="The Tow Guys shop on SE Dodge Park Blvd in Gresham, with a Tow Guys wrecker parked out front" width={1140} height={900} fetchPriority="high" />
    </picture>
    <div className="intro-in">
      <h1>24/7 towing and roadside assistance in Gresham, OR</h1>
      <p className="intro-about">
        Tow Guys is a locally owned towing company with its own yard on SE Dodge Park Blvd. We tow cars, pickups, motorcycles and equipment, help with dead batteries, flats and lockouts, and pay cash for junk cars.
      </p>
      <a href={TEL} data-spot="big-number" className="intro-number">
        <span className="fitbox"><span className="fit">(971) 222-7994</span></span>
        <em className="sr-only">, call Tow Guys</em>
      </a>
      <a href={TEL} data-spot="hero" className="btn btn-call btn-big intro-call">
        <Phone className="w-7 h-7" />
        <span><b>Call now</b><small>A real person answers, day or night</small></span>
      </a>
      <p className="intro-proof">
        <a href={GOOGLE_REVIEWS} target="_blank" rel="noreferrer">4.9 on Google, 69 reviews</a>
        <span>Licensed and insured</span>
      </p>
    </div>
  </section>
);

/** Where a load waits on the road: its nose just behind the tail of the slid-back deck. */
const waiting = (k: LoadKey) => (9.15 + SLIDE) * SIN + 0.1 * COS + 0.3 - NOSE_AT[k];

const PickUp = ({ load, picked, setLoad }: { load: LoadKey; picked: boolean; setLoad: (k: LoadKey) => void }) => (
  <section className="stage" id="pickup">
    <div className="stage-pin">
      {/* The stalled car, on the road until Truck 22 hooks it */}
      <div className="stage-car" key={load} aria-hidden="true"><LoadPicture load={load} v={waiting(load)} lazy /></div>
      <div className="stage-in">
        <fieldset>
          <legend className="paint"><Fit lines={['What are we', 'picking up?']} /></legend>
          <div className="picks">
            {(Object.keys(LOADS) as LoadKey[]).map((k) => (
              <label key={k}>
                <input type="radio" name="load" value={k} checked={load === k} onChange={() => setLoad(k)} />
                <span>{LOADS[k].label}</span>
              </label>
            ))}
          </div>
        </fieldset>
        <SendLocation className="btn-call" label="Text my location" says={picked ? LOADS[load].says : ''} />
        <p className="stage-note">Opens a text to us with your map pin in it. Just press Send.</p>
      </div>
    </div>
  </section>
);

/** Where each name breaks when it's painted in a phone-width lane. */
const LINES: Record<string, string[]> = {
  'junk-car-removal': ['Cash for', 'Junk Cars'],
};

const Services = () => (
  <section className="services lane" id="services" aria-label="What we do">
    <ul>
      {SERVICES.map((s) => (
        <li key={s.slug}>
          <Link to={`/services/${s.slug}`}>
            <h2 className="paint"><Fit lines={LINES[s.slug] ?? s.name.split(' ')} /></h2>
            <Scene slug={s.slug} />
            <p>{s.summary} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></p>
          </Link>
          {s.slug === 'junk-car-removal' && <JunkQuote />}
        </li>
      ))}
    </ul>
  </section>
);

/** The light rail crossing, with the marking that's painted ahead of every one. */
const Tracks = () => (
  <div className="tracks" aria-hidden="true">
    <svg className="rxr" viewBox="0 0 300 420"><path d="M20 10 280 410M280 10 20 410" stroke="currentColor" strokeWidth="34" fill="none" /><text x="34" y="285" textAnchor="middle">R</text><text x="266" y="285" textAnchor="middle">R</text></svg>
    <i />
  </div>
);

const Overpass = () => (
  <section className="over" aria-label="Accident recovery">
    <div className="over-in">
      <div className="over-copy">
        <h2 className="paint"><Fit lines={['Trusted by', 'the local', 'police', 'department']} /></h2>
        <p>We work accident scenes alongside officers, recover vehicles carefully, and keep traffic moving.</p>
        <Link to="/services/accident-recovery" className="go">Accident recovery <ArrowRight className="w-5 h-5" /></Link>
      </div>
      <Picture src="/gallery/gallery1.jpg" alt="City of Gresham police SUV on a Tow Guys flatbed" sizes="(min-width: 900px) 62vw, 100vw" className="over-photo" width={1600} height={1200} />
    </div>
  </section>
);

const Towns = () => (
  <section className="towns lane" id="areas">
    <h2 className="towns-title">Towns we cover, day and night</h2>
    <ul>
      {SERVICE_AREAS.map((a) => (
        <li key={a.slug}>
          <Link to={`/towing/${a.slug}`}>
            <TurnArrow />
            <span className="paint"><Fit lines={a.name.split(' ')} /></span>
            <span className="sr-only">towing</span>
            <small>{a.highway}</small>
          </Link>
        </li>
      ))}
    </ul>
  </section>
);

const PARKED = [
  ['p3', -4], ['p6', -3], ['p2', -2], ['p5', -1], ['p8', 1], ['p7', 2], ['p4', 3], ['p6', 4], ['p2', 5],
] as const;

const Lot = () => (
  <section className="lot" aria-label="Private property impound">
    <div className="lot-copy">
      <h2 className="paint"><Fit lines={['Someone in', 'your spot?']} /></h2>
      <div>
        <p>Apartments, HOAs and businesses: we remove unauthorized and abandoned vehicles, at no cost to you.</p>
        <Link to="/services/private-property-impound" className="go">Private property impounds <ArrowRight className="w-5 h-5" /></Link>
      </div>
    </div>
    <div className="lot-stage" aria-hidden="true">
      <div className="lot-lines" />
      <p className="lot-yours paint"><Fit lines={['Your', 'spot']} /></p>
      {PARKED.map(([c, i], k) => (
        <img key={k} className="lot-car" style={{ '--i': i } as React.CSSProperties} src={`/road/${c}.webp`} alt="" width={370} height={590} loading="lazy" decoding="async" />
      ))}
      <div className="lot-job">
        <img className="lot-car" style={{ '--i': 0 } as React.CSSProperties} src="/road/p1.webp" alt="" width={370} height={590} loading="lazy" decoding="async" />
        <div className="lot-wrecker">
          <img src="/road/wrecker.webp" alt="" width={566} height={1209} loading="lazy" decoding="async" />
          <span className="t-beacon"><b /><b /></span>
        </div>
      </div>
    </div>
  </section>
);

// Real Google reviews, word for word.
const REVIEWS = [
  { name: 'Tawny Milton', text: 'Very easy, fast and good communication. After dealing with a different tow company for over 4 hours, Tow Guys came to help in 30 minutes. Highly recommend.' },
  { name: 'Geobuddy', text: 'This company made my day! My car broke down on the way up Mt Hood... I called a couple places and was eventually referred to these guys. When I called, the person who answered was super helpful.' },
  { name: 'Alex Ziegelmeier', text: 'Absolute Professionals!! I got into an accident with my BMW classic car and the tow process was lightning fast and without causing anymore additional damage to the car. Very happy!' },
  { name: 'Jim Bernard', text: 'On time and professional, if you need help or a tow tow guys are the ones to use. Alex picked up my old jag and dropped it off at my mechanics shop. Not often you can have a great experience when you need a car towed.' },
  { name: 'Nicole Hansel', text: 'Super fast roadside assistance to get my key out of my locked car. I highly recommend them!' },
  { name: 'Nikki Harbert', text: 'Super helpful, kind, and great communication. They were also easy to reach every time I called.' },
];

const Reviews = () => (
  <section id="reviews" className="cross">
    <div className="cross-head">
      <h2 className="paint"><Fit lines={['4.9 on Google']} /></h2>
      <a href={GOOGLE_REVIEWS} target="_blank" rel="noreferrer" className="go">Read all 69 reviews <ArrowRight className="w-5 h-5" /></a>
    </div>
    <div className="zebra" tabIndex={0} role="region" aria-label="Google reviews">
      {REVIEWS.map((r) => (
        <blockquote key={r.name}>
          <p>“{r.text}”</p>
          <footer>{r.name}</footer>
        </blockquote>
      ))}
    </div>
  </section>
);

const Yard = () => (
  <section id="recovery" className="yard">
    <div className="yard-scene" aria-hidden="true">
      <div className="yard-row">
        {['p7', 'p4', 'p3', 'p5', 'p2', 'p8', 'p6'].map((c, i) => <img key={i} src={`/road/${c}.webp`} alt="" width={370} height={590} loading="lazy" decoding="async" />)}
      </div>
      <div className="yard-row yard-row-2">
        {['p2', 'p1', 'p8', 'p4', 'p3', 'p6', 'p5'].map((c, i) => <img key={i} src={`/road/${c}.webp`} alt="" width={370} height={590} loading="lazy" decoding="async" />)}
      </div>
      <Truck className="yard-truck" />
      <img className="yard-car" src="/road/load-car.webp" alt="" width={555} height={855} loading="lazy" decoding="async" />
    </div>
    <div className="pad">
      <h2 className="paint"><Fit lines={['Car got', 'towed?']} /></h2>
      <p className="pad-lead">Come to 28901 SE Dodge Park Blvd in Gresham and look for this sign.</p>
      <Picture src="/gallery/gallery2.jpg" alt="Tow Guys sign at the entrance to the yard on SE Dodge Park Blvd in Gresham" sizes="(min-width: 1000px) 44vw, 92vw" className="pad-sign" width={1600} height={1200} />
      <h3>Bring</h3>
      <ul className="bring">
        <li>Valid photo ID <small>License or passport</small></li>
        <li>Proof of ownership <small>Title or registration</small></li>
        <li>Valid insurance policy</li>
        <li className="bring-cash">Cash <small>The only payment we take at pickup</small></li>
      </ul>
      <div className="pad-go">
        <a href={MAPS} target="_blank" rel="noopener noreferrer" className="btn btn-ink"><MapPin className="w-5 h-5" /> Directions</a>
        <a href={TEL} className="btn btn-call"><Phone className="w-5 h-5" /> Call ahead</a>
      </div>
      <p className="pad-ride">
        Need a ride to the yard?{' '}
        <a href="https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[formatted_address]=28901%20SE%20Dodge%20Park%20Blvd%2C%20Gresham%2C%20OR%2097080" target="_blank" rel="noopener noreferrer">Uber</a>
        {' '}or{' '}
        <a href="https://ride.lyft.com/app?destination[address]=28901%20SE%20Dodge%20Park%20Blvd,%20Gresham,%20OR%2097080" target="_blank" rel="noopener noreferrer">Lyft</a>
      </p>
    </div>
  </section>
);

export default function Home() {
  const root = useRef<HTMLElement>(null);
  const [load, setLoad] = useState<LoadKey>('car');
  // Only put the vehicle in the text if they chose one themselves.
  const [picked, setPicked] = useState(false);
  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    return startDrive(root.current!);
  }, []);

  return (
    <main ref={root} className="road">
      {/* The one truck that moves (road/drive.ts). The others are parked, for when scripts or motion are off. */}
      <div className="run" data-at="away"><i className="run-svh" /><div className="run-sway"><Truck load={load} /></div></div>
      <Helmet>
        <title>Tow Guys 24HR Roadside | 24/7 Towing in Gresham, OR</title>
        <meta name="description" content="Need a tow in Gresham, OR? Tow Guys offers 24/7 towing, roadside help, accident recovery, property impounds and cash for junk cars. Call 971-222-7994." />
        <meta property="og:title" content="Tow Guys 24HR Roadside | 24/7 Towing in Gresham, OR" />
        <meta property="og:description" content="24/7 towing, roadside assistance, accident recovery, and cash for junk cars in Gresham and East Portland. Call 971-222-7994." />
        <meta property="og:type" content="website" />
        <meta property="og:image" content="https://www.towguysgresham.com/images/og-share.jpg" />
        <meta property="og:url" content="https://www.towguysgresham.com/" />
        <link rel="canonical" href="https://www.towguysgresham.com/" />
        {alternates('/')}
      </Helmet>
      <Intro />
      {/* Truck 22 backs up to the stalled car, then rides along to the last town. */}
      <div className="route line">
        <Verge trees={[['r', 1, 1], ['l', 8, 2], ['r', 13, 2], ['l', 19, 1], ['r', 27, 1], ['l', 33, 2], ['r', 40, 2], ['l', 44, 1], ['r', 62, 1], ['l', 68, 2], ['r', 76, 2], ['l', 81, 1], ['l', 88, 2], ['r', 90, 1]]} />
        <div className="ride"><div className="ride-in"><Truck load={load} /></div></div>
        <PickUp load={load} picked={picked} setLoad={(k) => { setLoad(k); setPicked(true); }} />
        <Services />
        <Tracks />
        <Overpass />
        <Towns />
      </div>
      <Lot />
      <Reviews />
      <Yard />
    </main>
  );
}
