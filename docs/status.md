# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Phases 0–4 passed 2026-12-28.
- **Done:** repo, emulator and tools wired; recon in `docs/re/` (all text is 47 fixed Shift-JIS strings in the EXE
  drawn with the BIOS font; the rest of the Japanese is in plain TIM images, `docs/re/graphics.md`; no speech needing
  subtitles; no earlier patch). Debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 27 screens from a cold boot
  (stages 1-7, menus, save/load, slot, game over, stage clear, ending, credits, unused teaser) and `--var STR=n`
  shows any of the 47 strings in the game's own box (`docs/re/debug.md`). No save editor is needed.
  The build repacks the full cue, verifies audio, then keeps only track 1. Identity and a temporary EXE edit
  passed (`tests/test_build.py`, `docs/re/disc.md`). Leave `build_track1`'s default unedited for the identity test.
  Extracted all 47 slots to `script/` with `tools/extract.py` and `tbl/jp.tbl`. Six extraction tests verify
  all 1,692 bytes and 48 pointers against the original disc. See `docs/re/text.md` for IDs and viewer order.
- **Next:** phase 5. Set the width check in `docs/status.json`, test the two-ASCII-glyph hook proposed in
  `docs/re/text.md`, boot a marker build and measure each box in-game with proof shots for `boxes.py`.
- **For later:** the signs `落石注意!` (stage 1) and `↑この先,…!!` (stage 6) are above the stage start, so phase 8
  needs to scroll or climb to shoot them. The staff-name strings are drawn into VRAM but no frame of the warped ending
  showed them (`docs/re/debug.md`): settle that before phase 5 measures their box. The teaser (`BG_2_T*`) is never
  shown by the retail game; D5 still says to redraw it.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless).
- **Open bugs:** none
- **Waiting on the user:** nothing
