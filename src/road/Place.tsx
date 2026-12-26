import React from 'react';
import Roads from './Roads';

// Every town's own ground. The road narrows to the truck's lane and crosses it; the places
// people know are named on what's beside the road.
type Ground = 'river' | 'lake' | 'steel' | 'gorge' | 'snow' | 'nursery' | 'freeway' | 'lot' | 'yard';

const GROUND: Record<string, Ground> = {
  gresham: 'yard', // home: the yard on Dodge Park Blvd
  troutdale: 'river', // the Sandy River meets the Columbia here
  'wood-village': 'lot', // Wood Village Town Center
  fairview: 'lake', // Blue Lake
  boring: 'nursery', // farm and nursery country
  sandy: 'snow', // the climb to Mt. Hood
  corbett: 'gorge', // the Historic Highway's stone guard walls
  portland: 'steel', // a steel bridge into the city
  clackamas: 'freeway', // I-205
};

const img = (src: string, w: number, h: number, cls: string, style?: React.CSSProperties) => (
  <img key={cls + JSON.stringify(style ?? '')} className={cls} style={style} src={`/road/${src}.webp`} alt="" width={w} height={h} loading="lazy" decoding="async" />
);
/** car, lane, metres from the top (or from the bottom) */
const TRAFFIC = [['p3', 0, 0.4], ['p6', 1, -2.2], ['p2', 2, 1.3], ['p8', 3, -0.8], ['p7', 0, -1.6, 1], ['p4', 1, 0.5, 1], ['p5', 2, -2.4, 1], ['p1', 3, 0.9, 1]] as const;
const cars = (row: string, names: string[]) => (
  <div className={`place-cars ${row}`}>{names.map((n, i) => <React.Fragment key={i}>{img(n, 370, 590, 'place-car')}</React.Fragment>)}</div>
);

export default function Place({ slug, title, where, names }: { slug: string; title: string; where: string; names: string[] }) {
  const g = GROUND[slug] ?? 'river';
  return (
    <section className={`place place-${g}`}>
      <div className="place-art" aria-hidden="true">
        {(g === 'river' || g === 'lake' || g === 'steel') && <><i className="bank bank-top" /><i className="bank bank-bottom" /></>}
        {g === 'snow' && <><i className="drift drift-top" />{img('fir-snow', 700, 784, 'place-fir')}{img('fir-snow', 700, 784, 'place-fir place-fir-2')}</>}
        {g === 'gorge' && <><i className="slope" />{img('fir1', 700, 784, 'place-fir')}{img('fir2', 560, 602, 'place-fir place-fir-2')}</>}
        {g === 'nursery' && <i className="rows-of-trees" />}
        {g === 'lot' && <>{cars('place-cars-top', ['p6', 'p3', 'p8', 'p2', 'p5', 'p7', 'p4'])}{cars('place-cars-bottom', ['p4', 'p1', 'p7', 'p6', 'p3', 'p8', 'p2'])}</>}
        {g === 'yard' && <><i className="fence" />{cars('place-cars-top', ['p7', 'p4', 'p5', 'p3', 'p2', 'p8', 'p6'])}</>}
        {g === 'freeway' && <><i className="lanes" /><i className="lanes lanes-bottom" />{TRAFFIC.map(([c, n, t, last]) => img(c, 370, 590, `place-car traffic ${last ? 'traffic-last' : ''}`, { '--n': n, '--t': t } as React.CSSProperties))}</>}
        <i className="place-road" />
        {(g === 'river' || g === 'lake' || g === 'steel') && <><i className="side side-l" /><i className="side side-r" /></>}
        {g === 'gorge' && <i className="side side-wall" />}
        {g === 'snow' && <i className="drift-side" />}
        {g === 'lake' && img('boat', 550, 528, 'place-boat')}
      </div>
      {/* overhead steel goes above the truck, so it drives through */}
      {g === 'steel' && <i className="truss" aria-hidden="true" />}
      <div className="place-in">
        <h2><Roads text={title} /></h2>
        <p><Roads text={where} /></p>
        <ul>{names.map((n) => <li key={n} className="paint">{n}</li>)}</ul>
      </div>
    </section>
  );
}
