# Decisions taken without the user

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-08 | Tools, emulators, Whisper shared from ../Space Griffon/tools/ext and ../SubtitleEdit, as in Macross Plus | same setup | tools/paths.py |
| 2026-12-10 | Voice script translated by 4 parallel agents from the 3-model Whisper drafts; style notes shared; merged into script/en/voices.tsv (English, in git) + work/voices_ja.tsv (Japanese, not in git) | 1,825 cues is too much to do serially; parts checked for length/timing/ASCII | re-translate a part from work/trans/in_N.txt |
| 2026-12-10 | Minor names/call signs spelled by us where no source (glossary "(ours)"); operators Eimi Clocks, Clara Calette from the web | consistency | edit docs/glossary.md + replace in script/en/voices.tsv |
| 2026-12-10 | Subtitle cue limits: max 84 characters (2 lines of ~42), min 1.0 s, ASCII only | room on screen, font | re-split cues when the drawing code fixes the real line width |
| 2026-12-10 | No subtitle for screams only (clip 355); in-mission clips get subtitles too | rule "subtitle all voiced speech" | - |
