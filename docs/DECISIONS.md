# Decisions taken without the user

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-08 | Tools, emulators, Whisper shared from ../Space Griffon/tools/ext and ../SubtitleEdit, as in Macross Plus | same setup | tools/paths.py |
| 2026-12-10 | Voice script translated by 4 parallel agents from the 3-model Whisper drafts; style notes shared; merged into script/en/voices.tsv (English, in git) + work/voices_ja.tsv (Japanese, not in git) | 1,825 cues is too much to do serially; parts checked for length/timing/ASCII | re-translate a part from work/trans/in_N.txt |
| 2026-12-10 | Minor names/call signs spelled by us where no source (glossary "(ours)"); operators Eimi Clocks, Clara Calette from the web | consistency | edit docs/glossary.md + replace in script/en/voices.tsv |
| 2026-12-10 | Subtitle cue limits: max 84 characters (2 lines of ~42), min 1.0 s, ASCII only | room on screen, font | re-split cues when the drawing code fixes the real line width |
| 2026-12-10 | No subtitle for screams only (clip 355); in-mission clips get subtitles too | rule "subtitle all voiced speech" | - |
| 2026-12-10 | Voice subtitles: code + all lines in a new file SYSTEM/SUBTITLE.BIN, loaded by the game's own reader into free RAM $801E1000 (hook in the module loader; reloaded if ever missing) | program file cannot grow (no room at the disc end to move it); one file, no per-stage work | tools/voicesubs.py; drop it from the build |
| 2026-12-10 | Subtitle timing from the player's own "sectors read since clip start" counter, not a frame timer | follows the audio at any seek time / drive speed | - |
| 2026-12-10 | Subtitle picture drawn through a borrowed VRAM strip (256,488 64x23): saved, used, restored in the GPU queue each frame | no VRAM area is free on every screen | TVX/TVY in tools/voicesubs.py |
| 2026-12-10 | Subtitles at screen lines 200-222 (bottom), small font with outline, black box behind on every screen (also flight: the HUD's THRUST/weapon text is under the lines) | rule: box rather than moving when over the game's text | voicesubs.py: `bne t1, t5, BX_NO` line = no box in flight; or move SY for flight |
| 2026-12-10 | Flight/3D-screen subtitles: up to 3 lines, 160 px wide, centred between the HUD columns, box kept (user: don't cover the HUD, taller is fine) | user's request | WRAPN in tools/voicesubs.py |
| 2026-12-10 | Opening movie narration subtitled although the game's own English crawl is on screen (crawl is tiny/dim; rule: subtitle all speech); box at the bottom, crawl untouched | rule | drop the OP rows in script/en/movies.tsv |
| 2026-12-10 | Movie subtitles uploaded as 24-bit pixels into each frame (graphics chip cannot draw on 24-bit screens), black box | only way on 24-bit movies | tools/voicesubs.py MOVHOOK |
| 2026-12-10 | Title credit drawn into the title background picture (bottom, under the menus); also shows on screens reusing it | no code needed | tools/titlepic.py |
| 2026-12-10 | Trial "NOTICE!" picture (never shown) left in Japanese | not seen in the retail game | translate IMAGE000 block 5 |
| 2026-12-11 | Unsure lines: majority of 6 speech models decides; where they split, English worded to fit both (e.g. "sir"); an unknown mecha name left out | user: settle by models | work/asr/rehear/all.tsv; edit script/en/voices.tsv |
| 2026-12-11 | Opening movie "VF-X Ravens!" (133.8 s) dropped: no model hears speech (music) | rule: no lyrics/music | restore the row in script/en/movies.tsv |
| 2026-12-11 | Clip 27 countdown ("seven, six...") under "Heh, I'm counting on you" not subtitled: spoken in English | readable by ear | add a cue in voices.tsv |
