# Text drawn as graphics

Survey: every TIM rendered with CLUT 0 (`tools/tim.py`), one frame per second of every movie, and
`ocr_jp.py` over the TIM PNGs (7 flags, all listed below). Screens have not been toured in the emulator yet.

## Japanese: redraw in phase 6

| File | Japanese | Where it shows |
|---|---|---|
| `CHRSEL/P_SELECT.TIM` | プレイヤーを3つのタイプの中から選んでください。/ クライマー, スピードも耐久力も標準 / バニー, スピードはあるが耐久力はない / ロボット, 耐久力はあるがスピードはない | player select |
| `SLOT/SLOT_04.TIM` | アイテムスロットへうえるかむ / コイン1枚でスロットゲームを1回プレイできます。絵がそろうとアイテムや1UPがもらえるよ! / △ボタンでコイン投入 / ◎ボタンで決定 / ×ボタンでスロット終了 / ハズレ | item slot machine |
| `SLOT/SLOT_03.TIM` | left edge shows a slice of the same help panel (check in-game whether it is seen) | item slot machine |
| `MAP/MAP_03.TIM` | ◎=決定 SELECT=セーブ START=終了 | stage map footer |
| `MAP/MAP_01.TIM`, `MAP/MAP_02.TIM` | スロット (the slot building's plate) | stage map |
| `ST_1..ST_6/BONUS_S*.TIM` | 10000点 | bonus stage score tag |
| `ST_1/YAMA_A.TIM` | 落石注意! (wooden sign) | stage 1 scenery |
| `ST_6/CRY_A.TIM` | ↑この先,…!! (vertical road-style sign, partly cut by the tile layout: read it in-game) | stage 6 scenery |
| `TITLE/BG_2_T1.TIM` + `BG_2_T2.TIM` | ただ今、絶好調開発中! / 乞う御期待 / 2月中旬発売予定 / もうちょっと待っとってー | "coming soon" teaser; unused (only caller 0x80059658 is never called; `teaser` warp shows it) |

## Already English (no work)

Title logo, title menu, configuration and continue screens, save/quit windows, HUD (`CLIMBER/ASC_01.TIM`),
"NOW LOADING", "THE END" and the credit role titles (`STAFF/`), all movies (no Japanese in any sampled frame).
