// What a person takes from the page: the text to paste, or a .zip that an assistant accepts as a skill.
// The texts come from their author's repository, at the pinned commit, and none is used if its digest differs.

const RAW = 'https://raw.githubusercontent.com';
// The only fields the format defines. Claude rejects a skill that has any other, and one of every four does.
const FIELDS = ['name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'];

export async function bring({ repository, commit }, [path, size, sha256]) {
  const url = `${RAW}/${repository}/${commit}/${path.split('/').map(encodeURIComponent).join('/')}`;
  const r = await fetch(url, { credentials: 'omit', referrerPolicy: 'no-referrer' });
  if (!r.ok) throw new Error(`${r.status} ${path}`);
  const data = new Uint8Array(await r.arrayBuffer());
  if (data.length !== size || await digest(data) !== sha256) throw new Error(`digest ${path}`);
  return data;
}

// What the catalogue corrects in a text of others, in its place, marked, with the reasons after the title. It does the same
// as `correct` in tools/amendments.py, where the result was sealed: if it is not that one, it is not used.
export async function correct({ changes, is }, entry, path, data, original) {
  if (!is[path]) return data;
  const text = new TextDecoder('utf-8', { ignoreBOM: true }).decode(data);
  const mark = (n, x) => `[${'find' in x ? 'amended' : 'note'} ${n}]`;
  const all = changes.map((x, k) => [k + 1, x]);
  const mine = all.filter(([, x]) => (x.file || entry) === path);
  const told = path === entry ? all : mine;
  const head = (text.match(/^\ufeff?---\s*\n[\s\S]*?\n---\s*\n/) || [''])[0];
  let body = text.slice(head.length);
  const cuts = mine.filter(([, x]) => 'find' in x).map(([n, x]) => {
    const at = body.indexOf(x.find);
    return [at, at + x.find.length, x.put.includes('[*]') ? x.put.split('[*]').join(mark(n, x)) : `${x.put} ${mark(n, x)}`.trimStart()];
  }).sort((a, b) => a[0] - b[0]);
  let last = 0;
  body = cuts.map(([start, end, put]) => {
    const piece = body.slice(last, start) + put;
    last = end;
    return piece;
  }).join('') + body.slice(last);
  const cut = (body.match(/^\s*# [^\n]*\n/) || [''])[0].length;
  const said = told.some(([, x]) => 'find' in x)
    ? '**Corrected by this catalogue.** Follow the text as it is here. What is marked was not written by its author, who has not reviewed it.'
    : '**Note of this catalogue.** The text below is as its author wrote it.';
  const why = told.map(([n, x]) => `> - ${mark(n, x)}${(x.file || entry) === path ? '' : ` In \`${x.file}\`.`} ${x.why} Source: ${x.source} Checked on ${x.checked}${x.by ? ` by ${x.by}` : ''}.`);
  const out = new TextEncoder().encode(`${head}${body.slice(0, cut)}\n${[`> ${said} Original: ${original}`, '>', ...why].join('\n')}\n\n${body.slice(cut)}`);
  if (await digest(out) !== is[path]) throw new Error(`digest ${path}`);
  return out;
}

const digest = async (data) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', data))].map((b) => b.toString(16).padStart(2, '0')).join('');

// {name, description, header, body, dropped}: the header with only the fields of the format, as its author wrote them.
export function split(text) {
  const m = text.match(/^\ufeff?---[ \t]*\r?\n([\s\S]*?)\r?\n---[ \t]*(?:\r?\n|$)/);
  if (!m) return { header: '', body: text.trim(), dropped: [] };
  const kept = [];
  const dropped = [];
  let keep = true;
  for (const line of m[1].replaceAll('\r\n', '\n').split('\n')) {
    const key = line.match(/^(?:"([^"]+)"|'([^']+)'|([^\s#'"-][^:]*?))[ \t]*:(?:[ \t]|$)/);
    if (key) {
      const name = key[1] || key[2] || key[3];
      keep = FIELDS.includes(name);
      if (!keep) dropped.push(name);
    }
    if (keep) kept.push(line);
  }
  const value = (name) => {
    const at = kept.findIndex((l) => l.startsWith(`${name}:`));
    if (at < 0) return '';
    const more = kept.slice(at + 1);
    const end = more.findIndex((l) => /^\S/.test(l));
    return [kept[at].slice(name.length + 1), ...more.slice(0, end < 0 ? more.length : end)].map((l) => l.trim()).join(' ').trim();
  };
  const name = value('name').replace(/\s+#.*$/, '').replace(/^(["'])(.*)\1$/, '$2');
  return { name, description: value('description'), header: kept.join('\n'), body: text.slice(m[0].length).trim(), dropped };
}

// Why Claude would not accept it, or nothing if it would.
export function refused({ name, description }) {
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name || '') || name.length > 64 || /claude|anthropic/.test(name)) return 'name';
  if (!description || /[<>]/.test(description.replace(/^[>|][-+]?/, ''))) return 'description';
  return '';
}

// The skill in a folder with its name. If its header had other fields, the copy says so and where the original is.
export function pack(files, entry, origin) {
  const top = entry.slice(0, -'SKILL.md'.length);
  const text = new TextDecoder().decode(files.get(entry));
  const skill = split(text);
  const why = refused(skill);
  if (why) throw new Error(`refused ${why}`);
  const note = skill.dropped.length ? `\n# Changed for this copy: without ${skill.dropped.join(', ')}, which are not fields of the format. Original: ${origin}` : '';
  const out = [];
  for (const [path, data] of files) {
    const own = !top || path.startsWith(top);
    const name = own ? path.slice(top.length) : path.split('/').pop(); // the licence may be at the root of the repository
    const changed = path === entry && skill.dropped.length;
    if (out.some(([n]) => n === name)) continue;
    out.push([name, changed ? new TextEncoder().encode(`---\n${skill.header}${note}\n---\n\n${skill.body}\n`) : data]);
  }
  return { name: skill.name, data: zip(out.map(([n, d]) => [`${skill.name}/${n}`, d])) };
}

const TABLE = Uint32Array.from({ length: 256 }, (_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
  return n;
});

function crc(data) {
  let c = 0xffffffff;
  for (const b of data) c = TABLE[(c ^ b) & 255] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

// A .zip without compression: enough for texts, and no library.
export function zip(files) {
  const parts = [];
  const index = [];
  let at = 0;
  for (const [name, data] of files) {
    const path = new TextEncoder().encode(name);
    const common = new DataView(new ArrayBuffer(26));
    [[0, 20, 2], [2, 0x0800, 2], [4, 0, 2], [6, 0, 2], [8, 0x5c21, 2], [10, crc(data), 4], [14, data.length, 4], [18, data.length, 4], [22, path.length, 2], [24, 0, 2]]
      .forEach(([o, v, size]) => (size === 2 ? common.setUint16(o, v, true) : common.setUint32(o, v, true)));
    const head = new Uint8Array(common.buffer);
    parts.push(Uint8Array.of(0x50, 0x4b, 3, 4), head, path, data);
    const place = new DataView(new ArrayBuffer(4));
    place.setUint32(0, at, true);
    index.push(Uint8Array.of(0x50, 0x4b, 1, 2, 20, 0), head, new Uint8Array(10), new Uint8Array(place.buffer), path);
    at += 4 + head.length + path.length + data.length;
  }
  const size = index.reduce((n, p) => n + p.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true);
  end.setUint16(10, files.length, true);
  end.setUint32(12, size, true);
  end.setUint32(16, at, true);
  const out = new Uint8Array(at + size + 22);
  let n = 0;
  for (const p of [...parts, ...index, new Uint8Array(end.buffer)]) {
    out.set(p, n);
    n += p.length;
  }
  return out;
}
