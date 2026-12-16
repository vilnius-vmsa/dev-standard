---
name: dev-standard-adr
description: "Writes and revises Architecture Decision Records (ADRs, architecture decisions, decision records) that a newcomer can read: a short summary first, decisions and their reasons instead of logs and evidence, each fact said once, the end state instead of the pull request's history, every dev-standard rule ID explained in a few words, and plain language. Use it whenever the user asks to write, draft, rewrite, shorten, simplify, clean up or check an ADR or a file under docs/adr/, or when a reviewer says an ADR is too long, repetitive or hard to follow, or asks whether a change needs an ADR at all, even if the request does not say 'ADR'. For now it covers ADRs only, not other documentation."
argument-hint: "[path of the ADR to revise, or what the new ADR decides]"
---

<!-- Installed by the dev-standard sync from vilnius-vmsa/dev-standard. The next sync overwrites edits here. -->

# Vilnius dev standard: ADRs

An ADR (architecture decision record) tells a future reader what the team decided, why, what it costs and what it
rejected. That reader is often new to the project or not a developer: a newcomer, a reviewer from another team, a
manager, an auditor. Write for that reader. The pull request, its commits and the task keep everything else.

Scope for now: ADRs only, new or existing. Do not use it for other documents.

## The six rules

### 1. Record decisions, not logs or evidence

Readers come to an ADR to learn what was decided and why. Measurements, test results and step-by-step procedures
bury the decision, go stale, and already live in the pull request. The dev standard recommends the same: keep an
ADR short, clear and focused on the essence of the decision (DOC-ADR-R02).

- **Keep:** the decision; the facts that drove it, stated so that they stay true; consequences that matter to people
  (security, users, cost, upkeep, deadlines); risks with their mitigation; rejected options with their reason.
- **Move out:** measurements and counts (sizes, bytes, package counts, audit tables), test and verification results,
  command sequences, effort estimates, per-package version lists beyond the versions decided, release dates and
  authors of dependencies, and the dates on which something was measured. They belong in the PR description, which
  the standard expects to say how the change was verified (CODE-VCS-P21), in the commit messages, or in a linked
  report. The Related section links the PR.
- **Test each sentence:** if it disappeared, would a reader misunderstand a decision, a reason, a cost or a risk?
  If not, it is evidence: move it out.
- **Numbers:** keep one only when readers need it to judge the decision or its cost, such as a deadline, a chosen
  version or a cost users will feel, and round it: "about 4 KB more script per page", not "3,712 bytes gzip".
- **Evidence the decision rests on:** one sentence and a link, such as "A trial on a copy of the site found no
  visible change (PR #12)." The ADR must still make sense without the link.
- **Procedures and mitigations:** say what will be done, and by whom or by when, in one sentence. The steps, commands
  and variable lists belong in the PR description or a runbook. A procedure stays only when it is the decision
  itself, and then as one sentence with a link.
- **Items in tables and lists** (held-back updates, risks, rejected options) get one short sentence each, two at
  most.
- **Shorten without changing what a sentence claims.** Keep the words that limit it, such as "only", "on the server",
  "of the form fields" or "by default": a shorter claim must still be true.

For example, instead of "Compared with the previous build: the same lint, test and build results; 88 of 88
screenshots identical; 4,027 bytes less script", the ADR says nothing, or, if readers need the effect, "Pages look and
work as before."

### 2. Say each fact once

Repeats make an ADR long, and copies drift apart until they disagree.

- Give each fact one home: the situation in Context, what you will do in Decision, what follows in Consequences, what
  you rejected and why in Alternatives Considered.
- The summary is the only place that repeats the body. In the body, each date, version, reason and rule appears
  once. A table row and a risk about the same thing become one item.
- Point back to another section only where a reader needs it ("see Risks"). A text full of "(Context)" and
  "(Decision 3)" reads as badly as one full of repeats.
- No boilerplate repeated item by item, such as the same verification sentence under every decision. Several items
  that share it become one sentence, a list or a table.
- When AGENTS.md, a subsystem doc or another ADR already states a fact or a working rule, link to it instead of
  restating it, as the standard recommends (DOC-GEN-R03: link to the primary source instead of duplicating content).
  If the copies disagree, tell the user; do not fix other documents unless asked.
- Before you finish, read the ADR once looking only for the same point made twice.

### 3. Open with a short summary

Many readers stop after the first paragraph. The summary must stand on its own.

- Put `## Summary` first, right after the Date and Status lines.
- Two to four sentences, at most about 80 words, no list. Bottom line first: what was decided, the main reason, the
  main cost or trade-off, and, for a deferral, when it will be looked at again. Name the main rejected option when it
  explains the choice.
- Each decision that the summary names comes with its reason. A decision whose reason does not fit stays in the
  body.
- Write it for a manager: no rule IDs, version ranges or code names unless the decision is about them, and then
  explained.
- Do not repeat it in the first paragraph of Context. Write it last, once the body is settled, so that it matches.

For example: "We keep the payment library on its 2.x line and update it to 2.9, which fixes its known security
problems. Version 3 needs a helper package that no longer gets security fixes. The update changes nothing visible to
users; moving to 3.x waits for a release without that package."

The dev standard's ADR template (appendix D) has no Summary, and DOC-ADR-R01 recommends one ADR template for the
whole organisation. The Summary is this skill's one addition to that template.

### 4. Describe the end state, not the pull request's history

The ADR is read after the merge. Readers need what is true then, not a replay of how the pull request got there.

- Write about the state after the merge, in the present tense: "The site uses X 1.9." Decision keeps the
  template's "We will".
- Give final versions and final choices. Numbers, if any stay, describe the final state.
- An option that the pull request tried and dropped becomes one row in Alternatives Considered, with the reason. It
  is not a story in Context or Decision ("the first commit used 2.0; after the review the last commit moved to
  1.9").
- Organise by decision, not by commit. Leave out commit hashes, review rounds and "each commit adds its details to
  this record": git history and the pull request keep that.
- Keep the Date line: it is when the decision was made. Leave out the dates of measurements.

How far you may rewrite depends on whether the ADR is merged. The Status line does not tell you, because some teams
leave merged ADRs as Proposed. Check whether the file exists on the branch the pull request targets, for example
`git ls-tree -r --name-only origin/<base> -- docs/adr/`.

- **Not merged** (a draft in an open pull request): rewrite it freely to its end state.
- **Merged:** the decision is on record. You may add the summary and the rule meanings, shorten, and make the
  wording plainer, but keep every decision as it is and keep the supersession notes in Status. When the decision
  itself changes, do not rewrite it: write a new ADR that supersedes it, as DOC-ADR-P04 requires (a changed
  decision gets a new ADR that links to the old one), and ask the user first.

### 5. Explain every dev-standard rule ID

An ID such as VER-PKG-P14 means nothing to a newcomer, and readers should not have to look each one up.

- At the first mention of each rule ID, give its meaning in a few words. Meaning first, ID in brackets, reads best:
  "every pull request is reviewed by at least one other team member (CODE-REV-P01)". Later mentions may use the ID
  alone.
- Take the meaning from the rule's own text, never from memory:
  1. Dev-standard repositories list the rules that tools can check in
     `.github/instructions/dev-standard-*.instructions.md`, one line per rule: `**ID** (section): text.` and a link to
     the rule.
  2. Otherwise read the rules page, `https://vilnius-vmsa.github.io/dev-standard/rules#<id in lower case>`.
  3. Rules that need human judgement or concern process, such as DOC-ADR-R02, are on neither. Find them in the
     standard's chapter for their area, by section number; that text is in Lithuanian and binding, so translate it
     faithfully.
  4. If you still cannot find a rule, keep the ID, tell the user, and never guess a meaning.
- Shorten without changing the meaning or its strength: an ID with `-P` is mandatory ("requires", "forbids"), one
  with `-R` is a recommendation ("recommends", "prefers").
- Link the ID at its first mention, when the repository's docs link to external pages: to its entry on the rules
  page, or, for a rule that is not there, to its chapter section.
- When the ADR records a deviation from a rule, say which rule and what it means, what the team does instead, why,
  and what limits the risk or when the deviation ends.

### 6. Write for newcomers and non-specialists

Assume a reader who knows what software is but not this project, and a manager who reads only the summary and the
first lines of each section. The standard asks for documentation that a third party can follow without the author
(DOC-GEN-P04) and that is easy to follow for a new team member (DOC-FMT-P05).

- Explain each library, tool, service or project term at its first mention, in a few words: "axios, the library that
  sends the site's HTTP requests". If the project glossary (`docs/glossary.md`) defines it, link there instead. Use
  one term for each thing throughout, the glossary's term where there is one.
- Project names count as terms too. Introduce the dev standard once ("the Vilnius dev standard, the municipality's
  rules for software development"). Say what a repository file is the first time ("AGENTS.md, the repository's
  instructions for developers and coding agents"). Say which forms "the forms" are, what "the task" asked, and what
  "the planned rewrite" is.
- Spell out abbreviations at their first use, unless every reader knows them (URL, PDF), and spell out the project's
  own abbreviations even when the team never does. If an abbreviation would appear only once, write the words
  instead.
- One idea per sentence. Aim for 15 to 20 words on average, and split sentences over 25 words unless a list or a
  code name makes them longer.
- Paragraphs of three to five sentences, with the point in the first one.
- Use the active voice and name who does what: "We update", "The build loads".
- Say why something matters (security, users, cost, deadlines, effort) before how it works.
- Keep code names in backticks, and say what they do the first time: "`allowAbsoluteUrls: false`, an axios setting
  that keeps requests on the configured server".
- Plain does not mean vague. Keep exact versions, paths and names where readers need them to act or check.
- Use lists and tables for parallel items; avoid lists nested more than one level.
- Leave out internal shorthand: bare commit hashes, ticket numbers without a word on what they are, nicknames.
- Write in the language of the repository's other docs (DOC-GEN-P05: one documentation language, chosen when the
  project starts).

## Structure

Use the repository's ADR template and follow its existing ADRs (in dev-standard repositories:
`.agents/skills/dev-standard-docs/templates/adr.md`, appendix D of the standard), with the Summary added. Without a
template, use this one:

```markdown
# ADR-NNNN: <the decision, as a short phrase>

**Date:** YYYY-MM-DD
**Status:** Proposed | Accepted | Deprecated | Superseded by ADR-XXXX

## Summary

<Two to four sentences: what was decided, the main reason, the main cost, when it is looked at again.>

## Context

<The problem and the forces behind the decision: only what a reader needs to understand it.>

## Decision

We will:

1. <one decision per item, specific: versions, names, scope, and the deadline if the team commits to one>

## Consequences

### Positive
### Negative
### Risks

<Each risk with its mitigation.>

## Alternatives Considered

| Alternative | Why it was rejected |
|---|---|

## Related

- PR/MR:
- Task:
- Supersedes:
- Related ADRs:
```

## How to work

### First: one decision that needs a record

A record that holds several decisions cannot be short or clear: the reader has to work out which reason belongs to
which decision, and the summary cannot cover them all. A change with no decision behind it needs no record at all.

- The dev standard requires an ADR when the team chooses or changes a core technology, an architecture style or an
  integration model, makes a significant trade-off, or deviates from the standard (DOC-ADR-P01). The repository may
  add cases of its own in its documentation rules, such as a record for every deliberate deferral.
- Name the decision in one sentence. If that sentence needs "and" to join choices that could each be made, accepted or
  reversed on their own, for reasons of their own, the text holds several decisions.
- Keep together what belongs together: a decision and the choices that exist only because of it, such as how it is
  delivered. Choices of one kind, such as a list of updates held back, can share one record.
- When a draft holds several decisions, keep the main one and move each other decision, or each group of one kind,
  into a new ADR of its own: the next free number, the same structure and the same six rules, with links both ways
  under Related ADRs. Say in your reply what you split off and why.
- Do not split a merged ADR (rule 4). Tell the user what could be split.
- A change that meets none of these cases, such as a routine version update with no trade-off, needs no ADR: say so
  instead of writing one. When a reviewer or the user asks whether an ADR is needed, answer in one or two sentences
  with the case the decision meets, or say that it meets none.

### Revise an ADR

1. Read the ADR, the documents it links to, and the repository's documentation rules (`AGENTS.md`, `CONTRIBUTING.md`
   or the like). Check whether it is merged (rule 4).
2. List every decision, deferral, consequence, risk and rejected alternative in it, one line each. This list is your
   contract: each item stays in the new text or in an ADR split from it, possibly merged with another, or your reply
   names it as removed and says why. Then decide what the record holds: one decision, or a split (see above).
3. Sort the passages: keep (decision, reason, consequence, risk, alternative), move out (evidence, history), merge
   (repeats), link (facts that another document holds).
4. Rewrite: Decision first, then Context with only what the decisions need, Consequences, Alternatives Considered and
   Related. Write the Summary last and put it first.
5. Run the checks below, then compare the result with your list from step 2.

### Write a new ADR

1. Collect the decision, the forces behind it, the options considered, the consequences, and the pull request and
   task. Read the notes, pull request or discussion the user points to. Ask for what is missing; do not invent
   reasons or alternatives. Check that it is one decision that needs a record (see above).
2. Take the next free number in `docs/adr/`, Status Proposed, today's date.
3. Write it from the structure above, then run the checks.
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

It reports the length, the summary, sentences over 25 words, long paragraphs and table cells, repeated passages,
history words, rule IDs without a meaning, abbreviations never spelled out, wordy phrases, passive voice and
sentences that open with the same word. Its findings are hints, not targets: fix the real problems, leave false
alarms alone, and never trade a clear sentence for a better number.

- The summary comes first, has two to four sentences, and a reader who stops there knows what was decided and why.
- No logs, measurements, estimates or procedures are left; every sentence passes the test of rule 1.
- Each fact appears once in the body; each date, version and rule has one home; facts that other documents hold are
  links.
- The text describes the final state, in the present tense, organised by decision; dropped options appear only under
  Alternatives Considered.
- Every rule ID has its meaning at its first mention, taken from the rule's text, with the right strength.
- A newcomer can follow it. Every name a newcomer meets (a library, tool, file, service, project part, task or
  document) is explained or linked at its first mention; sentences are short; impact comes before mechanism.
- No claim became broader or narrower when you shortened it.
- Length: most ADRs need one or two pages, about 600 to 1,200 words. If yours is longer, look again for evidence,
  history and repeats, and cut each table item to its decision and reason. If what remains is several decisions,
  split them (see "First: one decision that needs a record").
- The repository's conventions hold: code referred to by path and symbol, never by line number; existing tables not
  re-aligned; links that resolve; the docs checker passes, where the repository has one
  (`python3 .agents/skills/dev-standard-docs/check-docs.py` in dev-standard repositories).
- No new claim crept in. Each version, date and number matches its source, and a fact you know only from the
  conversation or from memory is confirmed with the user or named in your reply. A fact you corrected is checked
  against the code (in dev-standard repositories the `dev-standard-docs` skill's rules for claims apply).
- **Fresh-reader pass.** The author cannot see their own gaps: in tests, most drafts still had several names that a
  newcomer could not place. Where you can start a subagent, give a fresh one only the finished ADR and ask
  for (1) what was decided and why, judged from the Summary alone; (2) every term, name or abbreviation it did not
  understand; (3) every passage it had to read twice. Explain or link each term it lists, rewrite those passages,
  and correct the Summary if the reader's answer is wrong. Without subagents, reread the ADR top to bottom as that
  reader and make the same list yourself.

## Your reply

- What changed, with the size before and after (lines and words).
- The evidence and history you took out, grouped, each with where it belongs: the PR description, a commit message,
  a report. Do not move it there yourself unless the user asks.
- For a merged ADR: that its decisions are unchanged.
- Anything you could not confirm: a rule you could not find, a fact you could not check.

## Working with the dev-standard-docs skill

In dev-standard repositories, `dev-standard-docs` also covers ADRs: it decides which documents a change must update
and requires every claim to be checked against the code. This skill decides how an ADR reads. Use both: check facts
by its rules, write by these.
