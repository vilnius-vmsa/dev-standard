---
name: dev-standard-adr
description: "Writes and revises Architecture Decision Records (ADRs, architecture decisions, decision records) as short as the example in appendix D of the dev standard: the appendix's template, every point in one or two sentences, decisions and their reasons instead of logs and evidence, each fact said once, the end state instead of the pull request's history, every dev-standard rule ID explained in a few words, and plain language a newcomer can follow. Use it whenever the user asks to write, draft, rewrite, shorten, simplify, clean up or check an ADR or a file under docs/adr/, or when a reviewer says an ADR is too long, repetitive or hard to follow, or asks whether a change needs an ADR at all, even if the request does not say 'ADR'. For now it covers ADRs only, not other documentation."
argument-hint: "[path of the ADR to revise, or what the new ADR decides]"
---

<!-- Installed by the dev-standard sync from vilnius-vmsa/dev-standard. The next sync overwrites edits here. -->

# Vilnius dev standard: ADRs

An ADR (architecture decision record) tells a future reader what the team decided, why, what it costs and what it
rejected, in about a page or less. That reader is often new to the project or not a developer: a newcomer, a reviewer
from another team, a manager, an auditor. The pull request, its commits and the task keep everything else.

Appendix D of the standard sets the form and the measure. Before you write, read both:

- the template: `.agents/skills/dev-standard-docs/templates/adr.md`;
- the example, an ADR of about 200 words: [adr-example.md](templates/adr-example.md).

Both come from appendix D: https://vilnius-vmsa.github.io/dev-standard/priedai/adr-sablonas. Match the example's
length and level of detail: each point is said in one or two sentences, without going into details.

Scope for now: ADRs only, new or existing. Do not use it for other documents.

## The six rules

### 1. Record decisions, not logs or evidence

Readers come to an ADR to learn what was decided and why. Measurements, test results and step-by-step procedures
bury the decision, go stale, and already live in the pull request. The dev standard recommends the same: keep an
ADR short, clear and focused on the essence of the decision (DOC-ADR-R02).

- **Keep:** the decision; the facts that drove it, stated so that they stay true; consequences that matter to people
  (security, users, cost, upkeep, deadlines); risks with their mitigation; rejected options with their reason.
- **Move out:** measurements and counts, test and verification results, command sequences, how something works
  inside, effort estimates, version lists beyond the versions decided, release dates and authors of dependencies, and
  the dates of measurements. They belong in the PR description, which the standard expects to say how the change was
  verified (CODE-VCS-P21), in the commit messages, in the docs of the code, or in a linked report.
- **Test each sentence:** if it disappeared, would a reader misunderstand a decision, a reason, a cost or a risk?
  If not, move it out.
- **Numbers:** keep one only when readers need it to judge the decision, such as a deadline, a chosen version or a
  cost users will feel, and round it: "about 4 KB more script per page", not "3,712 bytes gzip".
- **Procedures and mitigations:** say what will be done, and by whom or by when, in one sentence. The steps belong in
  the PR description or a runbook.
- **Shorten without changing what a sentence claims.** Keep the words that limit it, such as "only", "on the server"
  or "by default": a shorter claim must still be true.

For example, instead of "Compared with the previous build: the same lint, test and build results; 88 of 88
screenshots identical; 4,027 bytes less script", the ADR says nothing, or, if readers need the effect, "Pages look and
work as before."

### 2. Say each fact once

Repeats make an ADR long, and copies drift apart until they disagree.

- Give each fact one home: the situation in Context, what you will do in Decision, what follows in Consequences, what
  you rejected and why in Alternatives Considered. A table row and a risk about the same thing become one item.
- Point back to another section only where a reader needs it ("see Risks").
- No boilerplate repeated item by item. Several items that share a sentence become one item.
- When AGENTS.md, a subsystem doc or another ADR already states a fact or a working rule, link to it instead of
  restating it (DOC-GEN-R03: link to the primary source instead of duplicating content). If the copies disagree, tell
  the user; do not fix other documents unless asked.

### 3. Keep it as short as the example

The example in appendix D says the whole decision in about 200 words: three sentences of Context, one of Decision, a
line for each consequence, risk and rejected option. Readers stop early, so every point has to be complete in one or
two sentences.

- **Context:** two to four sentences. The first says what had to be decided and why; the others give the forces and
  constraints. Context and the first sentence of Decision are what a reader who stops early takes away, so they must
  stand on their own. Add no Summary section: the template has none, and the standard recommends one ADR template
  for the whole organisation (DOC-ADR-R01).
- **Decision:** start with "We will", as the template asks, and be specific: versions, names, scope, the deadline if
  the team commits to one. One or two sentences per decision; a decision with several parts gets a short list.
- **Consequences, risks and alternatives:** one line each, two sentences at most. A risk carries its mitigation in the
  same line: "(low risk; mitigation: monitor the search latency)".
- **Details:** leave out how a change works and how it was done. If a reader needs them, link the doc or the pull
  request that has them.
- **Length:** most ADRs need 200 to 500 words. More parts mean more items, not longer ones. Above about 500 words,
  look for evidence, history and repeats, or a second decision.

For example, instead of "With `HTTP_PROXY`, axios 0.36.0 sends each request whole to the proxy, as 0.27.2 does: https
requests too, so the proxy, not the server, makes the https connection and sees the URL, the headers and the body.
It also follows `ALL_PROXY`, npm's proxy variables and more `NO_PROXY` forms", write: "axios now also reads
`ALL_PROXY` and more proxy settings (mitigation: check the production proxy variables before the deployment)."

### 4. Describe the end state, not the pull request's history

The ADR is read after the merge. Readers need what is true then, not a replay of how the pull request got there.

- Write about the state after the merge: final versions and final choices. Decision keeps the template's "We will".
- An option that the pull request tried and dropped becomes one row in Alternatives Considered, with the reason.
- Organise by decision, not by commit. Leave out commit hashes, review rounds and what changed between commits.
- Keep the Date line: it is when the decision was made.

How far you may rewrite depends on whether the ADR is merged. The Status line does not tell you, because some teams
leave merged ADRs as Proposed. Check whether the file exists on the branch the pull request targets, for example
`git ls-tree -r --name-only origin/<base> -- docs/adr/`.

- **Not merged** (a draft in an open pull request): rewrite it freely to its end state.
- **Merged:** the decision is on record. You may shorten it, add the rule meanings and make the wording plainer, but
  keep every decision as it is and keep the supersession notes in Status. When the decision itself changes, do not
  rewrite it: write a new ADR that supersedes it, as DOC-ADR-P04 requires (a changed decision gets a new ADR that
  links to the old one), and ask the user first.

### 5. Explain every dev-standard rule ID

An ID such as VER-PKG-P14 means nothing to a newcomer, and readers should not have to look each one up.

- At the first mention of each rule ID, give its meaning in a few words, meaning first and ID in brackets: "every
  pull request is reviewed by at least one other team member (CODE-REV-P01)". Later mentions may use the ID alone.
- Take the meaning from the rule's own text, never from memory:
  1. Dev-standard repositories list the rules that tools can check in
     `.github/instructions/dev-standard-*.instructions.md`, one line per rule: `**ID** (section): text.` and a link to
     the rule.
  2. Otherwise read the rules page, `https://vilnius-vmsa.github.io/dev-standard/rules#<id in lower case>`.
  3. Rules that need human judgement or concern process, such as DOC-ADR-R02, are on neither. Find them in the
     standard's chapter for their area, by section number; that text is in Lithuanian and binding, so translate it
     faithfully.
  4. If you still cannot find a rule, keep the ID, tell the user, and never guess a meaning.
- Keep the strength: an ID with `-P` is mandatory ("requires", "forbids"), one with `-R` a recommendation
  ("recommends", "prefers").
- When the ADR records a deviation from a rule, say in one or two sentences which rule, what the team does instead,
  why, and when the deviation ends.

### 6. Write for newcomers and non-specialists

Assume a reader who knows what software is but not this project. The standard asks for documentation that a third
party can follow without the author (DOC-GEN-P04) and that is easy to follow for a new team member (DOC-FMT-P05).

- Name a library, tool or project part by what it is for, inside the sentence that needs it, as the example does:
  "the PostGIS extension for GIS data". Do not add a sentence only to explain a name. If the project glossary
  (`docs/glossary.md`) defines it, link there. Use one term for each thing throughout.
- Spell out the project's own abbreviations at their first use. Common technical ones (URL, GIS, LTS) may stay.
- One idea per sentence. Aim for 10 to 20 words on average, and split sentences over 25 words.
- Use the active voice and name who does what: "We update", "The build loads".
- Plain does not mean vague. Keep exact versions, paths and names where readers need them to act or check.
- Leave out internal shorthand: bare commit hashes, ticket numbers without a word on what they are, nicknames.
- Write in the language of the repository's other docs (DOC-GEN-P05: one documentation language, chosen when the
  project starts). Appendix D allows translating the headings when the docs are in Lithuanian.

## Structure

Use appendix D's template as it is: Date and Status, then Context, Decision, Consequences (Positive, Negative,
Risks), Alternatives Considered and Related. Add no sections and leave none out; write "None" under a heading that
has nothing. Follow the repository's existing ADRs where they agree with the template.

## How to work

### First: one decision that needs a record

A record that holds several decisions cannot be short or clear: the reader has to work out which reason belongs to
which decision. A change with no decision behind it needs no record at all.

- The dev standard requires an ADR when the team chooses or changes a core technology, an architecture style or an
  integration model, makes a significant trade-off, or deviates from the standard (DOC-ADR-P01). The repository may
  add cases of its own in its documentation rules, such as a record for every deliberate deferral.
- Name the decision in one sentence. If that sentence needs "and" to join choices that could each be made, accepted or
  reversed on their own, for reasons of their own, the text holds several decisions.
- Keep together a decision and the choices that exist only because of it, such as how it is delivered. Choices of
  one kind, such as a list of updates held back, can share one record.
- When a draft holds several decisions, keep the main one and move each other decision, or each group of one kind,
  into a new ADR of its own: the next free number, the same template, with links both ways under Related. Say in your
  reply what you split off and why.
- Do not split a merged ADR (rule 4). Tell the user what could be split.
- A change that meets none of these cases, such as a routine version update with no trade-off, needs no ADR: say so
  instead of writing one. When a reviewer or the user asks whether an ADR is needed, answer in one or two sentences
  with the case the decision meets, or say that it meets none.

### Revise an ADR

1. Read the ADR, the template and the example (see the top), the documents the ADR links to, and the repository's
   documentation rules (`AGENTS.md`, `CONTRIBUTING.md` or the like). Check whether it is merged (rule 4).
2. List every decision, deferral, consequence, risk and rejected alternative in it, one line each. This list is your
   contract: each item stays in the new text or in an ADR split from it, possibly merged with another, or your reply
   names it as removed and says why. Then decide what the record holds: one decision, or a split (see above).
3. Write each item of the list in one or two sentences, in the template's sections. Everything else is evidence,
   history, detail or a repeat: move it out or link it.
4. Run the checks below, then compare the result with your list from step 2.

### Write a new ADR

1. Collect the decision, the forces behind it, the options considered, the consequences, and the pull request and
   task. Read the notes, pull request or discussion the user points to. Ask for what is missing; do not invent
   reasons or alternatives. Check that it is one decision that needs a record (see above).
2. Take the next free number in `docs/adr/`, Status Proposed, today's date.
3. Write it from the template, at the example's length, then run the checks.
4. Add it where the repository lists its ADRs (in dev-standard repositories, the index in `docs/README.md`).

### Check an ADR without changing it

When the user only asks whether an ADR follows these rules, run the checks and report each problem on one line,
with a short quote and the rule number. Change nothing.

## Checks before you finish

Run the checker on every ADR file you wrote, and fix what it finds before the checks below. The path is where the
dev-standard sync installs this skill; elsewhere, run `scripts/check_adr.py` from this skill's folder.

```bash
python3 .agents/skills/dev-standard-adr/scripts/check_adr.py <ADR file> [<more ADR files>] [--original <the text you started from>]
```

It reports the length, sections that the template does not have, sentences over 25 words, paragraphs, list items
and table cells over their size, repeated passages, history words, rule IDs without a meaning, abbreviations never
spelled out, wordy phrases and passive voice. Its findings are hints, not targets: fix the real problems, leave false
alarms alone, and never trade a clear sentence for a better number.

- The ADR has the template's sections and no others, and is close to the example's length: 200 to 500 words for most.
- Each point is one or two sentences: Context two to four. A reader who stops after Context and the first sentence of
  Decision knows what was decided and why.
- No logs, measurements, estimates, procedures or inner workings are left; every sentence passes the test of rule 1.
- Each fact appears once; facts that other documents hold are links.
- The text describes the final state, organised by decision; dropped options appear only under Alternatives
  Considered.
- Every rule ID has its meaning at its first mention, taken from the rule's text, with the right strength.
- A newcomer can follow it: every name is said by what it is for, or linked; sentences are short.
- No claim became broader or narrower when you shortened it, and no new claim crept in. Each version, date and
  number matches its source; a fact you know only from the conversation is confirmed with the user or named in your
  reply.
- The repository's conventions hold: code referred to by path and symbol, never by line number; existing tables not
  re-aligned; links that resolve; the docs checker passes, where the repository has one
  (`python3 .agents/skills/dev-standard-docs/check-docs.py` in dev-standard repositories).
- **Fresh-reader pass.** The author cannot see their own gaps. Where you can start a subagent, give a fresh one only
  the finished ADR and ask for (1) what was decided and why, judged from Context and the first sentence of Decision
  alone; (2) every name or abbreviation it did not understand; (3) every passage it had to read twice. Fix what it
  lists without making the ADR longer than it needs to be. Without subagents, reread the ADR as that reader and make
  the same list yourself.

## Your reply

- What changed, with the size before and after (lines and words).
- What you took out, grouped, each with where it belongs: the PR description, a commit message, a doc, a report. Do
  not move it there yourself unless the user asks.
- For a merged ADR: that its decisions are unchanged.
- Anything you could not confirm: a rule you could not find, a fact you could not check.

## Working with the dev-standard-docs skill

In dev-standard repositories, `dev-standard-docs` also covers ADRs: it decides which documents a change must update
and requires every claim to be checked against the code. This skill decides how an ADR reads. Use both: check facts
by its rules, write by these.
