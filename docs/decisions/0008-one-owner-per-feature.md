# 0008. One repository owns each feature

- Status: Accepted
- Date: 2026-12-19
- Applies to: every ZirekHQ repository

## Decision

Each feature has one owning repository, listed in [`../architecture.md`](../architecture.md). Other repositories call
it instead of writing their own copy. Where copies exist today, the owner and the issue that removes the copy are
listed there.

## Why

The December 2026 review found the same feature in several places: two eSpeak builds in dengjen, four Sonic copies,
two sets of Go bindings, four voice catalogues and a rate, pitch and SSML mapping per platform. Each copy needs its
own fixes and licence checks.

## Rules

- Before adding a feature, check the ownership table. Add to the owner, or change the table in the same pull request.
- Platform apps keep only platform glue: UI, the system speech API and packaging.
