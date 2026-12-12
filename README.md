# Macross VF-X2 (PlayStation) — English Translation

An English fan translation of *Macross VF-X2* (マクロス VF-X2, Bandai Visual, developed by UNiT, 1999,
SLPS-02237) for the Sony PlayStation, by **shadwolf-labs**.

**Current version: 1.0** (11 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The opening movie with its narration subtitled](screenshots/opening_movie.png)

![A story scene](screenshots/story_scene.png)
![Aegis Focker's Personal Data screen](screenshots/personal_data.png)

![A mission briefing](screenshots/briefing.png)
![Fighter select](screenshots/fighter_select.png)

![Radio voices subtitled during a mission](screenshots/mission_radio.png)

## Translated

- English subtitles for all the game's voiced dialogue (about two hours of voice, 1,825 lines): the story scenes,
  the mission briefings, and the radio talk during missions. The original game shows no text for any of it.
  In flight the subtitles sit between the HUD's thrust meter and weapon list, so they don't cover the gauges.
- Subtitles for the spoken lines in the opening movie and the mid-game movie (songs are not subtitled)
- Every mission briefing page (31 pages)
- The plane descriptions on the fighter select screen
- The memory-card messages and the controller setup screen
- The "Personal Data" screen's developer joke lines
- The title screen, which now has a credit line

The menus, mission names, results screens and staff roll were already in English in the original game.

Names use the game's own English spellings where it prints them (Aegis Focker, Syun Tohma, Suzie Newtlet,
Gilliam Angreat ...). Otherwise they use the usual Macross romanizations.

## Patching

Only Track 1 (the data track) is patched. Tracks 2 and 3 (the CD audio) and the `.cue` stay as they are.

| Your copy (Redump) | Patch |
|---|---|
| `Macross VF-X2 (Japan) (Track 1).bin` (SLPS-02237) | `Macross.VF-X2.Japan.Track.1.English.1.0.xdelta` |

Apply the patch to the Track 1 `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or
another xdelta patcher. Keep the patched file's name as `Macross VF-X2 (Japan) (Track 1).bin`, or edit the `.cue`
to match. It goes next to the original Track 2 and Track 3 `.bin` files and the `.cue`.
The patch refuses a file that is not the right dump. Tested with Delta Patcher 3.1.6.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Track 1 | 430,867,584 | 9696EADB | 1d54a44b3b7320994cb4ad8cc72b17e6 | f7e0d5b2175850b77d5bd8e2efd2123d74240af9 |
| Track 2 | 47,451,600 | 2E07F6EB | 5f994376743b2be61867e2b54cc4510a | 68f587366f2ad490fe47d9c14056cb087ab47c46 |
| Track 3 | 37,573,200 | B65806D8 | b61fdb66b75a7e2919d6c53251f3a077 | 4bda128d58304d25207af2ffa564fd2493771db8 |

Track 1 after patching:

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Track 1 (English 1.0) | 430,867,584 | AABD4174 | d0fb3d02a92ffaa27080076e1b287595 | 6c288711cafd24ae9720401b0c6cb542f3d1da4d |

The patched game is meant to run on a real PlayStation. It was tested in PCSX-Redux and DuckStation.

## Known limitations

- Some minor names (call signs, planets, a few characters) have no official English spelling. They are our
  readings.
- A handful of radio lines are hard to make out under the sound effects. Their subtitles are our best reading,
  checked against several speech-recognition models.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow).
No game data is included in this repository. Put the Redump `.bin`/`.cue` files in the project folder and extract the
disc files to `work/disc/` with `tools/disc.py`. Then `python -X utf8 tools/build_all.py NAME` writes
`test_NAME/`, and `python -X utf8 tools/release.py VERSION` makes the patch. The English text is in
[`script/en/`](script/en/). [`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: Cabin Condensed (SIL Open Font License, `tools/fonts/LICENSE_CABIN_OFL.txt`) and DejaVu
(`tools/fonts/LICENSE_DEJAVU`).
*Macross* © Big West; *Macross VF-X2* © 1999 Big West / Bandai Visual, developed by UNiT. This is an unofficial
fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-11): first release.
