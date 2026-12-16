import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const CHECKER = fileURLToPath(new URL('../../../standard/skills/dev-standard-adr/scripts/check_adr.py', import.meta.url));

async function files(contents) {
  const root = await mkdtemp(path.join(os.tmpdir(), 'check-adr-'));
  const paths = {};
  for (const [name, content] of Object.entries(contents)) {
    paths[name] = path.join(root, `${name}.md`);
    await writeFile(paths[name], content);
  }
  return paths;
}

async function check(args) {
  try {
    const { stdout } = await promisify(execFile)('python3', [CHECKER, ...args]);
    return { code: 0, out: stdout };
  } catch (error) {
    return { code: error.code, out: error.stdout || error.stderr };
  }
}

const CLEAN = `# ADR-0001: Keep the payment library on 2.x

**Date:** 2026-12-01
**Status:** Proposed

## Summary

We keep the payment library on its 2.x line and update it to 2.9. Version 3 needs a helper that no longer gets security fixes. Users see no change.

## Context

The site takes payments through the library. At least one other team member reviews every pull request (CODE-REV-P01).

## Decision

We will update the library to 2.9.

## Consequences

The checkout works as before.

## Alternatives Considered

| Alternative | Why it was rejected |
|---|---|
| Version 3 | It needs an unsupported helper. |
`;

const MESSY = `# ADR-0002: Messy

**Date:** 2026-12-01
**Status:** Proposed

## Context

The first commit used version 2.0, and after the review 9f3c2ab moved to version 1.9 because the build of the site that runs on the server was too slow for the team and its users at the time. In order to fix it, the setting is changed by the build. The CSP blocks inline scripts. The library sends the requests of the site to the content server every time. The library sends the requests of the site to the content server every time. The team follows VER-PKG-P14 here.

## Summary

Short.
`;

test('a clean ADR gets only its sizes', async () => {
  const { clean } = await files({ clean: CLEAN });
  const result = await check([clean]);
  assert.equal(result.code, 0, result.out);
  assert.deepEqual(result.out.trim().split('\n').slice(1).map((line) => line.trim().split(':')[0]), ['Length', 'Summary', 'Sentences']);
  assert.match(result.out, /Summary: first, 3 sentences, 29 words\n/);
});

test('reports the problems the skill names', async () => {
  const { messy } = await files({ messy: MESSY });
  const result = await check([messy]);
  assert.equal(result.code, 0, result.out);
  for (const heading of [
    "Summary: missing, or not the first section (first is 'Context')",
    'Sentences over 25 words (split them): 1',
    'Repeated passages (8 or more words, said more than once): 1',
    'Possible pull-request history: 3',
    'Rule IDs that may lack a meaning at first mention: 1',
    'Abbreviations not spelled out at first use (skip those every reader knows): 1',
    'Wordy phrases: 1',
    'Passive voice (check that the reader learns who acts): 1',
  ]) assert.ok(result.out.includes(heading), `missing "${heading}" in:\n${result.out}`);
  assert.match(result.out, /commit hash\? 9f3c2ab/);
});

test('--json reports every measurement, the original included', async () => {
  const { clean, messy } = await files({ clean: CLEAN, messy: MESSY });
  const result = await check(['--json', messy, '--original', clean]);
  assert.equal(result.code, 0, result.out);
  const { adrs, original } = JSON.parse(result.out);
  assert.equal(adrs.length, 1);
  assert.equal(adrs[0].summary_present_first, false);
  assert.equal(adrs[0].max_sentence_words, 38);
  assert.deepEqual(adrs[0].rule_ids.map((r) => [r.id, r.explained_heuristic]), [['VER-PKG-P14', false]]);
  assert.deepEqual(adrs[0].abbreviations.map((a) => [a.abbreviation, a.spelled_out_at_first_use]), [['CSP', false]]);
  assert.equal(original.summary_present_first, true);
  assert.deepEqual(original.rule_ids.map((r) => [r.id, r.explained_heuristic]), [['CODE-REV-P01', true]]);
});

test('sums the words of the files of a split', async () => {
  const { clean, messy } = await files({ clean: CLEAN, messy: MESSY });
  const result = await check([clean, messy]);
  assert.equal(result.code, 0, result.out);
  assert.match(result.out, /\nAll files: \d+ words\n$/);
});

test('a missing file fails', async () => {
  const result = await check([path.join(os.tmpdir(), 'no-such-adr.md')]);
  assert.equal(result.code, 1);
  assert.match(result.out, /No such file/);
});
