# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- SKILL.md Step 0: `setup_repo.py --rom` hashes one file; a multi-track PS1 disc needs every .bin and the .cue added to `rom.sha1` by hand (`sha1sum rom/*`).
- platform-ps1.md: PCSX-Redux accepts a cue whose FILE lines point outside its folder (`../rom/... (Track 02).bin`), so a build needs only its own track 1. Boot to title tested; CD audio playback not yet.
- platform-ps1.md: If mkpsxiso changes only sector 16 when rebuilding a data track, check whether the volume size includes audio. Here, unpacking the full cue and splitting the rebuilt image at the original track 1 length gives an exact match.
- emulator-qa.md §Debug tool: `warp.lua.template` waits for a RAM flag and pokes it; a game whose state machine reads a jump table is warped more reliably from an exec hook on the dispatcher (override the loaded state register and the byte together), which needs no safe-screen flag.
- emulator-qa.md §emu.py: a probe run that starts into an unloaded screen shows as exit 124 "got 1 s of CPU": the game crashed and `--debugger` paused it, not a starved machine.
- translation.md §Batch design: `batches.py check` flags every fixed-width slot padded with fullwidth spaces ("trailing blank differs"): strip the JP's padding in `problems()`. `split` also skips slots whose JP is all fullwidth Latin (needs_english), so write those with `fix`.
- graphics.md §Edit and re-import: list the graphics texts in `script/graphics.json` (id, jp, en): the lint, pairs, chapters and story pass then cover them with the strings, and the redraw tool reads its wording there.
- graphics.md §Find the source (PS1): scan the EXE for sprite records with the TIM's texture page and CLUT position; they give each label's visible width, which can be narrower than the free texture beside it.
- platform-ps1.md: A cold warp can show textures in VRAM and correct sprite packets yet leave all names transparent. Check the CLUT selected by each packet against the palettes loaded on that route.
- emulator-qa.md §Visual QA: when the build keeps the original's timing, run the same warps on both discs and diff the shots per scene (`tools/debug/tourdiff.py`): any change outside the translated text shows at once, and every sheet gets a JP twin.
- emulator-qa.md §Visual QA: codex misread small pixel letters (an H "missing its upright") on a full-frame sheet and passed them on a 4x close-up: give each redrawn picture its own `sheet.py --crop --zoom 4` sheet.
- emulator-qa.md §Debug tool: warping straight into a memory card window skips the game's own card read, so a saved card looks empty. Go in through the title menu.
- platform-ps1.md: mkpsxiso "Cannot open or create output image file" during tests meant a full disk (2 GB free; each build test writes several disc images), not a bad build.
- emulator-qa.md §Agent playtest: a warp can skip initialization of lives and hand controls even with a working pause button. Reach the map via New Game and warp from that state for playable starts.
- pipeline.md §Release: qa_gate.py scope returns 0 even with scenes listed. Check stdout for scene rows (the count goes to stderr).
- human-qa.md §The Orca tab: `serve --orca` opens the tab before `serve_forever()`, so the page and `orca tab create` wait on each other for up to 30 s after "human QA tab at ..." prints. Wait for HTTP 200 before calling it ready; the ConnectionAbortedError tracebacks from that window are harmless.
