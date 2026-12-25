// How Truck 22 moves.
//
// The rule that keeps it smooth: the truck never chases the page's scroll position.
// A phone scrolls the page on one thread and runs scripts on another, so anything a
// script pins to the page trembles. Instead there is one truck, fixed to the screen.
// Scrolling only decides where it should be (home, away, at the car, riding along),
// and timed animations that run on the graphics layer take it there.
// The page hands over while everything on screen is standing still.
//
// Without this script, or with reduced motion, the parked trucks in the page show instead.
import { COS, DECK_Z, LOADS, NOSE_AT, SIN, SLIDE, TOP, type LoadKey } from './Truck';

type At = 'home' | 'away' | 'low';

const SMOOTH = 'cubic-bezier(0.45, 0.05, 0.25, 1)';
const T = { out: 850, pull: 1650, home: 950 }; // the deck out, the winch, the deck home (ms)

export function startDrive(root: HTMLElement) {
  const q = <E extends HTMLElement = HTMLElement>(s: string) => root.querySelector<E>(s)!;
  const run = q('.run');
  const sway = q('.run-sway');
  const truck = q('.run .truck');
  const bed = q('.run .t-bed');
  const cable = q('.run .t-cable');
  const stage = q('.stage');
  const pin = q('.stage-pin');
  const parked = () => q('.stage-car .t-load'); // looked up each time: a new pick is a new element
  const towns = q('.towns');
  const lot = q('.lot-stage');
  const job = q('.lot-job');

  let m = 1, vh = 1, head = 0;
  let pinStart = 0, pinEnd = 0, townsEnd = 0, lotMid = 0;
  let at: At = 'home';
  let job3: 'waiting' | 'working' | 'loaded' = 'waiting';
  let playing: Animation[] = [];
  let token = 0;
  let rush = 1; // hurry the job along once you've scrolled past it
  const load = () => q('.run .t-load');
  const kind = () => (load().dataset.load ?? 'car') as LoadKey;
  /** how far up the truck's frame a load's middle sits, in pixels from its own spot */
  const up = (v: number) => `translate3d(0, ${(-v * m).toFixed(2)}px, 0)`;
  const deckV = (k: LoadKey, slide = 0) => (LOADS[k].deck + slide) * SIN + DECK_Z * COS;

  const measure = () => {
    const y = window.scrollY;
    // svh, not innerHeight: innerHeight jumps when a phone's address bar hides
    vh = q('.run-svh').offsetHeight;
    const css = getComputedStyle(root), px = (name: string) => parseFloat(css.getPropertyValue(name)) || 0;
    head = px('--head');
    const bar = px('--bar');
    root.classList.toggle('is-tall', q('.stage-in').offsetHeight > vh - head - bar);
    m = truck.offsetWidth / 3.5;
    const s = stage.getBoundingClientRect();
    pinStart = s.top + y - head;
    pinEnd = Math.max(s.bottom + y - head - pin.offsetHeight, pinStart + vh * 0.3);
    townsEnd = towns.getBoundingClientRect().bottom + y;
    lotMid = lot.getBoundingClientRect().top + y + 2.6 * m;
    if (job3 !== 'working') rest();
    update();
  };

  // ── The job: deck out, winch, deck home ────────────────────────────────────
  const stop = () => { token++; playing.forEach((a) => a.cancel()); playing = []; };
  /** Puts the deck home, with the load on it or not. */
  const rest = () => {
    stop();
    load().style.transform = up(deckV(kind()));
    load().style.visibility = job3 === 'loaded' ? 'visible' : 'hidden';
    load().classList.toggle('is-on', job3 === 'loaded');
    parked().style.visibility = job3 === 'loaded' && at !== 'away' ? 'hidden' : 'visible';
    truck.classList.remove('is-working', 'is-open');
    run.style.removeProperty('--off');
  };
  const play = (el: HTMLElement, from: Keyframe, to: Keyframe, duration: number, easing: string) => {
    const a = el.animate([from, to], { duration, easing, fill: 'forwards' });
    a.playbackRate = rush;
    playing.push(a);
    return a.finished;
  };
  const doJob = async () => {
    stop();
    const me = token;
    const live = () => me === token;
    const k = kind();
    const l = load();
    job3 = 'working';
    truck.classList.add('is-working', 'is-open');
    const bedIn = 'translate3d(0, 0, 0) scaleY(1)';
    const bedOut = `translate3d(0, ${(-SLIDE * SIN * m).toFixed(2)}px, 0) scaleY(0.93)`;
    try {
      await play(bed, { transform: bedIn }, { transform: bedOut }, T.out, SMOOTH);
      if (!live()) return;
      // Hand over: the car in the page becomes the car on the winch, in the same place
      const frame = truck.getBoundingClientRect();
      const box = parked().getBoundingClientRect();
      // (if you've already scrolled on, it's pulled in from just above the screen)
      const above = TOP - (head - frame.top) / m - LOADS[k].v0 + 0.3;
      const from = Math.min(TOP - (box.top - frame.top) / m - LOADS[k].v1, above);
      const deckOut = deckV(k, SLIDE);
      l.style.transform = up(from);
      l.style.visibility = 'visible';
      parked().style.visibility = 'hidden';
      const drum = (2.95 + SLIDE) * SIN + 1.3 * COS;
      const line = (v: number) => ({ transform: `translate3d(0, ${((TOP - (v + NOSE_AT[k])) * m).toFixed(2)}px, 0) scaleY(${Math.max(0, v + NOSE_AT[k] - drum).toFixed(4)})` });
      cable.style.opacity = '1';
      play(cable, line(from), line(deckOut), T.pull, SMOOTH);
      await play(l, { transform: up(from) }, { transform: up(deckOut) }, T.pull, SMOOTH);
      if (!live()) return;
      cable.style.opacity = '';
      l.classList.add('is-on');
      play(l, { transform: up(deckOut) }, { transform: up(deckV(k)) }, T.home, SMOOTH);
      await play(bed, { transform: bedOut }, { transform: bedIn }, T.home, SMOOTH);
      if (!live()) return;
      job3 = 'loaded';
      rest();
    } catch {
      /* cancelled: whoever cancelled it has already set things right */
    }
  };

  // ── Where the truck should be ──────────────────────────────────────────────
  const go = (to: At, enter: 'below' | 'above' = 'below') => {
    if (at === to) return;
    if (at === 'away' && enter === 'above') {
      // it's off screen: come from behind you instead of from ahead
      run.dataset.at = 'above';
      run.classList.add('is-cut');
      void run.offsetWidth;
      run.classList.remove('is-cut');
    }
    at = to;
    run.dataset.at = to;
  };
  const inSight = () => { const t = truck.getBoundingClientRect(); return t.top < window.innerHeight && t.bottom > 0; };
  /** Takes the car off, out of sight. */
  const dropOff = () => {
    if (job3 !== 'loaded' || at !== 'away') return;
    if (inSight()) return;
    const c = parked().getBoundingClientRect(), h = window.innerHeight;
    const seen = c.top < h && c.bottom > 0;
    // at the very top only the car's nose can show, at the bottom edge: let it fade in
    if (seen && window.scrollY > pinStart * 0.3) return;
    job3 = 'waiting';
    rest();
    if (seen) parked().animate([{ opacity: 0 }, { opacity: 1 }], 500);
  };
  let first = true;
  const update = () => {
    const s = window.scrollY;
    if (s < pinStart - vh * 0.42) {
      // back at the top, or leaving for the job
      if (job3 === 'working' && s < pinStart - vh * 0.5) { job3 = 'loaded'; rest(); }
      // with a car on, it drives off first and comes back empty
      if (job3 === 'loaded') { go('away'); dropOff(); }
      if (job3 !== 'loaded') go(s < Math.min(90, pinStart * 0.12) ? 'home' : 'away');
    } else if (s < pinEnd + 2) {
      if (job3 === 'loaded' && at === 'home') { /* scrolled back up with the car on: stay put */ }
      else go('low');
      if (job3 === 'waiting' && s >= pinStart - 2) doJob();
    } else if (s < townsEnd - vh * 1.02) {
      // jumped here (a link, a fast flick) without seeing the job: arrive with it done,
      // or if the truck is in plain sight, winch the car in from just off screen
      if (job3 === 'waiting') {
        if (inSight()) doJob();
        else { job3 = 'loaded'; rest(); }
      }
      go('home', 'above');
    } else {
      if (job3 !== 'loaded' && !inSight()) { job3 = 'loaded'; rest(); }
      go('away');
    }
    const hurry = job3 !== 'working' || s < pinEnd + 60 ? 1 : s < townsEnd - vh * 1.02 ? 1.8 : 3.2;
    if (hurry !== rush) { rush = hurry; playing.forEach((a) => a.updatePlaybackRate(rush)); }
    if (first) { run.classList.remove('is-cut'); first = false; }

    const mid = lotMid - s;
    if (mid < vh * 0.7) job.classList.add('is-gone');
    else if (mid > vh * 0.92) job.classList.remove('is-gone');
  };

  // ── Riding along ───────────────────────────────────────────────────────────
  // The road drifts the truck a hand's width side to side, and it noses ahead a little
  // when you scroll fast. Both follow a smoothed copy of the scroll, so an uneven
  // finger or a stepped mouse wheel can't shake it.
  let raf = 0, last = 0, d = window.scrollY, v = 0, lean = 0, leanV = 0, weight = 0;
  const tick = (now: number) => {
    const dt = Math.min(0.05, last ? (now - last) / 1000 : 0.016);
    last = now;
    const s = window.scrollY;
    const step = (s - d) * (1 - Math.exp(-dt / 0.11));
    d += step;
    v += (step / dt - v) * (1 - Math.exp(-dt / 0.18));
    const riding = at === 'home' && s > pinEnd ? 1 : 0;
    weight += (riding - weight) * (1 - Math.exp(-dt / 0.5));
    // a critically damped spring: no overshoot, no buzz
    const want = weight * Math.max(-0.45, Math.min(0.75, v / 2600)) * m;
    leanV += ((want - lean) * 30 - leanV * 11) * dt;
    lean += leanV * dt;
    const wave = d / (6.5 * m);
    const x = weight * 0.11 * m * Math.sin(wave);
    const turn = -weight * Math.atan((0.11 / 6.5) * Math.cos(wave)) * (180 / Math.PI) * Math.max(-1, Math.min(1, v / 420));
    sway.style.transform = `translate3d(${x.toFixed(3)}px, ${lean.toFixed(3)}px, 0) rotate(${turn.toFixed(4)}deg)`;
    if (Math.abs(s - d) > 0.05 || Math.abs(v) > 0.5 || Math.abs(leanV) > 0.05 || Math.abs(want - lean) > 0.05 || Math.abs(riding - weight) > 0.004) raf = requestAnimationFrame(tick);
    else { raf = 0; last = 0; }
  };
  // Stopped just short of the pickup? The truck lines itself up with the car and gets on with it.
  let idle = 0;
  const settle = () => {
    const short = pinStart - window.scrollY;
    if (job3 !== 'waiting' || at !== 'low' || short < 2 || short > vh * 0.3) return;
    run.style.setProperty('--off', `${short.toFixed(1)}px`);
    doJob();
  };
  const onScroll = () => {
    update();
    if (!raf) raf = requestAnimationFrame(tick);
    clearTimeout(idle);
    idle = window.setTimeout(settle, 180);
  };

  const onArrive = (e: TransitionEvent) => { if (e.target === run) update(); };

  // A new pick mid-page: put the new load where the old one was
  const mo = new MutationObserver(() => {
    if (job3 === 'working') { stop(); cable.style.opacity = ''; job3 = 'waiting'; rest(); parked().style.visibility = 'visible'; update(); } else rest();
    clearTimeout(idle);
    idle = window.setTimeout(settle, 400);
  });
  mo.observe(q('.run .t-loads'), { childList: true });

  run.classList.add('is-cut');
  root.classList.add('is-live');
  const ro = new ResizeObserver(measure);
  ro.observe(root);
  window.addEventListener('scroll', onScroll, { passive: true });
  run.addEventListener('transitionend', onArrive);
  measure();
  return () => {
    stop();
    root.classList.remove('is-live');
    ro.disconnect();
    mo.disconnect();
    cancelAnimationFrame(raf);
    clearTimeout(idle);
    window.removeEventListener('scroll', onScroll);
    run.removeEventListener('transitionend', onArrive);
  };
}
