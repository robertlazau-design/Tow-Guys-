import React from 'react';
import Truck, { type LoadKey } from './Truck';
import Verge from './Verge';

/** The first screen of a service or town page: Truck 22 in its lane, the words in yours. */
export default function RoadTop({ load, wrecker, children }: { load?: LoadKey; wrecker?: boolean; children: React.ReactNode }) {
  return (
    <section className="ptop line">
      <Verge trees={[['l', 48, 1], ['r', 4, 2], ['l', -14, 2], ['r', 58, 1]]} />
      {wrecker
        ? <div className="ptop-truck ptop-wrecker" aria-hidden="true"><img src="/road/wrecker.webp" alt="" width={566} height={1209} decoding="async" fetchPriority="high" /></div>
        : <Truck eager load={load} className="ptop-truck" />}
      <div className="ptop-in">{children}</div>
    </section>
  );
}
