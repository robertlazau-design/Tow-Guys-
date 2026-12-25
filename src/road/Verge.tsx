import React from 'react';

/** Grass and firs beside the road. Wide screens only: a phone is all road. */
export default function Verge({ trees }: { trees: [side: 'l' | 'r', top: number, kind: 1 | 2][] }) {
  return (
    <div className="verge" aria-hidden="true">
      <i /><i />
      {trees.map(([side, top, kind], k) => (
        <img key={k} className={`fir fir-${kind} fir-${side}`} style={{ top: `${top}%` }} src={`/road/fir${kind}.webp`} alt="" width={kind === 1 ? 700 : 560} height={kind === 1 ? 784 : 602} loading="lazy" decoding="async" />
      ))}
    </div>
  );
}
