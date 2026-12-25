import React, { useEffect, useState } from 'react';

// PREVIEW ONLY. Lets Robert try the colors and letterings on his own phone. It never shows on
// towguysgresham.com. Once he picks, delete this file and the two looks he didn't choose in road.css.
const COLORS = [['concrete', 'Concrete'], ['blacktop', 'Blacktop'], ['blue', 'Truck blue']] as const;
const TYPES = [['block', 'Block'], ['tall', 'Tall'], ['tight', 'Tight']] as const;

export default function Looks() {
  const [on, setOn] = useState(false);
  const [look, setLook] = useState('concrete');
  const [type, setType] = useState('block');
  const [open, setOpen] = useState(true);
  useEffect(() => {
    if (/(^|\.)towguysgresham\.com$/.test(location.hostname)) return;
    setOn(true);
    const url = new URLSearchParams(location.search);
    let saved = ['', ''];
    try { saved = (localStorage.getItem('tg-look') ?? ',').split(','); } catch { /* storage off */ }
    const pick = (list: readonly (readonly [string, string])[], ...v: (string | null)[]) => v.find((x) => list.some(([k]) => k === x)) ?? list[0][0];
    setLook(pick(COLORS, url.get('look'), saved[0]));
    setType(pick(TYPES, url.get('type'), saved[1]));
  }, []);
  useEffect(() => {
    if (!on) return;
    document.documentElement.dataset.look = look;
    document.documentElement.dataset.type = type;
    try { localStorage.setItem('tg-look', `${look},${type}`); } catch { /* storage off */ }
  }, [on, look, type]);
  // Tuck away once he starts scrolling, so it doesn't sit on the truck
  useEffect(() => {
    const y = () => { if (window.scrollY > 240) { setOpen(false); window.removeEventListener('scroll', y); } };
    window.addEventListener('scroll', y, { passive: true });
    return () => window.removeEventListener('scroll', y);
  }, []);
  if (!on) return null;
  if (!open) return <aside className="looks" data-open="false" aria-label="Preview options"><button type="button" onClick={() => setOpen(true)}>Looks</button></aside>;
  return (
    <aside className="looks" aria-label="Preview options">
      <div role="group" aria-label="Colors">
        {COLORS.map(([k, name]) => <button key={k} type="button" aria-pressed={look === k} aria-label={`Colors: ${name}`} title={name} data-c={k} onClick={() => setLook(k)}><i /><i /><i /></button>)}
      </div>
      <div role="group" aria-label="Lettering">
        {TYPES.map(([k, name]) => <button key={k} type="button" aria-pressed={type === k} aria-label={`Lettering: ${name}`} title={name} data-t={k} onClick={() => setType(k)} />)}
      </div>
    </aside>
  );
}
