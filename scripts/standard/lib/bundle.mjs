import { toPlainText } from './markdown.mjs';
import { sectionOf } from './references.mjs';

const REPO = 'vilnius-vmsa/dev-standard';

export const ruleUrl = (siteUrl, id) => `${siteUrl}/rules#${id.toLowerCase()}`;

const notice = (version) =>
  `<!-- GENERATED from ${REPO} ${version}. Do not edit: the next sync overwrites this file. ` +
  `To change a rule, propose a change to the standard: https://github.com/${REPO} -->`;

function ruleLine(rule, siteUrl) {
  const section = sectionOf(rule.heading);
  return `- **${rule.id}**${section ? ` (${section})` : ''}: ${rule.en} ([rule](${ruleUrl(siteUrl, rule.id)}))`;
}

function ruleSections(rules, siteUrl) {
  const lines = [];
  for (const [title, level] of [['MUST (IDs with -P)', 'P'], ['SHOULD (IDs with -R)', 'R']]) {
    const matching = rules.filter((r) => r.level === level);
    if (matching.length) lines.push(`## ${title}`, '', ...matching.map((r) => ruleLine(r, siteUrl)), '');
  }
  return lines;
}

function instructionsFile(stack, info, rules, version, siteUrl, reviewMethod, notes) {
  return [
    '---',
    `applyTo: "${info.applyTo}"`,
    '---',
    '',
    notice(version),
    '',
    `# Vilnius dev standard: ${info.description} (${version})`,
    '',
    'English, non-binding summary of the Lithuanian standard; the Lithuanian text behind each link is binding.',
    '',
    ...(stack === 'all'
      ? [reviewMethod.trimEnd(), '']
      : ['Review method and severity labels: see `dev-standard-all.instructions.md`.', '']),
    ...(notes ? [notes.trimEnd(), ''] : []),
    ...(info.implies?.length
      ? [`This stack builds on ${info.implies.join(', ')}: also follow ${info.implies.map((s) => `\`dev-standard-${s}.instructions.md\``).join(', ')}.`, '']
      : []),
    ...(rules.length ? ruleSections(rules, siteUrl) : ['No rules are assigned to this stack in this version.', '']),
  ].join('\n');
}

// Raise when teams must re-paste the section; sync warns repositories whose AGENTS.md carries a lower number.
const AGENTS_SECTION_REVISION = 3;

const AGENTS_SNIPPET = `## Vilnius dev standard

<!-- dev-standard:agents-section ${AGENTS_SECTION_REVISION} -->
This repository follows the Vilnius City Municipality software development standard.
Before changing code, read the rules in \`.github/instructions/dev-standard-*.instructions.md\` whose \`applyTo\` matches the files you are changing, plus the repository's own \`dev-standard-local\` rules file in the same folder, if present. The \`dev-standard\` skill describes how to apply and review them. Cite rule IDs (for example \`CODE-SEC-P01\`) when you report violations.
When a change affects what the documentation describes, or when asked to write or check documentation, use the \`dev-standard-docs\` skill.
`;

// `skills`: the skills in standard/skills, name → (path inside the skill → content), copied unchanged.
// `prTemplate`: .github/pull_request_template.md, copied unchanged; sync installs it where a repository has none.
// `reviewNotes`: stack → review notes (standard/review-notes/<stack>.md), put at the top of that stack's file only,
// so a review reads them only when it changes a file the stack covers.
export function buildBundle({ rules, english, stacks, version, siteUrl, reviewMethod, skills = new Map(), prTemplate, reviewNotes = new Map() }) {
  const reviewable = rules
    .filter((r) => r.check === 'ai-reviewable')
    .map((r) => {
      const en = english[r.id]?.text?.trim();
      if (!en) throw new Error(`${r.id} is ai-reviewable but has no English text in standard/rules.en.yaml`);
      return { ...r, en };
    });

  const files = new Map();
  for (const [stack, info] of stacks) {
    const stackRules = reviewable.filter((r) => r.stacks.includes(stack));
    files.set(`instructions/dev-standard-${stack}.instructions.md`, instructionsFile(stack, info, stackRules, version, siteUrl, reviewMethod, reviewNotes.get(stack)));
  }
  for (const [name, skillFiles] of skills) {
    for (const [rel, content] of skillFiles) files.set(`skills/${name}/${rel}`, content);
  }
  files.set('agents-snippet.md', AGENTS_SNIPPET);
  if (prTemplate !== undefined) files.set('pull_request_template.md', prTemplate);
  files.set('rules.json', `${JSON.stringify({
    version,
    rules: reviewable.map((r) => ({
      id: r.id,
      level: r.level === 'P' ? 'MUST' : 'SHOULD',
      stacks: r.stacks,
      enforcedBy: r.enforcedBy,
      section: sectionOf(r.heading),
      en: r.en,
      lt: toPlainText(r.textLt.replace(/^[*-]\s+/gm, '')),
      url: ruleUrl(siteUrl, r.id),
      source: `${siteUrl}${r.route === '/' ? '/' : r.route}#${r.anchor}`,
    })),
  }, null, 2)}\n`);
  const implies = Object.fromEntries([...stacks].filter(([, info]) => info.implies?.length).map(([name, info]) => [name, info.implies]));
  const legacyIncludes = Object.fromEntries([...stacks].filter(([, info]) => info.legacyIncludes?.length).map(([name, info]) => [name, info.legacyIncludes]));
  files.set('manifest.json', `${JSON.stringify({ version, stacks: [...stacks.keys()], implies, ...(Object.keys(legacyIncludes).length ? { legacyIncludes } : {}), skills: [...skills.keys()], files: [...files.keys()].sort() }, null, 2)}\n`);
  return files;
}
