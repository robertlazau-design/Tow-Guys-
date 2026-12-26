import React from 'react';

/** Plain text, with road names like I-84 and US-26 kept in one piece at a line break. */
export default function Roads({ text }: { text: string }) {
  return <>{text.split(/((?:I|US)-\d+)/).map((t, i) => (i % 2 ? <span key={i} className="whitespace-nowrap">{t}</span> : t))}</>;
}
