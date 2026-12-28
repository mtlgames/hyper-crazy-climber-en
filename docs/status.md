# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Phase 0 (Setup) passed 2026-12-28.
- **Done:** repo wired (hooks, `rom.sha1` for all 18 tracks + cue, `tools/skill.py`); emulator, BIOS, mkpsxiso and xdelta3 fetched into `tools/`; emulator self-check passed on the original disc (boot, scripted input, Lua); the in-session guard canary was blocked; `doctor.py` all PASS. `tools/build.py` copies track 1 unchanged for now, and the built disc boots to the title.
- **Not checked:** keyboard input in the emulator's window (this run is unattended and headless; only scripted input was tested).
- **Next:** phase 1: list the disc's files, look for earlier patches, find text encoding, font and graphics text, write `docs/re/`. The title screen is already in English ("HYPER CRAZY CLIMBER", "PRESS START BUTTON"); the prompt blinks from about frame 2900 of a cold boot, so press Start after that.
- **Open bugs:** none
- **Waiting on the user:** nothing
