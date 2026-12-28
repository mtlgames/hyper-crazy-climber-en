# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Phases 0 (Setup) and 1 (Research and recon) passed 2026-12-28.
- **Done:** repo, emulator and tools wired (`doctor.py` all PASS); `tools/build.py` copies track 1 unchanged and the
  built disc boots to the title. Recon in `docs/re/`: all text is 47 fixed 32-byte Shift-JIS strings in the EXE
  drawn with the BIOS font; the rest of the Japanese is in plain TIM images (list in `docs/re/graphics.md`); no
  speech needing subtitles; no earlier patch.
- **Next:** phase 2. Try the leftover debug menu (function 0x80014458, `docs/re/disc.md`) from a PCSX-Redux Lua
  script to warp to stages; scenes needed: player select, stage map, each stage 1-7, bonus stages, item slot,
  save/load screens (memory card messages), config help, ending, credits, game over, and wherever the
  `BG_2_T*` teaser shows. Then `tools/debug/warp.lua` and `tools/debug/scenes.tsv`. The title's "PRESS START"
  blinks from about frame 2900 of a cold boot, so press Start after that.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless).
- **Open bugs:** none
- **Waiting on the user:** nothing
