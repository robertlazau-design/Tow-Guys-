import React, { useState } from 'react';
import { ArrowRight, MapPin, Phone } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import SERVICES from '../data/services';
import Picture from '../components/Picture';
import SendLocation, { openText } from '../components/SendLocation';
import { Letterbox, MagneticLink } from '../effects';
import { trackLead } from '../leadEvents';

// The page runs like a shift: night rain at the top, overcast in the middle,
// the yard at noon in the footer (App.tsx). Every photo is Tow Guys' own.

const TEL = 'tel:9712227994';
const NUMBER = '971-222-7994';
const MAPS = 'https://maps.google.com/?q=28901+SE+Dodge+Park+Blvd,+Gresham,+OR+97080';
const GOOGLE_REVIEWS = 'https://www.google.com/search?q=Tow+Guys+24HR+Roadside+Gresham';

const Hero = () => (
  <section className="tg-hero">
    <div className="tg-hero-photo" aria-hidden="true">
      <picture>
        <source media="(max-width: 767px)" srcSet="/images/hero-night-phone.webp" type="image/webp" />
        <source srcSet="/images/hero-night.webp" type="image/webp" />
        <img src="/images/hero-bg.jpg" alt="" width={1600} height={1200} fetchPriority="high" decoding="async" />
      </picture>
      <span className="tg-beacon tg-beacon-road" />
      <span className="tg-beacon tg-beacon-roof" />
    </div>

    <div className="tg-hero-top">
      <h1>Tow Guys: 24/7 towing, roadside assistance and cash for junk cars in Gresham, OR</h1>
      <a href={TEL} data-spot="big-number" aria-label="971-222-7994, call Tow Guys" className="tg-number">
        {NUMBER.split('').map((char, i) => (
          <span key={i} className="tg-glint" style={{ '--i': i } as React.CSSProperties}>{char}</span>
        ))}
      </a>
    </div>

    <div className="tg-hero-act" data-spot="hero" data-hero-actions>
      <MagneticLink href={TEL} className="tg-btn tg-btn-call tg-hero-call">
        <Phone className="w-7 h-7 shrink-0" />
        <span><b>Call now</b><small>A real person answers, day or night</small></span>
      </MagneticLink>
      {/* Texting a location only works from a phone */}
      <SendLocation className="tg-btn-white tg-phone-only" />
      <p className="tg-hero-note tg-phone-only">Can’t talk? This opens a text with a map pin.</p>
    </div>

    <p className="tg-hero-proof">
      <a href="#reviews">4.9 on Google, 69 reviews</a>
      <span>Licensed and insured</span>
    </p>
  </section>
);

const Police = () => (
  <>
    <Letterbox as="section" className="tg-band">
      <Picture src="/gallery/gallery1.jpg" alt="City of Gresham police SUV loaded on a Tow Guys flatbed" sizes="(min-width: 768px) 100vw, 65vw" className="w-full h-full object-cover" />
    </Letterbox>
    <section className="tg-day tg-wrap tg-police">
      <h2 className="tg-h1">Trusted by the Gresham Police Department</h2>
      <p>
        We work accident scenes alongside officers, recover vehicles carefully, and keep traffic moving.{' '}
        <Link to="/services/accident-recovery">See accident recovery</Link>
      </p>
    </section>
  </>
);

// The impound page leads with the yard sign, which has its own spot further down.
const rowPhoto = (s: (typeof SERVICES)[number]) => (s.slug === 'private-property-impound' ? s.images[2] : s.images[0]).src;

// Row photos are small, so they also come in 400px (made by hand, see CLAUDE.md).
const rowSrcSet = (src: string) => ['400', '800'].map((w) => `${src.replace(/\.jpe?g$/i, '')}-${w}.webp ${w}w`).join(', ');

const Services = () => (
  <section className="tg-day">
    <div className="tg-wrap">
      <h2 className="tg-h2 mb-6 md:mb-8">What we do</h2>
    </div>
    <ul className="tg-rows">
      {SERVICES.map((s) => (
        <li key={s.slug}>
          <Link to={`/services/${s.slug}`} className="tg-row">
            <h3>{s.name}</h3>
            <p>{s.summary}</p>
            <span className="tg-row-photo">
              <picture>
                <source type="image/webp" srcSet={rowSrcSet(rowPhoto(s))} sizes="(min-width: 768px) 24vw, 120px" />
                <img src={rowPhoto(s)} alt="" loading="lazy" decoding="async" className="w-full h-full object-cover" />
              </picture>
            </span>
          </Link>
        </li>
      ))}
    </ul>
  </section>
);

const GotTowed = () => (
  <section id="recovery" className="tg-towed scroll-mt-16">
    <figure>
      <Picture src="/gallery/gallery2.jpg" alt="Tow Guys sign at the entrance to the yard on SE Dodge Park Blvd in Gresham" sizes="(min-width: 768px) 50vw, 65vw" className="w-full h-full object-cover" />
    </figure>
    <div className="tg-towed-in">
      <h2 className="tg-h1">Car got towed?</h2>
      <p className="tg-lead">Come to 28901 SE Dodge Park Blvd in Gresham and look for this sign. Bring:</p>
      <ul className="tg-bring">
        <li>Valid photo ID <small>License or passport</small></li>
        <li>Proof of ownership <small>Title or registration</small></li>
        <li>Valid insurance policy</li>
        <li className="tg-bring-cash">Cash <small>The only payment we take at pickup</small></li>
      </ul>
      <div className="flex flex-col sm:flex-row gap-3">
        <a href={MAPS} target="_blank" rel="noopener noreferrer" className="tg-btn tg-btn-ink">
          <MapPin className="w-5 h-5" /> Directions
        </a>
        <a href={TEL} className="tg-btn tg-btn-call"><Phone className="w-5 h-5" /> Call ahead</a>
      </div>
      <p className="mt-6">
        Need a ride to the yard?{' '}
        <a href="https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[formatted_address]=28901%20SE%20Dodge%20Park%20Blvd%2C%20Gresham%2C%20OR%2097080" target="_blank" rel="noopener noreferrer">Uber</a>
        {' '}or{' '}
        <a href="https://ride.lyft.com/app?destination[address]=28901%20SE%20Dodge%20Park%20Blvd,%20Gresham,%20OR%2097080" target="_blank" rel="noopener noreferrer">Lyft</a>
      </p>
    </div>
  </section>
);

const JunkCar = () => {
  const [car, setCar] = useState({ year: '', make: '', model: '' });
  const field = (name: keyof typeof car, label: string, hint: string, extra?: React.InputHTMLAttributes<HTMLInputElement>) => (
    <label className="block">
      <span>{label}</span>
      <input required name={name} placeholder={hint} value={car[name]} onChange={(e) => setCar({ ...car, [name]: e.target.value })} autoComplete="off" {...extra} />
    </label>
  );
  const submit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    trackLead('Junk Car Quote Click', e.currentTarget);
    openText(`Junk Car Quote Request: ${car.year} ${car.make} ${car.model}. (I am attaching my 3 photos to this text now).`);
  };
  return (
    <form onSubmit={submit} className="tg-junk">
      <h2 className="tg-h1">Selling a junk car?</h2>
      <p className="tg-lead">Text 3 photos, get a quote, and we tow it away.</p>
      <div className="tg-fields">
        {field('year', 'Year', '2004', { inputMode: 'numeric', maxLength: 4 })}
        {field('make', 'Make', 'Honda')}
        {field('model', 'Model', 'Civic')}
      </div>
      <button type="submit" className="tg-btn tg-btn-ink">Text us for a quote</button>
      <p className="mt-4">
        This opens a text with your car filled in. Attach the front, the side and the interior.{' '}
        <span className="tg-desk-only">On a computer? Call <a href={TEL}>(971) 222-7994</a>.</span>
      </p>
    </form>
  );
};

const SellAndManage = () => (
  <section id="junk" className="tg-day">
    <div className="tg-wrap tg-pair">
      <JunkCar />
      <div className="tg-manage">
        <h2 className="tg-h2">Manage a property?</h2>
        <p>Unauthorized or abandoned vehicles on an apartment, HOA or business lot? Private property impounds, at no cost to you.</p>
        <Link to="/services/private-property-impound" className="tg-go">How it works <ArrowRight className="w-5 h-5" /></Link>
      </div>
    </div>
  </section>
);

// Real Google reviews, word for word.
const LEAD_REVIEW = {
  name: 'Tawny Milton',
  text: 'Very easy, fast and good communication. After dealing with a different tow company for over 4 hours, Tow Guys came to help in 30 minutes. Highly recommend.',
};
const REVIEWS = [
  { name: 'Alex Ziegelmeier', text: 'Absolute Professionals!! I got into an accident with my BMW classic car and the tow process was lightning fast and without causing anymore additional damage to the car. Very happy!' },
  { name: 'Jim Bernard', text: 'On time and professional, if you need help or a tow tow guys are the ones to use. Alex picked up my old jag and dropped it off at my mechanics shop. Not often you can have a great experience when you need a car towed.' },
  { name: 'Geobuddy', text: 'This company made my day! My car broke down on the way up Mt Hood... I called a couple places and was eventually referred to these guys. When I called, the person who answered was super helpful.' },
  { name: 'Nicole Hansel', text: 'Super fast roadside assistance to get my key out of my locked car. I highly recommend them!' },
  { name: 'Nikki Harbert', text: 'Super helpful, kind, and great communication. They were also easy to reach every time I called.' },
];

const Reviews = () => (
  <section id="reviews" className="tg-reviews scroll-mt-16">
    <div className="tg-wrap">
      <h2 className="tg-h2">4.9 on Google, 69 reviews</h2>
      <blockquote className="tg-lead-review">
        <p>“{LEAD_REVIEW.text}”</p>
        <footer>{LEAD_REVIEW.name}</footer>
      </blockquote>
      <div className="tg-more-reviews">
        {REVIEWS.map((r) => (
          <blockquote key={r.name}>
            <p>“{r.text}”</p>
            <footer>{r.name}</footer>
          </blockquote>
        ))}
      </div>
      <a href={GOOGLE_REVIEWS} target="_blank" rel="noreferrer" className="tg-go mt-10">Read them all on Google <ArrowRight className="w-5 h-5" /></a>
    </div>
  </section>
);

export default function Home() {
  return (
    <main>
      <Helmet>
        <title>Tow Guys 24HR Roadside | 24/7 Towing in Gresham, OR</title>
        <meta name="description" content="Need a tow in Gresham, OR? Tow Guys offers 24/7 towing, roadside help, accident recovery, property impounds and cash for junk cars. Call 971-222-7994." />
        <meta property="og:title" content="Tow Guys 24HR Roadside | 24/7 Towing in Gresham, OR" />
        <meta property="og:description" content="24/7 towing, roadside assistance, accident recovery, and cash for junk cars in Gresham and East Portland. Call 971-222-7994." />
        <meta property="og:type" content="website" />
        <meta property="og:image" content="https://www.towguysgresham.com/images/og-share.jpg" />
        <meta property="og:url" content="https://www.towguysgresham.com/" />
        <link rel="canonical" href="https://www.towguysgresham.com/" />
        {/* The night photo is the largest thing on the first screen: fetch it first. */}
        <link rel="preload" as="image" type="image/webp" href="/images/hero-night-phone.webp" media="(max-width: 767px)" fetchPriority="high" />
        <link rel="preload" as="image" type="image/webp" href="/images/hero-night.webp" media="(min-width: 768px)" fetchPriority="high" />
      </Helmet>
      <Hero />
      <Police />
      <Services />
      <GotTowed />
      <SellAndManage />
      <Reviews />
    </main>
  );
}
