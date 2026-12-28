# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator, not started. Phases 0–6 passed 2026-12-28, phase 7 on 2026-12-29.
- **Done:** repo, emulator and tools wired; recon in `docs/re/` (47 fixed Shift-JIS strings in the EXE drawn with the
  BIOS font; the rest of the Japanese is in plain TIM images; no speech needing subtitles; no earlier patch).
  Debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 27 screens from a cold boot, and `--var STR=n` shows any of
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
- **Next:** phase 8. Set its check to `python -X utf8 tools/skill.py qa_gate.py check work/qa/manifest.tsv
  work/qa/verdicts`, tour the scenes, dialogue crops at `--zoom 2`, visual-QA verdicts from codex (`review_agent.py`),
  stress saves, `textcover.py`.
- **For later:** the signs `FALLING ROCKS!` (stage 1) and `↑AHEAD…!!` (stage 6) are above the stage start, so phase 8
  needs to scroll or climb to shoot them. The slot's MISS plate and the bonus tag need a play or a poke too. Use the
  credits palette fix in `tools/lettering.py` (see `docs/re/debug.md`). The teaser (`BG_2_T*`) is never shown by the
  retail game; D5 still says to redraw it, and the `teaser` warp shows it. README still has template placeholders.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless). In the emulator so far:
  player select, slot panel, map footer and teaser; not yet the MISS plate, bonus tag or the two signs.
- **Open bugs:** none
- **Waiting on the user** (not blocking; the current choice stands until told otherwise):
  - The staff names are read the usual way (e.g. 一輝 = Kazuki, 美芳 = Miyoshi); no source confirms them. MobyGames has a
    credits page but refuses automated access. Corrections go in `glossary.md` and `script/staff.json`.
  - The bonus tag says `10000 PTS`: "POINTS" does not fit the 48-pixel plate. It is the only abbreviation.
