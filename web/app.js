// The page: a directory of trades, a search and, for each method, the way to take it away. No library and no server:
// what the person types stays on their device, and the only outside address is the repository of each author.
import { bring, pack, split } from './take.js?v=EDITION';

const [TAKE, COPY, TERMINAL, WAITS] = [0, 1, 2, 3];
const [ID, NAME, PURPOSE, FIELD, PLACE, HOW, SOURCE, LICENCE] = [0, 1, 2, 3, 4, 5, 6, 7];
const GITHUB = 'https://github.com';

const TEXTS = {
  es: {
    other: 'English',
    skip: 'Saltar al contenido',
    title: 'Métodos para que tu asistente de IA haga bien tu trabajo',
    lead: 'Busca lo que necesitas hacer o mira en tu oficio. Te llevas el método y se lo das a Claude, a ChatGPT o al que uses. Es gratis y abierto.',
    ask: '¿Qué necesitas hacer?',
    example: 'preparar una reclamación',
    search: 'Buscar',
    private: 'Se busca en tu dispositivo: esta página no envía lo que escribes a ningún sitio.',
    trades: 'Por oficio',
    yours: 'Escribe el tuyo',
    index: 'Índice alfabético',
    noTrade: (q) => `Ningún oficio se llama «${q}». Prueba con otro nombre, o cuenta en el buscador lo que necesitas hacer.`,
    fields: 'Por materia',
    methods: (n) => (n === 1 ? '1 método' : `${n.toLocaleString('es')} métodos`),
    results: 'Lo que más se parece, por orden.',
    weak: 'Nada encaja del todo. Esto es lo más cercano: prueba a nombrar la tarea como lo haría alguien del oficio.',
    nothing: 'No hay nada para eso. Prueba con otras palabras o mira por oficio.',
    idle: 'Escribe qué hay que hacer y te digo qué método sirve.',
    loading: 'Cargando el buscador. Son unos 10 MB, solo la primera vez.',
    refining: 'Ordenado solo por palabras. Se afina en cuanto termine de cargar.',
    wordsOnly: 'Ordenado solo por palabras: el resto del buscador no se ha podido cargar.',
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
    zip: 'Descargar como skill (.zip)',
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
    not: 'Para qué no sirve',
    needs: 'Qué necesita',
    touches: 'Qué puede tocar',
    whose: 'De quién es',
    own: 'Escrito para este catálogo. Licencia MIT.',
    theirs: (r, l) => `Lo escribió ${r}, con licencia ${l}. Aquí se enlaza sin cambiar nada; pasó un filtro automático, pero nadie del catálogo lo ha leído entero.`,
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
    example: 'prepare a claim',
    search: 'Search',
    private: 'The search runs on your device: this page does not send what you type anywhere.',
    trades: 'By trade',
    yours: 'Type yours',
    index: 'Alphabetical index',
    noTrade: (q) => `No trade is called “${q}”. Try another name, or tell the search what you need to do.`,
    fields: 'By field',
    methods: (n) => (n === 1 ? '1 method' : `${n.toLocaleString('en')} methods`),
    results: 'The closest ones, in order.',
    weak: 'Nothing fits completely. These are the closest: try naming the task as somebody in the trade would.',
    nothing: 'There is nothing for that. Try other words, or look by trade.',
    idle: 'Type what has to be done, to see which method helps.',
    loading: 'Loading the search. It is about 10 MB, only the first time.',
    refining: 'Ordered by words only. It gets better as soon as the rest has loaded.',
    wordsOnly: 'Ordered by words only: the rest of the search could not be loaded.',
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
    zip: 'Download as a skill (.zip)',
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
    not: 'What it is not for',
    needs: 'What it needs',
    touches: 'What it may touch',
    whose: 'Whose it is',
    own: 'Written for this catalogue. MIT licence.',
    theirs: (r, l) => `Written by ${r}, under the ${l} licence. It is linked here unchanged; it went through an automatic filter, but nobody in the catalogue has read all of it.`,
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
const words = (caps, n) => (lang === 'es' && es.caps[n] ? { name: es.caps[n][0], purpose: es.caps[n][1], own: true } : { name: pretty(caps[n][NAME]), purpose: caps[n][PURPOSE] });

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
  const input = h('input', { type: 'search', id, name: 'q', value, placeholder: t.example, autocomplete: 'off', enterkeyhint: 'search', 'aria-label': t.ask });
  return h('form', { class: 'search', role: 'search', onsubmit: (e) => {
    e.preventDefault();
    if (!input.value.trim()) return input.focus();
    input.blur();
    travel(go('buscar', input.value.trim()));
  } }, input, h('button', {}, t.search));
}

// --- Views ----------------------------------------------------------------------------------------

function cover() {
  const letters = new Map();
  const list = home.trades.map((x) => ({ x, name: tradeName(x), said: [...x[3], x[1], tradeName(x)].map(flat) }))
    .sort((a, b) => a.name.localeCompare(b.name, lang));
  for (const one of list) {
    const letter = flat(one.name)[0].toUpperCase();
    if (!letters.has(letter)) letters.set(letter, []);
    letters.get(letter).push(one);
  }
  const from = h('span');
  const to = h('span');
  const none = h('p', { class: 'none', hidden: true, role: 'status' });
  const sections = [...letters].map(([letter, ones]) => {
    const items = ones.map((one) => Object.assign(one, { li: h('li', {}, h('a', { href: go('oficio', one.x[0]) }, one.name)) }));
    return { letter, ones: items, node: h('section', { class: 'letter', 'aria-label': letter }, h('h3', { class: 'condensed', 'aria-hidden': 'true' }, letter), h('ul', {}, items.map((o) => o.li))) };
  });
  const thumbs = h('nav', { class: 'thumbs', 'aria-label': t.index }, sections.map((s) => {
    s.thumb = h('button', { type: 'button', onclick: () => {
      s.node.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      s.ones.find((o) => !o.li.hidden)?.li.firstChild.focus({ preventScroll: true });
    } }, s.letter);
    return s.thumb;
  }));
  const guide = h('div', { class: 'guide', 'aria-hidden': 'true' }, from, to);
  const filter = h('input', { type: 'search', autocomplete: 'off', oninput: () => {
    const q = flat(filter.value.trim());
    let any = false;
    for (const s of sections) {
      for (const o of s.ones) o.li.hidden = q && !o.said.some((w) => w.startsWith(q) || w.includes(` ${q}`));
      s.node.hidden = s.ones.every((o) => o.li.hidden);
      s.thumb.hidden = s.node.hidden;
      any ||= !s.node.hidden;
    }
    none.hidden = any;
    none.textContent = any ? '' : t.noTrade(filter.value.trim());
    follow();
  } });
  const directory = h('section', { class: 'directory', 'aria-labelledby': 'trades' },
    h('header', {}, h('h2', { id: 'trades', class: 'condensed' }, t.trades), h('label', {}, t.yours, filter)), guide, sections.map((s) => s.node), none);

  // The guide words say which trades are in sight, and the thumb index in which letter.
  let waiting = false;
  const follow = () => {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(() => {
      waiting = false;
      if (!directory.isConnected) return;
      const top = guide.getBoundingClientRect().bottom;
      const box = directory.getBoundingClientRect();
      thumbs.classList.toggle('on', box.top < innerHeight * 0.7 && box.bottom > innerHeight * 0.4);
      const seen = sections.flatMap((s) => s.ones).filter(({ li }) => {
        const r = li.getBoundingClientRect();
        return !li.hidden && r.height && r.bottom > top && r.top < innerHeight;
      }).sort((a, b) => a.name.localeCompare(b.name, lang));
      from.textContent = seen.length ? seen[0].name : '';
      to.textContent = seen.length > 1 ? seen.at(-1).name : '';
      const now = sections.find((s) => !s.node.hidden && s.node.getBoundingClientRect().bottom > top + 24);
      for (const s of sections) s === now ? s.thumb.setAttribute('aria-current', 'true') : s.thumb.removeAttribute('aria-current');
    });
  };
  addEventListener('scroll', follow, { passive: true });
  addEventListener('resize', follow);
  leave = () => {
    removeEventListener('scroll', follow);
    removeEventListener('resize', follow);
  };
  follow();

  const fields = h('section', { class: 'fields' }, h('h2', { class: 'condensed' }, t.fields), h('ul', {}, home.domains.map((d, n) => {
    const many = d[3].reduce((a, x) => a + x[2], 0);
    return many ? h('li', {}, h('a', { href: go('materia', d[0]) }, fieldName(n)), h('span', {}, `${lang === 'es' ? es.domains[d[0]].when : d[2]}. ${t.methods(many)}.`)) : null;
  })));
  return [h('section', { class: 'cover' }, h('h1', { class: 'condensed' }, t.title),
    h('div', {}, h('p', { class: 'lead' }, t.lead), h('label', { for: 'q' }, t.ask), searchForm('', 'q'), h('p', { class: 'private' }, t.private))),
  directory, thumbs, fields];
}

function item(caps, n, sources, note = true) {
  const { name, purpose, own } = words(caps, n);
  const cap = caps[n];
  const why = cap[HOW] === TERMINAL ? t.terminal : cap[HOW] === WAITS ? t.waits : cap[SOURCE] < 0 ? '' : sources[cap[SOURCE]][0];
  return h('li', {}, h('a', { href: go('metodo', cap[ID]) }, name), h('p', { lang: own ? lang : 'en' }, purpose), note && why ? h('span', { class: 'note' }, why) : null);
}

const able = (caps) => (n) => caps[n][HOW] === TAKE || caps[n][HOW] === COPY;

async function results(query) {
  const said = h('p', { class: 'note', role: 'status' }, level ? '' : t.loading);
  const also = h('p', { class: 'note' });
  const list = h('ul', { class: 'found' });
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
    if (r.failed) {
      said.textContent = t.failed;
      return;
    }
    const good = r.found.filter(able(caps));
    const rest = r.found.slice(0, 50).filter((n) => !able(caps)(n));
    const shown = all ? r.found : good;
    said.textContent = r.idle ? t.idle : !shown.length ? t.nothing : !r.meaning ? (level === 'words only' ? t.wordsOnly : t.refining) : r.weak ? t.weak : t.results;
    list.replaceChildren(...shown.slice(0, size).map((n) => item(caps, n, sources)));
    after.replaceChildren(
      ...(shown.length > size ? [h('button', { class: 'more', onclick: () => { size += 20; show(r); } }, t.more)] : []),
      ...(!all && rest.length && r.meaning ? [h('p', {}, h('button', { class: 'more', onclick: () => { all = true; show(r); } }, t.hidden(rest.length)))] : []));
  }
  better(false);
  return [h('section', { class: 'page' }, h('h1', { class: 'condensed' }, query), said, also, list, after)];
}

async function trade(id) {
  const x = home.trades.find((y) => y[0] === id);
  if (!x) return lost();
  const { caps, sources } = await load('catalog.json');
  const jobs = x[4].map(([name, found], n) => {
    const job = lang === 'es' ? es.trades[id].jobs[n] : name;
    if (!found.length) return h('li', {}, h('h2', {}, pretty(job)), h('p', { class: 'note' }, t.noJob, ' ', h('a', { href: go('buscar', job) }, t.tryIt), '.'));
    const ready = found.some(able(caps));
    return h('li', {}, h('h2', {}, pretty(job)), ready ? null : h('p', { class: 'note' }, t.notFromHere(found.length)),
      h('ul', { class: 'found' }, found.map((k) => item(caps, k, sources, !ready))));
  });
  return [h('section', { class: 'page' }, h('h1', { class: 'condensed' }, tradeName(x)), h('p', { class: 'note' }, t.jobs), h('ul', { class: 'jobs' }, jobs), h('p', {}, t.notHere))];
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
      const draw = () => box.replaceChildren(h('ul', { class: 'found' }, mine.slice(0, size).map((k) => item(caps, k, sources))),
        ...(mine.length > size ? [h('button', { class: 'more', onclick: () => { size += 45; draw(); } }, t.more)] : []));
      draw();
    } }, h('summary', {}, placeName(n, p), h('span', {}, `  ${t.methods(many)}`)), box);
    return open;
  });
  return [h('section', { class: 'page' }, h('h1', { class: 'condensed' }, fieldName(n)), h('p', {}, lang === 'es' ? es.domains[id].when : home.domains[n][2], '.'), h('div', { class: 'found' }, places))];
}

async function method(id) {
  const { caps, sources, licences } = await load('catalog.json');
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
  const said = h('p', { class: 'said', role: 'status' });
  const text = () => bring({ repository, commit }, files[1].find(([p]) => p === files[0])).then((d) => split(new TextDecoder().decode(d)).body);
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
  });
  const save = busy(async () => {
    const found = await Promise.all(files[1].map(async (f) => [f[0], await bring({ repository, commit }, f)]));
    const made = pack(new Map(found), files[0], original);
    const url = URL.createObjectURL(new Blob([made.data], { type: 'application/zip' }));
    h('a', { href: url, download: `${made.name}.zip` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    said.textContent = t.saved(made.name);
  });
  const reading = h('pre', { lang: 'en' });
  const read = h('details', { ontoggle: () => {
    if (!read.open || reading.textContent) return;
    reading.textContent = t.bringing;
    text().then((x) => { reading.textContent = x; }, (e) => { reading.textContent = /^digest/.test(e.message) ? t.changed : t.unreachable; });
  } }, h('summary', {}, t.read), reading);
  const [title, why] = CAUTIONS[caution(fieldId, placeId)]?.[lang] || [];
  const part = (heading, lines) => (lines.length ? [h('h2', {}, heading), h('ul', { class: 'plain', lang: 'en' }, lines.map((x) => h('li', {}, x)))] : []);
  const link = (href, label) => h('a', { href, rel: 'noopener' }, label);
  return [h('article', { class: 'page method' }, h('h1', { class: 'condensed' }, name), h('p', { class: 'lead', lang: own ? lang : 'en' }, purpose),
    can && !own && t.english ? h('p', { class: 'note' }, t.english) : null,
    title ? h('p', { class: 'caution' }, h('b', {}, title), why) : null,
    can ? [h('div', { class: 'actions' }, h('button', { onclick: copy }, t.copy), cap[HOW] === TAKE ? h('button', { onclick: save }, t.zip) : null), said,
      h('p', { class: 'note' }, t.person)] : h('p', { class: 'said' }, cap[HOW] === TERMINAL ? [t.terminal, ' ', link(`${GITHUB}/${home.repository}/blob/main/docs/connect.md`, t.howTerminal)] : [t.waits, ' ', link(original, t.origin)]),
    can ? [h('h2', {}, t.use), h('ol', {}, t.steps.slice(0, cap[HOW] === TAKE ? 3 : 1).map(([who, what, help]) => h('li', {}, h('b', {}, who), what, help ? [' ', link(help, t.help)] : null))),
      others.length || cap[HOW] === COPY ? h('p', { class: 'note' }, cap[HOW] === COPY ? t.textOnly : t.withFiles(others.length)) : null] : null,
    part(t.not, details[0]), part(t.needs, details[1]), part(t.touches, details[2]),
    h('h2', {}, t.whose), h('p', {}, cap[SOURCE] < 0 ? t.own : t.theirs(repository, licences[cap[LICENCE]]), ' ', link(original, t.origin)),
    h('p', { class: 'note' }, fieldName(cap[FIELD]), ', ', placeName(cap[FIELD], cap[PLACE]).toLowerCase(), '. ', cap[ID]), can ? h('div', { class: 'found' }, read) : null)];
}

const lost = () => [h('section', { class: 'page' }, h('p', {}, t.missing), h('p', {}, h('a', { href: '#/' }, t.home)))];

// --- Moving around -------------------------------------------------------------------------------------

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
  document.body.classList.toggle('sheet', sheet);
  $('skip').textContent = t.skip;
  $('skip').onclick = (e) => {
    e.preventDefault();
    $('main').focus();
  };
  $('top').replaceChildren(h('div', { class: 'bar' }, h('a', { href: '#/' }, 'Open Capability Catalog'), h('button', { type: 'button', lang: lang === 'es' ? 'en' : 'es', onclick: () => {
    lang = lang === 'es' ? 'en' : 'es';
    t = TEXTS[lang];
    try {
      localStorage.setItem('lang', lang);
    } catch { /* it lasts until the page is closed */ }
    draw();
  } }, t.other)), ...(sheet ? [searchForm(query, 'q')] : []));
  const repo = `${GITHUB}/${home.repository}`;
  $('foot').replaceChildren(h('p', {}, t.person, ' ', h('a', { href: `${repo}/blob/main/DISCLAIMER.md` }, t.legal)), h('p', {}, t.about(home.take.toLocaleString(lang)), ' ', h('a', { href: repo }, t.code)));
}

async function draw() {
  const here = location.hash;
  const [view, value] = here.replace(/^#\/?/, '').split('/').map((x) => { try { return decodeURIComponent(x); } catch { return ''; } });
  const back = !forward;
  forward = false;
  if (now) heights.set(now, scrollY);
  leave();
  leave = () => {};
  let made;
  try {
    [home, es] = await Promise.all([load('home.json'), lang === 'es' ? load('es.json') : es]);
    const views = { buscar: results, oficio: trade, materia: field, metodo: method };
    const sheet = view in views && value;
    frame(Boolean(sheet), view === 'buscar' ? value : '');
    made = sheet ? await views[view](value) : cover();
  } catch {
    made = [h('section', { class: 'page' }, h('p', {}, t.failed))];
  }
  if (location.hash !== here) return;
  $('main').replaceChildren(...made.filter(Boolean));
  const heading = $('main').querySelector('h1');
  document.title = view && heading ? `${heading.textContent} | Open Capability Catalog` : 'Open Capability Catalog';
  const first = !now;
  now = here || '#/';
  scrollTo(0, back ? heights.get(now) || 0 : 0);
  if (!first) $('main').focus({ preventScroll: true });
}

history.scrollRestoration = 'manual';
addEventListener('hashchange', draw);
document.addEventListener('click', (e) => { if (e.target.closest?.('a[href^="#/"]')) forward = true; });
draw();
