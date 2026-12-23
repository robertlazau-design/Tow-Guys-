import { useEffect, useState } from 'react';
import { Facebook, Instagram, Menu, Phone } from 'lucide-react';
import { Link, NavLink, Route, Routes, useLocation } from 'react-router-dom';
import Home from './pages/Home';
import BlogIndex from './pages/BlogIndex';
import Privacy from './pages/Privacy';
import ServiceArea from './pages/ServiceArea';
import ServicePage from './pages/ServicePage';
import SERVICE_AREAS from './data/serviceAreas';
import SERVICES from './data/services';
import MobileMenu from './components/MobileMenu';
import SendLocation from './components/SendLocation';
import { usePageEffects } from './effects';

const TEL = 'tel:9712227994';

const Logo = ({ className = '' }: { className?: string }) => (
  <img src="/logo-on-dark.webp" alt="Tow Guys 24 hr Roadside" width={560} height={123} className={`w-auto ${className}`} />
);

const Header = ({ isMenuOpen, openMenu }: { isMenuOpen: boolean; openMenu: () => void }) => {
  const { pathname } = useLocation();
  const link = (active: boolean) => `tg-nav ${active ? 'tg-nav-on' : ''}`;
  return (
    <header className="tg-header">
      <Link to="/" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} className="shrink-0">
        <Logo className="h-8 md:h-10" />
      </Link>
      <nav className="hidden lg:flex items-center gap-8 ml-auto mr-8" aria-label="Main">
        <Link to="/towing/gresham" className={link(pathname.startsWith('/towing/'))}>Service areas</Link>
        {/* Plain link so the browser scrolls to the section, from any page */}
        <a href="/#recovery" className={link(false)}>Car got towed?</a>
        <NavLink to="/blog" className={({ isActive }) => link(isActive)}>News and tips</NavLink>
      </nav>
      <a href={TEL} className="tg-btn tg-btn-call tg-btn-small hidden md:inline-flex max-lg:ml-auto max-lg:mr-3"><Phone className="w-4 h-4" /> (971) 222-7994</a>
      <button type="button" onClick={openMenu} className="tg-btn tg-btn-line tg-btn-small lg:hidden" aria-label="Open menu" aria-expanded={isMenuOpen}>
        <Menu className="w-5 h-5" /> Menu
      </button>
    </header>
  );
};

/** The yard at noon. The background is the photo's own sky, so the scene rises out of the page. */
const Footer = () => (
  <footer className="tg-footer">
    <div className="tg-wrap tg-footer-in">
      <div>
        <Logo className="h-12 md:h-14" />
        <address>
          28901 SE Dodge Park Blvd<br />
          Gresham, OR 97080<br />
          Open 24 hours, licensed and insured
        </address>
        <div className="flex gap-2 -ml-3">
          <a href="https://www.instagram.com/towguysgresham" target="_blank" rel="noreferrer" aria-label="Instagram" className="tg-social"><Instagram className="w-5 h-5" /></a>
          <a href="https://www.facebook.com/TowGuysPortland" target="_blank" rel="noreferrer" aria-label="Facebook" className="tg-social"><Facebook className="w-5 h-5" /></a>
        </div>
      </div>
      <nav aria-label="Services">
        <h2>Services</h2>
        <ul>{SERVICES.map((s) => <li key={s.slug}><Link to={`/services/${s.slug}`}>{s.name}</Link></li>)}</ul>
      </nav>
      <nav aria-label="Service areas">
        <h2>Service areas</h2>
        <ul className="tg-two">{SERVICE_AREAS.map((a) => <li key={a.slug}><Link to={`/towing/${a.slug}`}>{a.name}, OR</Link></li>)}</ul>
      </nav>
      <a href={TEL} className="tg-footer-number" aria-label="971-222-7994, call Tow Guys">971-222-7994</a>
    </div>
    <picture className="tg-yard">
      <source media="(max-width: 767px)" srcSet="/images/yard-noon-phone.webp" type="image/webp" />
      <source srcSet="/images/yard-noon.webp" type="image/webp" />
      <img src="/gallery/gallery10.jpg" alt="The Tow Guys yard and office on SE Dodge Park Blvd in Gresham, with a wrecker parked out front" width={1600} height={810} loading="lazy" decoding="async" />
    </picture>
    <p className="tg-legal">
      <span>© {new Date().getFullYear()} Tow Guys LLC</span>
      <Link to="/privacy">Privacy policy</Link>
    </p>
  </footer>
);

/**
 * Call and Text my location, pinned to the bottom on phones. On the home page
 * it waits until the hero's own copies of these buttons have scrolled away.
 */
const PhoneBar = () => {
  const { pathname } = useLocation();
  const [tucked, setTucked] = useState(pathname === '/');
  useEffect(() => {
    const hero = document.querySelector('[data-hero-actions]');
    if (!hero || typeof IntersectionObserver === 'undefined') {
      setTucked(false);
      return;
    }
    const io = new IntersectionObserver(([entry]) => setTucked(entry.isIntersecting));
    io.observe(hero);
    return () => io.disconnect();
  }, [pathname]);
  return (
    <div data-spot="mobile-bar" className={`tg-bar md:hidden ${tucked ? 'tg-bar-tucked' : ''}`}>
      <a href={TEL} className="tg-btn tg-btn-call"><Phone className="w-5 h-5" /> Call</a>
      <SendLocation className="tg-btn-white" />
    </div>
  );
};

export default function App() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { pathname } = useLocation();
  usePageEffects();
  useEffect(() => setIsMenuOpen(false), [pathname]);

  return (
    <div className="min-h-screen flex flex-col font-sans selection:bg-[var(--orange)] selection:text-[var(--night)]">
      <Header isMenuOpen={isMenuOpen} openMenu={() => setIsMenuOpen(true)} />
      <MobileMenu isOpen={isMenuOpen} onClose={() => setIsMenuOpen(false)} />
      <div className="flex-1 flex flex-col">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/blog" element={<BlogIndex />} />
          <Route path="/towing/:city" element={<ServiceArea />} />
          <Route path="/services/:service" element={<ServicePage />} />
          <Route path="/privacy" element={<Privacy />} />
        </Routes>
      </div>
      <Footer />
      <PhoneBar />
    </div>
  );
}
