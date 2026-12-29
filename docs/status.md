# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release passed 2026-12-29. All phases complete. Version 1.0 was published 2026-12-29:
  https://github.com/mtlgames/hyper-crazy-climber-en/releases/tag/v1.0 (repo made public the same day; the downloaded
  ZIP matches the local one).
- **Done:** repo, emulator and tools wired; recon in `docs/re/` (47 fixed Shift-JIS strings in the EXE drawn with the
  BIOS font; the rest of the Japanese is in plain TIM images; no speech needing subtitles; no earlier patch).
  Debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 40 screens from a cold boot, and `--var STR=n` shows any of
  the 47 strings in the game's own box (`docs/re/debug.md`). No save editor is needed.
  The build repacks the full cue, verifies audio, then keeps only track 1 (`docs/re/disc.md`). Leave `build_track1`'s
  default unedited for the identity test. `tools/marker.py` builds and checks `build/marker.cue` separately.
  Phase 6: all 47 slots and 21 graphics texts are in English in `script/` (`batches.py lint`: 0 problems).
  `tools/gfx.py` redraws the 16 TIMs (`docs/re/graphics.md`). Codex reviewed the lines, both story chapters and the
  redraws; the second round had no Critical or Important findings (`tools/review.py`). After it only the metal
  background of the slot panel changed; phase 8 looks at that panel again anyway.
  Phase 7: `tools/build.py` now ships the English (text and the 16 TIMs), with the staff names packed into new
  texture rows. `tests/test_english.py` checks that nothing else on the disc changed (`tools/allowed.txt`) and that
  the lines fit their boxes. All 27 warp scenes boot on the English build (`work/states/` is from it now), and all
  24 names were pixel-matched on the credit roll.
  The phase 7 review's three Important findings are fixed: the string viewer finds the packed staff names; every EXE
  write is logged and checked by `romdiff.py --writes`, apart from the tightened `tools/allowed.txt`; and
  `tools/scan.py` runs `jp_left.py` on the English and marker executables (0 hits, no exceptions needed).
  The second review's one Important finding is fixed too: the viewer repoints the credit sprites for every string
  (ID 16 shares its address with the viewer's first buffer), tested on what the sprites sample.
  Three Minor findings from both reviews are open: the width test skips when a proof shot is missing, the packed sprite test
  divides U and V, and no test checks for branches into the hook (the retail bytes at both sites are now pinned).
  Phase 8: `tools/tour.py` shoots 64 jobs on the English and Japanese discs. All 47 strings were shown and match
  `script/` pixel by pixel; every redrawn picture has a close-up; codex passed all 99 sheets. It caught one real
  mistake (a comma splice in the sound test help), and the type 3 controller help was reworded. The same chapter then
  passed a new story review. Blank, full and saved memory cards and the highest score were tried as stress cases.
  Phase 9: three agents played the candidate. All reports resolved in `docs/bugs.md`. New Game initializes the
  controls. The cold stage shortcut skips that step on both discs. From the initialized map, Type 2 climbing worked
  on all seven stages and in the bonus round (`docs/re/debug.md`). The unused teaser needs a warp.
  Four page screenshots committed. `python -X utf8 tools/release.py --version 1.0 --force` passed 33 tests,
  lint, smoke, Japanese scan, both QA manifests, scope (0 scenes), text coverage (47/47), widths, debug check,
  clean reapplication, patch audit and ZIP check. The command replaces local v1.0 outputs for harness reruns.
  `release/hyper-crazy-climber_en_v1.0.zip` contains just the xdelta and README. Track 1 SHA-1
  `d3af99544b5964e054ddf8d468668bfc94b36276` (CRC32 E462CA9B). Boot `build/hyper-crazy-climber_en.cue`.
  A second cold boot from the copied retail cue passed after applying the ZIP's README command (`work/qa/zip-smoke`).
  Human QA: the owner played one short session on the 1.0 build and filed no reports. It read 2 of the 47 strings, so
  it adds little text coverage. For another session, pass `--play-arg=--hook=tools/debug/textlog.lua` to
  `humanqa.py serve` so reports name the line on screen.
- **Next:** no further phase. Handle player reports from GitHub issues. Repeat the tour and reviews on changes as in
  `docs/re/debug.md`.
- **Disk:** free space fluctuates on C:. `tools/check.py` runs suites one at a time below 4 GiB free.
- **Not checked:** a full clear, two-controller play, keyboard input in the GUI and audio playback. The gates cover
  the surveyed text and scenes only. Main state 4 is unidentified.
- **Open bugs:** none
- **Waiting on the user** (not blocking; the current choice stands until told otherwise):
  - The staff names are read the usual way (e.g. 一輝 = Kazuki, 美芳 = Miyoshi); no source confirms them. MobyGames has a
    credits page but refuses automated access. Corrections go in `glossary.md` and `script/staff.json`.
  - The bonus tag says `10000 PTS`: "POINTS" does not fit the 48-pixel plate. It is the only abbreviation.
