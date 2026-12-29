// The search of the client (tools/capabilities.py, tools/semantic.py and tools/intent.py), for a browser.
// Weights, word lists and rules come from there, in data/engine.json. tests/test_site.py checks that both give the same.

const WORD = /[\p{L}\p{N}]+|[^\p{L}\p{N}_\s]/gu;

export class Engine {
  // `catalog` and `engine` are data/catalog.json and data/engine.json. With them alone it searches by words.
  constructor(catalog, engine) {
    this.caps = catalog.caps;
    this.e = engine;
    this.stop = new Set(engine.stop);
    this.off = new Set(engine.off);
    this.built = new Set(engine.built);
    this.door = new Set(Object.keys(engine.routes).map(Number));
    const whole = (s) => new RegExp(`^(?:${s})$`);
    this.idles = engine.idle.map(whole);
    this.bans = engine.bans.map(whole);
    this.apart = whole(engine.apart);
    this.quote = new RegExp(engine.quote, 'g');
    this.wording = new RegExp(engine.wording);
    this.others = new Set(engine.others);
    this.english = new Set(engine.english);
    this.prepare();
  }

  // --- By words -------------------------------------------------------------------------------

  words(text) {
    const t = text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
      .replaceAll('c#', 'dotnet').replaceAll('.net', ' dotnet').replaceAll('programar en ', 'developer ');
    return (t.match(/[a-z0-9]+/g) || []).filter((p) => !this.stop.has(p) && (p.length > 1 || /\d/.test(p)));
  }

  terms(text) {
    return this.words(text).map(root);
  }

  prepare() {
    const { extra, routes, asked, route } = this.e;
    // What people say when they want it: the needs of its routes and the jobs it was chosen for.
    const needs = new Map(Object.entries(routes).map(([n, said]) => [Number(n), [...said]]));
    for (const [name, ways, nombre, maneras, serve] of asked) for (const n of serve) needs.set(n, [...(needs.get(n) || []), name, ways, nombre, maneras]);
    this.docs = this.caps.map((cap, n) => {
      const d = new Map();
      const [tags, summary, locales] = extra[n] || ['', '', []];
      const texts = [[cap[1], 4], [tags, 1.5], [cap[2], 2], [summary, 1], [(needs.get(n) || []).join(' '), route]];
      for (const [name, purpose] of locales) texts.push([name, 4], [purpose, 2]);
      for (const [text, weight] of texts) for (const t of this.terms(text)) d.set(t, (d.get(t) || 0) + weight);
      let total = 0;
      for (const v of d.values()) total += v;
      return [d, total];
    });
    const df = new Map();
    let sum = 0;
    for (const [d, total] of this.docs) {
      sum += total;
      for (const t of d.keys()) df.set(t, (df.get(t) || 0) + 1);
    }
    const N = this.docs.length;
    this.average = sum / Math.max(N, 1);
    this.idf = new Map([...df].map(([t, n]) => [t, Math.log(1 + (N - n + 0.5) / (n + 0.5))]));
    this.unknown = Math.max(...this.idf.values());
    this.signals = Object.entries(routes).flatMap(([n, said]) => said.map((s) => [Number(n), new Set(this.terms(s))]));
  }

  byWords(query) {
    const { syn, signal } = this.e;
    const asked = new Set(this.terms(query));
    const q = new Map([...asked].map((t) => [t, 1]));
    for (const t of asked) if (t in syn && !q.has(syn[t])) q.set(syn[t], 0.7);
    const flat = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-');
    const exact = flat(query.trim().replace(/^\/+/, '')).replace(/^-+|-+$/g, '');
    const scores = new Map();
    const byName = new Set();
    this.docs.forEach(([d, total], n) => {
      if (this.off.has(n)) return;
      const cap = this.caps[n];
      let p = 0;
      for (const [t, w] of q) {
        const x = d.get(t);
        if (x !== undefined) p += w * this.idf.get(t) * x * 2.2 / (x + 1.2 * (0.4 + 0.6 * total / this.average));
      }
      if (exact && (exact === cap[0] || exact === flat(cap[1]))) {
        p += 1000;
        byName.add(n);
      }
      if (cap[8] === 'guard') p *= 0.4;
      if (p > 0) scores.set(n, p * (this.built.has(n) ? 1.2 : 1));
    });
    const best = new Map();
    for (const [n, s] of this.signals) {
      if (!s.size || this.off.has(n) || ![...s].every((t) => asked.has(t))) continue;
      let v = signal;
      for (const t of s) v += this.idf.get(t) || 0;
      best.set(n, Math.max(best.get(n) || 0, v));
    }
    for (const [n, v] of best) scores.set(n, (scores.get(n) || 0) + v);
    const ranking = this.ranked(scores);
    let cover = 0;
    if (ranking.length) {
      const words = this.docs[ranking[0]][0];
      let known = 0;
      let all = 0;
      for (const t of asked) {
        const v = this.idf.get(t) ?? this.unknown;
        all += v;
        if (words.has(t) || words.has(syn[t])) known += v;
      }
      cover = best.has(ranking[0]) ? 1 : known / (all || 1);
    }
    return { ranking, byName, cover };
  }

  ranked(scores) {
    const ids = this.caps;
    return [...scores.keys()].sort((a, b) => scores.get(b) - scores.get(a) || (ids[a][0] < ids[b][0] ? -1 : 1));
  }

  // --- By meaning -----------------------------------------------------------------------------

  // What takes longer to arrive: the small encoder and the vectors of the catalogue.
  learn(meta, table, pieces, vectors) {
    this.encoder = new Encoder(meta, table, pieces, this.e.longest);
    this.vectors = vectors;
  }

  byMeaning(query) {
    const q = this.encoder && this.encoder.encode(query);
    const out = new Map();
    if (!q) return out;
    const dim = this.encoder.meta.output;
    const body = this.vectors;
    const view = new DataView(body.buffer, body.byteOffset);
    const { counts, purpose, asked, job: [further, crowd, level], urgent: [sooner, emergencies] } = this.e;
    let at = counts.reduce((a, x) => a + x, 0) * (dim + 2); // the jobs go behind the Capabilities
    const like = () => {
      let dot = 0;
      let size = 0;
      for (let k = 0; k < dim; k++) {
        const v = (body[at + 2 + k] << 24) >> 24;
        dot += q[k] * v;
        size += v * v;
      }
      const discount = view.getInt16(at, true) / 10000;
      at += dim + 2;
      return dot / (Math.sqrt(size) || 1) - discount;
    };
    const jobs = new Map(); // for each Capability, how close the closest job that it serves is, and which one
    const likes = asked.map(() => Math.max(like(), like(), like(), like()));
    const less = Math.max(further, [...likes].sort((a, b) => b - a).slice(0, crowd).reduce((a, x) => a + x, 0) / crowd - level);
    asked.forEach((job, k) => {
      for (const n of job[4]) if (likes[k] - less > (jobs.get(n)?.[0] ?? -1)) jobs.set(n, [likes[k] - less, k]);
    });
    at = 0;
    this.why = new Map();
    for (let n = 0; n < this.caps.length; n++) {
      let most = -Infinity;
      for (let k = counts[2 * n]; k > 0; k--) most = Math.max(most, like());
      let need = most;
      for (let k = counts[2 * n + 1]; k > 0; k--) need = Math.max(need, like());
      const [close, job] = jobs.get(n) || [-1];
      if (close > need) this.why.set(n, job);
      need = Math.max(need, close);
      if (!this.off.has(n)) out.set(n, purpose * most + need + (emergencies.includes(n) ? sooner : 0) - (this.caps[n][8] === 'guard' ? 0.5 : 0));
    }
    return out;
  }

  // --- What the words ask for -------------------------------------------------------------------

  idle(text) {
    const parts = plain(text).split(/[.;:,!?¿¡\n]+|\s+(?:pero|but|y|and|e)\s+/).map((x) => x.trim()).filter(Boolean);
    return parts.length > 0 && parts.every((p) => this.idles.some((r) => r.test(p)));
  }

  core(text) {
    const kept = this.wording.test(plain(text.replace(this.quote, ' '))) ? text.replace(this.quote, ' ') : text;
    const parts = kept.split(/(?<=[.;:!?\n,])\s+/).map((x) => x.trim()).filter(Boolean);
    const strip = (p) => plain(p).replace(/^[ .;:!?,¿¡]+|[ .;:!?,¿¡]+$/g, '');
    const asked = parts.filter((p) => ![...this.bans, this.apart].some((r) => r.test(strip(p)))).join(' ');
    return /[\p{L}\p{N}_]{3}/u.test(asked) ? asked : text;
  }

  // What is written for others: the users of a product nobody has named, or the people of a narrow trade.
  foreign(text) {
    const said = new Set(text.toLowerCase().match(/[\p{L}\p{N}_]+/gu) || []);
    const asked = this.e.signs.map((signs) => [...said].some((w) => signs.some((s) => w.startsWith(s))));
    return (n) => {
      const r = this.e.reserved[n];
      return r !== undefined && !this.door.has(n) && ((r[0] && !said.has(r[0])) || (r[1] !== null && !asked[r[1]]));
    };
  }

  // Plainly in another language: by its small words and by letters that English does not have.
  notEnglish(text) {
    if (/[¿¡ñß]/.test(text) || /[^\P{L}a-zA-Z\u00c0-\u024f]/u.test(text)) return true;
    const said = plain(text).match(/[a-z'-]+/g) || [];
    const accents = (text.toLowerCase().match(/[\p{L}\p{N}_]*[áéíóúàèìòùâêôãõçäöü][\p{L}\p{N}_]*/gu) || []).length;
    const many = (list) => said.filter((w) => list.has(w)).length;
    return many(this.others) + accents > many(this.english);
  }

  // A request in Spanish, word by word in English.
  glossed(text) {
    const known = new Map([...new Set(this.words(text))].map((w) => [w, Object.hasOwn(this.e.glossary, root(w)) ? this.e.glossary[root(w)] : '']));
    return [...known.values()].some(Boolean) ? [...new Set([...known].map(([w, english]) => english || w))].join(' ') : '';
  }

  // {scores, confidence}: how well each one answers the text. `beside` is what else was said, only to know who is asked for.
  scored(text, beside = '') {
    const { words, silent, door, tied, gathers } = this.e;
    const query = this.core(text);
    const { ranking, byName, cover } = this.byWords(query);
    const scores = this.byMeaning(query);
    ranking.slice(0, 50).forEach((n, k) => {
      scores.set(n, (scores.get(n) || 0) + words / (k + 1) * (cover >= 0.3 || byName.has(n) ? 1 : 0.5));
    });
    if (!byName.size) for (const n of this.door) if (scores.has(n)) scores.set(n, scores.get(n) + door);
    const other = this.foreign(`${query} ${beside}`);
    for (const [n, v] of scores) if (other(n)) scores.set(n, v - tied);
    let top = 0;
    for (const v of scores.values()) top = Math.max(top, v);
    for (const n of byName) scores.set(n, (scores.get(n) || 0) + 10);
    if (!byName.size && top < silent) return { scores: new Map(), confidence: 0 };
    this.caps.forEach((_, n) => {
      const taken = (gathers[n] || []).filter((x) => scores.has(x) && !byName.has(x));
      if (!taken.length || !scores.has(n)) return;
      scores.set(n, Math.max(scores.get(n), ...taken.map((x) => scores.get(x))));
      taken.forEach((x) => scores.delete(x));
    });
    return { scores, confidence: byName.size ? 1 : top };
  }

  // Best first: {found: [positions], confidence, weak, meaning: whether it was compared by meaning too}.
  // If a request that is not in English finds little by itself, it is tried again with its words in English beside it.
  search(text, said = '', limit = 50) {
    const first = this.answers(text, said, limit);
    if (said || first.idle || !first.meaning || first.confidence >= this.e.weak || !this.notEnglish(text)) return first;
    const rough = this.glossed(text);
    const better = rough ? this.answers(rough, text, limit) : first;
    return better.found.length ? better : first;
  }

  // `said` are the person's own words beside the task in English: each one finds what the other misses.
  answers(text, said, limit) {
    const { silent, weak, said: share } = this.e;
    const answer = ({ scores, confidence }) => {
      const found = this.ranked(scores).slice(0, limit);
      return { found, why: found.map((n) => this.why.get(n) ?? -1), confidence, weak: confidence < weak, meaning: true };
    };
    const other = said && said.trim().toLowerCase() !== text.trim().toLowerCase() && !this.idle(said);
    if (!this.encoder) {
      if (this.idle(other ? said : text)) return { found: [], confidence: 0, idle: true };
      const { ranking } = this.byWords(this.core(other ? `${text} ${said}` : text));
      return { found: ranking.slice(0, limit), confidence: ranking.length ? 1 : 0, meaning: false };
    }
    if (other) {
      const [theirs, mine] = [this.scored(said, text), this.idle(text) ? { scores: new Map() } : this.scored(text, said)];
      if (theirs.scores.size && mine.scores.size) {
        const scores = new Map();
        for (const n of [...theirs.scores.keys(), ...mine.scores.keys()]) scores.set(n, share * (theirs.scores.get(n) || 0) + (1 - share) * (mine.scores.get(n) || 0));
        const top = Math.max(...scores.values());
        return top < silent ? { found: [], confidence: 0, meaning: true } : answer({ scores, confidence: Math.min(top, 1) });
      }
    }
    return this.idle(text) ? { found: [], confidence: 0, idle: true } : answer(this.scored(text));
  }
}

// Somebody may be talking about harming themselves, or about somebody who is: the page answers that before any method.
// What is only a way of speaking, or an accident, is taken out first. In doubt it answers: that costs whoever was after a method one tap.
const SELF = '(myself|himself|herself|themselves|themself)';
const FIGURATIVE = [
  '(matar|morir)(me|se|te)? (a \\w+[aei]r|de (risa|hambre|sed|calor|frio|sueno|verguenza|aburrimiento|viej[oa]))',
  'vivir (sol[oa]|de|del|en|con (mis?|sus?))(?! este mundo)',
  `(without|avoid|not) (hurting|harming|cutting|killing) ${SELF}`,
  '(live|be here) (in|with my|near|on|at|alone|off)',
];
const CRISIS = [
  '(suicid|autolesi|self.?harm)\\w*',
  'matar(me|se)', '(me|se) (quiero|quiere|queria|voy a|va a) (matar|morir)', '(quitar(me|se)|quitado|quito) la vida', 'quitar(me|se) de en medio', 'acabar con (mi|su) vida', 'cortar(me|se) las venas',
  '(quiero|quiere|queria|ganas de|deseo|desea) morir(me|se)?', 'no (quiero|quiere) (seguir )?(viv(ir|iendo)|en este mundo|viv[oa]|con vida)', '(motivos?|razon|razones|ganas) (para|de) (seguir )?viv(ir|iendo)',
  'no .{0,20}sentido a (la vida|vivir)', 'mejor (muert[oa]|sin mi(?! \\w))',
  '(quiero|quiere|queria|ganas de|impulsos? de|dej\\w+ de|piens[oa] en|voy a|va a|amenaza con) hacer(me|se) dano', '(hacer(me|se)|me hago|se hace) dano (a (mi|si) mism[oa]|a proposito|adrede)',
  '(me corto|se corta) (los brazos|las munecas|a proposito|la piel)',
  `kill(ing|s)? ${SELF}`, `(hurting|harming|cutting) ${SELF}`, `(wants?|wanna|urges?|thoughts?|trying|going|tries|threatens) (to |of )?(hurt|harm|cut) ${SELF}`,
  '(end|ending|take|taking) (my|his|her|their) (own )?(life|lives)(?! (insurance|savings))', 'end it all', '(wants? to|wanna) die', 'wish (i|he|she) (was|were) dead', 'better off (dead|without me)',
  "(don'?t|do not|doesn'?t|does not|no longer) (wants? to|wanna) (live|be alive|exist|be here|wake up)", 'reasons? to live',
];
const [figurative, serious] = [[FIGURATIVE, 'g'], [CRISIS, '']].map(([ways, how]) => new RegExp(`\\b(${ways.join('|')})\\b`, how));
export const crisis = (text) => serious.test(text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/’/g, "'").replace(figurative, ' '));

function root(p) {
  if (p.endsWith('s') && p.length > 4) p = p.slice(0, -1);
  for (const s of ['amiento', 'imiento', 'iendo', 'ando', 'acione', 'acion', 'mente', 'ing', 'ar', 'er', 'ir', 'a', 'o', 'e']) {
    if (p.length - s.length >= 4 && p.endsWith(s)) return p.slice(0, -s.length);
  }
  return p;
}

function plain(text) {
  const from = 'áéíóúüàèìòù';
  return text.toLowerCase().replaceAll('’', "'").replace(/[áéíóúüàèìòù]/g, (x) => 'aeiouuaeiou'[from.indexOf(x)]);
}

// One vector per piece of a word, one attention layer, one small network and a weighted mean. See tools/semantic.py.
class Encoder {
  constructor(meta, table, pieces, longest) {
    this.meta = meta;
    this.most = longest;
    this.table = table;
    this.view = new DataView(table.buffer, table.byteOffset);
    this.scores = new Map();
    this.row = new Map();
    this.longest = 0;
    pieces.split('\n').slice(0, -1).forEach((line, n) => {
      const [piece, score] = line.split('\t');
      this.scores.set(piece, Number(score));
      this.row.set(piece, n);
      this.longest = Math.max(this.longest, [...piece].length);
    });
    const d = meta.dimensions;
    this.stride = 4 + d / 2;
    let at = this.stride * meta.pieces;
    const shapes = { widen: [2 * d, d], narrow: [d, 2 * d], output: [meta.output, d] };
    this.layers = {};
    for (const name of ['query', 'key', 'value', 'join', 'widen', 'narrow', 'output']) {
      const [rows, width] = shapes[name] || [d, d];
      this.layers[name] = { at, rows, width };
      at += rows * (4 + width);
    }
  }

  segment(word) {
    const t = ['\u2581', ...word];
    const n = t.length;
    const best = [0, ...Array(n).fill(-1e9)];
    const back = Array(n + 1).fill(0);
    for (let end = 1; end <= n; end++) {
      for (let start = Math.max(0, end - this.longest); start < end; start++) {
        const v = this.scores.get(t.slice(start, end).join('')) ?? (end - start === 1 ? -25 : null);
        if (v !== null && best[start] + v > best[end]) {
          best[end] = best[start] + v;
          back[end] = start;
        }
      }
    }
    const out = [];
    for (let end = n; end; end = back[end]) out.push(t.slice(back[end], end).join(''));
    return out.reverse().filter((p) => this.scores.has(p));
  }

  piece(p) {
    const a = this.row.get(p) * this.stride;
    const s = this.view.getFloat32(a, true);
    const out = new Float64Array(this.meta.dimensions);
    for (let k = 0; k < out.length; k += 2) {
      const b = this.table[a + 4 + k / 2];
      out[k] = s * ((b & 15) - 8);
      out[k + 1] = s * ((b >> 4) - 8);
    }
    return out;
  }

  apply(name, v) {
    const { at, rows, width } = this.layers[name];
    const out = new Float64Array(rows);
    for (let r = 0, a = at; r < rows; r++, a += 4 + width) {
      let dot = 0;
      for (let k = 0; k < width; k++) dot += ((this.table[a + 4 + k] << 24) >> 24) * v[k];
      out[r] = this.view.getFloat32(a, true) * dot;
    }
    return out;
  }

  encode(text) {
    const { heads, dimensions: d, near, weight, output } = this.meta;
    const words = [...text].slice(0, 2000).join('').toLowerCase().match(WORD) || [];
    const h = words.flatMap((w) => this.segment([...w].slice(0, 60))).slice(0, this.most).map((p) => this.piece(p));
    if (!h.length) return null;
    const size = Math.floor(d / heads);
    const flat = h.map(level);
    const [q, k, v] = ['query', 'key', 'value'].map((name) => flat.map((f) => this.apply(name, f)));
    const mean = new Float64Array(d);
    let total = 0;
    const next = h.map((own, i) => {
      const mixed = new Float64Array(d);
      for (let n = 0; n < heads; n++) {
        const w = h.map((_, j) => {
          let dot = 0;
          for (let x = n * size; x < (n + 1) * size; x++) dot += q[i][x] * k[j][x];
          return dot / Math.sqrt(size) + near[Math.max(-4, Math.min(4, j - i)) + 4][n];
        });
        const top = Math.max(...w);
        const e = w.map((x) => Math.exp(x - top));
        const sum = e.reduce((a, b) => a + b, 0);
        e.forEach((x, j) => {
          for (let y = n * size; y < (n + 1) * size; y++) mixed[y] += x / sum * v[j][y];
        });
      }
      return this.apply('join', mixed).map((x, y) => x + own[y]);
    });
    for (const x of next) {
      const wide = this.apply('widen', level(x)).map((y) => Math.max(0, y));
      const y = this.apply('narrow', wide).map((z, n) => z + x[n]);
      let dot = 0;
      level(y).forEach((z, n) => { dot += z * weight[n]; });
      const w = Math.exp(Math.max(-5, Math.min(5, dot)));
      total += w;
      y.forEach((z, n) => { mean[n] += w * z; });
    }
    const out = this.apply('output', mean.map((x) => x / total));
    const norm = Math.sqrt(out.reduce((a, x) => a + x * x, 0)) || 1;
    return out.length === output ? out.map((x) => x / norm) : null;
  }
}

function level(v) {
  const n = Math.sqrt(v.reduce((a, x) => a + x * x, 0) / v.length + 1e-6);
  return v.map((x) => x / n);
}
