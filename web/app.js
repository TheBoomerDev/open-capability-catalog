// The page: a search, the trades by sector and, for each method, the way to take it away. No library and no server:
// what the person types stays on their device, and the only outside address is the repository of each author.
import { ICONS } from './icons.js?v=EDITION';
import { crisis } from './search.js?v=EDITION';
import { bring, correct, pack, split } from './take.js?v=EDITION';

const [TAKE, COPY, TERMINAL, WAITS] = [0, 1, 2, 3];
const [ID, NAME, PURPOSE, FIELD, PLACE, HOW, SOURCE, LICENCE] = [0, 1, 2, 3, 4, 5, 6, 7];
const GITHUB = 'https://github.com';
// On the first screen, jobs of very different trades: [trade, which of its jobs].
const EXAMPLES = [['freelancer', 2], ['teacher', 0], ['lawyer', 0], ['job-seeker', 2], ['homemaker', 2], ['electrician', 3]];

const TEXTS = {
  es: {
    other: 'English',
    skip: 'Saltar al contenido',
    title: 'Métodos para que tu asistente de IA haga bien tu trabajo',
    lead: 'Busca lo que necesitas hacer o mira en tu oficio. Te llevas el método y se lo das a Claude, a ChatGPT o al que uses. Es gratis y abierto.',
    ask: '¿Qué necesitas hacer?',
    examples: 'Por ejemplo',
    search: 'Buscar',
    private: 'Se busca en tu dispositivo: esta página no envía lo que escribes a ningún sitio.',
    serves: 'Sirve para: ',
    trades: 'Por oficio',
    yours: 'Escribe tu oficio',
    browse: 'Explorar',
    noTrade: (q) => `Ningún oficio se llama «${q}». Prueba con otro nombre, o cuenta en el buscador lo que necesitas hacer.`,
    fields: 'Por materia',
    methods: (n) => (n === 1 ? '1 método' : `${n.toLocaleString('es')}\u00a0métodos`),
    found: 'Resultados',
    results: 'Lo que más se parece, por orden.',
    weak: 'Nada encaja del todo. Esto es lo más cercano: prueba a nombrar la tarea como lo haría alguien del oficio.',
    nothing: 'No hay nada para eso. Prueba con otras palabras o mira por oficio.',
    idle: 'Escribe qué hay que hacer y te digo qué método sirve.',
    loading: 'Cargando el buscador. Son unos 11 MB, solo la primera vez.',
    refining: 'Ordenado solo por palabras. Se afina en cuanto termine de cargar.',
    wordsOnly: 'Ordenado solo por palabras: el resto del buscador no se ha podido cargar.',
    alone: 'No te quedes a solas con esto',
    talk: 'Si hay peligro ahora mismo, llama al 112 o al número de emergencias de tu país. En España, el 024 atiende a cualquier hora a quien piensa en el suicidio y a quien se preocupa por alguien.',
    call: [['Llamar al 024', '024'], ['Llamar al 112', '112']],
    anyway: 'Buscar métodos',
    failed: 'No se ha podido cargar. Comprueba la conexión y vuelve a intentarlo.',
    asWell: (q) => `Buscado también en inglés, que es la lengua del catálogo: «${q}».`,
    translate: 'Buscar mejor: que mi navegador lo traduzca aquí (descarga el idioma una vez)',
    more: 'Ver más',
    hidden: (n) => `Mostrar ${n} que ${n === 1 ? 'necesita' : 'necesitan'} un ordenador preparado o ${n === 1 ? 'espera' : 'esperan'} aprobación`,
    jobs: 'Lo que se le pide a este oficio y los métodos que sirven para cada cosa, elegidos uno a uno.',
    notFromHere: (n) => (n === 1 ? 'Hay uno, pero no para llevártelo de aquí:' : 'Los que hay no se pueden llevar de aquí:'),
    noJob: 'Todavía no hay un método para esto.',
    tryIt: 'Buscar lo más parecido',
    notHere: '¿No está lo tuyo? Cuéntalo en el buscador, con tus palabras.',
    english: 'El texto está en inglés. Tu asistente lo entiende y te contesta en español.',
    copy: 'Copiar el método',
    done: 'Copiado',
    zip: 'Descargar como skill (.zip)',
    short: 'Skill',
    bringing: 'Trayendo el texto de su autor…',
    copied: 'Copiado. Pégalo en tu asistente y cuéntale tu caso.',
    saved: (n) => `Descargado: ${n}.zip`,
    refused: 'Esta no se puede subir como skill: su nombre o su descripción no cumplen el formato. Copia el método.',
    changed: 'El texto no coincide con el del catálogo, así que no se usa. Puedes leerlo en su origen.',
    unreachable: 'No se ha podido traer el texto. Comprueba la conexión, o léelo en su origen.',
    noClipboard: 'Tu navegador no deja copiar. Abre «Leer el método» y cópialo desde ahí.',
    use: 'Cómo se usa',
    steps: [['En cualquier asistente:', ' copia el método, pégalo en una conversación nueva y cuenta tu caso.'],
      ['En Claude:', ' descarga la skill y súbela en Personalizar, Skills. Claude la usará sola cuando venga al caso.', 'https://support.claude.com/en/articles/12512180-use-skills-in-claude'],
      ['En ChatGPT, con cuenta de empresa o de centro educativo:', ' descarga la skill y súbela en Skills, Crear, Subir desde el ordenador.', 'https://help.openai.com/en/articles/20001066-skills']],
    help: 'Ayuda oficial',
    withFiles: (n) => `Trae ${n === 1 ? 'otro fichero' : `otros ${n} ficheros`} que el texto menciona. Al copiar va solo el texto; en el .zip van todos.`,
    textOnly: 'Usa ficheros de otros métodos de su autor, así que aquí solo se puede copiar el texto.',
    terminal: 'Este necesita un ordenador con el catálogo instalado.',
    howTerminal: 'Cómo instalarlo',
    waits: 'Nadie del catálogo ha aprobado todavía esta fuente. Léelo en su origen y decide tú si te fías.',
    unread: 'Pide bajar un programa de Internet y ejecutarlo tal como esté ese día. Nadie aquí puede haber leído lo que trae hoy: decide si te fías antes de usarlo.',
    corrected: 'Corregido por este catálogo',
    noted: 'Aviso de este catálogo',
    marked: 'El texto que copias o descargas ya lleva estas correcciones, cada una con su marca. Su autor no las ha revisado.',
    source: 'Fuente',
    signed: 'Comprobado por',
    not: 'Para qué no sirve',
    needs: 'Qué necesita',
    touches: 'Qué puede tocar',
    whose: 'De quién es',
    own: 'Escrito para este catálogo. Licencia MIT.',
    theirs: (r, l, fixed) => `Lo escribió ${r}, con licencia ${l}. Aquí se enlaza ${fixed ? 'y se corrige lo que se dice arriba, sin tocar su original' : 'sin cambiar nada'}; pasó un filtro automático, pero nadie del catálogo lo ha leído entero.`,
    origin: 'Ver el original',
    read: 'Leer el método',
    person: 'El método ayuda, no decide. Tú validas el criterio, supervisas lo que se hace y respondes del resultado.',
    legal: 'Aviso legal',
    about: (n) => `${n} métodos que se pueden llevar sin instalar nada, cada uno con su autor y su licencia. Sin cookies, sin registro y sin seguimiento.`,
    code: 'Código y catálogo completo',
    missing: 'Eso ya no está en el catálogo.',
    home: 'Volver al principio',
    preamble: (files) => `Sigue este método para ayudarme y contéstame en español. Si te falta un dato, pregúntamelo antes de suponerlo. No hagas nada que publique, gaste, borre o no se pueda deshacer sin preguntarme. Al terminar dime en una línea qué tengo que comprobar yo y, si toca salud, derecho, dinero o seguridad, qué profesional debería verlo.${files ? ` El método menciona ficheros que no tienes (${files}): si necesitas alguno, pídemelo.` : ''}\n\nLo que necesito: [cuenta aquí tu caso]`,
  },
  en: {
    other: 'Español',
    skip: 'Skip to content',
    title: 'Methods that help your AI assistant do your job well',
    lead: 'Search for what you need to do, or look up your trade. Take the method and give it to Claude, ChatGPT or the one you use. It is free and open.',
    ask: 'What do you need to do?',
    examples: 'For example',
    search: 'Search',
    private: 'The search runs on your device: this page does not send what you type anywhere.',
    serves: 'For: ',
    trades: 'By trade',
    yours: 'Type your trade',
    browse: 'Browse',
    noTrade: (q) => `No trade is called “${q}”. Try another name, or tell the search what you need to do.`,
    fields: 'By field',
    methods: (n) => (n === 1 ? '1 method' : `${n.toLocaleString('en')}\u00a0methods`),
    found: 'Results',
    results: 'The closest ones, in order.',
    weak: 'Nothing fits completely. These are the closest: try naming the task as somebody in the trade would.',
    nothing: 'There is nothing for that. Try other words, or look by trade.',
    idle: 'Type what has to be done, to see which method helps.',
    loading: 'Loading the search. It is about 11 MB, only the first time.',
    refining: 'Ordered by words only. It gets better as soon as the rest has loaded.',
    wordsOnly: 'Ordered by words only: the rest of the search could not be loaded.',
    alone: 'You do not have to face this alone',
    talk: 'If there is danger right now, call your emergency number. There is somebody to talk to at any hour, also if you are worried about someone: 988 in the United States and Canada, 116 123 in the United Kingdom and Ireland, 024 in Spain.',
    call: [['Call 988', '988'], ['Call 116 123', '116123'], ['Call 024', '024']],
    anyway: 'Search for methods',
    failed: 'It could not be loaded. Check your connection and try again.',
    asWell: (q) => `Also searched in English: “${q}”.`,
    translate: 'Search better: let my browser translate it here (it downloads the language once)',
    more: 'Show more',
    hidden: (n) => `Show ${n} that ${n === 1 ? 'needs' : 'need'} a computer set up for it or ${n === 1 ? 'waits' : 'wait'} for approval`,
    jobs: 'What this trade is asked for, and the methods that serve each job, chosen one by one.',
    notFromHere: (n) => (n === 1 ? 'There is one, but not to take from here:' : 'None of these can be taken from here:'),
    noJob: 'There is no method for this yet.',
    tryIt: 'Search for the closest',
    notHere: 'Not there? Tell the search what you need, in your own words.',
    english: '',
    copy: 'Copy the method',
    done: 'Copied',
    zip: 'Download as a skill (.zip)',
    short: 'Skill',
    bringing: 'Bringing the text from its author…',
    copied: 'Copied. Paste it into your assistant and tell it your case.',
    saved: (n) => `Downloaded: ${n}.zip`,
    refused: 'This one cannot be uploaded as a skill: its name or its description does not follow the format. Copy the method.',
    changed: 'The text is not the one in the catalogue, so it is not used. You can read it at its origin.',
    unreachable: 'The text could not be brought. Check your connection, or read it at its origin.',
    noClipboard: 'Your browser does not allow copying. Open “Read the method” and copy it from there.',
    use: 'How to use it',
    steps: [['In any assistant:', ' copy the method, paste it into a new conversation and tell your case.'],
      ['In Claude:', ' download the skill and upload it in Customize, Skills. Claude will use it by itself when it applies.', 'https://support.claude.com/en/articles/12512180-use-skills-in-claude'],
      ['In ChatGPT, with a business or school account:', ' download the skill and upload it in Skills, Create, Upload from your computer.', 'https://help.openai.com/en/articles/20001066-skills']],
    help: 'Official help',
    withFiles: (n) => `It comes with ${n === 1 ? 'another file' : `${n} other files`} that the text mentions. Copying takes only the text; the .zip has them all.`,
    textOnly: 'It uses files of other methods by its author, so here only the text can be copied.',
    terminal: 'This one needs a computer with the catalogue installed.',
    howTerminal: 'How to install it',
    waits: 'Nobody in the catalogue has approved this source yet. Read it at its origin and decide whether you trust it.',
    unread: 'It asks to download a program from the Internet and run it as it is that day. Nobody here can have read what it holds today: decide whether you trust it before using it.',
    corrected: 'Corrected by this catalogue',
    noted: 'Note of this catalogue',
    marked: 'The text you copy or download already has these corrections, each one marked. Its author has not reviewed them.',
    source: 'Source',
    signed: 'Checked by',
    not: 'What it is not for',
    needs: 'What it needs',
    touches: 'What it may touch',
    whose: 'Whose it is',
    own: 'Written for this catalogue. MIT licence.',
    theirs: (r, l, fixed) => `Written by ${r}, under the ${l} licence. It is linked here ${fixed ? 'and corrected as said above, without touching the original' : 'unchanged'}; it went through an automatic filter, but nobody in the catalogue has read all of it.`,
    origin: 'See the original',
    read: 'Read the method',
    person: 'The method helps, it does not decide. You validate the judgement, supervise what is done and answer for the result.',
    legal: 'Legal notice',
    about: (n) => `${n} methods that can be taken without installing anything, each with its author and its licence. No cookies, no accounts and no tracking.`,
    code: 'Code and full catalogue',
    missing: 'That is no longer in the catalogue.',
    home: 'Back to the start',
    preamble: (files) => `Follow this method to help me. If something is missing, ask me before assuming it. Do not publish, spend, delete or do anything that cannot be undone without asking me. When you finish, tell me in one line what I have to check myself and, if it touches health, law, money or safety, which professional should see it.${files ? ` The method mentions files you do not have (${files}): if you need one, ask me for it.` : ''}\n\nWhat I need: [tell your case here]`,
  },
};

// Where a mistake does harm, who has to see it.
const CAUTIONS = {
  health: { es: ['Salud.', ' Es un apoyo: no sustituye a un profesional sanitario. Si es urgente, llama al 112 o al número de emergencias de tu país.'], en: ['Health.', ' It is support: it does not replace a health professional. If it is urgent, call your emergency number.'] },
  law: { es: ['Derecho e impuestos.', ' No sustituye a un abogado ni a un asesor fiscal. Las normas cambian y dependen del país: comprueba la vigente.'], en: ['Law and taxes.', ' It does not replace a lawyer or a tax adviser. Rules change and depend on the country: check the one in force.'] },
  money: { es: ['Dinero.', ' No es un consejo de inversión. Quien asesora o audita con licencia es quien puede decirte si te conviene.'], en: ['Money.', ' It is not investment advice. A licensed adviser or auditor is who can tell you whether it suits you.'] },
  safety: { es: ['Seguridad.', ' Un error aquí puede hacer daño. Lo revisa quien esté habilitado para ese trabajo.'], en: ['Safety.', ' A mistake here can hurt somebody. Whoever is qualified for that work has to check it.'] },
  danger: { es: ['Emergencias.', ' Si alguien está en peligro, llama ya al 112 o al número de emergencias de tu país.'], en: ['Emergencies.', ' If somebody is in danger, call your emergency number now.'] },
  attack: { es: ['Seguridad informática.', ' Úsalo solo en sistemas tuyos, o con permiso por escrito de quien los tiene.'], en: ['Security.', ' Use it only on systems of your own, or with written permission from their owner.'] },
};
const caution = (field, place) => {
  if (field === 'health' || (field === 'science' && /medicine|pharmacology/.test(place)) || (field === 'people' && place === 'psychology')) return 'health';
  if (field === 'life' && place === 'emergencies') return 'danger';
  if (field === 'law') return 'law';
  if ((field === 'business' && /finance|investment|accounting|audit/.test(place)) || (field === 'life' && place === 'money')) return 'money';
  if (field === 'security') return 'attack';
  if (/^(trades|transport|primary)$/.test(field) || (field === 'engineering' && /electrical|energy|mechanical|robotics|civil|industrial/.test(place)) || (field === 'public' && /safety|defence/.test(place))) return 'safety';
  return '';
};

const memo = new Map();
function load(name) {
  if (!memo.has(name)) {
    const asked = fetch(`data/${name}?v=EDITION`).then((r) => {
      if (!r.ok) throw new Error(`${r.status} ${name}`);
      return r.json();
    });
    asked.catch(() => memo.delete(name));
    memo.set(name, asked);
  }
  return memo.get(name);
}

function h(tag, props, ...inside) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== undefined && v !== null && v !== false) e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...inside.flat(9).filter((x) => x !== null && x !== undefined && x !== false && x !== ''));
  return e;
}

const $ = (id) => document.getElementById(id);
let lang = 'en';
try {
  lang = localStorage.getItem('lang') || (navigator.language || '').slice(0, 2);
} catch { /* no storage: the language of the browser */ }
if (!(lang in TEXTS)) lang = 'en';
let t = TEXTS[lang];
let home;
let es;
const go = (...parts) => `#/${parts.map(encodeURIComponent).join('/')}`;
const pretty = (name) => (/\s/.test(name) ? name : name.replace(/[-_]+/g, ' ')).replace(/^\p{L}/u, (x) => x.toUpperCase());
const flat = (s) => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
const fieldName = (n) => (lang === 'es' ? es.domains[home.domains[n][0]].title : home.domains[n][1]);
const placeName = (n, p) => (lang === 'es' ? es.domains[home.domains[n][0]].subdomains[home.domains[n][3][p][0]] : home.domains[n][3][p][1]);
const tradeName = (x) => (lang === 'es' ? es.trades[x[0]].name : pretty(x[1]));
const words = (caps, n) => (lang === 'es' && es.caps[n] ? { name: pretty(es.caps[n][0]), purpose: es.caps[n][1], own: true } : { name: pretty(caps[n][NAME]), purpose: caps[n][PURPOSE] });

// --- Search ---------------------------------------------------------------------------------------

let worker;
let level = '';
let listen = () => {};
let asked = 0;
function ask(text, said, answer) {
  if (!worker) {
    worker = new Worker('worker.js?v=EDITION', { type: 'module' });
    worker.onerror = () => {
      level = 'failed';
      listen({ failed: true });
    };
    worker.onmessage = ({ data }) => {
      if (data.ready) level = data.ready;
      else if (data.ask === asked) listen(data);
    };
  }
  listen = answer;
  asked += 1;
  worker.postMessage({ ask: asked, text, said });
  if (level === 'failed') answer({ failed: true });
  return asked;
}

// Some browsers carry a translator that works on the device. With the task in English beside the person's own words, the
// search finds much more. Null means that it could be used if the browser downloads the language, which is for them to say.
// The search never waits for it: some browsers have the name and never answer.
let translator;
async function inEnglish(text, download) {
  if (lang !== 'es' || !('Translator' in self)) return '';
  const pair = { sourceLanguage: 'es', targetLanguage: 'en' };
  try {
    const state = await self.Translator.availability(pair);
    if (state === 'unavailable') return '';
    if (state !== 'available' && !translator && !download) return null;
    translator ||= await self.Translator.create(pair);
    return await translator.translate(text);
  } catch {
    return '';
  }
}

function searchForm(value, id) {
  const input = h('input', { type: 'search', id, name: 'q', value, placeholder: t.ask, autocomplete: 'off', enterkeyhint: 'search', 'aria-label': t.ask });
  return h('form', { class: 'search', role: 'search', onsubmit: (e) => {
    e.preventDefault();
    if (!input.value.trim()) return input.focus();
    input.blur();
    travel(go('buscar', input.value.trim()));
  } }, input, h('button', { 'aria-label': t.search }, icon('search')));
}

// --- Pieces ---------------------------------------------------------------------------------------

function icon(name) {
  const made = (tag, props, ...inside) => {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k, v] of Object.entries(props)) e.setAttribute(k, v);
    e.append(...inside);
    return e;
  };
  return made('svg', { viewBox: '0 0 24 24', class: 'icon', 'aria-hidden': 'true' }, ...ICONS[name].map(([tag, props]) => made(tag, props)));
}

const link = (href, label) => h('a', { href, rel: 'noopener' }, label);
const back = (href, label) => h('a', { class: 'back', href }, icon('back'), label);
const warning = (what) => {
  const [title, why] = CAUTIONS[what]?.[lang] || [];
  return title ? h('p', { class: 'caution' }, icon('alert'), h('span', {}, h('b', {}, title), why)) : null;
};
// A line of a list. The link is the name; the whole line answers to it.
const row = (href, name, note, sign) => h('li', {}, sign ? h('span', { class: 'sign' }, icon(sign)) : null, h('a', { href }, name), note ? h('p', {}, note) : null, icon('next'));

// --- Views ----------------------------------------------------------------------------------------

const sectorName = (s) => (lang === 'es' ? es.sectors[s] : pretty(s));
// “Medicina, cirugía, DevOps”: one capital, except where the name has its own.
const inOne = (names) => names.map((x, n) => (n && !/^\S+\p{Lu}/u.test(x) ? x[0].toLowerCase() + x.slice(1) : x)).join(', ');
const jobName = (x, n) => (lang === 'es' ? es.trades[x[0]].jobs[n] : x[4][n][0]);
// The jobs of the trades in the order of the search, which says for which of them it brings each method.
const jobAt = (k) => home.trades.flatMap((x) => x[4].map((_, n) => [x, n]))[k];

function cover(by) {
  const form = searchForm('', 'q');
  const sectors = new Map();
  for (const x of home.trades) sectors.set(x[2], [...(sectors.get(x[2]) || []), x]);
  const list = h('ul', { class: 'group two' }, [...sectors].map(([s, ones]) => row(go('sector', s), sectorName(s), inOne(ones.map(tradeName)), s)));

  const known = home.trades.map((x) => ({ x, name: tradeName(x), said: [...x[3], x[1], tradeName(x)].map(flat) }));
  const none = h('p', { class: 'note', role: 'status' });
  const box = h('div', {}, list);
  const filter = h('input', { type: 'search', autocomplete: 'off', placeholder: t.yours, 'aria-label': t.yours, oninput: () => {
    const q = flat(filter.value.trim());
    const ones = known.filter((o) => o.said.some((w) => w.startsWith(q) || w.includes(` ${q}`)))
      .sort((a, b) => flat(b.name).startsWith(q) - flat(a.name).startsWith(q) || a.name.localeCompare(b.name, lang));
    box.replaceChildren(...(!q ? [list] : ones.length ? [h('ul', { class: 'group two' }, ones.map(({ x, name }) => row(go('oficio', x[0]), name, sectorName(x[2]))))] : []));
    none.textContent = q && !ones.length ? t.noTrade(filter.value.trim()) : '';
  } });

  const views = [['', t.trades, h('div', {}, h('div', { class: 'filter' }, icon('search'), filter), box, none)],
    ['materias', t.fields, h('ul', { class: 'group two' }, home.domains.map((d, n) => {
      const many = d[3].reduce((a, x) => a + x[2], 0);
      return many ? row(go('materia', d[0]), fieldName(n), `${lang === 'es' ? es.domains[d[0]].when : d[2]}. ${t.methods(many)}.`) : null;
    }))]];
  const tabs = views.map(([where, label]) => h('a', { href: go(...(where ? [where] : [''])), onclick: (e) => {
    e.preventDefault();
    e.stopPropagation();
    history.replaceState(null, '', e.currentTarget.href);
    now = location.hash;
    choose(where);
  } }, label));
  const choose = (chosen) => views.forEach(([where, , view], n) => {
    view.hidden = where !== chosen;
    if (view.hidden) tabs[n].removeAttribute('aria-current');
    else tabs[n].setAttribute('aria-current', 'true');
  });
  choose(by);

  // Once the search has gone up, the bar has one.
  const seen = new IntersectionObserver(([x]) => $('top').classList.toggle('searching', !x.isIntersecting), { rootMargin: '-64px 0px 0px' });
  enter = () => seen.observe(form);
  leave = () => seen.disconnect();
  return [h('section', { class: 'hero' }, h('h1', {}, t.title), h('p', { class: 'lead' }, t.lead), form,
    h('ul', { class: 'examples', 'aria-label': t.examples }, EXAMPLES.map(([id, n]) => h('li', {}, h('a', { href: go('oficio', id, n) }, pretty(jobName(home.trades.find((x) => x[0] === id), n)))))),
    h('p', { class: 'note' }, t.private)),
  h('section', { class: 'browse' }, h('nav', { class: 'switch', 'aria-label': t.browse }, tabs), views.map(([, , view]) => view))];
}

function sector(name) {
  const ones = home.trades.filter((x) => x[2] === name);
  if (!ones.length) return lost();
  return [h('section', { class: 'page' }, back('#/', t.trades), h('h1', {}, sectorName(name)),
    h('ul', { class: 'group' }, ones.map((x) => row(go('oficio', x[0]), tradeName(x), `${pretty(jobName(x, 0))}, ${x[4].slice(1, 3).map((_, n) => jobName(x, n + 1)).join(', ')}…`))))];
}

function item(caps, n, sources, note = true, job = null) {
  const { name, purpose, own } = words(caps, n);
  const cap = caps[n];
  const why = cap[HOW] === TERMINAL ? t.terminal : cap[HOW] === WAITS ? t.waits : cap[SOURCE] < 0 ? '' : sources[cap[SOURCE]][0];
  return h('li', {}, h('a', { href: go('metodo', cap[ID]) }, name), job ? h('p', { class: 'use' }, t.serves, jobName(...job)) : null,
    h('p', { lang: own ? lang : 'en' }, purpose), note && why ? h('small', {}, why) : null, icon('next'));
}

const able = (caps) => (n) => caps[n][HOW] === TAKE || caps[n][HOW] === COPY;

async function results(query, anyway) {
  // Whoever speaks of harming themselves is not after a list of methods. A professional who is can still ask for it.
  if (crisis(query) && !anyway) {
    return [h('section', { class: 'page' }, h('h1', { 'data-title': query }, t.alone), h('p', { class: 'lead' }, t.talk),
      h('div', { class: 'calls' }, t.call.map(([label, number]) => h('a', { href: `tel:${number}` }, label))), h('p', {}, h('a', { class: 'more', href: go('buscar', query, 'todo') }, t.anyway)))];
  }
  const said = h('p', { class: 'lead', role: 'status' }, level ? '' : t.loading);
  const first = h('div');
  const also = h('p', { class: 'note' });
  const list = h('ul', { class: 'group' }, [1, 2, 3].map(() => h('li', { class: 'ghost' }, h('i'), h('i'), h('i'))));
  const after = h('div');
  const { caps, sources } = await load('catalog.json');
  let size = 10;
  let all = false;
  const mine = ask(query, '', show);
  const better = async (download) => {
    const english = await inEnglish(query, download);
    if (asked !== mine) return;
    also.replaceChildren(...(english ? [t.asWell(english)] : english === null ? [h('button', { class: 'more', onclick: (e) => { e.currentTarget.disabled = true; better(true); } }, t.translate)] : []));
    if (english) ask(english, query, show);
  };
  function show(r) {
    list.hidden = r.failed;
    if (r.failed) {
      said.textContent = t.failed;
      return;
    }
    const good = r.found.filter(able(caps));
    const rest = r.found.slice(0, 50).filter((n) => !able(caps)(n));
    const shown = all ? r.found : good;
    said.textContent = r.idle ? t.idle : !shown.length ? t.nothing : !r.meaning ? (level === 'words only' ? t.wordsOnly : t.refining) : r.weak ? t.weak : t.results;
    const jobs = new Map(r.found.map((n, k) => [n, r.why?.[k] >= 0 ? jobAt(r.why[k]) : null]));
    list.replaceChildren(...shown.slice(0, size).map((n) => item(caps, n, sources, true, jobs.get(n))));
    list.hidden = !shown.length;
    // Only when it is the first one and fits: with a warning over whatever mentions a house or a river, nobody would heed it.
    const top = caps[shown[0]];
    first.replaceChildren(...(top && !r.weak && home.domains[top[FIELD]][3][top[PLACE]][0] === 'emergencies' ? [warning('danger')] : []));
    after.replaceChildren(
      ...(shown.length > size ? [h('button', { class: 'more', onclick: () => { size += 20; show(r); } }, t.more)] : []),
      ...(!all && rest.length && r.meaning ? [h('p', {}, h('button', { class: 'more', onclick: () => { all = true; show(r); } }, t.hidden(rest.length)))] : []));
  }
  better(false);
  return [h('section', { class: 'page' }, h('h1', { 'data-title': query }, t.found), said, first, also, list, after)];
}

async function trade(id, at) {
  const x = home.trades.find((y) => y[0] === id);
  if (!x) return lost();
  const { caps, sources } = await load('catalog.json');
  const jobs = x[4].map(([, found], n) => {
    const job = jobName(x, n);
    const ready = found.some(able(caps));
    return h('section', { class: 'job' }, h('h2', {}, pretty(job)),
      ready ? null : h('p', { class: 'note' }, found.length ? t.notFromHere(found.length) : [t.noJob, ' ', h('a', { href: go('buscar', job) }, t.tryIt), '.']),
      found.length ? h('ul', { class: 'group' }, found.map((k) => item(caps, k, sources, !ready))) : null);
  });
  if (jobs[at]) enter = () => jobs[at].scrollIntoView();
  return [h('section', { class: 'page' }, back(go('sector', x[2]), sectorName(x[2])), h('h1', {}, tradeName(x)), h('p', { class: 'lead' }, t.jobs), jobs, h('p', { class: 'note' }, t.notHere))];
}

async function field(id) {
  const n = home.domains.findIndex((d) => d[0] === id);
  if (n < 0) return lost();
  const { caps, sources } = await load('catalog.json');
  const places = home.domains[n][3].map(([, , many], p) => {
    if (!many) return null;
    const box = h('div');
    const open = h('details', { ontoggle: () => {
      if (!open.open || box.firstChild) return;
      const mine = caps.map((_, k) => k).filter((k) => caps[k][FIELD] === n && caps[k][PLACE] === p && able(caps)(k))
        .sort((a, b) => (caps[a][SOURCE] >= 0) - (caps[b][SOURCE] >= 0) || words(caps, a).name.localeCompare(words(caps, b).name, lang));
      let size = 15;
      const draw = () => box.replaceChildren(h('ul', { class: 'group' }, mine.slice(0, size).map((k) => item(caps, k, sources))),
        ...(mine.length > size ? [h('button', { class: 'more', onclick: () => { size += 45; draw(); } }, t.more)] : []));
      draw();
    } }, h('summary', {}, placeName(n, p), h('span', {}, t.methods(many)), icon('next')), box);
    return open;
  });
  return [h('section', { class: 'page' }, back('#/materias', t.fields), h('h1', {}, fieldName(n)), h('p', { class: 'lead' }, lang === 'es' ? es.domains[id].when : home.domains[n][2], '.'), h('div', { class: 'folds' }, places))];
}

async function method(id) {
  const { caps, sources, licences, corrected, unread } = await load('catalog.json');
  const n = caps.findIndex((x) => x[ID] === id);
  if (n < 0) return lost();
  const cap = caps[n];
  const { name, purpose, own } = words(caps, n);
  const fieldId = home.domains[cap[FIELD]][0];
  const placeId = home.domains[cap[FIELD]][3][cap[PLACE]][0];
  const [repository, commit] = cap[SOURCE] < 0 ? [home.repository, home.commit] : sources[cap[SOURCE]];
  const details = (await load(`details/${fieldId}.json`).catch(() => ({})))[id] || [[], [], []];
  const can = able(caps)(n);
  const files = can ? (await load(`files/${cap[SOURCE] < 0 ? 'own' : repository.replace('/', '+')}.json`))[id] : null;
  const original = files ? `${GITHUB}/${repository}/blob/${commit}/${files[0]}` : `${GITHUB}/${cap[SOURCE] < 0 ? home.repository : repository}`;
  const others = files ? files[1].map(([p]) => p).filter((p) => p !== files[0] && !/(^|\/)(LICEN[SC]E|COPYING|NOTICE|README|provenance|cases)[^/]*$/i.test(p)) : [];
  const fixes = corrected.includes(n) ? (await load('corrected.json'))[id] : null;
  const changed = fixes?.changes.some((x) => 'find' in x);
  const at = (path) => `${GITHUB}/${repository}/blob/${commit}/${path.split('/').map(encodeURIComponent).join('/')}`;
  const said = h('p', { class: 'said', role: 'status' });
  const get = (file) => bring({ repository, commit }, file).then((d) => (fixes ? correct(fixes, files[0], file[0], d, at(file[0])) : d));
  const text = () => get(files[1].find(([p]) => p === files[0])).then((d) => split(new TextDecoder().decode(d)).body);
  const failure = (e) => {
    said.textContent = /^refused/.test(e.message) ? t.refused : /^digest/.test(e.message) ? t.changed : e.name === 'NotAllowedError' ? t.noClipboard : t.unreachable;
  };
  const busy = (work) => async (e) => {
    const button = e.currentTarget;
    if (button.getAttribute('aria-busy') === 'true') return;
    button.setAttribute('aria-busy', 'true');
    said.textContent = t.bringing;
    await work().catch(failure);
    button.removeAttribute('aria-busy');
  };
  const copy = busy(async () => {
    const short = others.map((p) => p.split('/').pop());
    const whole = text().then((body) => `${t.preamble(short.length ? short.slice(0, 6).join(', ') + (short.length > 6 ? '…' : '') : '')}\n\n---\n\n${body}\n`);
    // Safari only lets a page copy what was promised while the button was being pressed.
    if (typeof ClipboardItem === 'function') await navigator.clipboard.write([new ClipboardItem({ 'text/plain': whole.then((x) => new Blob([x], { type: 'text/plain' })) })]);
    else await navigator.clipboard.writeText(await whole);
    said.textContent = t.copied;
    label('done', t.done);
    setTimeout(label, 2500, 'copy', t.copy);
  });
  const save = busy(async () => {
    const found = await Promise.all(files[1].map(async (f) => [f[0], await get(f)]));
    const made = pack(new Map(found), files[0], original);
    const url = URL.createObjectURL(new Blob([made.data], { type: 'application/zip' }));
    h('a', { href: url, download: `${made.name}.zip` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    said.textContent = t.saved(made.name);
  });
  const copying = h('button', { onclick: copy });
  const label = (sign, words) => copying.replaceChildren(icon(sign), words);
  label('copy', t.copy);
  const reading = h('pre', { lang: 'en' });
  const read = h('details', { ontoggle: () => {
    if (!read.open || reading.textContent) return;
    reading.textContent = t.bringing;
    text().then((x) => { reading.textContent = x; }, (e) => { reading.textContent = /^digest/.test(e.message) ? t.changed : t.unreachable; });
  } }, h('summary', {}, t.read, icon('next')), reading);
  const uses = home.trades.flatMap((x) => x[4].flatMap(([, found], k) => (found.includes(n) ? [h('a', { href: go('oficio', x[0], k) }, jobName(x, k))] : []))).slice(0, 4);
  const part = (heading, lines) => (lines.length ? [h('h2', {}, heading), h('ul', { class: 'group', lang: 'en' }, lines.map((x) => h('li', {}, x)))] : []);
  return [h('article', { class: 'page method' }, back(go('materia', fieldId), fieldName(cap[FIELD])), h('h1', {}, name), uses.length ? h('p', { class: 'use' }, t.serves, uses.flatMap((x, k) => (k ? ['; ', x] : [x])), '.') : null,
    h('p', { class: 'lead', lang: own ? lang : 'en' }, purpose),
    can && !own && t.english ? h('p', { class: 'note' }, t.english) : null,
    warning(caution(fieldId, placeId)),
    unread.includes(n) ? h('p', { class: 'caution' }, icon('alert'), h('span', {}, t.unread)) : null,
    fixes ? [h('h2', {}, changed ? t.corrected : t.noted), h('ul', { class: 'group' }, fixes.changes.map((x) => h('li', {}, (lang === 'es' && x.es) || x.why, ' ', link(x.source, t.source), x.by ? `. ${t.signed} ${x.by}.` : ''))),
      changed ? h('p', { class: 'note' }, t.marked) : null] : null,
    can ? h('div', { class: 'actions' }, said, h('div', {}, copying,
      cap[HOW] === TAKE ? h('button', { onclick: save, 'aria-label': t.zip }, icon('download'), h('span', { class: 'long' }, t.zip), h('span', { class: 'short' }, t.short)) : null))
      : h('p', { class: 'caution' }, icon('alert'), h('span', {}, cap[HOW] === TERMINAL ? [t.terminal, ' ', link(`${GITHUB}/${home.repository}/blob/main/docs/connect.md`, t.howTerminal)] : [t.waits, ' ', link(original, t.origin)])),
    can ? [h('p', { class: 'note' }, t.person), h('h2', {}, t.use),
      h('ul', { class: 'group' }, t.steps.slice(0, cap[HOW] === TAKE ? 3 : 1).map(([who, what, help]) => h('li', {}, h('b', {}, who), what, help ? [' ', link(help, t.help)] : null))),
      others.length || cap[HOW] === COPY ? h('p', { class: 'note' }, cap[HOW] === COPY ? t.textOnly : t.withFiles(others.length)) : null] : null,
    part(t.not, details[0]), part(t.needs, details[1]), part(t.touches, details[2]),
    h('h2', {}, t.whose), h('div', { class: 'group' }, h('p', {}, cap[SOURCE] < 0 ? t.own : t.theirs(repository, licences[cap[LICENCE]], changed), ' ', link(original, t.origin)),
      h('p', { class: 'note' }, fieldName(cap[FIELD]), ', ', placeName(cap[FIELD], cap[PLACE]).toLowerCase(), '. ', cap[ID])),
    can ? h('div', { class: 'folds' }, read) : null)];
}

const lost = () => [h('section', { class: 'page' }, back('#/', t.home), h('p', { class: 'lead' }, t.missing))];

// --- Moving around -------------------------------------------------------------------------------------

let enter = () => {}; // what a view does when it is already on the page, and when it goes
let leave = () => {};
let forward = false;
let now = '';
const heights = new Map();
function travel(to) {
  forward = true;
  if (location.hash === to) draw();
  else location.hash = to;
}

function frame(sheet, query) {
  document.documentElement.lang = lang;
  $('skip').textContent = t.skip;
  $('skip').onclick = (e) => {
    e.preventDefault();
    $('main').focus();
  };
  const other = lang === 'es' ? 'en' : 'es';
  $('top').classList.toggle('searching', sheet);
  $('top').replaceChildren(h('div', { class: 'bar' },
    h('a', { class: 'brand', href: '#/', 'aria-label': 'Open Capability Catalog' }, h('img', { src: 'icon.svg', alt: '', width: 28, height: 28 }), h('span', {}, 'Open Capability Catalog')),
    searchForm(query, sheet ? 'q' : null),
    h('button', { type: 'button', class: 'other', lang: other, 'aria-label': t.other, onclick: () => {
      lang = other;
      t = TEXTS[lang];
      try {
        localStorage.setItem('lang', lang);
      } catch { /* it lasts until the page is closed */ }
      draw();
    } }, h('span', { class: 'long' }, t.other), h('span', { class: 'short' }, other.toUpperCase()))));
  const repo = `${GITHUB}/${home.repository}`;
  $('foot').replaceChildren(h('p', {}, t.person, ' ', h('a', { href: `${repo}/blob/main/DISCLAIMER.md` }, t.legal)), h('p', {}, t.about(home.take.toLocaleString(lang)), ' ', h('a', { href: repo }, t.code)));
}

async function draw() {
  const here = location.hash;
  const [view, ...values] = here.replace(/^#\/?/, '').split('/').map((x) => { try { return decodeURIComponent(x); } catch { return ''; } });
  const returned = !forward;
  forward = false;
  if (now) heights.set(now, scrollY);
  leave();
  enter = leave = () => {};
  let made;
  try {
    [home, es] = await Promise.all([load('home.json'), lang === 'es' ? load('es.json') : es]);
    const views = { buscar: results, oficio: trade, sector, materia: field, metodo: method };
    const sheet = Boolean(view in views && values[0]);
    frame(sheet, view === 'buscar' ? values[0] : '');
    made = sheet ? await views[view](...values) : cover(view === 'materias' ? view : '');
  } catch {
    made = [h('section', { class: 'page' }, h('p', { class: 'lead' }, t.failed))];
  }
  if (location.hash !== here) return;
  const first = !now;
  now = here || '#/';
  const show = () => {
    $('main').replaceChildren(...made.filter(Boolean));
    const heading = $('main').querySelector('h1');
    document.title = view && heading ? `${heading.dataset.title || heading.textContent} | Open Capability Catalog` : 'Open Capability Catalog';
    const height = returned ? heights.get(now) || 0 : 0;
    scrollTo(0, height);
    enter();
    if (height) scrollTo(0, height);
    if (!first) $('main').focus({ preventScroll: true });
  };
  // The old page fades into the new one, if the browser knows how and the person has not asked for stillness.
  if (first || !document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) show();
  else document.startViewTransition(show).ready.catch(() => {}); // if another one begins before it ends
}

history.scrollRestoration = 'manual';
addEventListener('hashchange', draw);
document.addEventListener('click', (e) => { if (e.target.closest?.('a[href^="#/"]')) forward = true; });
draw();
