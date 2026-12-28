# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check, not started. Phases 0–6 passed 2026-12-28.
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
  **The standard build is still the identity build: none of the English is on the disc yet.**
- **Next:** phase 7.
  1. In `build.py`'s `main`, pass an edit that writes `gfx.redraw()` into the tree and calls `lettering.patch` with the
     lines from `script/` (split staff entries at `|`).
  2. The names are too long for `lettering.STAFF`. Keep that layout for the marker and add a packed one for the English:
     the 24 names fit in 12 of the 14 texture rows (`docs/re/text.md`). Update `export_boxes` and `docs/boxes.tsv` to match.
  3. Check with `boxes.py`, `romdiff.py` ranges and a cold boot of config, card, credits, player select, slot and map.
  Set the phase's check in `docs/status.json`. `docs/polish.md` is fully ticked.
- **For later:** the signs `FALLING ROCKS!` (stage 1) and `↑AHEAD…!!` (stage 6) are above the stage start, so phase 8
  needs to scroll or climb to shoot them. The slot's MISS plate and the bonus tag need a play or a poke too. Use the
  credits palette fix in `tools/lettering.py` (see `docs/re/debug.md`). The teaser (`BG_2_T*`) is never shown by the
  retail game; D5 still says to redraw it, and the `teaser` warp shows it. README still has template placeholders.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless). The redraws have only
  been seen as images, not in the emulator.
- **Open bugs:** none
- **Waiting on the user** (not blocking; the current choice stands until told otherwise):
  - The staff names are read the usual way (e.g. 一輝 = Kazuki, 美芳 = Miyoshi); no source confirms them. MobyGames has a
    credits page but refuses automated access. Corrections go in `glossary.md` and `script/staff.json`.
  - The bonus tag says `10000 PTS`: "POINTS" does not fit the 48-pixel plate. It is the only abbreviation.
