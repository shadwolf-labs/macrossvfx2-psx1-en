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
- Files probably opened by name (ISO directory) - not checked yet. Check for a program-side position table
  before moving any file (Macross Plus had one).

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
