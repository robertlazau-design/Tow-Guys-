import React from 'react';
import { useEs } from '../lang';
import Fit from './Fit';

// What you'd find at each stop, parked in your lane. Sizes are in metres, like the truck's.
type Part = { src?: string; draw?: 'stall' | 'reserved' | 'hatch' | 'frames' | 'fence'; w: number; h: number; x: number; y: number; lights?: 'hazard' | 'police' };
const S: Record<string, { h: number; parts: Part[] }> = {
  'emergency-towing': { h: 5.6, parts: [{ src: 'hoodup', w: 3.7, h: 6.05, x: 0.35, y: -0.45, lights: 'hazard' }, { src: 'cone', w: 1.1, h: 1.05, x: 0, y: 4.5 }] },
  'flatbed-towing': { h: 6, parts: [{ src: 'load-bike', w: 3.15, h: 3.5, x: -0.75, y: 1.2 }, { src: 'classic', w: 3.8, h: 6.4, x: 0.95, y: -0.25 }] },
  'roadside-assistance': { h: 5.6, parts: [{ src: 'flat', w: 4.1, h: 5.95, x: -0.15, y: -0.2 }] },
  'accident-recovery': { h: 8.2, parts: [{ src: 'police', w: 3.8, h: 5.95, x: 1.15, y: -0.3, lights: 'police' }, { src: 'wreck', w: 4.3, h: 5.9, x: -0.55, y: 2.75 }, { src: 'cone', w: 1.1, h: 1.05, x: 2.9, y: 5.3 }, { src: 'cone', w: 1.1, h: 1.05, x: 3.4, y: 6.4 }] },
  // the service pages
  boxtruck: { h: 7.7, parts: [{ src: 'boxtruck', w: 4.7, h: 8.2, x: -0.2, y: -0.25 }] },
  classic: { h: 6, parts: [{ src: 'classic', w: 3.8, h: 6.4, x: 0.3, y: -0.25 }] },
  jump: { h: 5.6, parts: [{ src: 'jump', w: 3.8, h: 6.05, x: 0.1, y: -0.45 }] },
  lockout: { h: 5.4, parts: [{ src: 'lockout', w: 4.1, h: 5.95, x: 0, y: -0.3 }] },
  flat: { h: 5.6, parts: [{ src: 'flat', w: 4.1, h: 5.95, x: -0.15, y: -0.2 }] },
  fuel: { h: 5.4, parts: [{ src: 'fuel', w: 3.8, h: 5.95, x: 0.1, y: -0.3 }] },
  ditch: { h: 6.1, parts: [{ src: 'ditch', w: 5.4, h: 6.3, x: -0.55, y: -0.1 }] },
  wreck: { h: 5.8, parts: [{ src: 'wreck', w: 4.3, h: 5.9, x: -0.2, y: -0.1 }, { src: 'cone', w: 1.1, h: 1.05, x: 3.2, y: 4.4 }, { src: 'cone', w: 1.1, h: 1.05, x: 3.1, y: 0.4 }] },
  police: { h: 6.6, parts: [{ src: 'police', w: 3.8, h: 5.95, x: 0.7, y: -0.3, lights: 'police' }, { src: 'cone', w: 1.1, h: 1.05, x: 0, y: 5.4 }, { src: 'cone', w: 1.1, h: 1.05, x: 1.5, y: 5.75 }, { src: 'cone', w: 1.1, h: 1.05, x: 3, y: 5.4 }] },
  store: { h: 5.9, parts: [{ draw: 'fence', w: 20, h: 0.4, x: -0.4, y: 0 }, { src: 'load-car', w: 3.7, h: 5.7, x: -0.35, y: 0.3 }, { src: 'p5', w: 3.7, h: 5.9, x: 2.3, y: 0.2 }] },
  photos: { h: 6, parts: [{ src: 'junk', w: 4.1, h: 6.1, x: 0, y: -0.1 }, { draw: 'frames', w: 4.1, h: 6.1, x: 0, y: -0.1 }] },
  abandoned: { h: 5.7, parts: [{ draw: 'stall', w: 2.9, h: 5.2, x: 0.15, y: 0 }, { src: 'junk', w: 4.1, h: 6.1, x: 0, y: -0.35 }] },
  reserved: { h: 6.8, parts: [{ draw: 'stall', w: 2.9, h: 6.6, x: 0.15, y: 0 }, { src: 'load-suv', w: 3.7, h: 5.9, x: 0.25, y: -0.3 }, { draw: 'reserved', w: 2.5, h: 0.75, x: 0.35, y: 5.65 }] },
  firelane: { h: 5.9, parts: [{ draw: 'hatch', w: 3.7, h: 5.7, x: -0.05, y: 0 }, { src: 'load-low', w: 3.7, h: 5.7, x: 0.3, y: 0 }] },
  'junk-car-removal': { h: 5.7, parts: [{ src: 'junk', w: 4.1, h: 6.1, x: 0, y: -0.25 }] },
};

export const hasScene = (slug: string) => slug in S;

export default function Scene({ slug }: { slug: string }) {
  const s = S[slug];
  const es = useEs();
  if (!s) return null;
  return (
    <span className="scene" style={{ '--h': s.h } as React.CSSProperties} aria-hidden="true">
      {s.parts.map((p, i) => (
        <span key={i} className="scene-part" style={{ '--x': p.x, '--y': p.y, '--w': p.w, '--ph': p.h } as React.CSSProperties}>
          {p.src && <img src={`/road/${p.src}.webp`} alt="" width={Math.round(p.w * 100)} height={Math.round(p.h * 100)} loading="lazy" decoding="async" />}
          {p.draw && <span className={`d-${p.draw}`}>{p.draw === 'reserved' && <Fit lines={['Reserved']} />}{p.draw === 'frames' && <><i><b>1 {es ? 'Frente' : 'Front'}</b></i><i><b>2 {es ? 'Lado' : 'Side'}</b></i><i><b>3 Interior</b></i></>}</span>}
          {p.lights === 'hazard' && <span className="t-hazards"><b /><b /><b /><b /></span>}
          {p.lights === 'police' && <span className="t-police"><b /><b /></span>}
        </span>
      ))}
    </span>
  );
}
