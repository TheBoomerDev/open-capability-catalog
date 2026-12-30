// `dome create`: a new dome is born with its history; a folder that already held notes is left as it was.
import { afterEach, beforeEach, expect, it } from 'vitest';
import { spawnSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { pathToFileURL } from 'node:url';

let root: string;
beforeEach(() => { root = fs.mkdtempSync(path.join(os.tmpdir(), 'savia-dome-create-')); });
afterEach(() => fs.rmSync(root, { recursive: true, force: true }));
const create = (name: string, dir: string) => spawnSync(process.execPath,
  ['--import', pathToFileURL(path.resolve('node_modules/tsx/dist/loader.mjs')).href, path.resolve('src/cli/index.ts'), 'dome', 'create', name, '--path', dir],
  { cwd: root, encoding: 'utf-8' });

it('a new one has its repository', () => {
  const dir = path.join(root, 'new');
  const r = create('new', dir);
  expect(r.status, r.stderr).toBe(0);
  expect(fs.existsSync(path.join(dir, '.git'))).toBe(true);
});

it('a folder with notes is not touched, and it says that it will have no history', () => {
  const dir = path.join(root, 'old');
  fs.mkdirSync(dir);
  fs.writeFileSync(path.join(dir, 'mine.md'), 'mine\n');
  const r = create('old', dir);
  expect(r.status, r.stderr).toBe(0);
  expect(r.stdout).toContain('git init');
  expect(fs.readdirSync(dir)).toEqual(['mine.md']);
});

it('the server also starts from the local list alone', () => {
  const dir = path.join(root, 'notes');
  expect(create('notes', dir).status).toBe(0);
  fs.renameSync(path.join(root, 'savia-vaults.domes.json'), path.join(root, 'savia-vaults.domes.local.json'));
  const r = spawnSync(process.execPath, ['--import', pathToFileURL(path.resolve('node_modules/tsx/dist/loader.mjs')).href, path.resolve('src/cli/index.ts'), 'serve', '--transport', 'mcp'],
    { cwd: root, encoding: 'utf-8', input: '', timeout: 6000 });  // a server does not end by itself
  expect(r.stderr).toContain('Multi-dome mode: 1 domes');
});
