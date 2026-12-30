/**
 * The Spanish pages (/es). They say only what the English pages already say: no prices, no
 * response times. Someone answers in Spanish during business hours only (Robert, Dec 29, 2026),
 * so every mention says so. The text buttons send Spanish and English together at any hour.
 */

import type { FAQItem, GalleryImage, SEOContentBlock } from './serviceAreas';

export interface EsPage {
  path: string;
  /** Short name for links and the breadcrumb */
  name: string;
  /** Even shorter, for the header */
  nav: string;
  /** Short line for links to this page */
  summary: string;
  serviceType: string;
  areas: string[];
  metaTitle: string;
  metaDescription: string;
  /** The H1, one painted line each */
  headline: string[];
  intro: string;
  /** What rides on Truck 22 */
  load: 'car' | 'pickup' | 'junk';
  /** The part before the | is painted big, the rest follows in plain text. */
  stops: { text: string; scene?: string }[];
  content: SEOContentBlock[];
  faqs: FAQItem[];
  images: GalleryImage[];
  /** The last call, one painted line each */
  finish: string[];
}

/** Under the call button. Towing is 24 hours; Spanish isn't, so it keeps its limit. */
export const SPANISH_HOURS = 'Hablamos español en horario de oficina.';

const SPEAK: FAQItem = {
  question: '¿Hablan español?',
  answer:
    'Sí, en horario de oficina. A otras horas también contestamos, pero puede que no haya alguien que hable español. También puede mandarnos un texto: los botones de esta página lo escriben en español y en inglés.',
};
const PAY: FAQItem = {
  question: '¿Cómo puedo pagar?',
  answer: 'Para el servicio de grúa aceptamos efectivo y tarjeta. Para recoger un carro de nuestro lote, el pago es solo en efectivo.',
};
const TEXT_US: FAQItem = {
  question: '¿Puedo mandar un texto en vez de llamar?',
  answer: 'Sí. Toque «Enviar mi ubicación» en su teléfono y se abre un mensaje, en español y en inglés, con el lugar exacto donde está. Solo presione Enviar.',
};

const ES_PAGES: EsPage[] = [
  {
    path: '/es',
    name: 'Servicio de grúa',
    nav: 'Grúa',
    summary: 'Grúa, paso de corriente, llantas y carros cerrados, las 24 horas.',
    serviceType: 'Servicio de grúa y auxilio vial',
    areas: ['Gresham', 'Troutdale', 'Fairview', 'Wood Village', 'Boring', 'Sandy', 'Corbett', 'Clackamas', 'Portland'],
    metaTitle: 'Grúa en Gresham, OR 24 Horas | Servicio de Grúa | Tow Guys',
    metaDescription:
      '¿Necesita una grúa en Gresham o el este de Portland? Servicio de grúa las 24 horas. Hablamos español en horario de oficina. Llame al 971-222-7994.',
    headline: ['Servicio', 'de grúa', '24 horas en', 'Gresham, OR'],
    intro:
      '¿Su carro no arranca, chocó o se quedó tirado? Le mandamos una grúa a cualquier hora, también de noche y en días festivos, desde nuestro lote en Gresham.',
    load: 'car',
    stops: [
      { text: 'Grúa de emergencia|, de día y de noche', scene: 'emergency-towing' },
      { text: 'Grúa de plataforma|, para motos y carros 4x4, bajos o clásicos', scene: 'flatbed-towing' },
      { text: 'Paso de corriente|, si se le bajó la batería', scene: 'jump' },
      { text: 'Carro cerrado|, con las llaves adentro', scene: 'lockout' },
      { text: 'Llanta ponchada|, le ponemos la de repuesto', scene: 'flat' },
      { text: 'Sin gasolina|, le llevamos suficiente para llegar a la gasolinera', scene: 'fuel' },
      { text: 'Carro atascado|, en una zanja, el lodo o la nieve', scene: 'ditch' },
      { text: 'Carro chocado|, lo recogemos y lo guardamos en un lote seguro', scene: 'wreck' },
    ],
    content: [
      {
        headline: 'Grúas locales de Gresham',
        body:
          'Cuando usted llama, contesta nuestro propio despacho en Gresham, y la grúa que llega es nuestra. Conocemos las calles de esta zona: Powell, Division, Burnside, Stark, la I-84 y la US-26.',
      },
      {
        headline: 'Llevamos su carro a donde usted diga',
        body:
          'A su mecánico, a la agencia, a su casa o a nuestro lote seguro en Gresham, si necesita tiempo para decidir. Díganos a dónde va cuando llame.',
      },
      {
        headline: 'Después de un choque',
        body:
          'Recogemos carros dañados de calles, zanjas y barrancos, y trabajamos junto con la policía en el lugar. Su carro se queda en nuestro lote cercado hasta que usted, su seguro o su taller estén listos.',
      },
      {
        headline: 'Mientras espera la grúa',
        body:
          'Si puede, salga por completo del camino o entre a un estacionamiento. Prenda las luces intermitentes y, en vías rápidas como la I-84 o la US-26, quédese en el carro con el cinturón puesto.',
      },
    ],
    faqs: [
      SPEAK,
      {
        question: '¿Trabajan las 24 horas?',
        answer: 'Sí. Mandamos grúas las 24 horas, los 7 días de la semana, también en días festivos. Llame al (971) 222-7994 a cualquier hora.',
      },
      {
        question: '¿Cuánto cuesta una grúa en Gresham?',
        answer: 'Depende del vehículo, la distancia y la hora. Le damos el precio por teléfono antes de mandar la grúa.',
      },
      {
        question: '¿Qué zonas cubren?',
        answer: 'Gresham, Troutdale, Fairview, Wood Village, Boring, Sandy, Corbett, Clackamas y el este de Portland.',
      },
      PAY,
      TEXT_US,
    ],
    images: [
      { src: '/gallery/gallery6.jpg', alt: 'Grúa de Tow Guys remolcando un camión de mudanza en Gresham, Oregon' },
      { src: '/gallery/gallery3.jpg', alt: 'Camioneta Ram sobre una grúa de plataforma de Tow Guys' },
      { src: '/gallery/gallery7.jpg', alt: 'Tow Guys recuperando una camioneta chocada cerca de la I-84' },
    ],
    finish: ['¿Necesita', 'una grúa?'],
  },
  {
    path: '/es/grua-portland',
    name: 'Grúas en Portland',
    nav: 'Portland',
    summary: 'Este de Portland, I-84, I-205 y Gateway, las 24 horas.',
    serviceType: 'Servicio de grúa',
    areas: ['Portland'],
    metaTitle: 'Grúas en Portland, Oregon | Servicio 24 Horas | Tow Guys',
    metaDescription:
      'Grúas en Portland, Oregon las 24 horas: este de Portland, I-84, I-205 y 82nd Ave. Hablamos español en horario de oficina. Llame al 971-222-7994.',
    headline: ['Grúas en', 'Portland', 'Oregon'],
    intro:
      'Cubrimos el este de Portland las 24 horas: la I-84, la I-205, Gateway y las avenidas 82 y 122. También vamos al centro de Portland, según las grúas disponibles.',
    load: 'pickup',
    stops: [
      { text: 'Grúa 24 horas|, también en días festivos', scene: 'emergency-towing' },
      { text: 'Choques| en la I-84 y la I-205', scene: 'accident-recovery' },
      { text: 'Grúa de plataforma|, para motos y carros 4x4, bajos o clásicos', scene: 'flatbed-towing' },
      { text: 'Auxilio vial|, paso de corriente, llantas, gasolina y carros cerrados', scene: 'flat' },
    ],
    content: [
      {
        headline: 'Cerca del este de Portland',
        body:
          'Nuestro lote está en Gresham, y el este de Portland es una de las zonas donde más trabajamos: Gateway, la I-205, Division Street y las avenidas 82 y 122.',
      },
      {
        headline: 'Choques en la I-84 y la I-205',
        body:
          'Respondemos a choques en la I-84 y en el cruce con la I-205, con grúas para todo tipo de vehículo. Nos coordinamos con la policía para despejar el camino de forma segura.',
      },
      {
        headline: 'De Portland a su taller',
        body:
          'Llevamos su carro al taller de su confianza, a la agencia, a su casa o a nuestro lote seguro en Gresham. Díganos a dónde va cuando llame.',
      },
    ],
    faqs: [
      SPEAK,
      {
        question: '¿Cubren todo Portland?',
        answer:
          'Sobre todo el este de Portland: la I-84, la I-205, las avenidas 82 y 122 y la zona de Gateway. También vamos al centro de Portland, según las grúas disponibles.',
      },
      {
        question: '¿Cuánto cuesta una grúa en Portland?',
        answer: 'Depende del vehículo, la distancia y la hora. Le damos el precio por teléfono antes de mandar la grúa.',
      },
      PAY,
      TEXT_US,
    ],
    images: [
      { src: '/gallery/gallery9.jpg', alt: 'Grúa de plataforma de Tow Guys para el servicio en Portland, Oregon' },
      { src: '/gallery/gallery11.jpg', alt: 'Tow Guys despejando un choque en una calle mojada' },
      { src: '/images/tow2.jpg', alt: 'Motocicleta amarrada sobre una grúa de plataforma de Tow Guys' },
    ],
    finish: ['¿Tirado en', 'Portland?'],
  },
  {
    path: '/es/compro-carros',
    name: 'Compramos carros para yonke',
    nav: 'Compro carros',
    summary: 'Mande 3 fotos por texto, reciba una oferta y nos lo llevamos.',
    serviceType: 'Compra de carros para yonke',
    areas: ['Gresham', 'Troutdale', 'Fairview', 'Wood Village', 'Portland'],
    metaTitle: 'Compro Carros para Yonke en Gresham y Portland | Tow Guys',
    metaDescription:
      'Compramos carros viejos, chocados o descompuestos en Gresham y el este de Portland. Hablamos español en horario de oficina. Llame al 971-222-7994.',
    headline: ['Compramos', 'carros para', 'yonke'],
    intro:
      '¿Tiene un carro que no prende, está chocado o solo ocupa espacio en Gresham o el este de Portland? Se lo compramos en efectivo y nos lo llevamos en la grúa. No tiene que arreglarlo primero.',
    load: 'junk',
    stops: [
      { text: 'Descompuestos|, prendan o no prendan', scene: 'junk-car-removal' },
      { text: 'Chocados|, dañados o con muchas millas', scene: 'wreck' },
      { text: 'Lo recogemos| en su casa, en la calle o en el taller' },
    ],
    content: [
      {
        headline: 'Su oferta por teléfono',
        body:
          'No tiene que llevar el carro a ningún lado ni esperar a que alguien vaya a verlo. Mándenos tres fotos y los datos básicos, y le contestamos con una oferta.',
      },
      {
        headline: 'Tenga listos sus papeles',
        body:
          'Normalmente necesita demostrar que el carro es suyo: tenga el título y una identificación con foto cuando lo recojamos. Si le falta algo, pregúntenos por texto y le decimos qué se necesita.',
      },
    ],
    faqs: [
      SPEAK,
      { question: '¿El carro tiene que prender?', answer: 'No. Compramos carros que prenden y que no prenden, y nos los llevamos en la grúa.' },
      {
        question: '¿Cómo recibo una oferta?',
        answer: 'Mande tres fotos (frente, lado e interior) con el año, la marca y el modelo al (971) 222-7994.',
      },
      {
        question: '¿Y si no tengo el título?',
        answer: 'Díganoslo en su mensaje y le explicamos qué opciones tiene. Normalmente se necesita el título y una identificación con foto vigente.',
      },
    ],
    images: [
      { src: '/images/tow3.jpg', alt: 'Grúas de Tow Guys listas para recoger carros viejos en Gresham' },
      { src: '/gallery/gallery8.jpg', alt: 'Grúa de plataforma de Tow Guys dentro de una bodega' },
    ],
    finish: ['¿Vende', 'su carro?'],
  },
];

export default ES_PAGES;
