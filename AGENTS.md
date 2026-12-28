# Hyper Crazy Climber (PS1) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: the SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work. `python tools/skill.py <script>.py ...` runs a skill script from any shell.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`        -> build/hyper-crazy-climber_en.cue + .bin (checks the dump against `rom.sha1` first; the audio tracks are read from `rom/`)
- Markers:  `python -X utf8 tools/marker.py` -> build/marker.cue + .bin, cold-boot pixel and width checks. Requires Pillow, NumPy and `python tools/skill.py fetch_emu.py armips --version v0.11.0` (also needed by tests).
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Graphics: `python -X utf8 tools/gfx.py` -> work/gfx/en/ (JP and EN pictures, zoomed pairs c1-c8.png; wording in `script/graphics.json`)
- Review:   `python -X utf8 tools/batches.py chapters`, `... batches.py pairs b001 --out work/review/b001.txt`, `tools/gfx.py`, then `python -X utf8 tools/review.py` (lines, story, art by codex)
- Tour:     `python -X utf8 tools/tour.py en` (and `jp`) -> every screen in `work/qa/tour/`, all English text pixel-checked; the visual-QA steps after it: `docs/re/debug.md`
- Smoke:    `python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='stage3'" --debugger --frames 14000` (scenes, string viewer and the all-scene regen: `docs/re/debug.md`); never ask the user to play to a scene
- Release:  `python -X utf8 tools/release.py --version X.Y` (added in phase 9: patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/skill.py clean.py` (lists rebuildable/downloadable files; `--yes` deletes)
- Once per clone: `git config core.hooksPath tools/hooks`

## Paths
- Original disc: `rom/Hyper Crazy Climber (Japan).cue` + 18 .bin tracks (gitignored; SHA-1s in `rom.sha1`, checked by `tools/check_rom.py`). Track 1 is data (MODE2/2352), 2-18 are CD audio.
- Emulator: this repo's own PCSX-Redux in `tools/pcsx/` (release `qa-3`, `fetch_emu.py pcsx --version qa-3`, https://github.com/mtlgames/pcsx-redux/releases/download/qa-3/pcsx-redux-qa-f22bab49-win64.zip). BIOS: `tools/bios/scph5500.bin` (`fetch_emu.py psx-bios`). Also `tools/mkpsxiso/` (v2.30) and `tools/xdelta3/` (v3.1.0). All gitignored.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
