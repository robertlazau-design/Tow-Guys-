import { useEffect, useState } from 'react';
import { Facebook, Instagram, Menu, Phone } from 'lucide-react';
import { Link, Route, Routes, useLocation } from 'react-router-dom';
import Home from './pages/Home';
import Privacy from './pages/Privacy';
import Espanol from './pages/Espanol';
import ServiceArea from './pages/ServiceArea';
import ServicePage from './pages/ServicePage';
import ES_PAGES from './data/es';
import SERVICE_AREAS from './data/serviceAreas';
import SERVICES from './data/services';
import MobileMenu from './components/MobileMenu';
import SendLocation from './components/SendLocation';
import { LanguageLink, useEs } from './lang';

const TEL = 'tel:9712227994';

const Logo = ({ className = '' }: { className?: string }) => (
  <img src="/logo-on-dark.webp" alt="Tow Guys 24 hr Roadside" width={560} height={123} className={`w-auto ${className}`} />
);

const Header = ({ isMenuOpen, openMenu }: { isMenuOpen: boolean; openMenu: () => void }) => {
  const { pathname } = useLocation();
  const es = useEs();
  const link = (active: boolean) => `${active ? 'on' : ''}`;
  return (
    <header className="top">
      <Link to={es ? '/es' : '/'} onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} className="shrink-0">
        <Logo className="h-8 md:h-10" />
      </Link>
      <nav className="hidden lg:flex items-center gap-8 ml-auto mr-8" aria-label={es ? 'Principal' : 'Main'}>
        {es
          ? ES_PAGES.slice(1).map((p) => <Link key={p.path} to={p.path} className={link(pathname === p.path)}>{p.nav}</Link>)
          : <Link to="/towing/gresham" className={link(pathname.startsWith('/towing/'))}>Service areas</Link>}
        {/* Plain link so the browser scrolls to the section, from any page */}
        <a href={es ? '/es#corralon' : '/#recovery'} className={link(false)}>{es ? '¿Se llevaron su carro?' : 'Car got towed?'}</a>
        <LanguageLink />
      </nav>
      {/* Beside the menu button on phones. The narrowest ones find it in the menu. */}
      <LanguageLink className="lang lg:hidden max-[359px]:hidden" />
      <a href={TEL} className="btn btn-call btn-small hidden md:inline-flex max-lg:mr-3"><Phone className="w-4 h-4" /> (971) 222-7994</a>
      <button type="button" onClick={openMenu} className="btn btn-line btn-small lg:hidden" aria-label={es ? 'Abrir menú' : 'Open menu'} aria-expanded={isMenuOpen}>
        <Menu className="w-5 h-5" /> {es ? 'Menú' : 'Menu'}
      </button>
    </header>
  );
};

/** The yard at noon. The background is the photo's own sky, so the scene rises out of the page. */
const Footer = () => {
  const es = useEs();
  return (
  <footer className="foot">
    <div className="wrap foot-in">
      <div>
        <Logo className="h-12 md:h-14" />
        <address>
          28901 SE Dodge Park Blvd<br />
          Gresham, OR 97080<br />
          {es ? 'Abierto las 24 horas, con licencia y seguro' : 'Open 24 hours, licensed and insured'}
        </address>
        <div className="flex gap-2 -ml-3">
          <a href="https://www.instagram.com/towguysgresham" target="_blank" rel="noreferrer" aria-label="Instagram" className="social"><Instagram className="w-5 h-5" /></a>
          <a href="https://www.facebook.com/TowGuysPortland" target="_blank" rel="noreferrer" aria-label="Facebook" className="social"><Facebook className="w-5 h-5" /></a>
        </div>
      </div>
      {es ? (
        <>
          <nav aria-label="En español">
            <h2>En español</h2>
            <ul>{ES_PAGES.map((p) => <li key={p.path}><Link to={p.path}>{p.name}</Link></li>)}</ul>
          </nav>
          <div>
            <h2>Zonas que cubrimos</h2>
            <ul className="two">{SERVICE_AREAS.map((a) => <li key={a.slug} className="py-[7px]">{a.name}, OR</li>)}</ul>
          </div>
        </>
      ) : (
        <>
          <nav aria-label="Services">
            <h2>Services</h2>
            <ul>{SERVICES.map((s) => <li key={s.slug}><Link to={`/services/${s.slug}`}>{s.name}</Link></li>)}</ul>
          </nav>
          <nav aria-label="Service areas">
            <h2>Service areas</h2>
            <ul className="two">{SERVICE_AREAS.map((a) => <li key={a.slug}><Link to={`/towing/${a.slug}`}>{a.name}, OR</Link></li>)}</ul>
          </nav>
        </>
      )}
      <a href={TEL} className="foot-number">971-222-7994<span className="sr-only">{es ? ', llame a Tow Guys' : ', call Tow Guys'}</span></a>
    </div>
    <picture className="foot-yard">
      <source media="(max-width: 767px)" srcSet="/images/yard-noon-phone.webp" type="image/webp" />
      <source srcSet="/images/yard-noon.webp" type="image/webp" />
      <img src="/gallery/gallery10.jpg" alt="The Tow Guys yard and office on SE Dodge Park Blvd in Gresham, with a wrecker parked out front" width={1600} height={810} loading="lazy" decoding="async" />
    </picture>
    <p className="legal">
      <span>© {new Date().getFullYear()} Tow Guys LLC</span>
      <LanguageLink />
      {es ? <a href="/privacy" hrefLang="en">Privacidad (en inglés)</a> : <Link to="/privacy">Privacy policy</Link>}
    </p>
  </footer>
  );
};

/** Call and Text my location, pinned to the bottom on phones, on every page. */
const PhoneBar = () => {
  const es = useEs();
  return (
    <aside data-spot="mobile-bar" className="bar md:hidden" aria-label={es ? 'Llamar o mandar texto' : 'Call or text'}>
      <a href={TEL} className="btn btn-call"><Phone className="w-5 h-5" /> {es ? 'Llamar' : 'Call now'}</a>
      <SendLocation className="btn-white" />
    </aside>
  );
};

export default function App() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { pathname } = useLocation();
  useEffect(() => setIsMenuOpen(false), [pathname]);

  return (
    <div className="min-h-screen flex flex-col font-sans selection:bg-[var(--hot)] selection:text-[var(--hot-ink)]">
      <Header isMenuOpen={isMenuOpen} openMenu={() => setIsMenuOpen(true)} />
      <MobileMenu isOpen={isMenuOpen} onClose={() => setIsMenuOpen(false)} />
      <div className="flex-1 flex flex-col">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/towing/:city" element={<ServiceArea />} />
          <Route path="/services/:service" element={<ServicePage />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route path="/es/*" element={<Espanol />} />
        </Routes>
      </div>
      <Footer />
      <PhoneBar />
    </div>
  );
}
