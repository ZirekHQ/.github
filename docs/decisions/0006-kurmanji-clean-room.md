# 0006. Kurmanji is rebuilt clean-room

- Status: Accepted, in progress (eDeng#78)
- Date: 2026-12-19
- Applies to: eDeng, voice-models

## Decision

The Kurmanji pack is rewritten from sources that never touched eSpeak output: dictionaries, grammars and native
speakers. The people and tools who write it work from a written specification and those sources, not from the old
pack, its tests or eSpeak's output. The current `edeng-kmr` data stays GPL-only until the clean pack replaces it.

## Why

The current Kurmanji data was written from the recorded output of a port of eSpeak's Kurmanji rules, so it may be
derived from eSpeak ([0002](0002-nothing-derived-from-espeak.md)). The maintainer and the AI tools used so far have
seen those outputs, so a clean result needs a written record of who saw what and which sources were used.

## Rules

- Each clean data file names its real source in the pack manifest's `[[data]]` `source` field. "Written for eDeng" is
  not enough for a file written from other material.
- The clean pack's tests come from the new sources, not from the old goldens.
- Decide sound set version 2 before writing the pack (eDeng#82).

## Open questions

- Does a clean room need separate people, or is a documented process with new sources enough? (.github#44)
