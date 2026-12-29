# ZirekHQ architecture

How the ZirekHQ repositories fit together after the eSpeak-free plan of December 2026, and which repository owns
each feature. The reasons are in the [decision records](decisions/README.md). The short rules list for people and
AI tools is in [`AGENTS.md`](../AGENTS.md). A change that moves a feature, adds a component or adds a dependency
between components updates the repository's own architecture page in the same change, and this page in a linked pull
request.

## Text to speech, end to end

```mermaid
flowchart LR
    apps["Platform apps<br/>dengjen-nvda, dengjen-android,<br/>dengjen-apple, dengjen-windows"]
    dengjen["dengjen<br/>engine and frontends"]
    router["dengjen-phonemizer<br/>(crate in dengjen)"]
    edeng["eDeng<br/>text to phonemes"]
    wasm["edeng-wasm<br/>(crate in eDeng)<br/>draft packs in a browser"]
    oxide["espeak-ng-oxide<br/>bridge, GPL, retiring"]
    tashkeel["dengjen-tashkeel<br/>Arabic diacritics"]
    sonic["libsonic-rs<br/>speed and pitch"]
    voices["voice-models<br/>training, model cards"]

    apps -->|C API, JNI, gRPC, SAPI| dengjen
    dengjen --> router
    router -->|languages eDeng has| edeng
    router -.->|other languages, espeak feature only| oxide
    wasm --> edeng
    dengjen --> tashkeel
    dengjen --> sonic
    voices -->|ONNX voices| dengjen
```

- In dengjen, text reaches phonemes only through `dengjen-phonemizer`
  ([0005](decisions/0005-dengjen-holds-no-phoneme-code.md)).
- `edeng-wasm` checks a draft language pack and reads text with it in a browser. dengjen does not use it. The planned
  volunteer site of dengjen-werger will (dengjen-werger#163).
- The dotted line is the bridge. It exists only in builds with dengjen's `espeak` feature, never in App Store builds,
  and loses one language at a time ([0004](decisions/0004-espeak-ng-oxide-is-a-bridge.md)).
  The diagram shows the target: dengjen still uses the C eSpeak NG library until dengjen#766.
- A language moves to eDeng together with voices trained on eDeng's sound set
  ([0007](decisions/0007-new-sound-sets-need-new-voices.md)).

## Who owns what

| Feature | Owner | Copies to remove |
| --- | --- | --- |
| Text to phonemes: normalization, lexicons, stress, homographs | eDeng | dengjen Hebrew, Chinese, Japanese phonemizers (eDeng#88, #89) |
| Checking a draft language pack in a browser | eDeng (`edeng-wasm`, eDeng#227) | |
| Choosing a language's phonemizer | dengjen (`dengjen-phonemizer`) | Per-voice choice still to do (dengjen#772) |
| Languages eDeng does not have yet | espeak-ng-oxide (bridge) | C eSpeak NG in dengjen (dengjen#766), then oxide itself (dengjen#767) |
| Arabic diacritization | dengjen-tashkeel. eDeng's Arabic pack, `edeng-arb` (eDeng#87), reads only text with all its vowel marks | dengjen-tashkeel, once eDeng's planned vowel-mark model ships (eDeng#11) |
| Neural inference, audio, frontends, recognition | dengjen | |
| Speed and pitch (Sonic) | libsonic-rs | espeak-ng-sonic, once upstreamed (.github#48). dengjen-sonic stays as the C reference for libsonic-rs's goldens |
| Go bindings | dengjen (`bindings/go`) | dengjen-tts-go: regenerate per release or archive (dengjen-tts-go#4) |
| Voice catalogue | dengjen (`dengjen-voices`, C API) | Android (dengjen-android#24, dengjen#771), NVDA (dengjen-nvda#422) |
| Rate, pitch and SSML mapping | dengjen (dengjen#769) | Per-platform mappings in Apple, Android, speechd, SAPI, NVDA |
| Voice training, recording script, model cards | voice-models | |
| Translation review for Kurmanji | dengjen-werger | |
| End-to-end NVDA testing | nvda-addon-testkit | |
| Docs site | ZirekHQ.github.io | |
| Org rules, shared workflows, community files | .github | |

## Licences

| Repository | Licence | Note |
| --- | --- | --- |
| eDeng | MPL-2.0 | `edeng-kmr` stays GPL-3.0-or-later until eDeng#78 ([0003](decisions/0003-edeng-licence-mpl-2.0.md)) |
| dengjen | GPL-3.0-or-later | CLA allows relicensing. App Store route open: .github#15, #28, #44 |
| espeak-ng-oxide | GPL-3.0-or-later | A port of eSpeak NG, so GPL for good |
| dengjen-tashkeel | MIT or Apache-2.0 | Model training-data licence open: dengjen-tashkeel#309 |
| libsonic-rs, dengjen-sonic, espeak-ng-sonic | Apache-2.0 | |
| dengjen-nvda, nvda-addon-testkit | GPL-2.0 | NVDA's licence |
| dengjen-android, dengjen-apple, dengjen-windows, dengjen-werger, dengjen-tts-go | GPL-3.0 | |
| voice-models | No root licence file | Only `data/recording-script/` has one. Voice rights: voice-models#20 |
| ZirekHQ.github.io | No licence file | |

## Checks

| Rule | How it is checked |
| --- | --- |
| No eSpeak crates outside the bridge | `org-policy.yaml`, crate check |
| No eSpeak data files outside the bridge | `org-policy.yaml`, data check |
| App Store crates are permissive or MPL-2.0 | `org-policy.yaml` with `permissive-only: true` |
| Every pack data file names its source and licence | eDeng `cargo xtask check` (pack audit) |
| Nothing derived from eSpeak, sources listed | Pull request template checklist, review |
| Rule files reviewed by maintainers | `CODEOWNERS` in each repository, with code-owner review required by the org ruleset. dengjen-android, dengjen-apple, dengjen-windows, dengjen-tts-go and the two Sonic forks have no `CODEOWNERS` yet |

## Repository docs, reviewed 2026-12-19

The design and architecture docs each repository keeps, and what in them disagrees with the decisions above.
Per-repository pull requests fix the stale parts. This table is the 2026-12-19 review plus the follow-up fixes.

| Repository | Docs | State |
| --- | --- | --- |
| .github | `profile/README.md`, `CONTRIBUTING.md` | Profile said Kurmanji phoneme support goes upstream to espeak-ng and did not mention eDeng or espeak-ng-oxide. Fixed with this page |
| ZirekHQ.github.io | `docs/.../architecture.adoc`, `index.adoc`, `get-involved.adoc` | Fix in ZirekHQ/ZirekHQ.github.io#89 |
| dengjen | `docs/.../architecture.adoc`, `AGENTS.md` | Fix in ZirekHQ/dengjen#831. The Apple XCFramework builds with `espeak` by default, iOS slices included; an App Store build needs `--features coreml,voices`. That build links `edeng-kmr` statically, while eDeng's design note plans a downloaded GPL-only pack |
| eDeng | `docs/design.md`, `docs/.../architecture.adoc`, `AGENTS.md` | Licence fixed by ZirekHQ/eDeng#146. `edeng-kmr` `[[data]]` says "written for eDeng" for data written from eSpeak-port output (see [0006](decisions/0006-kurmanji-clean-room.md)) |
| espeak-ng-oxide | `README.md`, `AGENTS.md` (code not read) | Describes a full eSpeak port; does not say it is a bridge that retires per language |
| dengjen-nvda | `docs/.../architecture.adoc`, `speech-engine-process.adoc` | Architecture current. Process page describes NVDA's bundled eSpeak data, which changes with dengjen#766 |
| dengjen-tashkeel | `docs/.../architecture.adoc` | Fix in ZirekHQ/dengjen-tashkeel#311 |
| dengjen-werger | `ARCHITECTURE.adoc`, design spec | Current; no phonemization |
| dengjen-android | `README.md`, `PRIVACY.md`, `docs/fdroid/` | Current for today's build (C eSpeak NG via `espeak-rs-sys`); changes with dengjen#766 |
| dengjen-apple | `README.md` | Current: Kurmanji only, no eSpeak data |
| dengjen-windows | `README.md` | Current; no phonemization |
| dengjen-tts-go | `README.md`, release tags | `main` is stale and keeps the old dengjen-tts name; release tags are current. Releases bundle `espeak-ng-data` (dengjen-tts-go#4) |
| voice-models | `tts/README.md`, `tts/kokoro/README.md` | Fixed by ZirekHQ/voice-models#25 |
| libsonic-rs, dengjen-sonic, espeak-ng-sonic, nvda-addon-testkit | `README`, `AGENTS.md`/`CLAUDE.md` | Current; no phonemization |

Not reviewed: dengjen-piper-rs, which is archived, and espeak-ng-oxide's source, which was not read on
purpose ([0002](decisions/0002-nothing-derived-from-espeak.md)).
