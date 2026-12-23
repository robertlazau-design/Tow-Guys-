import React from 'react';
import { ArrowRight, MapPin, Phone } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import Picture from '../components/Picture';
import OneTake from '../film/OneTake';
import { NUMBER, TALL } from '../film/shots';
import LoadYours from '../film/LoadYours';

const TEL = 'tel:9712227994';
const MAPS = 'https://maps.google.com/?q=28901+SE+Dodge+Park+Blvd,+Gresham,+OR+97080';
const GOOGLE_REVIEWS = 'https://www.google.com/search?q=Tow+Guys+24HR+Roadside+Gresham';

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
const Manage = () => (
  <section className="spot">
    <div className="tg-wrap spot-in">
      <h2>Someone in your spot?</h2>
      <div className="spot-copy">
        <p>Apartments, HOAs and businesses: we remove unauthorized and abandoned vehicles, at no cost to you.</p>
        <Link to="/services/private-property-impound" className="tg-go">Private property impounds <ArrowRight className="w-5 h-5" /></Link>
      </div>
      <img
        className="spot-truck"
        srcSet="/film/wrecker-900.webp 900w, /film/wrecker-1502.webp 1502w"
        sizes="(min-width: 900px) 58vw, 105vw"
        src="/film/wrecker-900.webp"
        alt="Tow Guys’ white wrecker with its boom raised"
        width={1502}
        height={954}
        loading="lazy"
        decoding="async"
      />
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
        {/* The number on the truck is the first thing people need: fetch it first. */}
        <link rel="preload" as="image" type="image/webp" href="/film/tower-760.webp" media={TALL} imageSrcSet={NUMBER.tall} imageSizes={NUMBER.sizes} fetchPriority="high" />
        <link rel="preload" as="image" type="image/webp" href="/film/number-860.webp" media={`not all and ${TALL}`} imageSrcSet={NUMBER.wide} imageSizes={NUMBER.sizes} fetchPriority="high" />
      </Helmet>
      <OneTake />
      <GotTowed />
      <LoadYours />
      <Manage />
      <Reviews />
    </main>
  );
}
