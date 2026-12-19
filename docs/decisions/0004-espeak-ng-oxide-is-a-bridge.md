# 0004. espeak-ng-oxide is a bridge, retired per language

- Status: Accepted
- Date: 2026-12-18
- Applies to: dengjen, espeak-ng-oxide, the platform apps, eDeng

## Decision

espeak-ng-oxide replaces the C eSpeak NG library in dengjen (dengjen#766). It serves only the languages that eDeng
does not have yet. It is left out of App Store builds. When an eDeng pack and voices trained on its sound set exist
for a language, dengjen moves that language to eDeng (eDeng#92, dengjen#773 to #827). When no served voice needs it,
dengjen drops it (dengjen#767).

## Why

Removing eSpeak in one step would drop every language but Kurmanji and English. A Rust port keeps them working while
the C build, its data-directory handling and its unsafe FFI go. It is GPL-3.0 forever, because it is a port.

Alternative considered: keep C eSpeak NG until eDeng covers every language. Not taken: two eSpeak copies in dengjen
(memory: espeak-rs-sys and oxide) cost more than a one-time switch.

## Rules

- Only dengjen's `espeak` feature reaches espeak-ng-oxide. App Store builds build without it. Checked by
  `org-policy.yaml` run with the App Store feature set.
- espeak-ng-oxide code and its output never feed eDeng ([0002](0002-nothing-derived-from-espeak.md)). Black-box
  diffing of finished outputs for review is allowed; the diff is not copied into packs.
- espeak-ng-oxide gets no new features for languages that eDeng already covers.
