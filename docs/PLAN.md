# Plan

Each phase ends with something you can see in the emulator. Test discs are always new copies.

1. **Survey** (started 2026-12-08): files, pictures, voices, movies (NOTES.md).
2. **Tooling**: rebuilt disc identical to the original; one English picture on screen (briefing panel).
3. **Script dump**: every Japanese picture cut into lines; VOICE.XA, OP.STR, INTMISON.STR transcribed (Whisper,
   3 models) and checked; matched to where each clip plays.
4. **Pictures**: briefings, plane descriptions, memory-card messages, anything else.
5. **Voice subtitles**: story scenes, briefings, in-mission radio (our own drawing code, hooked on XA playback).
6. **Movie subtitles** (if the movies have speech). Title-screen credit. Staff roll, if any.
7. **Whole-game checks** (memory, CD speeds, DuckStation + Redux, play-through), then **release** when you say.

## Open decisions for the user
(none)
## Decided by the user
- 2026-12-08 Release repository: https://github.com/shadwolf-labs/macrossvfx2-psx1-en (publish only when the user says so).
- 2026-12-08 Names: the game's own English spellings wherever it prints them (SYUN TOHMA, SUZIE NEWTLET ...);
  otherwise the usual Macross romanizations.
- 2026-12-10 The romanized-Japanese developer joke on the "Personal Data" screen is translated into English too.
- 2026-12-11 Briefing-talk subtitles stay at the bottom of the screen (not in the green centre box).
- 2026-12-11 Opening movie narration stays subtitled, even with the game's own English crawl on screen.
- 2026-12-11 Unsure lines: settled by several speech models re-hearing them (as in the other projects), not by the
  user listening (not a native speaker). Only one speech model runs at a time (PC performance).
