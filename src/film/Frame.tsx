import React from 'react';
import { Letters, clean } from './LoadYours';
import { SHOTS, Img, Still, Truck22, at } from './shots';

// One still frame from the film behind the top of a service or town page.
// `load` is what's on the truck: a real job, or a word in the film's 3D letters.

export type FrameLoad = 'police' | 'dig' | 'night' | 'wrecker' | { word: string };

export default function Frame({ load, children }: { load: FrameLoad; children: React.ReactNode }) {
  const s = SHOTS.find((shot) => shot.id === load) ?? SHOTS[0];
  return (
    <div className={`frame ${load === 'wrecker' ? 'frame-blue' : ''}`} style={{ '--sky': s.sky } as React.CSSProperties}>
      {load === 'wrecker' ? (
        <img className="frame-wrecker" srcSet="/film/wrecker-900.webp 900w, /film/wrecker-1502.webp 1502w" sizes="(min-width: 1024px) 44vw, 78vw" src="/film/wrecker-900.webp" alt="" width={1502} height={954} fetchPriority="high" />
      ) : (
        <div className="frame-set" aria-hidden="true">
          <Still s={s} />
          <div className="film-shade" />
          {typeof load === 'object' && <Letters text={clean(load.word)} />}
          {load === 'police' && <Img name="suv" vw={[42, 28]} w={[780, 1340]} size={[670, 270]} style={at(s, 680, 390, 1350)} />}
          {s.id === 'number' || load === 'police' ? <Truck22 s={s} vw={[90, 55]} /> : null}
          {load === 'dig' && <img src="/film/dig-shadow.webp" alt="" width={800} height={145} style={at(s, 0, 760, 1600)} decoding="async" />}
          {load === 'dig' && <Img name="dig" vw={[90, 55]} w={[1500, 2600]} size={[1576, 570]} style={at(s, 20, 340, 1596)} />}
          {load === 'night' && <Img name="night" vw={[90, 55]} w={[1500, 2600]} size={[1490, 650]} style={at(s, 70, 270, 1560)} />}
        </div>
      )}
      <div className="frame-in">{children}</div>
    </div>
  );
}
