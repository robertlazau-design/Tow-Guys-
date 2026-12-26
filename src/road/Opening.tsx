// The first screen, three ways, with three letterings for the phone number (Dec 26, 2026).
//
// PREVIEW ONLY. Robert's brother didn't like the number painted in three big stacked rows, so these are
// for him to choose from. Once he picks: keep that one opening and that one lettering, and delete the
// other two, <Switch> and its styles (.switch in road.css), and the unused public/fonts/number-*.woff2.
// A link can open on any mix: /?open=2&number=plate
import React, { useEffect, useState } from 'react';
import { Phone } from 'lucide-react';
import Truck from './Truck';
import Fit from './Fit';
import Verge from './Verge';
import { ems } from './letters';

const TEL = 'tel:9712227994';
const GOOGLE_REVIEWS = 'https://www.google.com/search?q=Tow+Guys+24HR+Roadside+Gresham';

type Open = '1' | '2' | '3';
type Lettering = 'sign' | 'plate' | 'block';
const OPENINGS: [Open, string, Lettering][] = [['1', 'Road sign', 'sign'], ['2', 'Words first', 'plate'], ['3', 'Two rows', 'plate']];
const LETTERINGS: [Lettering, string][] = [['sign', 'Highway sign'], ['plate', 'License plate'], ['block', 'Block']];

// How wide each character is, in digit heights. (The block lettering's are in letters.ts.)
const EM: Record<'sign' | 'plate', Record<string, number>> = {
  sign: { ' ': 0.35, '(': 0.532, ')': 0.532, '-': 0.586, 1: 0.57, 2: 0.859, 4: 0.915, 7: 0.759, 9: 0.872 },
  plate: { ' ': 0.286, '(': 0.47, ')': 0.47, '-': 0.529, 1: 0.456, 2: 0.713, 4: 0.777, 7: 0.644, 9: 0.689 },
};
const wide = (t: string, l: Lettering) => (l === 'block' ? ems(t) : Number([...t].reduce((n, c) => n + EM[l][c], 0).toFixed(3)));

/** The phone number. Every row is one size, set by the widest row, in whichever lettering is on. */
const Num = ({ rows }: { rows: string[] }) => {
  const w = (l: Lettering) => Math.max(...rows.map((r) => wide(r, l)));
  return (
    <span className="fitbox num" style={{ '--sign': w('sign'), '--plate': w('plate'), '--block': w('block') } as React.CSSProperties}>
      {rows.map((r, i) => <React.Fragment key={r}>{i > 0 && ' '}<span className="fit">{r}</span></React.Fragment>)}
    </span>
  );
};

const H1 = () => <h1>Tow Guys: 24/7 towing, roadside assistance and cash for junk cars in Gresham, OR</h1>;
const Proof = () => (
  <p className="hero-proof">
    <a href={GOOGLE_REVIEWS} target="_blank" rel="noreferrer">4.9 on Google, 69 reviews</a>
    <span>Licensed and insured</span>
  </p>
);
const Call = () => (
  <a href={TEL} data-spot="hero" className="btn btn-call btn-big hero-call">
    <Phone className="w-7 h-7" />
    <span><b>Call now</b><small>A real person answers, day or night</small></span>
  </a>
);

/** 1. The number on one line, on a sign over the road. Truck 22 comes out from under it. */
const Sign = () => (
  <>
    <div className="gantry">
      <div className="gantry-sign">
        <H1 />
        <a href={TEL} data-spot="big-number"><Num rows={['971-222-7994']} /><em className="sr-only">, call Tow Guys</em></a>
      </div>
    </div>
    <div className="hero-in">
      <p className="hero-words paint"><Fit lines={['Open', '24 hours']} /></p>
      <Proof />
      <Call />
    </div>
  </>
);

/** 2. What we do for you, painted big. The number is on the button. */
const Words = () => (
  <div className="hero-in">
    <p className="hero-words paint"><Fit lines={['We\u2019ll', 'come', 'get you']} /></p>
    <div className="hero-side">
      <a href={TEL} data-spot="big-number" className="btn btn-call hero-button">
        <small>Call now, 24/7</small>
        <Num rows={['(971) 222-7994']} /><em className="sr-only">, call Tow Guys</em>
      </a>
      <H1 />
      <Proof />
    </div>
  </div>
);

/** 3. Still painted on the road, but in two rows, the way a number is written. */
const TwoRows = () => (
  <div className="hero-in">
    <H1 />
    <a href={TEL} data-spot="big-number" className="hero-two"><Num rows={['(971)', '222-7994']} /><em className="sr-only">, call Tow Guys</em></a>
    <Proof />
    <Call />
  </div>
);

const Switch = ({ open, number, set }: { open: Open; number: Lettering; set: (o: Open, n: Lettering) => void }) => (
  <aside className="switch" aria-label="Preview only: choose an opening">
    <div>{OPENINGS.map(([o, name, n]) => <button key={o} type="button" aria-pressed={open === o} aria-label={`Opening ${o}: ${name}`} onClick={() => set(o, n)}>{o}</button>)}</div>
    <div>{LETTERINGS.map(([n, name]) => <button key={n} type="button" data-n={n} aria-pressed={number === n} aria-label={`971, ${name} lettering`} onClick={() => set(open, n)}>971</button>)}</div>
  </aside>
);

export default function Opening() {
  const [{ open, number }, setPick] = useState<{ open: Open; number: Lettering }>({ open: '1', number: 'sign' });
  useEffect(() => {
    const q = new URLSearchParams(window.location.search);
    const o = OPENINGS.find(([k]) => k === q.get('open')) ?? OPENINGS[0];
    setPick({ open: o[0], number: LETTERINGS.find(([k]) => k === q.get('number'))?.[0] ?? o[2] });
  }, []);
  useEffect(() => {
    document.documentElement.dataset.number = number; // the footer's number wears it too
    return () => { delete document.documentElement.dataset.number; };
  }, [number]);
  const set = (o: Open, n: Lettering) => {
    setPick({ open: o, number: n });
    const u = new URL(window.location.href);
    u.searchParams.set('open', o); u.searchParams.set('number', n);
    window.history.replaceState(window.history.state, '', u);
    window.scrollTo({ top: 0, behavior: 'instant' });
  };
  return (
    <>
      <section className="hero line" data-open={open} data-number={number}>
        <Verge trees={[['l', 52, 1], ['r', -6, 2], ['l', -14, 2]]} />
        <Truck eager className="hero-truck" />
        {open === '1' ? <Sign /> : open === '2' ? <Words /> : <TwoRows />}
      </section>
      <Switch open={open} number={number} set={set} />
    </>
  );
}
