# 0001. Record org-wide decisions here

- Status: Accepted
- Date: 2026-12-19
- Applies to: every ZirekHQ repository

## Decision

Decisions that bind more than one repository live in `ZirekHQ/.github/docs/decisions/`. The architecture page,
[`docs/architecture.md`](../architecture.md), shows which repository owns what. The short rules list in
[`AGENTS.md`](../../AGENTS.md) is what every repository's `AGENTS.md` and `CONTRIBUTING.md` points to.

## Why

The eSpeak-free plan changes how eDeng, dengjen, espeak-ng-oxide, the platform apps and voice-models relate. Until now
the reasoning lived in issues (.github#42, .github#15), a roadmap document and per-repository design notes, and some
repository docs still describe the old plan. One place, linked from every repository, gives people and AI tools the
same rules.

Alternatives considered:

- Each repository repeats the rules in full. Not taken: copies drift, as the stale docs listed in the architecture
  page show.
- Rules only in issues. Not taken: issues close, and AI tools rarely read them.

## Rules

- Each repository's `AGENTS.md` and `CONTRIBUTING.md` carries the short org rules block and links here. Checked in
  review.
- A pull request that changes an org decision changes the record, the architecture page and the rules block together.
  `CODEOWNERS` requests review from `@ZirekHQ/maintainers`.
- Checks that a machine can do run in the reusable `org-policy.yaml` workflow.
