# Debug tool

`tools/debug/warp.lua` boots cold and lands on a named screen; `tools/debug/scenes.tsv` lists the scenes. All hooks
need `--debugger` (near full speed on the qa-3 PCSX-Redux). Regenerate every state with a proof shot:

```
python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/hyper-crazy-climber_en.cue --warp tools/debug/warp.lua --out work/states --jobs 3 --debugger --frames 14000
```

One scene: `emu.py ... --script tools/debug/warp.lua --var "SCENE='stage3'" --debugger --frames 14000`.
The run stops itself once the screen has settled. No save editor is needed: the warps reach every screen, and the
`load` and `save_done` scenes cover the memory card windows.
`--var STR=n` shows string n (0-46) in the box of that scene's table (`config`, `credits`, `save_done`, `load`).
`--var CHAR=1|2` picks the bunny or robot on the way through player select.

## Game state (verified by the warps)

| RAM | What |
|---|---|
| 0x80108E80 | main state; dispatcher at 0x80013610, jump table at 0x80010000 |
| 0x80108D7C | sub-state inside a state (title: 1 press start, 3 menu, 5 load, 6 config or movie viewer) |
| 0x80108F40 | stage round, 0-6 |
| 0x80108DC0 | game mode chosen on the title menu (0 new game through the stage map) |
| 0x80108C6C | climber (0 climber) |

Main states: 0 boot, 1 player select, 2 load stage, 3 gameplay, 4 not identified, 5 game over, 6 stage clear fly-over,
7 logo movies and title, 8 stage result (round 6: ending movie and credits), 9 item slot, 10 not identified,
11 stage map, 12 movie viewer, 13 time map.

Function 0x80059718 (called only by 0x80059658, which nothing calls) shows the `BG_2_T1/T2` "coming soon" picture:
the retail game never shows it. The leftover debug menu at 0x80014458 was not needed.

The `BONUS_S*.TIM` sprites (with the 10000点 tag) are bonus characters inside the stages, not separate stages.

## Open: staff names in the credits

The 14 staff-name strings are rendered into VRAM (near x 896, y 256, seen in a dump during the roll), but no frame
of the warped ending (shots every 200 frames) shows them beside the role titles. Before translating them, find the
primitive that should draw them (function 0x800B0318) or confirm the retail game never shows them.

## Not covered

- The signs `落石注意!` (stage 1) and `↑この先,…!!` (stage 6) sit higher up than the stage start the warp lands on;
  phase 8 needs a scroll or climb to shoot them.
- The continue screen (English already) and states 4 and 10.
