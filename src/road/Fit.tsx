import React from 'react';
import { ems } from './letters';

/** Painted words. On phones each line is sized to fill the lane; wider screens set them on one line. */
export default function Fit({ lines }: { lines: string[] }) {
  return (
    <>
      {lines.map((l, i) => (
        <React.Fragment key={l}>
          {i > 0 && ' '}
          <span className="fit" style={{ '--w': ems(l) } as React.CSSProperties}>{l}</span>
        </React.Fragment>
      ))}
    </>
  );
}
