import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { X, Phone, ChevronRight } from 'lucide-react';
import { LanguageLink, useEs } from '../lang';
import ES_PAGES from '../data/es';
import SERVICES from '../data/services';
import SERVICE_AREAS from '../data/serviceAreas';

/** Full-screen navigation for phones (the wide header shows links inline). */
export default function MobileMenu({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const es = useEs();
  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', onKey);
      document.body.style.overflow = '';
    };
  }, [isOpen, onClose]);

  // Stays in the page for a moment after closing, so it can fade out.
  const [shown, setShown] = useState(isOpen);
  useEffect(() => {
    if (isOpen) { setShown(true); return; }
    const t = window.setTimeout(() => setShown(false), 200);
    return () => window.clearTimeout(t);
  }, [isOpen]);
  if (!isOpen && !shown) return null;

  const rowClass =
    'paint flex items-center justify-between py-4 border-b-2 border-white/20 text-[1.625rem]';

  return (
    <div
      data-open={isOpen}
      inert={!isOpen}
      className="menu fixed inset-0 z-[110] bg-[var(--ink)] text-white flex flex-col lg:hidden"
      role="dialog"
      aria-modal="true"
      aria-label={es ? 'Menú' : 'Menu'}
    >
      <div className="flex items-center justify-between p-4 border-b border-white/10">
        <span className="text-base font-bold text-white/80">{es ? 'Menú' : 'Menu'}</span>
        <button
          onClick={onClose}
          className="w-12 h-12 bg-white/10 flex items-center justify-center"
          aria-label={es ? 'Cerrar menú' : 'Close menu'}
        >
          <X className="w-6 h-6" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-5 pb-8">
        <Link to={es ? '/es' : '/'} onClick={onClose} className={rowClass}>
          {es ? 'Inicio' : 'Home'} <ChevronRight className="w-5 h-5 text-white/60" />
        </Link>
        {/* Plain link so the browser scrolls to the section, from any page */}
        <a href={es ? '/es#corralon' : '/#recovery'} onClick={onClose} className={rowClass}>
          {es ? '¿Se llevaron su carro?' : 'Car Got Towed?'} <ChevronRight className="w-5 h-5 text-white/60" />
        </a>
        {es && ES_PAGES.slice(1).map((p) => (
          <Link key={p.path} to={p.path} onClick={onClose} className={rowClass}>
            {p.name} <ChevronRight className="w-5 h-5 text-white/60" />
          </Link>
        ))}
        <LanguageLink onClick={onClose} className={rowClass}><ChevronRight className="w-5 h-5 text-white/60" /></LanguageLink>

        {!es && <>
        <p className="text-base font-bold text-white/70 mt-8 mb-1">Services</p>
        {SERVICES.map((s) => (
          <Link key={s.slug} to={`/services/${s.slug}`} onClick={onClose} className={rowClass}>
            {s.name} <ChevronRight className="w-5 h-5 text-white/60" />
          </Link>
        ))}

        <p className="text-base font-bold text-white/70 mt-8 mb-1">Service Areas</p>
        <div className="grid grid-cols-2 gap-x-6">
          {SERVICE_AREAS.map((c) => (
            <Link key={c.slug} to={`/towing/${c.slug}`} onClick={onClose} className="paint flex items-center min-h-14 border-b-2 border-white/20 text-[1.25rem]">
              {c.name}
            </Link>
          ))}
        </div>
        </>}
      </nav>

      <div className="p-4 border-t border-white/10">
        <a
          href="tel:9712227994"
          data-spot="menu"
          className="btn btn-call w-full"
        >
          <Phone className="w-5 h-5" />
          {es ? 'Llamar al' : 'Call'} (971) 222-7994
        </a>
      </div>
    </div>
  );
}
