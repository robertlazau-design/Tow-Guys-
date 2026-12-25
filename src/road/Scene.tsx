import React from 'react';

// What you'd find at each stop, parked in your lane. Sizes are in metres, like the truck's.
type Part = { src: string; w: number; h: number; x: number; y: number; lights?: 'hazard' | 'police' };
const S: Record<string, { h: number; parts: Part[] }> = {
  'emergency-towing': { h: 5.6, parts: [{ src: 'hoodup', w: 3.7, h: 6.05, x: 0.35, y: -0.45, lights: 'hazard' }, { src: 'cone', w: 1.1, h: 1.05, x: 0, y: 4.5 }] },
  'flatbed-towing': { h: 6, parts: [{ src: 'load-bike', w: 3.15, h: 3.5, x: -0.75, y: 1.2 }, { src: 'classic', w: 3.8, h: 6.4, x: 0.95, y: -0.25 }] },
  'roadside-assistance': { h: 5.6, parts: [{ src: 'flat', w: 4.1, h: 5.95, x: -0.15, y: -0.2 }] },
  'accident-recovery': { h: 8.2, parts: [{ src: 'police', w: 3.8, h: 5.95, x: 1.15, y: -0.3, lights: 'police' }, { src: 'wreck', w: 4.3, h: 5.9, x: -0.55, y: 2.75 }, { src: 'cone', w: 1.1, h: 1.05, x: 2.9, y: 5.3 }, { src: 'cone', w: 1.1, h: 1.05, x: 3.4, y: 6.4 }] },
  'junk-car-removal': { h: 5.7, parts: [{ src: 'junk', w: 4.1, h: 6.1, x: 0, y: -0.25 }] },
};

export const hasScene = (slug: string) => slug in S;

export default function Scene({ slug }: { slug: string }) {
  const s = S[slug];
  if (!s) return null;
  return (
    <span className="scene" style={{ '--h': s.h } as React.CSSProperties} aria-hidden="true">
      {s.parts.map((p, i) => (
        <span key={i} className="scene-part" style={{ '--x': p.x, '--y': p.y, '--w': p.w, '--ph': p.h } as React.CSSProperties}>
          <img src={`/road/${p.src}.webp`} alt="" width={Math.round(p.w * 100)} height={Math.round(p.h * 100)} loading="lazy" decoding="async" />
          {p.lights === 'hazard' && <span className="t-hazards"><b /><b /><b /><b /></span>}
          {p.lights === 'police' && <span className="t-police"><b /><b /></span>}
        </span>
      ))}
    </span>
  );
}
