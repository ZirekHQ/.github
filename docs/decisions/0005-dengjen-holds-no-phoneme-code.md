# 0005. dengjen holds no phoneme code

- Status: Accepted, in progress
- Date: 2026-12-19
- Applies to: dengjen, eDeng, dengjen-tashkeel

## Decision

dengjen turns text into phonemes only by calling a phonemizer library. One routing crate, `dengjen-phonemizer`
(dengjen PR #764), decides which library serves a language. The Kurmanji phonemizer that lived in dengjen is gone.
The Hebrew, Chinese and Japanese phonemizers are replaced by eDeng packs (eDeng#88, #89), and Arabic moves to an
eDeng pack (eDeng#87), which decides what remains of the diacritization path through dengjen-tashkeel. A voice's own config will pick its phoneme source (dengjen#772).

## Why

Phoneme rules are language data with their own sources and licences. Keeping them in eDeng gives each language one
home, one test format and one licence check, and keeps dengjen's licence questions to the engine itself. Part of the
code being replaced came from older upstream projects that were partly eSpeak-based.

## Rules

- New language rules, lexicons and normalization go to eDeng, not dengjen. Checked in review.
- `dengjen-phonemizer` is the only place that names a language's phonemizer. dengjen's architecture page documents it.
- Models keep only the adaptation from IPA to their own phoneme IDs.
