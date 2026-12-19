# Contributing

Thanks for considering it. These guidelines apply to every repository in this
organisation unless a repository overrides them with its own
`CONTRIBUTING.md`.

## You don't need to write code

Most of what these projects need is language knowledge, not programming:

- Reviewing or extending translations
- Judging whether a character description or symbol name reads naturally
- Recording speech for voice training
- Reporting that something is pronounced wrongly, with the text that triggers it

Open an issue describing what you noticed. Please include the exact text and,
for a mispronunciation, what it should sound like.

## Translations

The NVDA add-ons are translated in the NVDA community's Crowdin project, not
through pull requests. The steps to join are on the
[Get involved](https://zirekhq.github.io/home/get-involved.html#_translate)
page.

Where a repository holds gettext `.po` catalogues directly, edit them with a
PO editor (Poedit, Lokalize, or `msgfmt`-aware tooling) rather than a plain text
editor, so the metadata and plural forms stay intact. Keep the existing
`Last-Translator` and `Language-Team` attributions when you add to someone
else's work — append yourself rather than replacing them.

## Org rules

Some rules hold in every repository, because they keep the speech stack free of eSpeak-derived material and shippable
in app stores. The short list is in [`AGENTS.md`](AGENTS.md), and the reasons are in the
[decision records](docs/decisions/README.md). In brief:

- Add nothing derived from eSpeak NG: no code, data files, rules or recorded output. The exceptions are
  espeak-ng-oxide, a bridge that is being retired, and the current Kurmanji data in eDeng's `edeng-kmr`, which the
  clean pack replaces.
- Pronunciation rules and word lists go in [eDeng](https://github.com/ZirekHQ/eDeng), not in dengjen or the apps.
- Name the source and licence of every language data file you add.
- Before adding a feature, check which repository owns it in [`docs/architecture.md`](docs/architecture.md).

The pull request template asks you to confirm these. If a rule blocks something you need, open an issue in
[`ZirekHQ/.github`](https://github.com/ZirekHQ/.github/issues).

## Pull requests

1. Fork, then branch from the default branch.
2. Keep a pull request to one concern. A translation pass and a build change
   should be two pull requests.
3. Describe what you changed and how you verified it. For pronunciation
   changes, say which words you tested.

We squash-merge. The squash commit subject usually follows the PR title, but
repository settings or the merger's edits can change it.
Prefix the PR title with a type — `feat:`, `fix:`, `docs:`, `chore:`,
`refactor:`, `test:` — as in [Conventional Commits](https://www.conventionalcommits.org/),
for example `fix: stop clipping the last syllable`. It keeps release notes and
`git log` readable. A repository's own `CONTRIBUTING.md` may add to this.

The prefix is a recommendation: a PR without one is not rejected, and a
maintainer may retitle it before merging. A clear description matters more.

## Working with AI tools (optional)

You are the author of your change. AI tools make mistakes, so use them to help you, not to decide
the fix for you. Before you ask for review:

- read every changed line, and be able to explain why it is there
- run the repository's checks yourself; its `AGENTS.md` or `CONTRIBUTING.md` names them
- check claims in AI-written issue or pull request text against the code
- sign the contributor agreement yourself, where the repository asks for one

If you use Claude Code, the steps below need two plugins:

```text
/plugin marketplace add austek/ustekai-skills
/plugin install pr-workflow-oss@ustekai-skills
/plugin install pr-review-toolkit@claude-plugins-official
```

The steps need `pr-workflow-oss` 1.23.0 or later. If Claude Code does not find a short command
name below, add the plugin prefix, as in `/pr-workflow-oss:next-issue`.

1. `/next-issue`, if you don't know what to work on. Tell it to ask you before it opens or updates
   a pull request.
2. Or work on an issue yourself. Understand the problem before you accept a fix.
3. `/review-pr-oss --uncommitted` for changes you have not committed, or `--branch` for committed
   ones. Judge each finding yourself.
4. `/create-pr-oss`. Ask it to show you the description before it posts.
5. `/review-pr-oss <pr> --pending`, and read the draft before you submit it.
6. `/land-pr-oss <pr> --autonomy off` or `/babysit-pr-oss <pr> --autonomy off`, so that every push
   waits for you.

## Licensing

Contributions are accepted under whichever licence the repository declares —
check its `LICENSE` file, as it varies. NVDA-derived work is GPL, so
contributions there are GPL too.
