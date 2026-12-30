import React, { useState } from 'react';
import { Loader2, MapPin, MessageSquare, Phone } from 'lucide-react';
import { trackLead } from '../leadEvents';
import { useEs } from '../lang';

const PHONE = '+19712227994';

/** Opens a text to dispatch. iOS and Android want different separators before the body. */
export function openText(message: string) {
  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  window.location.href = `sms:${PHONE}${isIOS ? '&' : '?'}body=${encodeURIComponent(message)}`;
}

/**
 * "Text my location": finds the phone's position, then opens a text to dispatch
 * with a map pin in it. If location is denied or unavailable it calls instead,
 * and says so. The most-tapped lead button on the site.
 */
export default function SendLocation({ className = '', label, says = '' }: { className?: string; label?: string; /** what they picked, added to the text */ says?: string }) {
  const [state, setState] = useState<'idle' | 'locating' | 'success' | 'calling'>('idle');
  const es = useEs();

  const send = (e: React.MouseEvent<HTMLButtonElement>) => {
    if (state !== 'idle') return;
    trackLead('Send Location Click', e.currentTarget);

    const callInstead = () => {
      setState('calling');
      window.location.href = `tel:${PHONE}`;
      setTimeout(() => setState('idle'), 4000);
    };

    if (!navigator.geolocation) {
      callInstead();
      return;
    }

    setState('locating');
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        const pin = `https://maps.google.com/?q=${coords.latitude},${coords.longitude}`;
        // Tell them what happens next before their messages app opens
        setState('success');
        setTimeout(() => {
          // From a Spanish page the text says it in both languages, so whoever is on dispatch can read it
          openText(es
            ? `¡Necesito una grúa! Hablo español. Mi ubicación: ${pin} (I need a tow and I speak Spanish. My location is above.)`
            : `I need a tow!${says ? ` ${says}` : ''} My exact location is: ${pin}`);
          // Keep the "press Send" reminder up for when they switch back to the page
          setTimeout(() => setState('idle'), 15000);
        }, 1200);
      },
      (error) => {
        console.warn('Geolocation failed or denied:', error);
        callInstead();
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 },
    );
  };

  return (
    <button type="button" onClick={send} disabled={state !== 'idle'} className={`btn disabled:cursor-wait ${className}`}>
      {/* Plain swaps, no enter/exit animation: the label must never be blank,
          even before JS loads or while a background tab pauses animations. */}
      <span className="flex items-center gap-2.5" aria-live="polite">
        {state === 'idle' && (<><MapPin className="w-5 h-5 shrink-0" /><span>{label ?? (es ? 'Enviar ubicación' : 'Text my location')}</span></>)}
        {state === 'locating' && (<><Loader2 className="w-5 h-5 shrink-0 animate-spin" /><span>{es ? 'Buscándolo…' : 'Finding you…'}</span></>)}
        {state === 'success' && (<><MessageSquare className="w-5 h-5 shrink-0" /><span>{es ? 'Presione Enviar' : 'Now press Send'}</span></>)}
        {state === 'calling' && (<><Phone className="w-5 h-5 shrink-0" /><span>{es ? 'Mejor llamamos…' : 'Calling instead…'}</span></>)}
      </span>
    </button>
  );
}
