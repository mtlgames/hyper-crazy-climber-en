# Bugs

## Release candidate 1.0

Track 1 SHA-1 `d3af99544b5964e054ddf8d468668bfc94b36276`. The shorter hashes below identify the cue.
Three playtesters used PCSX-Redux qa-3 and `play.py` on 2026-12-29. Sessions under `work/rc/`:

| Session | Last step | What was checked |
|---|---|---|
| title_menu | 0026 | Continue, all three controller help pages, sound test controls, New Game, player select, map, save menu, four climbing steps |
| stage1, stage2–stage7 | 0015, 0002 each | Stage starts, hand controls, hazards, pause and resume on stage 1 |
| map_open | 0005 | Select for Save, Start for Quit, cancel both |
| slot | 0005 | Help, machine and Quit. This state had no coins. The separate slot_miss tour spends a coin and stops the reels. |
| bonus | 0005 | Bonus timer, objects and controls |
| credits | 0007 | Names from Character Design onward, closing message, THE END, return to map |

After starting New Game, I repeated the four Type 2 hand movements on stages 2–7 from the initialized map.
They scored 600, 800, 1000, 1200, 1400 and 1800 respectively (`work/rc/play2/end/final.png` through
`work/rc/play7/end/final.png`). These tests sampled all seven stages. They did not include a complete clear,
audio monitoring or two-controller play.

## 2026-12-29 playtest - hyper-crazy-climber_en.cue sha1 4c6eb6737656
Evidence: `work/playtest/credits/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0002 - wording - waived: “Thank You For Your Playing. And See You Again.” is original English artwork. The two credit frames at `work/qa/runs/{jp,en}/credits/f006900.png` are byte-identical. Preserve it along with the original role titles.

## 2026-12-29 playtest - hyper-crazy-climber_en.cue sha1 4c6eb6737656
Evidence: `work/playtest/bonus/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0001-0005 - blocker - resolved in the test setup. The same cold warp and inputs left the climber still on the retail disc (`work/rc/jp_bonus/compare.png`). Entering the map through New Game before triggering the bonus and replaying the same inputs collected two crystals and scored 500 (`work/rc/new_bonus_route/f000300.png`).

## 2026-12-29 playtest - hyper-crazy-climber_en.cue sha1 4c6eb6737656
Evidence: `work/playtest/stage1/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0000-0015 - blocker - resolved in the test setup. The cold warp skips New Game setup. The retail replay also showed zero lives and no movement (`work/rc/jp_stage1/compare.png`). From New Game with two spare lives, alternating Up + Cross and Down + Triangle twice raised the score from zero to 400 (`work/rc/title_menu/0025.png` and `0026.png`). See [how to start a playable warp](re/debug.md#playable-stage-starts).
