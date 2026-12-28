#!/usr/bin/env node
// SignalGrid Data — Contractor License Verifier quickstart
// Requires Node.js 18 or later. No dependencies.

import { readFile } from 'node:fs/promises';

const endpoint = 'https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items';

function parseArgs(argv) {
  const args = new Map();
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i];
    if (key === '--help' || key === '-h') {
      console.log('Usage: node quickstart.mjs [options] [--input input.json] [--dry-run]');
      process.exit(0);
    }
    if (key === '--dry-run') {
      args.set(key, true);
      continue;
    }
    if (!key.startsWith('--') || i + 1 >= argv.length) {
      throw new Error('Invalid argument: ' + key);
    }
    args.set(key, argv[++i]);
  }
  return args;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const state = (args.get('--state') ?? 'CA').toUpperCase();
  const licenseNumber = args.get('--license') ?? '1100000';
  const input = {
    mode: 'verify',
    expiringWithinDays: 30,
    verifications: [{ state, licenseNumber }],
  };

  const payload = args.has('--input')
    ? JSON.parse(await readFile(args.get('--input'), 'utf8'))
    : input;

  if (args.has('--dry-run')) {
    console.log(JSON.stringify({ endpoint, input: payload }, null, 2));
    return;
  }

  const token = process.env.APIFY_TOKEN;
  if (!token) throw new Error('Set the APIFY_TOKEN environment variable.');

  const response = await fetch(endpoint, {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + token,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(310_000),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error('Apify returned HTTP ' + response.status + ': ' + detail.slice(0, 500));
  }

  const items = await response.json();
  if (!Array.isArray(items)) throw new Error('Expected a JSON array from Apify.');
  console.log(JSON.stringify(items, null, 2));
  const review = items.filter((item) => item.compliancePass !== true).length;
  console.error(items.length + ' record(s) returned; ' + review + ' need review.');
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
