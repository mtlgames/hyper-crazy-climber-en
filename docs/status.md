# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Phases 0–5 passed 2026-12-28.
- **Done:** repo, emulator and tools wired; recon in `docs/re/` (all text is 47 fixed Shift-JIS strings in the EXE
  drawn with the BIOS font; the rest of the Japanese is in plain TIM images, `docs/re/graphics.md`; no speech needing
  subtitles; no earlier patch). Debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 27 screens from a cold boot
  (stages 1-7, menus, save/load, slot, game over, stage clear, ending, credits, unused teaser) and `--var STR=n`
  shows any of the 47 strings in the game's own box (`docs/re/debug.md`). No save editor is needed.
  The build repacks the full cue, verifies audio, then keeps only track 1. Identity and a temporary EXE edit
  passed (`tests/test_build.py`, `docs/re/disc.md`). Leave `build_track1`'s default unedited for the identity test.
  Extracted all 47 slots to `script/` with `tools/extract.py` and `tbl/jp.tbl`. Six extraction tests verify
  all 1,692 bytes and 48 pointers against the original disc. See `docs/re/text.md` for IDs and viewer order.
  `python -X utf8 tools/marker.py` builds `build/marker.cue` separately, smoke boots, checks the pixels of
  95 printable glyphs and 57 visible fields, then runs `boxes.py` (zero problems). Shots and TSV in
  `work/qa/marker/`. All 12 tests passed. The standard build is still the identity build.
- **Next:** phase 6. Set the check for translation, review, story pass and graphics in `docs/status.json`.
  Use `docs/boxes.tsv` and `docs/re/text.md` before batching. The 14 staff slots hold 24 individual labels.
  Preserve full names, reallocating sprite widths and remeasuring if needed. Keep the original JP slots intact.
  The English font, layout and insertion code are in `tools/lettering.py`. Use the harness's codex review agent.
- **For later:** the signs `落石注意!` (stage 1) and `↑この先,…!!` (stage 6) are above the stage start, so phase 8
  needs to scroll or climb to shoot them. Use the credits palette fix in `tools/lettering.py` for the English
  build (see `docs/re/debug.md`). The teaser (`BG_2_T*`) is never
  shown by the retail game; D5 still says to redraw it.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless).
- **Open bugs:** none
- **Waiting on the user:** nothing
