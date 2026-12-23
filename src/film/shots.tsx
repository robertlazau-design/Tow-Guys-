import React from 'react';
import type { RoadName } from './road';

// The four trucks in the film, and how to place a picture so it lines up with them.
// Used by the home page's film (OneTake.tsx) and the still frames on other pages (Frame.tsx).

export type Shot = { id: string; road: RoadName; still: string; /** flat color behind the picture */ sky: string; /** scale to match truck 22 */ k: number; /** middle of the truck and ground line, photo px */ ax: number; gy: number };
export const SHOTS: Shot[] = [
  { id: 'number', road: 'day', still: 'still-day', sky: '#33506f', k: 1, ax: 766, gy: 858 },
  { id: 'police', road: 'day', still: 'still-day', sky: '#33506f', k: 1, ax: 766, gy: 858 },
  { id: 'dig', road: 'dig', still: 'still-dig', sky: '#2e70c2', k: 0.84, ax: 806, gy: 897 },
  { id: 'night', road: 'night', still: 'still-night', sky: '#0e0e12', k: 0.91, ax: 810, gy: 745 },
];

/** Places something by its box in the photo. Pure CSS, so it is right before any script runs. */
export const at = (s: Shot, x0: number, y0: number, x1: number): React.CSSProperties => ({
  left: `calc(var(--cx) + var(--u) * ${((x0 - s.ax) * s.k).toFixed(2)})`,
  top: `calc(var(--gl) + var(--u) * ${((y0 - s.gy) * s.k).toFixed(2)})`,
  width: `calc(var(--u) * ${((x1 - x0) * s.k).toFixed(2)})`,
});

/** Upright phones and tablets. The same query is in film.css. */
export const TALL = '(max-width: 1023px) and (orientation: portrait)';
/** `sizes` for a picture: share of the screen on tall screens, then on wide ones. Tall is
    set a little low on purpose, so 3x phones take the small file. */
const share = (tall: number, wide: number) => `${TALL} ${tall}vw, ${wide}vw`;
const files = (name: string, w: [number, number]) => `/film/${name}-${w[0]}.webp ${w[0]}w, /film/${name}-${w[1]}.webp ${w[1]}w`;

/** The number on the deck: in a row, or stacked on tall screens. Home.tsx preloads it. */
export const NUMBER = { tall: files('tower', [760, 1320]), wide: files('number', [860, 1560]), sizes: share(55, 59) };

export const Img = ({ name, w, size, style, className, later, vw = [115, 98], alt = '' }: { name: string; w: [number, number]; size: [number, number]; vw?: [number, number]; style: React.CSSProperties; className?: string; later?: boolean; alt?: string }) => {
  const set = files(name, w);
  const sizes = share(...vw);
  return later
    ? <img data-srcset={set} data-sizes={sizes} alt={alt} width={size[0]} height={size[1]} style={style} className={className} decoding="async" />
    : <img srcSet={set} sizes={sizes} src={`/film/${name}-${w[0]}.webp`} alt={alt} width={size[0]} height={size[1]} style={style} className={className} decoding="async" fetchPriority="high" />;
};

export const Truck22 = ({ s, later, vw }: { s: Shot; later?: boolean; vw?: [number, number] }) => (
  <Img name="truck22" vw={vw} w={[1500, 2600]} size={[1300, 480]} style={at(s, 120, 390, 1420)} className="film-truck" later={later} />
);

/** The road, blurred, as a still picture: first paint, and wherever nothing moves. */
export const Still = ({ s, later }: { s: Shot; later?: boolean }) => (
  <img {...(later ? { 'data-srcset': `/film/${s.still}.webp` } : { src: `/film/${s.still}.webp` })} alt="" width={880} height={840} className="film-still" style={at(s, -300, -700, 1900)} decoding="async" />
);
