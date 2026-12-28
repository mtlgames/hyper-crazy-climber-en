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
| 0x80108F88 | coins in the item slot (halfword) |
| 0x80108B38 | score, capped at 9999999 |
| 0x80109094 | stages cleared, for the map: the slot machine opens at 2, stage 7 at 6 |
| 0x80108CDC | per stage: bonus round crystal won (drawn on the map) |
| 0x80108E38 | crystals caught in the bonus round; 100 end it |
| 0x80108C48 | bonus round seconds left; frame counter at 0x80108B30 |
| 0x80108E8C | bonus round prize: 0 none, 1 crystal, 2 the 10000 PTS tag (0x80108C18 set) |
| 0x8017601A | scroll y of the stage background, 3072 at the start (stage 1 sign near 1840, stage 6 sign near 1530) |
| 0x80108E78 / 0x80108E4C | pad held / pressed |

Main states: 0 boot, 1 player select, 2 load stage, 3 gameplay, 4 not identified, 5 game over, 6 stage clear fly-over,
7 logo movies and title, 8 stage result (round 6: ending movie and credits), 9 item slot, 10 bonus round,
11 stage map, 12 movie viewer, 13 time map.

0x800B16B0 draws one string (record in a0, pointer at +16): `tools/debug/textlog.lua` logs it for `textcover.py`.

Climbing: two pad probes (controller types 1 and 2) did not move the climber. Phase 9's playtest needs this solved;
the signs are reached by poking the scroll instead.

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

## Screen tour and visual QA

`tools/tour.py [en] [jp] [JOB ..]` shoots every scene on both discs (about 90 s for both). It compares every help line,
card message and staff name with `script/`, and fails on a miss. `tools/debug/cards.py` makes its blank and full memory
cards; `load_done` loads the card `save_done` wrote. Other `warp.lua` options: `SNAP={60,120}` extra shots,
`MAX=1` highest score, `STAGE=n`. `tools/debug/tourdiff.py` lists where the two discs' shots differ.

After a tour:

```
python -X utf8 tools/skill.py textcover.py work/qa/runs/en build/strings.tsv
python -X utf8 tools/skill.py qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/hyper-crazy-climber_en.bin --text-src script/config.json script/memcard.json script/staff.json --export build/text.tsv --cover work/qa/runs/en --strings build/strings.tsv
python -X utf8 tools/skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 28 --out-dir work/qa/chunks
python -X utf8 tools/skill.py vqa.py codex <chunk files> --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md --jp work/qa/tour_jp --batch 8 --jobs 5 --passes 2
python -X utf8 tools/skill.py qa_gate.py check work/qa/manifest.tsv work/qa/verdicts --polish docs/polish.md
```

## Playable stage starts

For screenshots the cold stage warp skips the title menu. Both discs then show zero spare lives and
ignore the hand controls. For a playtest, start New Game first. From the current build's title_menu
state, these commands choose the default character, save the initialized map, enter the bonus round
and move the climber. Substitute `stage1` through `stage7` for `bonus` to practice a stage.

```
python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/rc/new_map --state-in work/states/title_menu.sstate --route-str "10 -;6 circle;590 -;6 circle;680 -" --state-out work/rc/new_map.sstate
python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/rc/new_bonus --state-in work/rc/new_map.sstate --script tools/debug/warp.lua --var "SCENE='bonus'" --debugger --frames 3000 --state-out work/rc/new_bonus.sstate
python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/rc/new_bonus_move --state-in work/rc/new_bonus.sstate --route-str "20 up+cross;20 down+triangle;20 up+cross;20 down+triangle;10 -"
```

## Not covered

- State 4.
- `load_done` needs a card, so only the tour runs it, not the scene list.
