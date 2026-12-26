import React from 'react';
import { ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import Picture from '../components/Picture';
import type { GalleryImage } from '../data/serviceAreas';
import { ems } from './letters';
import Fit from './Fit';
import Roads from './Roads';
import Truck, { Layer, LoadPicture, onDeck, Wrecker, type AnyLoad } from './Truck';
import Verge from './Verge';

// The inner pages are one road too. Truck 22 rides beside whatever you're reading, held by CSS
// sticky (no script, so nothing to tremble), and drives under every overpass it meets.

/** The whole page: the truck stays in its lane from the first screen to the last call button. */
export default function Ride({ load, wrecker, children }: { load?: AnyLoad; wrecker?: boolean; children: React.ReactNode }) {
  return (
    <main className="asphalt ride-page">
      <div className="ride"><div className="ride-in">{wrecker ? <Wrecker eager /> : <Truck eager load={load} />}</div></div>
      {children}
    </main>
  );
}

type Trees = React.ComponentProps<typeof Verge>['trees'];

/** A stretch of road with words painted in your lane. */
export function Lane({ className = '', trees = [['l', 12, 2], ['r', 48, 1], ['l', 78, 1]], swap, children, ...rest }: { trees?: Trees; swap?: AnyLoad } & React.HTMLAttributes<HTMLElement>) {
  return (
    <section className={`line ${className}`} {...rest}>
      <Verge trees={trees} />
      {swap && <div className="swap swap-all"><Swap load={swap} /></div>}
      <div className="lane">{children}</div>
    </section>
  );
}

/** Breaks a phrase into painted lines a phone's lane can hold. */
export function paintLines(words: string, most = 5.4) {
  const out: string[] = [];
  for (const w of words.split(' ')) {
    const last = out[out.length - 1];
    if (last && ems(`${last} ${w}`) <= most) out[out.length - 1] = `${last} ${w}`;
    else out.push(w);
  }
  return out;
}

/** One line of a list: the part before the | painted, the rest in plain text. */
export const Painted = ({ text }: { text: string }) => {
  const [big, rest = ''] = text.split('|');
  return (<><b className="paint"><Fit lines={paintLines(big)} /></b>{rest && <span className="after">{rest.replace(/^, /, '').trim()}</span>}</>);
};

/** Night: the same truck in the same place, after dark. It shows only inside its own stretch of road. */
export function Night({ children, ...rest }: { children: React.ReactNode } & React.HTMLAttributes<HTMLElement>) {
  return (
    <section className="night line" {...rest}>
      <div className="rig" aria-hidden="true">
        <img className="beams" src="/road/beams.webp" alt="" width={450} height={560} loading="lazy" decoding="async" />
        <Truck load="car" />
      </div>
      <div className="lane">{children}</div>
    </section>
  );
}

/** What's on the deck while this stretch goes by. The truck underneath never moves. */
export const Swap = ({ load }: { load: AnyLoad }) => (
  <div className="rig" aria-hidden="true">
    <div className="truck"><LoadPicture load={load} v={onDeck(load)} className="is-on" /><Layer name="cab" /></div>
  </div>
);

/** An overpass: full width, for anything longer than a few words. */
export function Overpass({ pale, title, lead, photo, children, ...rest }: { pale?: boolean; title: React.ReactNode; lead?: React.ReactNode; photo?: GalleryImage; children?: React.ReactNode } & Omit<React.HTMLAttributes<HTMLElement>, 'title'>) {
  return (
    <section className={`over over-page ${pale ? 'over-pale' : ''}`} {...rest}>
      <div className={photo ? 'over-in' : 'over-in over-plain'}>
        <div className="over-copy">{title}{lead}</div>
        {photo && <Picture src={photo.src} alt={photo.alt} sizes="(min-width: 900px) 62vw, 100vw" className="over-photo" width={1600} height={1200} />}
        {children && <div className="over-rest">{children}</div>}
      </div>
    </section>
  );
}

/** The arrow painted in a turn lane. */
export const TurnArrow = () => (
  <svg className="turn" viewBox="0 0 60 130" aria-hidden="true"><path d="M8 130V62C8 40 20 30 34 30V8l24 34-24 34V52c-6 0-10 4-10 12v66z" fill="currentColor" /></svg>
);

/** Turnoffs: painted names, each with its arrow. */
export const Turnoffs = ({ items }: { items: { to: string; name: string; note?: string; more?: string }[] }) => (
  <ul className="turnoffs">
    {items.map((t) => (
      <li key={t.to}>
        <Link to={t.to}>
          <TurnArrow />
          <span className="paint"><Fit lines={t.name.split(' ')} /></span>
          {t.note && <small><Roads text={t.note} /></small>}
          {t.more && <p>{t.more} <ArrowRight className="inline w-5 h-5" aria-hidden="true" /></p>}
        </Link>
      </li>
    ))}
  </ul>
);

/** Pages that are all reading (news, privacy): a sheet of paper beside the truck, full width on a phone. */
export const Paper = ({ children }: { children: React.ReactNode }) => <div className="paper"><div className="paper-in">{children}</div></div>;
