# Hyper Crazy Climber · English patch {VERSION}

An unofficial fan translation for the Japanese PlayStation game. You need your own copy of
[Hyper Crazy Climber (Japan), SLPS-00248](http://redump.org/discs/quicksearch/hyper-crazy-climber/).
No pre-patched disc images are included. Please share only the patch.

## Check your disc

Use a cue sheet and 18 separate BIN files. Apply the patch only to
`Hyper Crazy Climber (Japan) (Track 01).bin` (MODE2/2352).

| Track 1 | Identification |
|---|---|
| Original | {BASE} |
| Original MD5 | `1ee17d7c28bfd4f0906316f7f33965a7` |
| Patched | {PATCHED} |

## Apply the patch

1. Keep the original dump intact. Extract the ZIP beside your original cue sheet. Make an empty
   subfolder called `English`. Copy the cue sheet and audio tracks 02 through 18 into that folder.
2. Run [xdelta3](https://github.com/jmacd/xdelta-gpl/releases) from the folder containing the original track 01.
   Use your executable's filename in place of `xdelta3` if necessary.

   ```sh
   xdelta3 -d -B 136956960 -s "Hyper Crazy Climber (Japan) (Track 01).bin" "hyper-crazy-climber_en_v{VERSION}.xdelta" "English/Hyper Crazy Climber (Japan) (Track 01).bin"
   ```

3. Check the patched track against the table. Keep the original filenames so the copied cue can find every track.
4. Cold boot `English/Hyper Crazy Climber (Japan).cue` in your emulator. Loading a Japanese savestate can
   bring back the old code and graphics. Tested in PCSX-Redux qa-3 with the Japanese SCPH-5500 BIOS.

## Translation status

| Part | Status |
|---|---|
| Controls, sound test and memory card prompts | Translated |
| Player select, map, slot machine, signs, bonus tag and unused teaser | Translated |
| Title and existing English labels | Preserved |
| Dialogue and name entry | Neither occurs in this game |
| Movies and audio | No movie dialogue to subtitle. Original audio preserved. |
| Staff roll | Names romanized, English job titles preserved |

## Known issues

Some staff name readings are uncertain. The 48-pixel bonus tag uses `10000 PTS`.
The original English credits still end with “Thank You For Your Playing.”

## Credits

Hyper Crazy Climber © 1996 Nihon Bussan Co., Ltd. This project is independent of the publisher.
English patch by minhnhattonthat with extensive AI assistance, including OpenAI Codex for review and testing.
Artwork uses lettering drawn for this project and Liberation Sans Bold (SIL Open Font License 1.1).
Please [report problems](https://github.com/mtlgames/hyper-crazy-climber-en/issues) with the patch version,
emulator and steps to reproduce them.
