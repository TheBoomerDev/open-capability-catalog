// Without SAVIA_VAULTS_CLIENT the server takes every client for a cloud one and gives nothing of N3 or higher.
// Whoever works with a local model has to find it in the README, with its exact value.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, it } from 'vitest';
import { CLIENT_ENV } from '../../../src/security/egress.js';

const text = readFileSync(join(__dirname, '..', '..', '..', 'README.md'), 'utf8');

it('the README says how a local model is declared, and that asking for every dome never includes N3', () => {
  expect(text).toContain(`${CLIENT_ENV}=local`);
  expect(text).toMatch(/Asking for all the domes never includes N3 or N4/);
});
