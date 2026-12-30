import React from 'react';

// Truck 22, seen from above. Every picture shares one frame, measured in metres:
// 3.5 m wide and 9.8 m tall, so the pieces line up however big the page draws them.
// (--m in road.css is how many pixels one metre gets.) Renders: tools/road.

export type LoadKey = 'car' | 'pickup' | 'bike' | 'digger';

/** x0..x1 and v0..v1: the picture's edges around the vehicle's own middle, in metres.
    deck: where that middle sits, measured back from the truck's front axle. */
type Load = { x0: number; x1: number; v0: number; v1: number; deck: number; label: string; says: string };
export const LOADS: Record<LoadKey, Load> = {
  car: { x0: -1.35, x1: 2.35, v0: -2.95, v1: 2.75, deck: 5.75, label: 'Car or SUV', says: 'It’s a car.' },
  pickup: { x0: -1.5, x1: 2.8, v0: -1.9, v1: 5.8, deck: 4.5, label: 'Pickup', says: 'It’s a pickup.' },
  bike: { x0: -1.25, x1: 1.9, v0: -1.6, v1: 1.9, deck: 5.6, label: 'Motorcycle', says: 'It’s a motorcycle.' },
  digger: { x0: -1.3, x1: 3.0, v0: -1.7, v1: 3.9, deck: 4.75, label: 'Equipment', says: 'It’s equipment.' },
};
/** Loads that only show up on the service pages: same measurements, never on the picker. */
export const MORE_LOADS: Record<'suv' | 'low' | 'classic' | 'junk', Load> = {
  suv: { x0: -1.35, x1: 2.35, v0: -2.95, v1: 2.95, deck: 5.75, label: '', says: '' },
  low: { x0: -1.35, x1: 2.35, v0: -2.95, v1: 2.75, deck: 5.75, label: '', says: '' },
  junk: { x0: -1.35, x1: 2.35, v0: -2.95, v1: 2.75, deck: 5.75, label: '', says: '' },
  classic: { x0: -1.4, x1: 2.4, v0: -3.2, v1: 3.2, deck: 5.85, label: '', says: '' },
};
export type AnyLoad = LoadKey | keyof typeof MORE_LOADS;
const every: Record<AnyLoad, Load> = { ...LOADS, ...MORE_LOADS };
const picture = (k: AnyLoad) => (k === 'classic' ? '/road/classic.webp' : `/road/load-${k}.webp`);
/** Where a load's middle sits when it's on the deck, in the truck's frame. */
export const onDeck = (k: AnyLoad) => every[k].deck * SIN + DECK_Z * COS;
/** Where the winch line hooks on, up from the load's middle, in projected metres. */
export const NOSE_AT: Record<LoadKey, number> = { car: -1.9, pickup: -0.9, bike: -0.6, digger: -1.2 };

export const TOP = 8.75; // the top edge of the truck's frame
export const SIN = 0.8829; // the camera looks down at 62 degrees
export const COS = 0.4695;
export const DECK_Z = 1.16;
export const SLIDE = 2.6; // how far back the deck goes, in metres

const m = (n: number) => `calc(${n.toFixed(3)} * var(--m))`;
const set = (name: string) => `/road/${name}-300.webp 300w, /road/${name}-525.webp 525w`;
const SIZES = '(min-width: 1100px) 225px, 165px';

const Layer = ({ name, eager }: { name: string; eager?: boolean }) => (
  <img className={`t-${name}`} src={`/road/${name}-525.webp`} srcSet={set(name)} sizes={SIZES} alt="" width={525} height={1470} loading={eager ? 'eager' : 'lazy'} decoding="async" {...(eager ? { fetchPriority: 'high' as const } : {})} />
);

/** The vehicle on its own. v is how high its middle sits in the truck's frame. */
export function LoadPicture({ load, v, lazy, className = '' }: { load: AnyLoad; v?: number; lazy?: boolean; className?: string }) {
  const l = every[load];
  return (
    <div
      className={`t-load t-load-${load} ${className}`}
      data-load={load}
      style={{ left: m(1.75 + l.x0), top: m(TOP - l.v1), width: m(l.x1 - l.x0), height: m(l.v1 - l.v0), ...(v === undefined ? {} : { transform: `translateY(${m(-v)})` }) }}
    >
      <img src={picture(load)} alt="" width={Math.round((l.x1 - l.x0) * 150)} height={Math.round((l.v1 - l.v0) * 150)} loading={lazy ? 'lazy' : undefined} decoding="async" />
      {load === 'bike' && <img className="t-straps" src="/road/load-bike-straps.webp" alt="" width={472} height={525} decoding="async" />}
      {(load === 'car' || load === 'pickup') && <span className="t-hazards"><b /><b /><b /><b /></span>}
    </div>
  );
}

export default function Truck({ load, eager, className = '' }: { load?: AnyLoad; eager?: boolean; className?: string }) {
  return (
    <div className={`truck ${className}`} aria-hidden="true">
      <img className="t-shadow" src="/road/shadow.webp" alt="" width={340} height={560} loading={eager ? 'eager' : 'lazy'} decoding="async" {...(eager ? { fetchPriority: 'high' as const } : {})} />
      <Layer name="chassis" eager={eager} />
      <div className="t-bed">
        <img className="t-bedshadow" src="/road/shadow-deck.webp" alt="" width={340} height={560} loading="lazy" decoding="async" />
        <Layer name="deck" eager={eager} />
      </div>
      <i className="t-cable" />
      <div className="t-loads">{load && <React.Fragment key={load}><LoadPicture load={load} v={onDeck(load)} lazy={!eager} className="is-on" /></React.Fragment>}</div>
      <Layer name="cab" eager={eager} />
      <span className="t-beacon"><b /><b /></span>
    </div>
  );
}

/** The white Ram wrecker, for the impound page. */
export const Wrecker = ({ eager }: { eager?: boolean }) => (
  <div className="wrecker" aria-hidden="true">
    <img src="/road/wrecker.webp" alt="" width={566} height={1209} decoding="async" {...(eager ? { fetchPriority: 'high' as const } : { loading: 'lazy' as const })} />
  </div>
);
