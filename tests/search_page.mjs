// Runs the search of the page without a browser: node tests/search_page.mjs SITE < queries.json > found.json
// Each query is a text, or [task in English, the person's own words].
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { pathToFileURL } from 'node:url';

const site = path.resolve(process.argv[2]);
const { Engine } = await import(pathToFileURL(path.join(site, 'search.js')));
const read = (f) => fs.readFileSync(path.join(site, 'data', f));
const json = (f) => JSON.parse(read(f));
const open = (f) => zlib.gunzipSync(read(f));
const catalog = json('catalog.json');
const engine = new Engine(catalog, json('engine.json'));
const ids = (r) => ({ ...r, found: r.found.map((n) => catalog.caps[n][0]) });
const queries = JSON.parse(fs.readFileSync(0, 'utf8'));
const words = queries.map((q) => ids(engine.search(...[q, ''].flat().slice(0, 2), 8)));
engine.learn(json('encoder.json'), open('encoder.gz'), open('pieces.gz').toString('utf8'), open('meanings.gz'));
const start = performance.now();
const both = queries.map((q) => ids(engine.search(...[q, ''].flat().slice(0, 2), 8)));
console.log(JSON.stringify({ words, both, ms: (performance.now() - start) / queries.length }));
