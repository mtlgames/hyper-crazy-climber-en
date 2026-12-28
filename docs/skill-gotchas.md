# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- SKILL.md Step 0: `setup_repo.py --rom` hashes one file; a multi-track PS1 disc needs every .bin and the .cue added to `rom.sha1` by hand (`sha1sum rom/*`).
- platform-ps1.md: PCSX-Redux accepts a cue whose FILE lines point outside its folder (`../rom/... (Track 02).bin`), so a build needs only its own track 1. Boot to title tested; CD audio playback not yet.
- platform-ps1.md: If mkpsxiso changes only sector 16 when rebuilding a data track, check whether the volume size includes audio. Here, unpacking the full cue and splitting the rebuilt image at the original track 1 length gives an exact match.
- emulator-qa.md §Debug tool: `warp.lua.template` waits for a RAM flag and pokes it; a game whose state machine reads a jump table is warped more reliably from an exec hook on the dispatcher (override the loaded state register and the byte together), which needs no safe-screen flag.
- emulator-qa.md §emu.py: a probe run that starts into an unloaded screen shows as exit 124 "got 1 s of CPU": the game crashed and `--debugger` paused it, not a starved machine.
- platform-ps1.md: A cold warp can show textures in VRAM and correct sprite packets yet leave all names transparent. Check the CLUT selected by each packet against the palettes loaded on that route.
