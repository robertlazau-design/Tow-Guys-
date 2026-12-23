import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import SendLocation, { openText } from '../components/SendLocation';
import { trackLead } from '../leadEvents';
import { RoadCanvas } from './road';
import ADVANCE from './letters.json';

// "What are we picking up?" Whatever the visitor types is loaded onto truck 22
// in the same 3D letters as the phone number, then goes into their text.
// Each letter is its own small picture (public/film/letters), rendered once at
// the middle of the deck and moved along it in the photo's perspective.

const AX = 766, GY = 858; // truck 22, as in shots.tsx
const F = (26 / 36) * 1600;
const SIZE = 1.72987, TRACK = 1.03, DECK = 6.12, MAX = 18;
const YAW = Math.atan2(3137 - 800, F);
const N = [-Math.cos(YAW), Math.sin(YAW), 0];

type V = [number, number, number];
const onDeck = (x: number, y: number): V => {
  const d: V = [x - 800, F, 600 - y];
  const k = 6.42 / (d[0] * N[0] + d[1] * N[1]);
  return [d[0] * k, d[1] * k, d[2] * k];
};
const A = onDeck(704, 634), B = onDeck(1392, 646), HOME = onDeck(980, 638.8);
const LEN = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]);
const spot = (s: number) => {
  const p = A.map((a, i) => a + ((B[i] - a) * s) / LEN);
  return { x: 800 + (F * p[0]) / p[1], y: 600 - (F * p[2]) / p[1], k: HOME[1] / p[1] };
};

const place = (x: number, y: number, w: number): React.CSSProperties => ({
  left: `calc(var(--cx) + var(--u) * ${(x - AX).toFixed(2)})`,
  top: `calc(var(--gl) + var(--u) * ${(y - GY).toFixed(2)})`,
  width: `calc(var(--u) * ${w.toFixed(2)})`,
});

export const clean = (s: string) => s.toUpperCase().normalize('NFD').replace(/[^A-Z0-9&' -]/g, '');

export function Letters({ text }: { text: string }) {
  const advance = ADVANCE as Record<string, number>;
  const total = [...text].reduce((sum, c) => sum + (advance[c] ?? 0.3) * TRACK * SIZE, 0);
  const fit = Math.min(1, DECK / Math.max(total, 0.01));
  let s = 0.06;
  return (
    <div aria-hidden="true">
      {[...text].map((c, i) => {
        const here = spot(s);
        s += (advance[c] ?? 0.3) * TRACK * SIZE * fit;
        if (c === ' ') return null;
        const k = here.k * fit;
        return (
          <img
            key={`${i}${c}`}
            src={`/film/letters/${c.charCodeAt(0)}.webp`}
            alt=""
            width={190}
            height={220}
            decoding="async"
            className="loady-letter"
            style={{ ...place(here.x - 50 * k, here.y - 198.8 * k, 190 * k), zIndex: MAX - i }}
          />
        );
      })}
    </div>
  );
}

export default function LoadYours() {
  const root = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [car, setCar] = useState('');
  const [near, setNear] = useState(false);

  useEffect(() => {
    const el = root.current!;
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let road: RoadCanvas | null = null;
    let raf = 0, last = 0;
    const truck = () => el.querySelector<HTMLElement>('.film-truck')!;
    const rig = el.querySelector<HTMLElement>('.loady-rig')!;
    let box: [number, number, number] = [0, 0, 1];
    const measure = () => {
      const t = truck();
      const k = t.offsetWidth / 1300;
      box = [t.offsetLeft - 120 * k, t.offsetTop - 390 * k, k];
      road?.resize(el.clientWidth, el.clientHeight);
    };
    const frame = (time: number) => {
      raf = requestAnimationFrame(frame);
      const dt = Math.min((time - (last || time)) / 1000, 0.05);
      last = time;
      if (!road?.has('day')) return;
      road.draw(['day', box], null, 0, 1150 * dt, time / 1000);
      rig.style.transform = `translate3d(0, ${((Math.sin(time / 97) * 0.5 + Math.sin(time / 43) * 0.35) * box[2]).toFixed(2)}px, 0)`;
    };
    // Wait until the section is close before loading anything for it.
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setNear(true);
        if (still) return;
        if (!road && (road = RoadCanvas.create(canvas.current!))) {
          measure();
          road.load('day').then(() => { el.dataset.rolling = ''; }).catch(() => undefined);
        }
        if (road && !raf) { last = 0; raf = requestAnimationFrame(frame); }
      } else {
        cancelAnimationFrame(raf);
        raf = 0;
      }
    }, { rootMargin: '300px' });
    io.observe(el);
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
    };
  }, []);

  const name = car.trim();
  const junk = (e: React.MouseEvent<HTMLButtonElement>) => {
    trackLead('Junk Car Quote Click', e.currentTarget);
    openText(`Junk Car Quote Request: ${name || '(year, make, model)'}. (I am attaching my 3 photos to this text now).`);
  };

  return (
    <section ref={root} id="junk" className="loady scroll-mt-16">
      <div className="loady-set" aria-hidden="true">
        <img src="/film/still-day.webp" alt="" width={880} height={840} loading="lazy" className="film-still" style={place(-300, -700, 2200)} />
      </div>
      <canvas ref={canvas} aria-hidden="true" />
      <div className="film-shade" aria-hidden="true" />
      <div className="loady-set loady-rig" aria-hidden="true">
        {near && <Letters text={clean(car).trim() || 'YOUR CAR'} />}
        <img
          srcSet="/film/truck22-1500.webp 1500w, /film/truck22-2600.webp 2600w"
          sizes="(max-width: 767px) 115vw, 98vw"
          src="/film/truck22-1500.webp"
          alt=""
          width={1300}
          height={480}
          loading="lazy"
          decoding="async"
          className="film-truck"
          style={{ ...place(120, 390, 1300), zIndex: MAX + 1 }}
        />
      </div>
      <form className="loady-form" onSubmit={(e) => e.preventDefault()}>
        <div className="loady-ask">
          <label htmlFor="car">What are we picking up?</label>
          <input id="car" name="car" value={car} maxLength={MAX} onChange={(e) => setCar(e.target.value)} placeholder="2004 Honda Civic" autoComplete="off" autoCapitalize="words" enterKeyHint="done" />
        </div>
        <div className="loady-do">
          <SendLocation className="tg-btn-call" label="Text it with my location" vehicle={name} />
          <button type="button" className="tg-btn tg-btn-ink" onClick={junk}>Get a junk car quote</button>
          <p>For a junk car quote, attach 3 photos to the text. <Link to="/services/junk-car-removal">How cash for junk cars works</Link></p>
        </div>
      </form>
    </section>
  );
}
