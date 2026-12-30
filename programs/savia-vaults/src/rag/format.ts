import type { RagHit, RagResponse } from './types.js';

/**
 * Respuesta de `vault_rag` para agentes.
 * `lean`: JSON compacto con lo mínimo por hit; `maxChars` acota la respuesta
 * entera recortando el texto de los hits (nunca omite un hit).
 * `full`: JSON compacto con todos los campos (depuración).
 */
export type RagFields = 'lean' | 'full';

const MIN_TEXT_PER_HIT = 200;
/** An empty answer because nothing was searched is not the same as finding nothing. */
export const NOTHING_SEARCHED = 'No dome you can read has this search on. Turn it on in the list of domes ("rag": {"enabled": true}), or use vault_search.';
const round = (n: number) => Math.round(n * 10000) / 10000;

function leanHit(h: RagHit, withText: boolean) {
  return {
    dome: h.dome,
    confidentiality: h.confidentiality,
    path: h.path,
    heading: h.heading,
    ...(withText ? { text: h.text } : {}),
    score: round(h.score),
    // Fecha del fichero (ya la calcula el servicio): sin ella el cliente no puede mostrar frescura.
    ...(h.freshness.modified ? { modified: h.freshness.modified } : {}),
    ...(h.freshness.status ? { status: h.freshness.status } : {}),
    ...(h.freshness.supersededBy ? { supersededBy: h.freshness.supersededBy } : {}),
    // Procedencia de fichero (documento, revisión, localizador) para citar.
    ...(h.source ? { source: h.source } : {}),
    // Vecino de un identificador buscado (false) o documento literal (true).
    ...(h.exactMatch !== undefined ? { exactMatch: h.exactMatch } : {}),
  };
}

function lean(res: RagResponse) {
  return {
    results: res.results.map(r => ({
      query: r.query, hits: r.hits.map(h => leanHit(h, true)), ...(r.warnings ? { warnings: r.warnings } : {}),
      // Solo con `route`.
      ...(r.evidence ? { evidence: r.evidence } : {}), ...(r.trace ? { trace: r.trace } : {}),
      ...(r.consumed ? { consumed: r.consumed } : {}), ...(r.abstain ? { abstain: true } : {}),
    })),
    ...(res.route ? { route: res.route } : {}),
    // Los textos ya van en `results`: `merged` solo ordena.
    ...(res.merged ? { merged: res.merged.map(h => leanHit(h, false)) } : {}),
    domes: res.domes.map(d => ({ name: d.name, status: d.status, ...(d.detail ? { detail: d.detail } : {}) })),
    ...(res.fusion ? { fusion: res.fusion } : {}),
    ...(res.domes.length ? {} : { note: NOTHING_SEARCHED }),
    totalMs: res.timings.totalMs,
  };
}

export function formatRagResponse(res: RagResponse, opts: { fields: RagFields; maxChars: number }): string {
  if (opts.fields === 'full') return JSON.stringify(res.domes.length ? res : { ...res, note: NOTHING_SEARCHED });
  const body = lean(res);
  let out = JSON.stringify(body);
  if (out.length <= opts.maxChars) return out;
  const hits = body.results.flatMap(r => r.hits);
  const texts = hits.map(h => h.text ?? '');
  for (const h of hits) h.text = '';
  const overhead = JSON.stringify(body).length;
  const per = Math.max(MIN_TEXT_PER_HIT, Math.floor((opts.maxChars - overhead) / Math.max(1, hits.length)));
  hits.forEach((h, i) => { h.text = texts[i].length > per ? `${texts[i].slice(0, per - 1)}…` : texts[i]; });
  out = JSON.stringify(body);
  return out;
}
