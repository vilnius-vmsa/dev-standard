import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { loadSkillFiles } from './skill-files.mjs';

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

## Context

The site takes payments through the payment library. Version 3 of it needs a helper that no longer gets security fixes. At least one other team member reviews every pull request (CODE-REV-P01).

## Decision

We will update the library to 2.9 and stay on its 2.x line.

## Consequences

### Positive
- It fixes the library's known security problems.

### Negative
- Version 3 features wait.

### Risks
- None.

## Alternatives Considered

| Alternative | Why it was rejected |
|---|---|
| Version 3 | It needs an unsupported helper. |

## Related

- Task: PAY-12
`;

const MESSY = `# ADR-0002: Messy

**Date:** 2026-12-01
**Status:** Proposed

## Context

The first commit used version 2.0, and after the review 9f3c2ab moved to version 1.9 because the build of the site that runs on the server was too slow for the team and its users at the time. In order to fix it, the setting is changed by the build. The CSP blocks inline scripts. The library sends the requests of the site to the content server every time. The library sends the requests of the site to the content server every time. The team follows VER-PKG-P14 here.

## Decision

- We will follow CODE-VCS-R05a and OPS-K8S-P01. The team agrees with both. It starts on Monday.

## Summary

Short.
`;

test('a clean ADR gets only its sizes', async () => {
  const { clean } = await files({ clean: CLEAN });
  const result = await check([clean]);
  assert.equal(result.code, 0, result.out);
  assert.deepEqual(result.out.trim().split('\n').slice(1).map((line) => line.trim().split(':')[0]), ['Length', 'Sections', 'Context', 'Sentences']);
  assert.match(result.out, /Sections: as in the template of appendix D\n/);
  assert.match(result.out, /Context: 3 sentences, 32 words\n/);
});

test('reports the problems the skill names', async () => {
  const { messy } = await files({ messy: MESSY });
  const result = await check([messy]);
  assert.equal(result.code, 0, result.out);
  for (const heading of [
    'Sections: <- not in the template of appendix D: Summary',
    'Context: 6 sentences, 88 words  <- aim for 2 to 4',
    'Sentences over 25 words (split them): 1',
    'Paragraphs over 4 sentences: 1',
    'List items and table cells over 2 sentences: 1',
    'Repeated passages (8 or more words, said more than once): 1',
    'Possible pull-request history: 3',
    'Rule IDs that may lack a meaning at first mention: 3',
    'Abbreviations not spelled out at first use (skip those every reader knows): 1',
    'Wordy phrases: 1',
    'Passive voice (check that the reader learns who acts): 1',
  ]) assert.ok(result.out.includes(heading), `missing "${heading}" in:\n${result.out}`);
  assert.match(result.out, /commit hash\? 9f3c2ab/);
});

test('reports a section the template lacks and one it has that is missing', async () => {
  const { partial } = await files({
    partial: CLEAN.replace('## Context', '## Summary\n\nWe stay on 2.x for now.\n\n## Context').replace(/## Related[\s\S]*$/, ''),
  });
  const result = await check([partial]);
  assert.match(result.out, /Sections: <- not in the template of appendix D: Summary; missing: Related\n/);
});

const LITHUANIAN = `# ADR-0003: Mokėjimų biblioteka lieka 2.x

**Data:** 2026-12-01
**Statusas:** Siūlomas

## Kontekstas

Svetainė priima mokėjimus per mokėjimų biblioteką. Žinome, kad jos 3 versijai reikia nebepalaikomo paketo. Šis paketas nebegauna saugumo pataisymų.

## Sprendimas

Atnaujinsime biblioteką iki 2.9 ir liksime 2.x linijoje.

## Pasekmės

### Teigiamos
- Ištaisomos žinomos saugumo spragos.

## Svarstytos alternatyvos

| Alternatyva | Kodėl atmesta |
|---|---|
| 3 versija | Jai reikia nebepalaikomo paketo. |

## Susiję

- Užduotis: PAY-12
`;

test('checks Lithuanian headings and sentences that start with a Lithuanian letter', async () => {
  const { lt, partial } = await files({
    lt: LITHUANIAN,
    partial: LITHUANIAN.replace(/## Pasekmės[\s\S]*?(?=## Svarstytos)/, '').replace(/## Susiję[\s\S]*$/, ''),
  });
  const full = await check([lt]);
  assert.match(full.out, /Sections: as in the template of appendix D\n/);
  assert.match(full.out, /Context: 3 sentences, \d+ words\n/);
  const result = await check([partial]);
  assert.match(result.out, /Sections: <- missing: Consequences, Related\n/);
});

test('compares every ADR with the template, however few of its headings it has', async () => {
  const { twoSections, otherHeadings } = await files({
    twoSections: CLEAN.replace(/## Consequences[\s\S]*$/, ''),
    otherHeadings: '# ADR-0004: Cache\n\n## Background\n\nWe need a cache. It must be fast.\n\n## Outcome\n\nWe will use Redis.\n',
  });
  const two = await check([twoSections]);
  assert.match(two.out, /Sections: <- missing: Consequences, Alternatives Considered, Related\n/);
  const other = await check([otherHeadings]);
  assert.match(other.out, /Sections: <- not in the template of appendix D: Background, Outcome; missing: Context, Decision, Consequences, Alternatives Considered, Related \(the checker knows/);
});

test('an ADR without headings misses every template section', async () => {
  const { bare } = await files({ bare: '# ADR-0005: Cache\n\nWe will use Redis. It is fast and simple.\n' });
  const result = await check([bare]);
  assert.match(result.out, /Sections: <- none found; missing: Context, Decision, Consequences, Alternatives Considered, Related\n/);
  assert.match(result.out, /Context: missing\n/);
});

test('appendix D\'s example passes the section and abbreviation checks', async () => {
  const { files: skillFiles } = await loadSkillFiles(fileURLToPath(new URL('../../../docs/', import.meta.url)));
  const example = skillFiles.find((f) => f.skill === 'dev-standard-adr' && f.path === 'templates/adr-example.md');
  const { adr } = await files({ adr: example.content });
  const [report] = JSON.parse((await check(['--json', adr])).out).adrs;
  assert.deepEqual([report.extra_sections, report.missing_sections], [[], []]);
  assert.deepEqual(report.abbreviations.filter((a) => !a.spelled_out_at_first_use), []);
});

test('--json reports every measurement, the original included', async () => {
  const { clean, messy } = await files({ clean: CLEAN, messy: MESSY });
  const result = await check(['--json', messy, '--original', clean]);
  assert.equal(result.code, 0, result.out);
  const { adrs, original } = JSON.parse(result.out);
  assert.equal(adrs.length, 1);
  assert.deepEqual(adrs[0].extra_sections, ['Summary']);
  assert.equal(adrs[0].max_sentence_words, 38);
  assert.deepEqual(adrs[0].rule_ids.map((r) => [r.id, r.explained_heuristic]), [
    ['VER-PKG-P14', false], ['CODE-VCS-R05a', false], ['OPS-K8S-P01', false],
  ]);
  assert.deepEqual(adrs[0].abbreviations.map((a) => [a.abbreviation, a.spelled_out_at_first_use]), [['CSP', false]]);
  assert.deepEqual([original.extra_sections, original.missing_sections, original.context_sentences], [[], [], 3]);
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
