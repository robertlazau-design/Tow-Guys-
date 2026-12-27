// From the Golden Boy motion kit (first built for RobertLazau.com). The home
// page's own motion is the road, in src/road.
import React from 'react';

const matches = (query: string) => typeof window !== 'undefined' && window.matchMedia(query).matches;

// ── Call buttons that lean toward the cursor ───────────────────────────────
// Only with a mouse, and not with reduced motion. The ease back is .lean in index.css.
type MagneticProps = React.AnchorHTMLAttributes<HTMLAnchorElement> & { 'data-spot'?: string; strength?: number; max?: number };
export function MagneticLink({ strength = 0.3, max = 10, className = '', ...rest }: MagneticProps) {
  const on = React.useRef(false);
  React.useEffect(() => { on.current = matches('(hover: hover) and (pointer: fine)') && !matches('(prefers-reduced-motion: reduce)'); }, []);
  const lean = (el: HTMLElement, x: number, y: number) => {
    const c = (v: number) => Math.max(-max, Math.min(max, v * strength)).toFixed(1);
    el.style.transform = x || y ? `translate(${c(x)}px, ${c(y)}px)` : '';
  };
  return (
    <a
      {...rest}
      className={`lean ${className}`}
      onPointerMove={(e) => {
        if (!on.current) return;
        const el = e.currentTarget, r = el.getBoundingClientRect(), t = new DOMMatrixReadOnly(getComputedStyle(el).transform);
        lean(el, e.clientX - (r.left - t.m41 + r.width / 2), e.clientY - (r.top - t.m42 + r.height / 2));
      }}
      onPointerLeave={(e) => lean(e.currentTarget, 0, 0)}
    />
  );
}
