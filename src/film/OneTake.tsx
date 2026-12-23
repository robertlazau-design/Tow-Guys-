import React, { useEffect, useRef } from 'react';
import { Phone } from 'lucide-react';
import { Link } from 'react-router-dom';
import { MagneticLink } from '../effects';
import { RoadCanvas, type Place } from './road';
import { NUMBER, SHOTS, TALL, Img, Still, Truck22, at } from './shots';

// "One take": a single tracking shot alongside Tow Guys' own trucks. Scrolling
// moves the shot on. Between shots a pole passes close to the camera and hides
// the cut, the way a long take does it on film.
//
// Every truck and load is cut from a real job photo. The only thing added is
// the phone number, modeled in 3D through the same camera as the photo.

const TEL = 'tel:9712227994';

// Scroll distance in screens: [start, end] of each cut, then the end of the film.
const CUTS: [number, number][] = [[0.4, 1.1], [1.65, 2.35], [2.9, 3.6]];
const EXIT: [number, number] = [4.0, 4.7];
/** Where each shot is fully in frame. */
const HOLD = [0, 1.38, 2.62, 3.8];
export const FILM_SCREENS = 5.3;

export default function OneTake() {
  const root = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const pole = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = root.current!, screen = canvas.current!, post = pole.current!;
    const html = document.documentElement;
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // Shots 2 to 4 wait until the first one is on screen.
    const loadRest = () => el.querySelectorAll<HTMLImageElement>('img[data-srcset]').forEach((img) => {
      if (img.dataset.sizes) img.sizes = img.dataset.sizes;
      img.srcset = img.dataset.srcset!;
      img.removeAttribute('data-srcset');
    });
    if (document.readyState === 'complete') loadRest();
    else window.addEventListener('load', loadRest, { once: true });

    const past = () => html.toggleAttribute('data-past-film', el.getBoundingClientRect().bottom < 90);
    past();

    if (still) {
      el.dataset.still = '';
      window.addEventListener('scroll', past, { passive: true });
      return () => {
        window.removeEventListener('scroll', past);
        html.removeAttribute('data-past-film');
      };
    }

    const sets = [...el.querySelectorAll<HTMLElement>('.film-set')];
    const rigs = sets.map((set) => set.querySelector<HTMLElement>('.film-rig')!);
    const copies = [...el.querySelectorAll<HTMLElement>('.film-copy')];
    const road = RoadCanvas.create(screen);
    let W = 0, H = 0, unit = 1, cx = 0, gl = 0, phone = false;

    const measure = () => {
      W = el.clientWidth;
      H = screen.clientHeight;
      const truck = sets[0].querySelector<HTMLElement>('.film-truck')!;
      unit = truck.offsetWidth / 1300;
      cx = truck.offsetLeft - unit * (120 - SHOTS[0].ax);
      gl = truck.offsetTop - unit * (390 - SHOTS[0].gy);
      phone = window.matchMedia(TALL).matches;
      road?.resize(W, H);
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);

    if (road) {
      road.load('day').then(() => {
        el.dataset.rolling = '';
        return Promise.all([road.load('dig'), road.load('night')]);
      }).catch(() => undefined);
    }

    const ease = (x: number) => x * x * (3 - 2 * x);
    const span = (t: number, [a, b]: [number, number]) => Math.min(Math.max((t - a) / (b - a), 0), 1);
    let raf = 0, last = 0, lastY = window.scrollY, now = -1, speed = 500;

    const frame = (time: number) => {
      raf = requestAnimationFrame(frame);
      const dt = Math.min((time - (last || time)) / 1000, 0.05);
      last = time;
      const target = -el.getBoundingClientRect().top / H;
      now = now < 0 || Math.abs(target - now) > 1.5 ? target : now + (target - now) * (1 - Math.exp(-dt * 11));
      // Scroll faster, drive faster.
      const pace = Math.min(Math.abs(window.scrollY - lastY) / Math.max(dt, 0.001), 5000);
      lastY = window.scrollY;
      speed += (1150 + pace * 0.9 - speed) * (1 - Math.exp(-dt * 3));

      const poleW = W * (phone ? 0.62 : 0.3);
      const cuts = CUTS.map((c) => span(now, c));
      const edges = cuts.map((c) => -poleW / 2 + (W + poleW) * c);
      const exit = span(now, EXIT) ** 2;
      const live = cuts.findIndex((c) => c > 0 && c < 1);
      const current = cuts.filter((c) => c >= 0.5).length;

      const places: Place[] = SHOTS.map((s, i) => {
        // The camera drifts along the truck while each shot holds. Phones start
        // at the cab and travel back to the load.
        const from = i ? CUTS[i - 1][0] : -0.4;
        const to = i < 3 ? CUTS[i][1] : EXIT[1];
        const drift = span(now, [from, to]);
        let x = phone && i ? (0.5 - ease(drift)) * Math.max(unit * 1290 - W, 0) * 1.12 - (cx - W / 2) : (0.5 - drift) * W * 0.03;
        if (i === 3) x -= exit * W * (phone ? 2.6 : 1.5);
        const bob = Math.sin(time / 97 + i) * 0.5 + Math.sin(time / 43) * 0.35;
        const left = i ? edges[i] ?? -1e4 : edges[0];
        const right = i ? edges[i - 1] : 1e5;
        const on = right > 0 && (i === 3 || left < W);
        sets[i].style.visibility = on ? 'visible' : 'hidden';
        if (on) {
          sets[i].style.clipPath = left > 0 || right < W ? `inset(0 ${Math.max(W - right, 0).toFixed(1)}px 0 ${Math.max(left, 0).toFixed(1)}px)` : 'none';
          rigs[i].style.transform = `translate3d(${x.toFixed(2)}px, ${(bob * unit).toFixed(2)}px, 0)`;
        }
        const k = unit * s.k;
        const base = i === 3 ? x + exit * W * (phone ? 2.6 : 1.5) : x;
        return [cx + base - s.ax * k, gl - s.gy * k, k];
      });

      copies.forEach((copy, i) => {
        const inn = i ? span(cuts[i - 1], [0.62, 1]) : 1;
        const out = i < 3 ? span(cuts[i], [0, 0.34]) : span(now, [EXIT[0] + 0.15, EXIT[1]]);
        const v = inn * (1 - out);
        copy.style.opacity = v.toFixed(3);
        copy.style.pointerEvents = v > 0.5 ? 'auto' : 'none';
        copy.style.transform = `translate3d(0, ${((1 - inn) * 18 - out * 14).toFixed(1)}px, 0)`;
      });

      const e = live < 0 ? -9999 : edges[live] - poleW / 2;
      post.style.transform = `translate3d(${e.toFixed(1)}px, 0, 0)`;
      post.dataset.cut = String(live);

      if (road?.has('day')) {
        if (live >= 0) road.draw([SHOTS[live].road, places[live]], [SHOTS[live + 1].road, places[live + 1]], edges[live], speed * dt, time / 1000);
        else road.draw([SHOTS[current].road, places[current]], null, 0, speed * dt, time / 1000);
      }
      past();
    };

    // Tabbing to a link that belongs to a later shot brings that shot up.
    const onFocus = (e: FocusEvent) => {
      const i = copies.findIndex((copy) => copy.contains(e.target as Node));
      if (i > -1 && Number(copies[i].style.opacity) < 0.5) window.scrollTo(0, window.scrollY + el.getBoundingClientRect().top + HOLD[i] * H);
    };
    el.addEventListener('focusin', onFocus);

    const start = () => { if (!raf && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } };
    const stop = () => { cancelAnimationFrame(raf); raf = 0; };
    const io = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) start(); else { stop(); past(); } });
    io.observe(el);
    const onVis = () => (document.hidden ? stop() : el.getBoundingClientRect().bottom > 0 && start());
    document.addEventListener('visibilitychange', onVis);
    return () => {
      stop();
      io.disconnect();
      ro.disconnect();
      document.removeEventListener('visibilitychange', onVis);
      el.removeEventListener('focusin', onFocus);
      html.removeAttribute('data-past-film');
    };
  }, []);

  const [number, police, dig, night] = SHOTS;
  const shot = (i: number) => ({ '--i': i, '--sky': SHOTS[i].sky }) as React.CSSProperties;

  return (
    <section ref={root} className="film" style={{ '--screens': FILM_SCREENS } as React.CSSProperties}>
      <div className="film-stage">
        <canvas ref={canvas} className="film-road" aria-hidden="true" />

        <div style={shot(0)} className="film-set">
          <Still s={number} />
          <div className="film-shade" />
          <div className="film-rig">
            <a href={TEL} data-spot="big-number" className="film-number" aria-label="971-222-7994, call Tow Guys">
              <picture>
                <source media={TALL} srcSet={NUMBER.tall} sizes={NUMBER.sizes} width={660} height={830} />
                <img srcSet={NUMBER.wide} sizes={NUMBER.sizes} src="/film/number-860.webp" alt="971-222-7994" width={780} height={260} decoding="async" fetchPriority="high" />
              </picture>
            </a>
            <Truck22 s={number} />
          </div>
        </div>

        <div style={shot(1)} className="film-set" aria-hidden="true">
          <Still later s={police} />
          <div className="film-shade" />
          <div className="film-rig">
            <Img later name="suv" vw={[60, 51]} w={[780, 1340]} size={[670, 270]} style={at(police, 680, 390, 1350)} />
            <Truck22 s={police} />
          </div>
        </div>

        <div style={shot(2)} className="film-set" aria-hidden="true">
          <Still later s={dig} />
          <div className="film-shade" />
          <div className="film-rig">
            <img data-srcset="/film/dig-shadow.webp" alt="" width={800} height={145} style={at(dig, 0, 760, 1600)} decoding="async" />
            <Img later name="dig" w={[1500, 2600]} size={[1576, 570]} style={at(dig, 20, 340, 1596)} />
          </div>
        </div>

        <div style={shot(3)} className="film-set" aria-hidden="true">
          <Still later s={night} />
          <div className="film-shade" />
          <div className="film-rig">
            <Img later name="night" w={[1500, 2600]} size={[1490, 650]} style={at(night, 70, 270, 1560)} />
          </div>
        </div>

        <div ref={pole} className="film-pole" aria-hidden="true" />
        <div className="film-copies">
          <div style={shot(0)} className="film-copy">
            <h1>Tow Guys: 24/7 towing, roadside assistance and cash for junk cars in Gresham, OR</h1>
            <p className="film-proof"><a href="#reviews">4.9 on Google, 69 reviews</a><span>Licensed and insured</span></p>
          </div>
          <div style={shot(1)} className="film-copy">
            <h2>Trusted by the Gresham Police Department</h2>
            <p>That’s one of their SUVs, on the same truck. <span className="film-links"><Link to="/services/accident-recovery">Accident recovery</Link></span></p>
          </div>
          <div style={shot(2)} className="film-copy">
            <h2>All four wheels off the ground</h2>
            <p>For AWD, classics, motorcycles and equipment. <span className="film-links"><Link to="/services/flatbed-towing">Flatbed towing</Link></span></p>
          </div>
          <div style={shot(3)} className="film-copy">
            <h2>Day or night, holidays included</h2>
            <p>
              Breakdowns, lockouts, jump starts, tire changes, fuel.{' '}
              <span className="film-links"><Link to="/services/emergency-towing">Emergency towing</Link> <Link to="/services/roadside-assistance">Roadside assistance</Link></span>
            </p>
          </div>
        </div>

        <div className="film-call" data-spot="hero">
          <MagneticLink href={TEL} className="tg-btn tg-btn-call tg-hero-call">
            <Phone className="w-7 h-7 shrink-0" />
            <span><b>Call 971-222-7994</b><small>A real person answers, day or night</small></span>
          </MagneticLink>
        </div>
      </div>
    </section>
  );
}
