# 0007. A new sound set needs new voices

- Status: Accepted
- Date: 2026-12-19
- Applies to: eDeng, voice-models, dengjen

## Decision

Today's voices were trained on eSpeak's phonemes. A language moves from espeak-ng-oxide to eDeng only together with
voices trained on eDeng's sound set for that language (voice-models#22, #23). The exception is a sound set that keeps
the symbols a voice was trained on: Kurmanji version 1 equals today's `ku` symbols, so current Kurmanji voices keep
working on eDeng. eDeng numbers its sound sets
(`inventory_version`), and a voice records the version it was trained on.

## Why

Feeding a voice phonemes from a different sound set makes it mispronounce. Kokoro and MeloTTS voices pin eSpeak
phonemes for this reason.

## Rules

- dengjen chooses the phonemizer per voice, from the voice's sound set version (dengjen#772).
- A voice's model card names its training data, its sound set and the rights to the recordings.
