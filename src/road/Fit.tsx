import React from 'react';
import { ems } from './letters';

/** Painted words: each line is sized to fill the space it's in, up to --max. Correct in the HTML, no script. */
export default function Fit({ lines, className = '' }: { lines: string[]; className?: string }) {
  return (
    <span className={`fitbox ${className}`}>
      {lines.map((l, i) => (
        <React.Fragment key={l}>
          {i > 0 && ' '}
          <span className={/[ÁÉÍÑÓÚÜ]/.test(l.toUpperCase()) ? 'fit fit-up' : 'fit'} style={{ '--w': ems(l) } as React.CSSProperties}>{l}</span>
        </React.Fragment>
      ))}
    </span>
  );
}
