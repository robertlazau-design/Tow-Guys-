import React, { useState } from 'react';
import { MessageSquare } from 'lucide-react';
import { trackLead } from '../leadEvents';
import { useEs } from '../lang';
import { openText } from './SendLocation';

/** Opens a text to dispatch with the car filled in. They attach the photos themselves. */
export default function JunkQuote() {
  const [car, setCar] = useState('');
  const id = React.useId();
  const es = useEs();
  const send = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    trackLead('Junk Car Quote Click', e.currentTarget);
    openText(es
      ? `Quiero vender mi carro: ${car.trim() || '(año, marca, modelo)'}. Hablo español. Aquí van mis 3 fotos. (Junk car quote request. I speak Spanish. My 3 photos are attached.)`
      : `Junk Car Quote Request: ${car.trim() || '(year, make, model)'}. (I am attaching my 3 photos to this text now).`);
  };
  return (
    <form className="junk" onSubmit={send}>
      <label htmlFor={id}>{es ? 'Año, marca y modelo' : 'Year, make and model'}</label>
      <div>
        <input id={id} value={car} onChange={(e) => setCar(e.target.value)} placeholder="2004 Honda Civic" autoComplete="off" maxLength={60} />
        <button type="submit" className="btn btn-call"><MessageSquare className="w-5 h-5" /> {es ? 'Pedir oferta' : 'Text for a quote'}</button>
      </div>
      <p>{es ? 'Se abre un mensaje de texto. Agregue 3 fotos y presione Enviar.' : 'This opens a text to us. Attach 3 photos, then press Send.'}</p>
    </form>
  );
}
