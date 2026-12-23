// From the Golden Boy motion kit (first built for RobertLazau.com). The home
// page's own motion is the tracking shot in src/film.
import React from 'react';
import { motion, useMotionValue, useSpring, type HTMLMotionProps } from 'motion/react';

const matches = (query: string) => typeof window !== 'undefined' && window.matchMedia(query).matches;
const reducedMotion = () => matches('(prefers-reduced-motion: reduce)');
const finePointer = () => matches('(hover: hover) and (pointer: fine)');

// ── Call buttons that lean toward the cursor ───────────────────────────────
// Uses motion's transform, so it never fights Tailwind's scale and translate
// classes (Tailwind 4 puts those on their own CSS properties).
type MagneticProps = HTMLMotionProps<'a'> & { strength?: number; max?: number };
export function MagneticLink({ strength = 0.3, max = 10, onPointerMove, onPointerLeave, style, ...rest }: MagneticProps) {
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { stiffness: 260, damping: 18, mass: 0.4 });
  const springY = useSpring(y, { stiffness: 260, damping: 18, mass: 0.4 });
  const enabled = React.useRef(false);
  React.useEffect(() => {
    enabled.current = finePointer() && !reducedMotion();
  }, []);
  const clamp = (v: number) => Math.max(-max, Math.min(max, v));
  return (
    <motion.a
      {...rest}
      style={{ ...style, x: springX, y: springY }}
      onPointerMove={(e) => {
        if (enabled.current) {
          const r = e.currentTarget.getBoundingClientRect();
          x.set(clamp((e.clientX - (r.left + r.width / 2)) * strength));
          y.set(clamp((e.clientY - (r.top + r.height / 2)) * strength));
        }
        onPointerMove?.(e);
      }}
      onPointerLeave={(e) => {
        x.set(0);
        y.set(0);
        onPointerLeave?.(e);
      }}
    />
  );
}
