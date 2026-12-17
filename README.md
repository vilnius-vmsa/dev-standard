[Lietuvių](README.lt.md) | **English**

# Software Development Standard

The standard for software development, modification, deployment, and
maintenance of Vilnius City Municipality.

[![Latest release](https://img.shields.io/github/v/release/vilnius-vmsa/dev-standard?display_name=tag&sort=semver&label=release)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)
[![Tests](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/ci.pipeline.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/ci.pipeline.yml)
[![Deployment](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/cd.deploy.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/cd.deploy.yml)
[![CodeQL](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/codeql.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/codeql.yml)
[![Node.js 20 | 22+](https://img.shields.io/badge/Node.js-20%20%7C%2022%2B-339933?logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-2b5797?logo=creativecommons&logoColor=white)](LICENSE)

## Navigation

- [Published standard website](https://vilnius-vmsa.github.io/dev-standard/)
- [Download the latest PDF](https://github.com/vilnius-vmsa/dev-standard/releases/latest/download/dev-standard.pdf)
- **[→ Quick start](docs/00-greitas-startas.md)** – start here
- [DevOps CI/CD models](docs/priedai/devops-ci-cd-modeliai.md) – Docker, Compose and branch/tag deployment patterns
- [Contents](docs/index.md) – the complete standard
- [Changelog](changelog.md) – version history

## Who it applies to

- Internal municipal teams
- Municipal institutions
- External suppliers engaged through public procurement

For details, see [Chapter 2 – Purpose and scope of the standard](docs/02-paskirtis-ir-taikymo-sritis.md).

## Version

[![Latest release](https://img.shields.io/github/v/release/vilnius-vmsa/dev-standard?display_name=tag&sort=semver&label=release)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)
[![Release date](https://img.shields.io/github/release-date/vilnius-vmsa/dev-standard?label=released)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)

## Running locally

Node.js 20, or 22 and later, is required.

```bash
npm ci
npm run build
```

Run the dependency security check used by CI:

```bash
npm audit --audit-level=high
```

The command fails if it finds vulnerabilities with a `high` or `critical`
severity level.

A local build contains only `docs/`. To preview the version dropdown, copy the
earlier versions from the release tags first, and remove them again with
`--clean`. The copy includes every version the next deploy could list, and the
dropdown labels `docs/` as unreleased (`Neišleista`):

```bash
npm run versions:snapshot
npm run versions:snapshot -- --clean
```

## Rules for AI agents

Every `ai-reviewable` rule in `docs/` has a tag like
`<!-- CODE-SEC-P01 | ai-reviewable | stacks=all | enforced-by=ai -->` and an English sentence in
`standard/rules.en.yaml`. The Lithuanian text is binding; the English is what agents and Copilot review read.

When you add or change an `ai-reviewable` rule:

1. Add or update the tag (`stacks` from `standard/stacks.yaml`, `enforced-by` is `ai` or `tool:<name>`).
2. Write the English in `standard/rules.en.yaml`, then run `npm run rules:accept -- <RULE-ID>`.
   CI blocks the change while the English is missing or out of date.
3. `npm run rules:validate -- --strict` must pass.

How AI reviewers should review (severity labels, finding format, summary) is written once in
`standard/skills/dev-standard/review-method.md`. The release puts it at the top of `dev-standard-all.instructions.md`,
and the `dev-standard` skill ships it as a file next to `SKILL.md`, so Copilot pull request reviews and local agent
reviews use the same format. Review notes that matter only for one stack's files (the DevOps profile checks) are in
`standard/review-notes/<stack>.md`; the release puts each at the top of that stack's instructions file, so a review
reads them only when the change touches those files. `rules:validate` fails if either cites a rule ID or section number that does not exist.

Each release attaches `dev-standard-agent-bundle.zip` (Copilot instruction files, the `dev-standard`,
`dev-standard-docs` and `dev-standard-adr` skills, `AGENTS.md` snippet, PR template, `rules.json`). The English rule list is at `/rules` on the site.

Skills live in `standard/skills/<name>/` (`dev-standard`, `dev-standard-docs`, `dev-standard-adr`) and go into the bundle unchanged;
`rules:validate` checks their frontmatter, relative links, rule IDs, section numbers and links into the
published site. `dev-standard-docs` carries the documentation methodology of appendix G
(`docs/priedai/dokumentacijos-rengimo-metodika.md`) for agents, with templates and the `check-docs.py` link checker.
`dev-standard-adr` says how an ADR reads: appendix D's template, as short as its example (the bundle adds the
example to the skill), each point in one or two sentences, decisions and reasons instead of logs, each fact once,
rule IDs with their meaning, plain language; its `check_adr.py` reports length, extra and missing
sections (English or Lithuanian headings), long sentences and items, repeats and unexplained rule IDs.
A code block in `docs/` preceded by `<!-- skill-file: <skill>/templates/<file> -->` is copied into that skill when the
bundle is built, so the ADR and runbook templates in appendices D and F have one source.

The GitHub organization's Copilot custom instructions are set once by hand and only point to the rule files
(Copilot code review cannot follow links, and the field allows 4,000 characters):

> Repositories follow the VMS dev standard. Its rules are in `.github/instructions/dev-standard-*.instructions.md`;
> apply them. If they are missing, say so in the review summary.

### Using the standard in your repository

1. An org owner enables **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests** (once per org).
2. Commit `.github/workflows/dev-standard-sync.yml`:

   ```yaml
   name: Dev standard sync

   on:
     schedule:
       - cron: "0 6 * * 1"
     workflow_dispatch:
       inputs:
         stacks:
           description: "First setup or a stacks change: the full list, e.g. laravel,frontend,flow-branch,compose"
           required: false
         version:
           description: "latest or a release such as v1.3.1; empty keeps the pinned one"
           required: false

   permissions:
     contents: write
     pull-requests: write

   concurrency:
     group: dev-standard-sync
     cancel-in-progress: false

   jobs:
     sync:
       runs-on: ubuntu-latest
       steps:
         - uses: vilnius-vmsa/dev-standard/.github/actions/sync@main
           with:
             stacks: "${{ inputs.stacks }}"
             version: "${{ inputs.version }}"
   ```

3. Open **Actions → Dev standard sync → Run workflow** and enter your stacks (`php`, `laravel`, `symfony`,
   `frontend`, `mobile`, `db`, and the DevOps profiles: one release model, `flow-branch` or `flow-tag`, and one
   deployment method, `compose`, `compose-blue-green` or `k8s`; `all` and the common `infra` rules are included
   automatically; `docker` comes with every deployment method and is listed on its own only when the repository builds
   images but deploys with a method the standard does not describe). A stack that a newer release introduced (the DevOps profiles) can be listed only
   after moving to that release: run the workflow with `version` set to `latest`. A repository that has CI but deploys nothing lists `infra` alone: it gets
   only the common rules, and sync notes the missing profiles, which such a repository can ignore. Merge the pull request it opens.
4. Paste the section from the pull request's warning into your `AGENTS.md`, outside any block a tool generates (sync
   never edits it). Laravel Boost repositories also pin Claude Code's guidelines to `AGENTS.md` (CODE-AI-P12); the sync
   pull request shows how. When a release changes that section, the sync pull request warns again and shows the new version.

Sync pins the version in `.dev-standard/config.json`. The weekly run opens a pull request when a new release
exists; a manual run without input restores the pinned files; a manual run with `version` set to `latest` (or a
release such as `v1.3.1`) moves to that release now; a manual run with `stacks` changes the stacks (give the full list). This is the way to change stacks: while a sync
pull request is open, sync reads `.dev-standard/config.json` from that pull request's branch, so an edit of the
file on the default branch is ignored and reverted when the pull request is merged. Repositories
set up before the `version` input existed add it to their workflow to get the field.
Vendor repositories that must stay on their contract version remove the `schedule` trigger. Put
repository-specific rules in `.github/instructions/dev-standard-local.instructions.md`; sync never touches it.
Pull requests opened by sync do not start your CI on their own; close and reopen one if required checks must run.

Sync installs each skill of the bundle in `.agents/skills/<name>` with a `.claude/skills/<name>` link, and removes
skills a release dropped. Names starting with `dev-standard` in those two folders belong to sync; give your own
skills other names. When the repository has no PR template, sync adds `.github/pull_request_template.md` from the
release. After that the template belongs to the team, and sync leaves it alone. To document a repository, ask your agent to use the `dev-standard-docs` skill; check the docs
with `python3 .agents/skills/dev-standard-docs/check-docs.py`. To write or revise an ADR, ask it to use the
`dev-standard-adr` skill.

## CI/CD and releases

For containerised applications, use the [DevOps CI/CD models appendix](docs/priedai/devops-ci-cd-modeliai.md) together with
[Chapter 8](docs/08-devops-ci-cd.md). It documents the repository layout, production Docker/Compose controls and two
supported release choices: branch-based deployment (`stage` → staging, `main` → production) and tag-based promotion of
an already tested immutable image. Select one model per application and document its protected branches/tags and rollback
procedure.

A pull request targeting the `main` branch automatically runs a dependency
security audit and verifies that the Docusaurus website builds successfully.

To publish a new version:

1. Merge the planned changes into the `main` branch.
2. Open **Actions** on GitHub and run the **CI: Create release tag** workflow.
3. Enter a tag consisting of `v` and three numbers, such as `v1.2.3`, newer
   than every existing version (the workflow tags `main`), and briefly explain
   why the version is being released.
4. The workflow validates the tag, creates a GitHub Release, and automatically
   generates a summary from Git commits and merged pull requests.
5. The release workflow builds a publicly downloadable PDF and attaches it to
   the GitHub Release.
6. **CD: Deploy to GitHub Pages** builds the tagged version and publishes the
   website to GitHub Pages. The tagged version is served at the site root; the
   version dropdown also lists the latest patch of each of the three previous
   minor releases (for example `1.3.5` at `/1.3/`), copied from its Git tag
   during the build. Releases before `1.3.0` are not listed.

A release is also created automatically when a correctly formatted Git tag,
such as `v1.2.3`, is pushed to GitHub. Tags containing letters, extra segments,
or pre-release suffixes are not accepted.

To redeploy an existing published version, manually run
**CD: Deploy to GitHub Pages** and provide its tag. The given version is served
at the site root, so the tag of an older minor release rolls the site back to
it; its version dropdown then lists only the releases before it.

To patch an older minor release (for example `v1.3.6` after `v1.4.0`), cut a
branch from that release's latest tag, commit the fix, and push the new tag from
that branch. GitHub runs the release workflow as stored in the tagged commit, so
first bring it up to date from `main`:

```bash
git checkout main -- .github/workflows/ci.create-tag.yml
git commit -m "Use the current release workflow"
```

The patch is then not marked as the latest GitHub Release, and the newest
release is deployed again; its version dropdown lists the patch if that minor
release is one of the three shown. If the patch was released with an outdated
workflow and became the latest release, mark the newest release as latest
again and manually run **CD: Deploy to GitHub Pages** with its tag:

```bash
gh release edit v1.4.0 --latest
```

GitHub Release notes are generated according to
[`.github/release.yml`](.github/release.yml). The
[`changelog.md`](changelog.md) file remains the long-term, manually maintained
version history.

## License

[![CC BY 4.0](https://licensebuttons.net/l/by/4.0/88x31.png)](https://creativecommons.org/licenses/by/4.0/)

This material is distributed under the
[Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE) license.

## Contact

[Innovation and Technology Group](https://vilnius.lt/struktura-ir-kontaktai/inovaciju-ir-technologiju-grupe), Vilnius City Municipal Administration
