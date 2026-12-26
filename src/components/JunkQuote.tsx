import React, { useState } from 'react';
import { MessageSquare } from 'lucide-react';
import { trackLead } from '../leadEvents';
import { openText } from './SendLocation';

/** Opens a text to dispatch with the car filled in. They attach the photos themselves. */
export default function JunkQuote() {
  const [car, setCar] = useState('');
  const id = React.useId();
  const send = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    trackLead('Junk Car Quote Click', e.currentTarget);
    openText(`Junk Car Quote Request: ${car.trim() || '(year, make, model)'}. (I am attaching my 3 photos to this text now).`);
  };
  return (
    <form className="junk" onSubmit={send}>
      <label htmlFor={id}>Year, make and model</label>
      <div>
        <input id={id} value={car} onChange={(e) => setCar(e.target.value)} placeholder="2004 Honda Civic" autoComplete="off" maxLength={60} />
        <button type="submit" className="btn btn-call"><MessageSquare className="w-5 h-5" /> Text for a quote</button>
      </div>
      <p>This opens a text to us. Attach 3 photos, then press Send.</p>
    </form>
  );
}
