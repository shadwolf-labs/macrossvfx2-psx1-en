# Progress

## 2026-12-08 Project set up and first survey
Finished: read the Macross Plus / Yamato project docs; CLAUDE.md, NOTES.md, docs set up; tools copied from Macross
Plus (disc, cdsector, timscan, pack, mips, vabx, vag, xasplit) + new tix.py, tixpng.py, sjisruns.py; disc
extracted to work/disc; all 1,421 pictures rendered (work/tix) and looked at as overview sheets.
Learned: no Shift-JIS text (all Japanese is pictures); Japanese pictures = mission briefings, plane descriptions,
memory-card messages; VOICE.XA is ~2 h of voiced story/radio with no text found -> voice subtitles are the main job.
Next: rebuild-identical disc test (build_disc.py from Macross Plus, check for a program file table); boot in
Redux and walk the game (where voices play, whether any subtitles exist); split VOICE.XA and run Whisper.
Decided: names = the game's own spellings (user).

## 2026-12-10 Tooling, first English picture, voice clip table
Finished: tools/build_disc.py (adapted to this 3-track disc) rebuilds a disc identical to the original; the game
boots and plays in Redux from power-on to mission 1 (save states kept); one briefing panel redrawn in English
(draft wording) and shown in the game (test_t03_move, also proves a file moved to the end of the disc is found);
the game's own voice clip table found (414 clips, all 1 h 56 min) and every clip cut to its own WAV.
Learned: files are opened by name (no position table, except the stage code sizes); voices are played by clip
number through one player function, so subtitles can hook there; clip numbers follow the story order.
Didn't work: memory-watch breakpoints on the CD hardware registers (Redux never triggers them); breakpoints set in
the first frame after a state load (set them at frame 30).
Next: Whisper on all 414 clips with 3 models (running), merge; log clip numbers for every scene while walking
the game; cut every Japanese picture into lines for the script sheet.
For the user: the "Personal Data" screen has a developer joke written in romanized Japanese - translate it to
English, or leave as is?
