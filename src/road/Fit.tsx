import React from 'react';
import { ems } from './letters';

/** Painted words: each line is sized to fill the space it's in, up to --max. Correct in the HTML, no script. */
export default function Fit({ lines, className = '' }: { lines: string[]; className?: string }) {
  return (
    <span className={`fitbox ${className}`}>
      {lines.map((l, i) => (
        <React.Fragment key={l}>
          {i > 0 && ' '}
          <span className="fit" style={{ '--w1': ems(l, 'block'), '--w2': ems(l, 'tall'), '--w3': ems(l, 'tight') } as React.CSSProperties}>{l}</span>
        </React.Fragment>
      ))}
    </span>
  );
}
