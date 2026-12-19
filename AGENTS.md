# ZirekHQ org rules

These rules apply to every ZirekHQ repository. Each repository's `AGENTS.md` and `CONTRIBUTING.md` repeats the short
list below and adds its own rules. Where a repository's rule and this list disagree, raise it in an issue here; do not
pick one silently.

## Rules

1. Nothing derived from eSpeak NG outside espeak-ng-oxide and the current Kurmanji data in eDeng's `edeng-kmr`: no
   code, data files, rules or recorded output. Do not read eSpeak source, or espeak-ng-oxide source, for eDeng work. ([0002](docs/decisions/0002-nothing-derived-from-espeak.md))
2. espeak-ng-oxide is a bridge for languages eDeng lacks. Only dengjen's `espeak` feature reaches it, App Store builds
   leave it out, and it retires one language at a time. ([0004](docs/decisions/0004-espeak-ng-oxide-is-a-bridge.md))
3. Text-to-phoneme rules, lexicons and normalization go in eDeng. dengjen holds no phoneme code and picks a
   language's phonemizer only in `dengjen-phonemizer`. ([0005](docs/decisions/0005-dengjen-holds-no-phoneme-code.md))
4. eDeng is MPL-2.0 (`edeng-kmr` GPL until the clean pack). Code that ships in an App Store build uses only permissive
   or MPL-2.0 dependencies. ([0003](docs/decisions/0003-edeng-licence-mpl-2.0.md))
5. Every language data file names its real source and licence. Kurmanji is rebuilt from sources that never touched
   eSpeak output. ([0006](docs/decisions/0006-kurmanji-clean-room.md))
6. A language moves to eDeng only with voices trained on its sound set. ([0007](docs/decisions/0007-new-sound-sets-need-new-voices.md))
7. Each feature has one owning repository. Check the ownership table in [`docs/architecture.md`](docs/architecture.md)
   before adding one. ([0008](docs/decisions/0008-one-owner-per-feature.md))

Changing a rule means a new decision record in [`docs/decisions/`](docs/decisions/README.md), an update to
`docs/architecture.md`, the same change to this list, and to `EXPECTED` in
[`org-policy.yaml`](.github/workflows/org-policy.yaml), in one pull request. A repository that calls the workflow updates
its `Org rules` section when it bumps the pinned SHA, or its `org-rules` job fails.

## This repository

- Organization-wide community files, reusable workflows and the decision records. See [`README.md`](README.md).
- Workflows: pin actions by commit SHA with a version comment, `permissions: {}` at the top, pass inputs through
  `env`, never `${{ }}` inside `run`, as zizmor expects.
- Changes here affect every repository. Keep one concern per pull request; Conventional Commit titles ending in the
  issue id or `NO_ISSUE`.
