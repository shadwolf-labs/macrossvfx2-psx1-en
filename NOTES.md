# Macross VF-X2 (PS1, Japan, SLPS-02237) - technical notes

Original disc (read-only): `Macross VF-X2 (Japan).cue` + Track 1 (MODE2/2352 data, 183,192 sectors) + Tracks 2, 3
(CD audio, 4:29 and 3:33). md5 Track 1 1d54a44b3b7320994cb4ad8cc72b17e6, Track 2 5f994376743b2be61867e2b54cc4510a,
Track 3 b61fdb66b75a7e2919d6c53251f3a077 (compare with Redump before release). (c) 1999 Big West / Bandai Visual,
developer UNiT (logos in DATA00/IMAGE000.TIX).

## First survey (2026-12-08)
- Boot: SLPS_022.37 (SYSTEM.CNF; STACK 801fff00). tools/disc.py extracted all 375 entries to work/disc
  (list in work/list.txt). Data ends at sector 183,042: 150 free sectors before the end of track 1 (as Macross Plus).
- Layout: DATA00 (shared: menus, briefings BRF, debriefings DEBRF, story stills DEMO, eyecatches, SPECIAL gallery),
  DATA01-15 + DATA99 = one folder per stage {MODULE0n.BIN code overlay, IMAGE*.TIX, DEMO*.TOX, models, BGM*.PAC},
  MOD/ (player planes), SYSTEM/ (sound effects SE_A/B.PAC, ADJUST, SOON), VOICE.XA, OP.STR, INTMISON.STR.
- Files are opened by name (CdSearchFile; libcd caches the ISO directory): no position table in the program
  (checked 2026-12-10: no {position, size} pairs of any file in SLPS_022.37 or MODULE*.BIN). Proven in the game:
  test disc t03 moved DATA00/BRF/IMGMSN01.TIX to the free sectors at the end and the briefing still loaded it.
- Exception: SLPS_022.37 has a table of the stage code files (near file offset 0x72600: name, size, load address
  and end address of each MODULEnn.BIN). tools/build_disc.py refuses a MODULE size change until that is handled.
- tools/build_disc.py --all rebuilds a disc identical to the original (md5 of all 3 tracks match, 2026-12-10).

## Text = pictures again
- Shift-JIS scan of every non-media file (tools/sjisruns.py -> work/sjisruns.txt): only the save title
  ＭＡＣＲＯＳＳＶＦ－Ｘ２ in DATA00/MODULE00.BIN; the rest is noise. No text encoding/font to crack.
- ASCII font sheets in DATA00/IMAGE010/IMAGE020 (English letters, used for HUD/menus/terminal text).
- Japanese pictures found (tools/tixpng.py -> work/tix, contact sheets work/tix/_sheet_*.png, overviews
  work/tixmont/*.png):
  - Mission briefings DATA00/BRF/IMGMSN01-14 (+ copies in each stage folder's IMAGE0n0.TIX?): mission name card
    (English), and 2-4 text panels 176x194 (4-bit) of Japanese: objective, situation, enemy/unit profiles.
    Some panels are placeholders "ミッションテキスト" with hand-drawn numbers (unused?).
  - Memory-card messages (~35 lines) and save/load questions: DATA00 IMAGE040-ish sheets (see d00 overview).
  - Plane-select descriptions (DATA00): ~13 Japanese blurbs beside English spec boxes (VF-1X PLUS, VF-11B, VF-17D,
    VF-19A, VF-22, VA-3M, VB-6 ...).
  - "NOTICE!" trial-version warning (IMAGE000) - probably never shown in the retail game.
- English already: title logo, mission names (GIGANT LULLABY, SNOW WHITE, WIZARD of OZ ...), FIGHTER SELECT,
  MISSION BRIEFING / REPORT, RESULTS, NOW LOADING, character name cards (SYUN TOHMA, SUZIE NEWTLET).
- DEMO/ and EYECATCH/ = story still pictures (anime art, no Japanese text seen). SPECIAL/SPECIAL2 = 16+16 gallery
  pictures 640x240 16-bit (no text seen).

## TIX format (tools/tix.py)
- u32 0x10, u16 type, u16 count, then `count` blocks {u32 len incl. 12-byte head, u16 x, y, w, h, data} = VRAM
  uploads. A 16- or 256-wide, 1-high block is the palette of the next picture (4-bit / 8-bit). Type 2/9 = plain TIM.

## Sound and movies
- VOICE.XA: 127,056 sectors, 16 channels, 37.8 kHz mono ADPCM (~2 h of audio incl. filler) = the voiced story
  (demo scenes over the DEMO stills, briefings, radio). No text for any of it found so far -> it likely all needs
  new subtitles drawn by our own code (as Macross Plus mission voices / Eiyuu no Kiseki). Biggest job.
- OP.STR (opening, stereo audio, 21,512 sectors) and INTMISON.STR (13,720 sectors, mono-channel 1) = FMV.
- Tracks 2, 3: CD audio (songs/music? to listen).
- BGM*.PAC: u32 count + {id, size} table, then VAB ("pBAV") + SEQs. DEMO*.TOX: unknown (scene scripts? motion?).

## Emulator (2026-12-10)
- tools/redux.py + tools/redux/drive.lua (from Macross Plus), plans in tools/redux/plans: boot.lua, walk1.lua (power-on
  to mission 1), shots.lua (from a state: screenshots, presses, states), cdlog.lua (every CD command), bpstate.lua.
  Redux runs with --bios us. Breakpoints set right after loading a state are lost: plans set them at frame 30.
- States (captures/, not in git): walk1/title.sstate (title), walk1/brief01_start.sstate (difficulty menu, NOT the
  briefing: press START), t01/story01.sstate (story scene 1 start, before mission 1's pictures load),
  t01/brief01.sstate (mission 1 briefing, pictures already loaded).
- tools/cdlog.py summarises a cdlog.lua log (seeks with file names, XA channel filters).
- Boot order: Sony/PS logos, copyright, EMOTION/UNiT logos, English text crawl (AD2050...), OP.STR movie, title
  (NEW GAME / LOAD GAME, then EASY/NORMAL/MANIAC), story scene (stills + voices), Aegis Focker "Personal Data"
  screen, mission briefing (portraits + voices, then text panels with voice), FIGHTER SELECT (Japanese plane
  text), NOW LOADING, mission intro (in-engine, radio portraits + voices), mission with radio voices.
- The "Personal Data" history lines are a developer joke in romanized Japanese ("kono koro ha nani yatteta ka
  wakaranai desu ... kono moji yometara daibu mazui desu yo!"), a picture. Translate or leave? (user)

## Voices (VOICE.XA) - clip table found (2026-12-10)
- VOICE.XA = 16 channels (file 1, channels 0-15, 37.8 kHz mono), each one long track of clips.
- SLPS_022.37 $800772DC (file 0x66ADC): 414 entries {u8 channel, u8 0, u16 start s, u16 length s, u16 0};
  covers every second of every channel. tools/voiceclips.py list -> work/voice_clips.tsv, cut -> work/audio/clips.
- Player: $8004E690(name, table) opens; $8004E6EC(index) plays: seek VOICE.XA + start*150 - 37 sectors, Setfilter
  (1, channel), ReadS, stop after `length` s. Called from $800194F4 (index from $80075654, set by the game/scene
  scripts each frame) and $8001AE8C (index from $8008442C).
- Clip numbers follow the story: story scene 1 = 1, 2, 3 (ch0), 22-25 (ch1); mission 1 briefing = 40-46 (one per
  page, Circle/NEXT cuts it short); mission 1 intro + play = 26, 27, 28 ... (log: Redux breakpoint at $8004E6EC, a0).
- Request: $8001AADC(index, a1) puts the clip in the queue $80075654 (clips 0-21 = channel 0, short stock radio
  calls?, only when nothing is queued; 22+ always). Stage code calls it with fixed numbers, e.g. MODULE01: 26, 27,
  29, 30, 32-34, 36-39; MODULE02: 49-60; MODULE04: 95-105; MODULE07: 186-200; MODULE08: 219-236; MODULE11:
  320-334; MODULE12: 346-360; MODULE14: 384-395; MODULE15: 404-408 (MODULE03/05/09/10/13 pass a variable).
  Story scenes / briefings play through $8001AE8C (index from $8008442C).
- Subtitles will hook here: clip index + time since start -> our text (like Macross Plus voicesubs).

## Pictures in the game
- Briefing panels (BRF/IMGMSNnn.TIX blocks 9, 11, 13 ...): 176x194, 16 greys, white on transparent black. The game's
  frame covers the left edge: keep text inside x 14..162 as the Japanese does. tools/tixput.py puts a PNG back into
  a TIX block with its own palette (round trip identical apart from two equal transparent entries).
- Test t03: panel 1 of mission 1 in English (draft wording, CabinCondensed-Bold 13/11 px), checked in Redux.

## Picture inventory: what has Japanese (2026-12-10, every TIX/TIM looked at; tools/tixgrey.py for pictures whose
## palette is elsewhere, tools/tixblock.py renders single blocks)
- Briefing text panels: DATA00/BRF/IMGMSNnn.TIX, the 176x194 4-bit blocks (44x194 in VRAM units): 35 panels in 13
  files (MSN01 has 5, of which 2 placeholders "ミッションテキスト 4/5"). The 140x104 8-bit blocks are map pictures.
- Plane descriptions: DATA00/IMAGE020.TIX blocks 191-209 (odd), 10 pictures 288x84 4-bit: Japanese blurb (left
  ~140 px) + English ARMAMENT list (right). Plane name cards 171-189 are English.
- Memory card messages: DATA00/IMAGE040.TIX blocks 7 and 9, 240x252 4-bit, one message per ~11.5 px line
  (22 lines each; block 9 ends with "ダミー" filler lines).
- Controller calibration: SYSTEM/ADJUST.TIX block 3 (240x252, ~20 lines).
- "Personal Data" joke lines (romanized Japanese): DATA00/DEMO/DEMO00_2.TIX picture 0 (block 1, 320x240 8-bit, palette block 0).
- English pictures (2026-12-10, all shown in Redux on test_t06_pics): tools/brfpics.py (31 briefing pages,
  script/en/briefings.txt), tools/planepics.py (planes.tsv), tools/linepics.py (lines.tsv: card + calibration),
  tools/personalpic.py (personal.txt); tools/allpics.py gathers them for build_disc. Real placeholder pages: 4
  (MSN01 b15/b17, MSN06 b09/b11), so 31 real pages.
- Fighter select shows only x 0..~136 of the 288-wide plane picture (the ARMAMENT half is shown elsewhere), so
  the English blurb must stay inside x 11..128. The small header (y 9..14) is partly covered by a banner (original).
- Menu paths (Redux, title.sstate): START, then menus are side by side; OPTION > CALIB = calibration screen
  (digital pad shows "Other controller connected"); GAME START > LOAD GAME > YES = "No memory card inserted".
  States captures/t06m/optmenu.sstate (OPTION menu), captures/t06m2/topmenu.sstate (GAME START selected).
- Trial-version leftovers, probably never shown: DATA00/IMAGE000.TIX "NOTICE!" text; SYSTEM/SOON.TIX
  "1999 夏 発売予定 / 価格未定 / Coming Soon!!". Check whether the program ever loads SOON.TIX (name not in the
  strings seen so far) before translating them.
- No Japanese: story stills (DEMO, EYECATCH: name cards, news screen, files are English), gallery (SPECIAL*),
  debriefing (DEBRF: English mission names), stage files (textures, English HUD font), MOD/TMD textures.

## Free memory (first look, 2026-12-10; mission 1 only)
- RAM zero in all 7 snapshots (story 1, briefing, panel, fighter select, mission intro, flying x2; captures/mem1):
  $801E0A30-$801FE600 (122 KB, just below the stack area), plus small pieces ($80078670 3.4 KB, $80086C50 4.4 KB,
  $801BF000 4 KB) and kernel-area gaps $800075E0-$8000FFFF (not to be trusted). Must be re-checked in every stage
  (bigger levels may use it) before the subtitle code/text goes there. States: mem1/select01, intro01, fly01.

## Drawing hook candidates (2026-12-10, not built yet)
- Frame end $8001A7D8(a0): DrawSync(-1) $8005692C, VSync(a0) $80055814, GsSwapDispBuff $8005ABC4, then
  DrawOTag(buffer + 0x10490) at $8001A824 (buffer = word $80075664[GsGetActiveBuff $8005A9E4]). Replace that jal
  with our routine: add the subtitle sprite, then DrawOTag. Checked: runs every frame in story scenes (60/s),
  briefings, missions (~20/s); not during the select01 state (NOW LOADING screen).
- DrawOTag = $80057984 (also called from $80056C00, library side). libgpu debug level byte $8007A2EE (0 in play):
  its debug message strings (file 0x71D5C-0x71F38, $8008255C...) are printed only at level >= 2 -> room for
  resident code, as Macross Plus (VARS/VON/SUBDRAW).

## Voice subtitles (built 2026-12-10, tools/voicesubs.py; details in its docstring)
- Player variables: state $8008422C (2 = playing), clip $80084260 (gp+0x14AC), sectors read since the clip's start
  $8008427C (gp+0x14C8, updated from CdlGetlocP by the player's poll; zeroed at play). gp = $80082DB4.
  Start position = start*150 - 37 sectors = the zero of our cut WAVs, so cue time * 150 compares directly.
- Game file reader: $8004D9A0(path "\DIR\NAME;1", dest) -> size, synchronous; $8001A910(name, buf) builds the path;
  $8001AA40(1) waits for the voice to stop. Module loader calls the reader at $80019424 (boot + every stage).
- libgpu: DrawOTag $80057984, LoadImage $8005763C, StoreImage $8005769C (all queued), current DRAWENV copy $8007A2FC
  (clip x,y,w,h, offset x,y): story (0,0), briefing (0,240)/(0,0), flight (160,120)/(160,360). All screens 320x240.
- New file SYSTEM/SUBTITLE.BIN at $801E1000 (112 KB with movie lines and a 24-bit buffer, ends at the limit
  $801FD000; stack low point seen $801FE600). tools/memcheck.py checks RAM dumps: block unchanged, stack depth.
- Layout at run time (RENDER, same rule as smallfont.wrap): 3-line picture 256x32 at VRAM (320,478) (palette row
  510); screens whose DRAWENV offset is not at the clip corner (flight, fighter select) wrap at 160 px = between
  the HUD columns (THRUST ends x ~77, weapon list starts x ~246), others at 246 px. Box around the lines only.
  tools/build_disc.py now adds new files (directory record + data at the end of the data track).
- Movies (MODULE00): player $8009F84C(path, buffer *$80084288, 24-bit=1, x, y, last frame); OP.STR last frame
  0x858, INTMISON 0x53C (15 fps, 24-bit 320x240 full screen). Struct $800A86FC (+8 per-frame callback = skip
  check $8009F938, +0x1c last frame); frame number $800B9E80 (from the frame's sector header); frame place x,y
  $800B9E78. Strips are LoadImage'd, then at $8009FCBC `lw v0,8(s6)` -> our MOVHOOK: uploads the subtitle box as
  24-bit pixels into the same frame (after its strips in the queue). The block survives movies (checked).
  INTMISON = story switch case 12 ($800844DC, $80090A1C). Test-only: OP slot plays INTMISON (t11m disc).
- Title screen: 640x240 16-bit; background DATA00/IMAGE011.TIX (16-bit TIM 320x240 at 640,256) drawn stretched 2x
  wide at half brightness -> credit drawn into it squeezed (tools/titlepic.py).
- Staff roll: MODULE13/15 hold it as romanized ASCII already (STAFF, DIRECTOR ...): nothing to translate.
- IMAGE000 block 5 "NOTICE!" = trial-version warning, never shown by the retail boot: left in Japanese.
- Mission jumps (test only): tools/redux/plans/jump.lua keeps the progress byte $80085908 = mission-1 while the
  walk1 presses run (MODULE00 picks module = byte+1, 6 -> 7, 11 -> 14 by a flag).
- Pad: buffer $800842C0 {status, type, 2 button bytes}; read every frame at $8001894C (both ports). DuckStation
  driver tools/ds_gdb.py (from Cosmowarrior Zero) writes buttons there; tools/ds_check.py = walk1 in DuckStation.
- Checked in Redux (test_t08_subs, captures/t08): story 1, Personal Data, briefing, mission intro and flight lines
  appear in time with the voices.

## Untranslated-content audit (2026-12-11)
- Every disc file type: TIX (121 files, 1,421 pictures, all looked at 2026-12-10), TIM (3: DATA99 planet/cloud
  pictures), MOD (plane/enemy models: tools/timscan.py finds 46 embedded TIM textures, no text; the undrawn ones are
  2x1 / 8x32 colour strips), TMD (models), TOX (= Sony TOD animation: 'P' file id, motion for in-engine scenes),
  BGD/CEL/POS (BG tile maps pointing at TIX textures), PAC (sound: VAB banks + SEQ), BIN (code), XA, STR, CNF.
- Movies at 1 frame/s: only English text on screen (OP roster screen ~34 s, INTMISON monitor ~12 s, the crawl).
- Sound banks: 437 samples (239 >= 0.4 s) through Whisper large-v3: no speech (stock hallucinations, sound words;
  a few "hai"-like hits only in music banks = instruments). CD tracks 2, 3: instrumental (no words heard).
- SYSTEM/SOON.TIX ("Coming Soon", Japanese): no program file names it -> never shown. IMAGE000 NOTICE: never shown.
- Only Shift-JIS text: the save title ＭＡＣＲＯＳＳＶＦ－Ｘ２ (full-width Latin, already readable).
- VRAM dumps (missions 1, 2, 5, 10, 15): only English text textures.
