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

IDs 16-29 are the staff strings. The English build packs their names into other rows, so there the viewer reads each
name through its sprite descriptor (RAM 0x800EEF64). Two names that do not fit one box alternate between its records
(config rows, credit roll); `--var FIELD=1|2` picks one, and picks the one shown in the single-line card window.
On the English credit roll the viewer also points every name sprite at the shown rows, for any string ID. The retail
and marker discs keep the slot's own row. `tests/test_viewer.py` checks all three (`--var STAFF_DUMP=1` logs what
each staff string shows; `--var ROLL_DUMP=1` on `credits` logs what the roll's sprites sample after the upload).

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

## Staff names in the credits

0x800B0318 uploads 14 rows at VRAM (896,256). The loop at 0x800B0518 reads 56 pairs of
16-bit (scroll tick, screen x) at EXE 0x273C and sprite IDs at 0x2820. IDs 1–24 are staff
sprites, some repeated. IDs ≥32 are role and other graphics. Each is drawn twice, the second
copy offset by (1,1) and darkened for the shadow. For staff sprite n, EXE offset
`0xDF764 + (n - 1) * 28` holds `u16 width,height,page; u8 u,v; u16 clut_x,clut_y`.

The original warped roll emits the correct GPU packets but the CLUT at (0,511) is empty.
Adding `--script tools/debug/palette.lua` to the original credits warp makes the Japanese names
visible using the gradient at (0,485). This only establishes what happens on the warp, which
skips earlier screens. The English patch selects this loaded palette in the descriptors and
centres each sprite in every occurrence. Use the ordinary warp without the palette probe for QA.

## Marker viewer

`--var PAGE=n` on `config_sound` puts four successive strings starting at STR n into the four
real help rows. Add `--var GLYPHS=1` to stress all 95 printable ASCII glyphs and two spaces.
On `save_done`, PAGE selects three successive strings for the three-line card window by passing
the format prompt records and count to 0x800B361C. Without PAGE the normal single message appears.
For `credits`, `--var SETTLE=6000 --shot-every 150` covers the name roll. `tools/marker.py`
uses these modes from cold boots. It writes proof shots under `work/qa/marker/`.

## Not covered

- The signs `落石注意!` (stage 1) and `↑この先,…!!` (stage 6) sit higher up than the stage start the warp lands on;
  phase 8 needs a scroll or climb to shoot them.
- The continue screen (English already) and states 4 and 10.
