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
Decided (user): translate the "Personal Data" joke lines too.

## 2026-12-10 (later) All Japanese pictures in English
Finished: English for every picture with Japanese that the game shows: 31 mission briefing pages, 10 plane
descriptions (fighter select), 33 memory-card messages, 19 calibration-screen lines, the "Personal Data" joke.
Each is drawn by a tool from a text file in script/en/ (edit the text, rerun) and gathered by tools/allpics.py.
Test disc test_t06_pics: checked in Redux - Personal Data screen, mission 1 briefing pages, fighter select,
controller calibration, load screen ("Load your data?", "No memory card inserted.") all show the English.
Script sheet now has a Pictures tab. "Tonhughes" changed to "Don Hughes" everywhere.
Learned: fighter select shows only the left ~136 px of the plane picture (first try was cut off; fixed).
Not checked in game yet: briefing pages of missions 2-14 (only seen as pictures), the other planes' blurbs, save
messages. These are plain picture swaps (no new code), so DuckStation is not needed for them.
Next: the voice-subtitle drawing code (hook at $8001A824), then the title credit and movie subtitles.
For the user: the 2049 line of the Personal Data joke is barely legible in the original; it is a loose reading.

## 2026-12-10 (later) Voice subtitles working
Finished: subtitles for every voice clip (1,825 lines) drawn by the game itself (tools/voicesubs.py): a new file
SYSTEM/SUBTITLE.BIN (code + text) loaded into unused memory by the game's own loader; timing follows the CD
position of the playing clip. tools/build_disc.py can add new files. DuckStation driver (tools/ds_gdb.py,
tools/ds_check.py, from Cosmowarrior Zero) adapted: button presses work through the pad buffer.
Checked: test_t09_subs in Redux (captures/t08, same code) and DuckStation (captures/ds09): story scene 1,
Personal Data, mission 1 briefing, fighter select, intro and flight lines in time with the voices, black box
behind; no damage to the game's graphics (borrowed VRAM strip restored).
Learned: the game's fixed memory ends at $801E0A24, no heap; libgpu queues Load/StoreImage with DrawOTag.
Didn't work: first DuckStation pad breakpoint ($80018F54) is never run; the real read is $8001894C.
Not checked yet: free RAM / stack depth in missions 2-15 (only mission 1 seen); subtitles in later missions.
Next: walk later missions (or save states) to check RAM and subtitles; title credit "Translation by
shadwolf-labs"; movies (OP.STR, INTMISON.STR) - speech?; staff roll; list of uncertain lines for the user.
For the user: in flight the subtitle box covers part of the HUD (THRUST number, weapon list) while a line
shows - keep the box (rule), or move flight lines higher without a box?

## 2026-12-10 (night) Flight subtitles clear of the HUD; movie subtitles; title credit
Finished:
- Voice subtitles now laid out by the game at run time: on flight/3D screens up to 3 lines, 160 px wide, centred
  between the THRUST meter and the weapon list (user's request); on other screens up to 2 lines, full width.
  Box around the lines only.
- Both movies subtitled: OP.STR (opening narration, 5 lines) and INTMISON.STR (mid-game movie, 15 lines),
  script/en/movies.tsv. Drawn as 24-bit pixels into each movie frame (hook in the movie player).
- Title credit "Translation by shadwolf-labs" at the bottom of the title screen (tools/titlepic.py).
- Script spreadsheet has a Movies sheet. Staff roll checked: already in English (romanized) in the game.
Checked: Redux - opening movie, title, story, briefing, flight (captures/t10, t12op), INTMISON via a test disc
(captures/t12m); missions 2, 5, 10, 15 reached by jump (captures/jump*): subtitles show, the subtitle memory is
never touched, deepest stack $801FE6E8 (5.8 KB above our block). DuckStation: flight/briefing (captures/ds10),
INTMISON movie (captures/ds11m). Test disc to play: test_t12 (test_t12m_movietest = opening replaced by INTMISON,
test only).
Learned: title screen = 640 wide, background stretched; movies are 24-bit (the graphics chip can't draw there).
Didn't work: memcheck against a rebuilt block after loading an older save state (state carries the old block).
Next: user review (scenes in pairs per REVIEW_LOG rules); listen to the yellow (unsure) lines.
For the user (decisions):
1. Briefing talk: subtitles stay at the bottom; the green centre box is empty in the original during the talk.
   Option: draw them inside the green box instead (bigger, centred). Recommendation: keep the bottom (consistent).
2. Opening movie: the narration is subtitled even though the game's own small English text crawl is on screen.
   Keep (recommended: the crawl is tiny and words differ) or drop.
3. "VF-X Ravens!" at the end of the opening movie: may be part of the music; keep or drop?
4. Unsure lines: 70 voice lines + 3 movie lines marked yellow in script/VFX2_script.xlsx - need a listen.
5. Personal Data 2049 line: loose reading (barely legible in the original).
6. Trial-version NOTICE picture (never shown in the retail game) left in Japanese.

## 2026-12-11 Unsure lines settled by 6 speech models; test_t13
Finished: all 67 unsure lines (64 voice, 3 movie) re-heard by 6 models one at a time (faster-whisper large-v2,
large-v3, large-v3-turbo, medium; anime-whisper; kotoba-whisper v2.0); table work/asr/rehear/all.tsv. Most confirmed
what we had. Changed: clip 59 enemy name left out ("VSリー", no such mecha known), 79 "Roger!" -> "No problem!",
246/260 "point QE" -> "the rescue point", 286 grid F4L -> FOL, 391 "Captain" -> "sir" (models split 隊員/大尉),
Japanese 188/354 -> 大尉 (English names no rank). Opening movie "VF-X Ravens!" dropped: no model hears speech
there. INTMISON 84.6 is the full "愛、覚えていますか". No yellow lines left in the sheet.
New tools/build_all.py builds the whole test disc in one step (python -X utf8 tools/build_all.py t13).
Checked: test_t13 in Redux (captures/t13op): boots, opening movie ends with no subtitle where "VF-X Ravens!" was,
title + credit fine; SUBTITLE.BIN on the disc holds the new lines and its code equals t12's except the movie
cue-list pointer (OP has one cue fewer). Not seen on screen: the changed mission lines themselves (data only, same
code). test_t12 deleted (replaced).
Decided (user): briefing subtitles stay at the bottom; opening narration stays subtitled; unsure lines settled by
models, not by ear; one speech model at a time.
Next: user review of test_t13, two scenes at a time (cutscenes first): story scene 1 + Personal Data, then the
mission 1 briefing + fighter select.
For the user: (5) Personal Data 2049 line is a loose reading; (6) trial NOTICE picture left in Japanese - both
only need an OK.

## 2026-12-11 (later) Personal Data 2049 line; untranslated-content audit; test_t14
Finished: 2049 line re-read from a zoomed picture: "Veneb base ni ite seiseki yuushuu no tame tenzoku ni shigan
kana..." -> "Was at Veneb Base. Top of the class, / so I was thinking about a transfer." (old text wrongly said
"Venus Base"). Audit of every disc file type for anything untranslated (NOTES.md "Untranslated-content audit"):
nothing left except two trial-version pictures the retail game never shows (NOTICE, SOON - user: ignore).
Checked: test_t14 in Redux from story01.sstate (captures/t14pd): Personal Data screen shows the new 2049 line.
test_t13 deleted (replaced).
Next: user review of test_t14 (story scene 1 + Personal Data first).

## 2026-12-11 Release 1.0 (user: "it looks excellent please push as v1.0")
- Track 1 checked against Redump (libretro mirror of the Redump DAT): size, CRC, MD5, SHA-1 all match.
- tools/release.py (from Macross Plus) builds the disc, patches Track 1 only (Tracks 2, 3 unchanged, checked), and
  checks the patch reproduces the disc: identical to the reviewed test_t14. Patch 0.8 MB, work/release/.
- Applied with the real Delta Patcher (tools/deltapatcher_test.ps1): result md5 d0fb3d02... = expected.
- README with screenshots/ (title from captures/t13op, Personal Data from t14pd, others from t10 = same text
  layout), pushed to github.com/shadwolf-labs/macrossvfx2-psx1-en, release v1.0.
- Only the opening, story scene 1 and Personal Data were reviewed by the user before release; the rest was
  checked by us in Redux/DuckStation (missions 1, 2, 5, 10, 15 by jump).

## 2026-12-11 Cleanup after 1.0 (user: yes)
Deleted (~8 GB): work/asr/hf + work/asr/venv (speech models; tools/asr_hf.py needs them reinstalled to run again),
work/audio/xa (raw XA splits; tools/xasplit.py remakes them), test_t12m_movietest, work/release check copy and
duplicate patch name, captures/ except the 21 save states, work/tixmont, work/tixgrey, work/test, work/titlepic*.png.
Kept: original disc, test_t14 (= 1.0 disc), work/disc, work/audio/clips + movies, transcripts, work/tix/tims/pics,
work/release (published patch + README.txt).
