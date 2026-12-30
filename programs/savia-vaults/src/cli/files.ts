// CLI de Savia Files. Módulo separado del resto de la CLI (arranque en frío),
// misma capa FilesService que la tool MCP `vault_files`. Uso local del operador: sin ACL de red.
import { Command } from 'commander';
import * as fs from 'node:fs';
import { pipeline } from 'node:stream/promises';
import * as path from 'node:path';
import { DomeRegistry } from '../registry/domes.js';
import { FilesService } from '../files/service.js';
import { locatorLabel } from '../files/rag-source.js';
import { FilesError } from '../files/types.js';
import { Tools, type Component } from '../files/setup.js';
import { RagService } from '../rag/service.js';
import { importRecovery, keysHome, sealKeyBackup } from '../files/keys.js';
import { sodiumReady } from '../files/crypto.js';

const program = new Command();
program.name('savia-vaults');

function filesService(domesFile: string): FilesService {
  const reg = new DomeRegistry(path.resolve(domesFile));
  reg.load();
  // El índice RAG de una cúpula que se cifra (o rota su clave) se re-sella.
  const rag = new RagService({
    domes: () => reg.listActive().map(d => ({ name: d.name, path: d.path, confidentiality: d.confidentiality, rag: d.rag, files: d.files })),
    background: false,
  });
  return new FilesService({
    domes: () => reg.listActive().map(d => ({ name: d.name, confidentiality: d.confidentiality, files: d.files })),
    onEncrypted: (dome) => rag.sealIndex(dome),
    resealIndex: (dome) => rag.resealIndex(dome),
  });
}

function fail(e: unknown): never {
  console.error(`Error: ${e instanceof Error ? e.message : String(e)}`);
  process.exit(e instanceof FilesError && e.code === 'LOCKED' ? 3 : 1);
}

const print = (v: unknown) => console.log(JSON.stringify(v, null, 2));
const cmd = program.command('files').description('Original files: kept unchanged, read by page or cell, and cited in the searches');
const domesOpt = ['--domes-file <file>', 'Registry de cúpulas', 'savia-vaults.domes.json'] as const;
const domeOpt = ['--dome <name>', 'Cúpula con files.enabled'] as const;

cmd.command('add <paths...>').description('Keep one or several files, scan them and read their text')
  .option(...domesOpt).requiredOption(...domeOpt).option('--tags <list>', 'tags a,b')
  .option('--confidentiality <nivel>', 'N1|N2|N3|N4').option('--replaces <documentId>', 'replace it with a new revision (a single file)')
  .option('--json', 'salida JSON', false)
  .action(async (paths: string[], opts) => {
    try {
      if (opts.replaces && paths.length !== 1) throw new FilesError('INVALID_INPUT', '--replaces admite un solo fichero');
      const svc = filesService(opts.domesFile);
      // Un solo lote; los ofimáticos se extraen en un único worker.
      const out = await svc.putMany({
        dome: opts.dome,
        // En streaming desde disco (memoria acotada, ficheros de gigas)
        files: paths.map((p) => ({
          name: path.basename(p), size: fs.statSync(p).size, stream: () => fs.createReadStream(p), replaces: opts.replaces,
        })),
        tags: opts.tags ? String(opts.tags).split(',').map((t: string) => t.trim()).filter(Boolean) : undefined,
        confidentiality: opts.confidentiality,
      });
      if (!opts.json) {
        for (const r of out) {
          const skipped = r.skipped.map(s => `${s.reason}×${s.count}`).join(', ');
          console.log(`${r.documentId} ${r.revisionId} ${r.status} ${r.extracted}/${r.units} ${r.name}${skipped ? ` [${skipped}]` : ''}${r.error ? ` — ${r.error}` : ''}`);
        }
      }
      if (opts.json) print(out);
    } catch (e) { fail(e); }
  });

cmd.command('list').description('List the documents of a dome').option(...domesOpt).requiredOption(...domeOpt)
  .option('--tag <tag>').option('--json', 'salida JSON', false)
  .action(async (opts) => {
    try {
      const res = await filesService(opts.domesFile).list({ dome: opts.dome, tag: opts.tag });
      if (opts.json) return print(res);
      for (const d of res.documents) console.log(`${d.id}  ${d.status.padEnd(12)} ${String(d.size).padStart(10)} B  r${d.revisions}  ${d.name}`);
      if (!res.documents.length) console.log('(sin documentos)');
      if (res.corrupt) console.error(`Aviso: ${res.corrupt} documento(s) con manifiesto corrupto; ver docs/files.md (Operación)`);
    } catch (e) { fail(e); }
  });

cmd.command('show <id>').description('A document, its revisions and how much of it was read').option(...domesOpt).requiredOption(...domeOpt)
  .action(async (id: string, opts) => {
    try { print(await filesService(opts.domesFile).get({ dome: opts.dome, id })); } catch (e) { fail(e); }
  });

cmd.command('text <id>').description('Its text, with the page or the cell').option(...domesOpt).requiredOption(...domeOpt)
  .option('--revision <revisionId>').option('--max-chars <n>', 'longest text', '12000').option('--json', 'salida JSON', false)
  .action(async (id: string, opts) => {
    try {
      const t = await filesService(opts.domesFile).text({ dome: opts.dome, id, revisionId: opts.revision, maxChars: parseInt(opts.maxChars, 10) });
      if (opts.json) return print(t);
      for (const u of t.units) console.log(`[${locatorLabel(u.locator)}] ${u.text}${u.formula ? `  (${u.formula})` : ''}`);
      if (t.truncated) console.log('… (recortado por --max-chars)');
    } catch (e) { fail(e); }
  });

cmd.command('get <id>').description('Write the original in a file, checked by its SHA-256').option(...domesOpt).requiredOption(...domeOpt)
  .option('--revision <revisionId>').requiredOption('-o, --output <file>', 'file to write').option('--force', 'overwrite', false)
  .option('--range <inicio-fin>', 'only those bytes, from 0 and both included, as in 0-1048575')
  .action(async (id: string, opts) => {
    try {
      if (fs.existsSync(opts.output) && !opts.force) throw new FilesError('INVALID_INPUT', `${opts.output} ya existe (usar --force)`);
      let range: { start: number; end?: number } | undefined;
      if (opts.range !== undefined) {
        const m = /^(\d+)-(\d*)$/.exec(String(opts.range));
        if (!m) throw new FilesError('INVALID_INPUT', '--range: formato inicio-fin (p. ej. 0-1023) o inicio- (hasta el final)');
        range = { start: Number(m[1]), ...(m[2] ? { end: Number(m[2]) } : {}) };
      }
      const r = await filesService(opts.domesFile).openRead({ dome: opts.dome, id, revisionId: opts.revision, range });
      // En streaming a un .part que solo se renombra si todo llegó y se verificó
      const part = `${opts.output}.part-${process.pid}`;
      try {
        await pipeline(r.stream, fs.createWriteStream(part, { mode: 0o600 }));
      } catch (e) {
        fs.rmSync(part, { force: true });
        throw e;
      }
      fs.renameSync(part, opts.output);
      console.log(`${r.end - r.start + 1} bytes → ${opts.output}`);
    } catch (e) { fail(e); }
  });

cmd.command('rm <id>').description('Delete it for good: bytes, text and, in the next sync, what the search held')
  .option(...domesOpt).requiredOption(...domeOpt)
  .action(async (id: string, opts) => {
    try {
      const r = await filesService(opts.domesFile).delete({ dome: opts.dome, id });
      console.log(`borrado ${r.deleted} (${r.revisions} revisiones) · operación ${r.operationId}`);
    } catch (e) { fail(e); }
  });

cmd.command('reprocess <id>').description('Scan and read again the current revision, or --revision')
  .option(...domesOpt).requiredOption(...domeOpt).option('--revision <revisionId>')
  .action(async (id: string, opts) => {
    try { print(await filesService(opts.domesFile).reprocess({ dome: opts.dome, id, revisionId: opts.revision })); } catch (e) { fail(e); }
  });

cmd.command('gc').description('Delete what was left without an owner').option(...domesOpt).requiredOption(...domeOpt)
  .action(async (opts) => {
    try { print(await filesService(opts.domesFile).gc({ dome: opts.dome })); } catch (e) { fail(e); }
  });

// Permisos por documento (la CLI local es del operador: sin ACL de red).
const userList = (v: string) => v.split(',').map((x) => x.trim()).filter(Boolean);
cmd.command('policy <id>').description('Change the level of a document and who may read or write it')
  .option(...domesOpt).requiredOption(...domeOpt)
  .option('--level <nivel>', 'N1, N2, N3 or N4, never above its dome')
  .option('--readers <usuarios>', 'only these users read (separated by commas; empty, only admin)')
  .option('--readers-inherit', 'the ones of the dome read', false)
  .option('--writers <usuarios>', 'only these users write (separated by commas; empty, only admin)')
  .option('--writers-inherit', 'the ones of the dome write', false)
  .action(async (id: string, opts) => {
    try {
      print(await filesService(opts.domesFile).policy({
        dome: opts.dome, id, confidentiality: opts.level,
        readers: opts.readersInherit ? null : opts.readers !== undefined ? userList(opts.readers) : undefined,
        writers: opts.writersInherit ? null : opts.writers !== undefined ? userList(opts.writers) : undefined,
      }));
    } catch (e) { fail(e); }
  });

// Ledger privado, journal y receipts.
cmd.command('verify').description('Check the ledger, the originals and the signatures of the receipts')
  .option(...domesOpt).requiredOption(...domeOpt).option('--deep', 'read every original again', false).option('--json', 'salida JSON', false)
  .action(async (opts) => {
    try {
      const r = await filesService(opts.domesFile).verify({ dome: opts.dome, deep: opts.deep });
      if (opts.json) print(r);
      else {
        console.log(`${r.ok ? 'OK' : 'PROBLEMAS'}: ${r.documents} documentos, ${r.operations} operaciones, ${r.receipts} receipts`);
        for (const p of r.problems) console.log(`- ${p.code}${p.id ? ` ${p.id}` : ''}`);
      }
      if (!r.ok) process.exit(1);
    } catch (e) { fail(e); }
  });

cmd.command('log').description('Last operations of a dome')
  .option(...domesOpt).requiredOption(...domeOpt).option('--limit <n>', 'how many', '20')
  .action(async (opts) => {
    try {
      const { operations } = await filesService(opts.domesFile).log({ dome: opts.dome, limit: Number(opts.limit) });
      for (const o of operations) console.log(`${o.at}  ${o.operationId}  ${o.kind.padEnd(9)} ${o.status.padEnd(9)} ${o.commitSha?.slice(0, 12) ?? ''}${o.errorCode ? ` ${o.errorCode}` : ''}`);
    } catch (e) { fail(e); }
  });

cmd.command('recover').description('Finish what was cut halfway and read what was pending, as after a restore')
  .option(...domesOpt).requiredOption(...domeOpt)
  .action(async (opts) => {
    try { print(await filesService(opts.domesFile).recover({ dome: opts.dome })); } catch (e) { fail(e); }
  });

// Instalador sin consola para el PM: Savia lo ejecuta; la salida es lenguaje llano.
cmd.command('status').description('What is installed to read files and what is missing')
  .option('--json', 'salida JSON', false)
  .action((opts) => {
    const st = new Tools().status();
    if (opts.json) return print(st);
    console.log(`- ${st.extractor.message}`);
    console.log(`- ${st.antivirus.message}`);
    if (st.supported && (st.extractor.state === 'missing' || st.antivirus.state !== 'installed')) {
      console.log('Para instalar lo que falta: savia-vaults files setup');
    }
  });

cmd.command('setup').description('Install the document reader and the antivirus without being an administrator (in ~/.savia-vaults/tools)')
  .option('--extractor', 'only the document reader (~2.2 GB with the models for PDF)', false)
  .option('--antivirus', 'only ClamAV (~150 MB)', false)
  .option('--uninstall', 'uninstall instead', false)
  .action(async (opts) => {
    try {
      const components: Component[] = opts.extractor || opts.antivirus
        ? [...(opts.extractor ? ['extractor' as const] : []), ...(opts.antivirus ? ['antivirus' as const] : [])]
        : ['extractor', 'antivirus'];
      const tools = new Tools();
      if (opts.uninstall) {
        for (const c of components) tools.uninstall(c);
        console.log(`Desinstalado: ${components.join(', ')}.`);
        return;
      }
      const results = await tools.setup(components, (phase) => console.log(`… ${phase}`));
      for (const r of results) console.log(`${r.ok ? 'OK' : 'ERROR'} ${r.component}: ${r.message}`);
      if (results.some((r) => !r.ok)) process.exit(1);
    } catch (e) { fail(e); }
  });

// Cifrado en reposo y claves. Uso local del operador (o de Savia en su nombre).
cmd.command('encrypt').description('Encrypt the files already in a dome that is N3, N4 or has files.encryption: true')
  .option(...domesOpt).requiredOption(...domeOpt)
  .action(async (opts) => {
    try {
      const r = await filesService(opts.domesFile).encrypt({ dome: opts.dome });
      console.log(`Cúpula ${opts.dome} cifrada: ${r.documents} documentos y ${r.revisions} revisiones migrados; índice RAG re-sellado.`);
    } catch (e) { fail(e); }
  });

const keysCmd = cmd.command('keys').description('Encryption keys of the files (~/.savia-vaults/keys/files)');

keysCmd.command('rotate').description('New key for an encrypted dome, without decrypting the originals')
  .option(...domesOpt).requiredOption(...domeOpt)
  .action(async (opts) => {
    try {
      await filesService(opts.domesFile).rotateKeys({ dome: opts.dome });
      console.log(`Clave de ${opts.dome} rotada.`);
    } catch (e) { fail(e); }
  });

keysCmd.command('rotate-signing').description('New key to sign receipts; the old ones still verify')
  .action(async () => {
    try {
      const r = await new FilesService({ domes: () => [] }).rotateSigningKey();
      console.log(`Clave de firma nueva: ${r.keyId}`);
    } catch (e) { fail(e); }
  });

keysCmd.command('export').description('Write the recovery file of the keys and its phrase in a new folder')
  .option('--dir <carpeta>', 'new folder for them (~/savia-recuperacion-DATE)')
  .action(async (opts) => {
    try {
      const svc = new FilesService({ domes: () => [] });
      const r = await svc.exportRecovery({ dir: opts.dir });
      console.log(`Recuperación de ${r.domes.join(', ')} en ${r.dir}`);
      console.log('Guarda la frase en tu gestor de contraseñas y el fichero .recovery fuera de este ordenador; después borra la carpeta (instrucciones en LEEME.txt).');
    } catch (e) { fail(e); }
  });

keysCmd.command('backup').description('Copy of every key that only the recovery file opens, for the nightly backup')
  .requiredOption('--out <fichero>', 'file to write')
  .action(async (opts) => {
    try {
      await sodiumReady();
      fs.writeFileSync(opts.out, sealKeyBackup(keysHome()), { mode: 0o600 });
      console.log(`Copia de claves sellada en ${opts.out}`);
    } catch (e) { fail(e); }
  });

keysCmd.command('import <fichero>').description('Restore the keys with the recovery file and its phrase, and the sealed copy')
  .requiredOption('--phrase-file <fichero>', 'file with the phrase, which never goes in the command')
  .option('--backup <fichero>', 'the sealed copy: it brings back the key of each file')
  .action(async (file: string, opts) => {
    try {
      await sodiumReady();
      const phrase = fs.readFileSync(opts.phraseFile, 'utf-8').trim();
      const domes = importRecovery(keysHome(), fs.readFileSync(file), phrase, opts.backup ? fs.readFileSync(opts.backup) : undefined);
      console.log(`Claves restauradas: ${domes.join(', ')}.`);
    } catch (e) { fail(e); }
  });

await program.parseAsync(process.argv);
