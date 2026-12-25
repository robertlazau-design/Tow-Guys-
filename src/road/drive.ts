// What scrolling does. The browser's own sticky positioning does the driving
// (see .ride in road.css); this only adds what a sticky element can't:
//   1. the hero truck pulls away,
//   2. the deck slides back, winches the load up and slides home,
//   3. the truck leaves ahead of you after the last town,
//   4. the wrecker pulls a car out of the reserved spot.
// Without this script, or with reduced motion, every truck is parked and loaded.
import { COS, DECK_Z, LOADS, SIN, type LoadKey } from './Truck';

const SLIDE = 3.2; // metres the deck slides back
const TAIL = 9.15;
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (t: number) => { const c = clamp(t); return c * c * (3 - 2 * c); };
const span = (v: number, a: number, b: number) => clamp((v - a) / (b - a));

export function startDrive(root: HTMLElement) {
  const q = <T extends HTMLElement = HTMLElement>(s: string) => root.querySelector<T>(s)!;
  const hero = q('.hero .truck');
  const ride = q('.ride');
  const truck = q('.ride .truck');
  const lot = q('.lot-stage');
  const job = q('.lot-job');
  let m = 1, vh = 1, stick = 0, heroTop = 0, rideTop = 0, rideEnd = 0, lotMid = 0;
  let p = -1, raf = 0;

  const measure = () => {
    const y = window.scrollY;
    vh = window.innerHeight;
    m = truck.offsetWidth / 3.5;
    stick = parseFloat(getComputedStyle(q('.ride-in')).top) || 0;
    heroTop = hero.getBoundingClientRect().top + y - (hero.dataset.dy ? parseFloat(hero.dataset.dy) : 0);
    const r = ride.getBoundingClientRect();
    rideTop = r.top + y;
    rideEnd = r.bottom + y;
    const l = lot.getBoundingClientRect();
    lotMid = l.top + y + 3.1 * m;
    ask();
  };

  const frame = () => {
    raf = 0;
    const s = window.scrollY;

    // 1. Pull away
    // (gone before the stalled car, which waits in the same lane, comes into view)
    const carTop = rideTop - 7.1 * m;
    const off = clamp((s - 12) / Math.max(120, carTop - vh - 12));
    const dy = off ** 1.8 * (vh - heroTop + (carTop - vh) + 1.5 * m);
    hero.dataset.dy = String(dy);
    hero.style.transform = `translate3d(0, ${dy.toFixed(1)}px, 0)`;
    hero.style.visibility = off >= 1 ? 'hidden' : '';

    // 2. Load up. Finishes just as the truck starts to ride along.
    const end = rideTop - stick;
    const target = span(s, end - 11.5 * m, end - 0.4 * m);
    p = p < 0 || Math.abs(target - p) < 0.002 ? target : p + (target - p) * 0.22;
    const bed = truck.querySelector<HTMLElement>('.t-bed')!;
    const load = truck.querySelector<HTMLElement>('.t-load');
    const cable = truck.querySelector<HTMLElement>('.t-cable')!;
    const open = ease(span(p, 0, 0.26)) - ease(span(p, 0.74, 1));
    const slide = SLIDE * open;
    bed.style.transform = `translate3d(0, ${(-slide * SIN * m).toFixed(1)}px, 0) scaleY(${(1 - 0.075 * open).toFixed(4)})`;
    truck.classList.toggle('is-open', open > 0.01);
    truck.classList.toggle('is-working', p > 0.001 && p < 0.999);
    if (load) {
      const kind = (Object.keys(LOADS) as LoadKey[]).find((k) => load.classList.contains(`t-load-${k}`))!;
      const l = LOADS[kind];
      const up = ease(span(p, 0.24, 0.76));
      const from = l.road, to = l.deck + SLIDE;
      const y = p < 0.75 ? from + (to - from) * up : l.deck + slide;
      const z = DECK_Z * ease(span(up, 0.12, 0.92));
      load.style.transform = `translate3d(0, ${(-(y * SIN + z * COS) * m).toFixed(1)}px, 0)`;
      load.classList.toggle('is-on', p > 0.98);
      // the winch line, from the drum on the deck to the load's nose
      const nose = (y + l.v0 * 0.72 + (kind === 'digger' ? -0.3 : 0.2)) * SIN + z * COS;
      const drum = (2.95 + slide) * SIN + 1.3 * COS;
      cable.style.opacity = p > 0.2 && p < 0.78 ? '1' : '0';
      cable.style.transform = `translate3d(0, ${((8.75 - nose) * m).toFixed(1)}px, 0) scaleY(${Math.max(0, nose - drum).toFixed(3)})`;
    }

    // Riding along: a little steering, then 3. off ahead of you
    const along = Math.max(0, s - end);
    const settle = ease(span(along, 0, 6 * m));
    const wave = (d: number) => 0.13 * Math.sin(d / (7.5 * m)) * settle;
    const x = wave(along) * m;
    const turn = -Math.atan((wave(along + 8) - wave(along - 8)) * m / 16) * (180 / Math.PI);
    const gone = clamp((s - (rideEnd - stick - 9.8 * m - vh * 0.72)) / (vh * 0.72));
    const ahead = gone * gone * vh * 1.15;
    truck.style.transform = `translate3d(${x.toFixed(2)}px, ${ahead.toFixed(1)}px, 0) rotate(${turn.toFixed(3)}deg)`;
    truck.style.visibility = gone >= 1 ? 'hidden' : '';

    // 4. The reserved spot
    const mid = lotMid - s;
    const t = span(mid, vh * 0.62, vh * 0.2);
    const pull = t * t * (vh * 0.95 + 4 * m);
    job.style.transform = `translate3d(0, ${pull.toFixed(1)}px, 0)`;
    job.style.visibility = t >= 1 ? 'hidden' : '';
    job.classList.toggle('is-working', t > 0 && t < 1);

    if (p !== target) ask();
  };
  const ask = () => { if (!raf) raf = requestAnimationFrame(frame); };

  root.classList.add('is-live');
  const ro = new ResizeObserver(measure);
  ro.observe(root);
  window.addEventListener('scroll', ask, { passive: true });
  window.addEventListener('resize', measure);
  // A new load in the picker needs placing straight away
  const mo = new MutationObserver(ask);
  mo.observe(truck, { childList: true });
  measure();
  return () => {
    root.classList.remove('is-live');
    ro.disconnect();
    mo.disconnect();
    cancelAnimationFrame(raf);
    window.removeEventListener('scroll', ask);
    window.removeEventListener('resize', measure);
  };
}
export { TAIL };
