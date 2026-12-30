// A dome keeps its own history. A folder inside the repository of a project must not put its notes there.
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { VaultStorage } from '../../../src/storage/index.js';

describe('the history of a dome', () => {
  let project: string;
  let dome: string;
  const git = (cwd: string, ...a: string[]) => execFileSync('git', ['-C', cwd, '-c', 'user.name=x', '-c', 'user.email=x@example.org', ...a], { encoding: 'utf-8' }).trim();
  const storage = () => new VaultStorage({ name: 'notes', path: dome, allowedExtensions: [], deniedPaths: [], maxDepth: 10, maxFileSize: 1 << 20 });

  beforeEach(() => {
    project = fs.mkdtempSync(path.join(os.tmpdir(), 'savia-own-history-'));
    git(project, 'init', '-q');
    fs.writeFileSync(path.join(project, 'code.py'), 'x = 1\n');
    git(project, 'add', '.');
    git(project, 'commit', '-qm', 'the project');
    dome = path.join(project, 'vaults/notes');
    fs.mkdirSync(dome, { recursive: true });
  });
  afterEach(() => fs.rmSync(project, { recursive: true, force: true }));

  it('never writes in the repository that contains it, and says that there is no history', async () => {
    const st = storage();
    expect((await st.write('a.md', '# Private\n')).committed).toBe(false);
    await st.delete('a.md');
    expect(git(project, 'log', '--oneline').split('\n')).toHaveLength(1);
    expect(git(project, 'diff', '--cached', '--name-only')).toBe('');
    expect(git(project, 'status', '--porcelain')).toBe('?? vaults/');
  });

  it('has one of its own once it is created, also inside a project', async () => {
    const st = storage();
    await st.init();
    expect((await st.write('a.md', '# One\n')).committed).toBe(true);
    expect((await st.write('a.md', '# One\n')).committed).toBe(true);  // nothing new to commit is not a failure
    await st.write('a.md', '# Two\n');
    expect((await st.log('a.md')).map(c => c.message)).toEqual(['Write a.md', 'Write a.md']);
    expect(git(project, 'log', '--oneline').split('\n')).toHaveLength(1);
  });

  it('commits what was written and nothing else that was waiting', async () => {
    const st = storage();
    await st.init();
    fs.writeFileSync(path.join(dome, 'mine.md'), 'half done\n');
    git(dome, 'add', 'mine.md');
    await st.write('a.md', '# One\n');
    expect(git(dome, 'diff', '--cached', '--name-only')).toBe('mine.md');
  });
});
