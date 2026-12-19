# 0002. Nothing derived from eSpeak outside the bridge

- Status: Accepted
- Date: 2026-12-19
- Applies to: every ZirekHQ repository except espeak-ng-oxide

## Decision

No ZirekHQ code or language data is derived from eSpeak NG, its ports, its data files or its recorded output, with
two exceptions:

1. `espeak-ng-oxide`, the Rust port of eSpeak NG, which is the bridge described in [0004](0004-espeak-ng-oxide-is-a-bridge.md).
2. eDeng's `edeng-kmr` crate, whose current Kurmanji data was written from the recorded output of a port of eSpeak's
   Kurmanji rules. It stays GPL-3.0-or-later and is replaced by the clean pack ([0006](0006-kurmanji-clean-room.md)).

dengjen may depend on espeak-ng-oxide, and on the C eSpeak NG library until dengjen#766 lands, only behind its
`espeak` feature.

## Why

eSpeak NG is GPL-3.0. Anything derived from it carries that licence, which blocks iOS App Store distribution and the
MPL-2.0 licence chosen for eDeng ([0003](0003-edeng-licence-mpl-2.0.md)). Keeping the derived material in two named
places means the rest can be shipped under any terms the project chooses.

"Derived" is a legal term, and whether rules written from recorded output are derived is one of the lawyer questions
in .github#44. Until that answer, treat recorded output as derived.

## Rules

- Do not read eSpeak NG source, espeak-ng-rs or espeak-ng-oxide source when writing eDeng engine code or language
  data. eDeng's `AGENTS.md` lists the allowed sources. Checked in review.
- Do not copy eSpeak data files (`espeak-ng-data/`, `dictsource/`, `phondata`, `phontab`, `phonindex`, `*_dict`) into
  a repository other than espeak-ng-oxide. Checked by `org-policy.yaml` (data check). A repository that bundles them
  today lists the path in `espeak-data-paths` until the bundle goes.
- Do not depend on a crate whose name contains `espeak` outside espeak-ng-oxide and dengjen's `espeak` feature.
  Checked by `org-policy.yaml` (crate check).
- Every language pack names the source and licence of each data file. eDeng's pack manifests already do this in
  `[[data]]`, and `cargo xtask check` fails on an unlisted file.
- Pull requests state that they add nothing derived from eSpeak. Checked by the pull request template.

## Open questions

- Is data written from eSpeak's recorded output a derivative work? (.github#44)
- Is a phoneme inventory, a fact list of a language's sounds, protectable at all? (.github#44)
