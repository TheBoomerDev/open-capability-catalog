// The search, away from the page so that nothing freezes: first by words, and by meaning when the rest has arrived.
import { Engine } from './search.js?v=EDITION';

const get = async (name, how) => {
  const r = await fetch(`data/${name}?v=EDITION`);
  if (!r.ok) throw new Error(`${r.status} ${name}`);
  return how === 'json' ? r.json() : new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
};
let engine;
let last;
const answer = () => last && postMessage({ ask: last.ask, ...engine.search(last.text, last.said, 400) });

onmessage = ({ data }) => {
  last = data;
  if (engine) answer();
};

const [catalog, extra] = await Promise.all([get('catalog.json', 'json'), get('engine.json', 'json')]);
engine = new Engine(catalog, extra);
postMessage({ ready: 'words' });
answer();
try {
  const [meta, table, pieces, vectors] = await Promise.all([get('encoder.json', 'json'), get('encoder.gz'), get('pieces.gz'), get('meanings.gz')]);
  engine.learn(meta, table, new TextDecoder().decode(pieces), vectors);
  postMessage({ ready: 'meaning' });
  answer();
} catch (e) {
  postMessage({ ready: 'words only', why: String(e) });
}
