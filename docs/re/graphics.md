# Text drawn as graphics

Survey: every TIM rendered with CLUT 0 (`tools/tim.py`), one frame per second of every movie, and
`ocr_jp.py` over the TIM PNGs (7 flags, all listed below). On the English build, player select, the slot panel and the map footer
have been seen in the emulator (phase 7); the rest is for phase 8.

## Japanese: redrawn by `tools/gfx.py`

The wording is in `script/graphics.json` (one row per text, linted with the strings). `python -X utf8 tools/gfx.py`
writes every picture and the zoomed JP|EN crops to `work/gfx/en/`. `gfx.redraw()` returns `{disc path: new bytes}` for
the build. `tests/test_gfx.py` checks that headers, CLUTs and all pixels outside the text areas are unchanged.

| File | Japanese | English | Where it shows |
|---|---|---|---|
| `CHRSEL/P_SELECT.TIM` | プレイヤーを3つのタイプの中から選んでください。, クライマー, バニー, ロボット and their descriptions | `psel_*` | player select |
| `SLOT/SLOT_04.TIM` + `SLOT_03.TIM` | help panel; the last 34 of its 272 columns are in SLOT_03 | `slot_title`, `slot_help`, `slot_coin`, `slot_ok`, `slot_quit` | item slot machine |
| `SLOT/SLOT_04.TIM` | ハズレ | `slot_miss` | slot result plate |
| `MAP/MAP_03.TIM` | ◎=決定 SELECT=セーブ START=終了; one strip cut in two, stacked at y 184 and 208 | `map_ok`, `map_save`, `map_quit` | stage map footer |
| `MAP/MAP_01.TIM`, `MAP/MAP_02.TIM` | スロット (grey and coloured plate) | `map_slot` | stage map |
| `ST_1..ST_6/BONUS_S*.TIM` | 10000点 (the same tag in all six) | `bonus` | bonus character score tag |
| `ST_1/YAMA_A.TIM` | 落石注意! (wooden sign) | `sign_rocks` | stage 1 scenery |
| `ST_6/CRY_A.TIM` | ↑この先、(torn)!! | `sign_ahead`; arrow, tear and !! kept | stage 6 scenery |
| `TITLE/BG_2_T1.TIM` + `BG_2_T2.TIM` | ただ今、絶好調開発中! / 乞う御期待 / 2月中旬発売予定 / もうちょっと待っとって | `teaser_*` | "coming soon" teaser; unused (only caller 0x80059658 is never called; `teaser` warp shows it) |

Every 16-pixel run replaced by the redraw was searched for in the 167 disc files outside `MOVIE/`: no other copies.

## Sprite descriptors (verified against the EXE)

The same 28-byte records as the staff names: `u16 width,height,page; u8 u,v; u16 clut_x,clut_y`, then offsets. The
visible width can be smaller than the free texture beside it. Player select: 0xC9BAC, 0xC9BC8, 0xC9BE4 and 0xC9C00 are
the first lines (224, 80, 48, 64 wide), 0xC9C3C, 0xC9C58, 0xC9C74 and 0xC9C90 the second (151, 176, 224, 224).
Slot panel: seven 34x64 pieces per row from 0xDD25C, the eighth from SLOT_03. Map footer: 0xCD714 and 0xCD730.

## Already English (no work)

Title logo, title menu, configuration and continue screens, save/quit windows, HUD (`CLIMBER/ASC_01.TIM`),
"NOW LOADING", "THE END" and the credit role titles (`STAFF/`), all movies (no Japanese in any sampled frame).
