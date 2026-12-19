## Zirek

Software that reads and speaks the languages large vendors don't get around to.

Two strands, and they meet: screen-reader support for under-served languages,
and the local neural speech synthesis that makes a screen reader usable in the
first place. Projects, releases and docs: [zirekhq.github.io](https://zirekhq.github.io/).

### Screen readers

- **[dengjen-nvda](https://github.com/ZirekHQ/dengjen-nvda)** ([overview](https://zirekhq.github.io/#dengjen-nvda)) — NVDA add-on for fast,
  fully local neural text-to-speech using [Piper](https://github.com/OHF-Voice/piper1-gpl)
  voices. No cloud service, no account, no network. In the official NVDA Add-on
  Store. Maintenance continuation of
  [mush42/sonata-nvda](https://github.com/mush42/sonata-nvda), renamed from
  Sonata Neural Voices at the original author's request as a condition of the
  store listing.
- **[nvda-addon-testkit](https://github.com/ZirekHQ/nvda-addon-testkit)** ([overview](https://zirekhq.github.io/#nvda-addon-testkit)) — end-to-end
  testing for NVDA add-ons against a real NVDA in CI, covering the seams an
  add-on actually needs: speech, braille, keys, config, log.

### Speech synthesis

The stack underneath the add-on, all continuations of
[Musharraf Omer's](https://github.com/mush42) work:

- **[dengjen](https://github.com/ZirekHQ/dengjen)** ([overview](https://zirekhq.github.io/#dengjen)) — cross-platform
  inference engine for neural speech models (Rust): text to speech with
  pluggable backends (Piper, Kokoro) and offline speech recognition. Includes the sentence segmentation that used to be a
  separate project (tqsm), tuned for speed over linguistic perfection —
  splitting text correctly is most of what makes synthesised speech sound
  unhurried.
- **[dengjen-piper-rs](https://github.com/ZirekHQ/dengjen-piper-rs)** ([overview](https://zirekhq.github.io/#dengjen-piper-rs)) /
  **[dengjen-tts-go](https://github.com/ZirekHQ/dengjen-tts-go)** ([overview](https://zirekhq.github.io/#dengjen-tts-go)) — the Piper
  backend crate, and Go bindings for dengjen (speech synthesis and recognition)
  with prebuilt native binaries.
- **[dengjen-tashkeel](https://github.com/ZirekHQ/dengjen-tashkeel)** ([overview](https://zirekhq.github.io/#dengjen-tashkeel)) — diacritic
  restoration for Arabic. Arabic is normally written without the short vowels a
  synthesiser needs, so they have to be inferred before anything can be spoken.
- **[voice-models](https://github.com/ZirekHQ/voice-models)** ([overview](https://zirekhq.github.io/#voice-models)) — training
  recipes, the recording script and benchmarks for the Kurmanji voices dengjen
  speaks with. Weights are published on Hugging Face.

- **[eDeng](https://github.com/ZirekHQ/eDeng)** — turns text into phonemes for
  speech engines (Rust). Language rules live in data files whose examples run as
  tests. Kurmanji is the flagship language; English is the second.
- **[espeak-ng-oxide](https://github.com/ZirekHQ/espeak-ng-oxide)** — a Rust port
  of eSpeak NG. It is set to replace the C eSpeak NG library in dengjen for
  languages eDeng does not cover yet, then retire one language at a time as
  eDeng packs and new voices arrive.

How the pieces fit, and the rules every repository follows:
[architecture](https://github.com/ZirekHQ/.github/blob/main/docs/architecture.md).

### Translation

- **[dengjen-werger](https://github.com/ZirekHQ/dengjen-werger)** ([overview](https://zirekhq.github.io/#dengjen-werger)) — commitment
  and peer-review layer for sustained Kurmanji translation contribution,
  sitting in front of Crowdin.

### Archived

- **[nvdaku](https://github.com/ZirekHQ/nvdaku)** — Kurdish (Kurmanji) localisation
  for NVDA from 2018: a partial interface translation, character descriptions and a
  symbol dictionary. No longer maintained.

### Help wanted

Kurmanji is badly served by assistive technology, and most of the gap needs
native speakers rather than programmers:

- **Voice recordings** for text-to-speech training. The
  [recording guide](https://zirekhq.github.io/voice-models/next/record-your-voice.html)
  has the steps.

Sorani and Zazaki speakers are just as welcome; the work is Kurmanji-first only
because that is where it started.

On the synthesis side the shortage is different:

- **Windows testers** for dengjen-nvda, especially against current NVDA releases.
- **Co-maintainers.** The add-on has one maintainer, which is one too few.

Ask questions and report words that sound wrong in
[Discussions](https://github.com/ZirekHQ/ZirekHQ.github.io/discussions), in Kurmanji or English; include the exact text and what it
should sound like. Open an issue on the relevant repository for bugs. [Contribute](https://zirekhq.github.io/home/contribute.html), in Kurmanji and
English, shows where to start for each role; developers see
[CONTRIBUTING.md](https://github.com/ZirekHQ/.github/blob/main/CONTRIBUTING.md).
You do not need to write code to help.

### Support

Zirek is maintained in spare time and paid for out of pocket. Donations through
[Open Collective](https://opencollective.com/zirek) pay for compute, model
training, dataset quality, testing hardware and contributor bounties, and every
expense is public.

