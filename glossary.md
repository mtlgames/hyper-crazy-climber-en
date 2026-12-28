# Glossary - Hyper Crazy Climber

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (the owner's answers; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated. Name order: Western (given name first).
- Romanisation source: official English names, else an earlier fan patch, else Hepburn without macrons.
- Credits: English.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ -> ..., ！？ -> !?
- Help text and system messages are plain and short. メモリーカード / メモリカード is "memory card", lowercase (not in a
  table: the word is split from its sentence across slots). A progress message ends in "...".
- Buttons are the symbols △ ○ × □, never the letters X and O. 方向キー is "D-pad".
- In `script/`, `|` separates the names sharing a staff slot, or the lines of a graphic. It is never drawn.
- 終了: "Quit" on the map and slot screens (the window it opens is titled QUIT), "Exit" in the configuration screen
  (its menu entry is EXIT).
- Staff pen names that read as a phrase keep the printed order. The readings of the real names are the usual ones,
  not confirmed by any source.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| クライマー | Climber | | player type | |
| バニー | Bunny | | player type | Bunnie |
| ロボット | Robot | | player type | |

## Staff
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 田中 | Takanori Tanaka | 32 | 孝則 | |
| 熊本 | Hiroyuki Kumamoto | 32 | 浩之 | |
| 国森 | Masatsugu Kunimori | 32 | 政嗣 | |
| 高橋 | Katsushi "WRX" Takahashi | 32 | 高橋ＷＲＸ克志, a car nickname inside the name | |
| りゃんた | Ryanta Robao | 32 | pen name, printed order | |
| 大森 | Hideto Omori | 32 | 英人 | Ohmori |
| 辻内 | Hiroyuki Tsujiuchi | 32 | 博幸 | |
| 宇野 | Kazuki Uno | 32 | 一輝 | |
| 世界最速 | World's Fastest Hide ZZR | 32 | 秀 = Hide, ZZR = a motorbike | |
| 坂井 | Super Sakaiyan? | 32 | す～ぱ～坂井ん？, pun on Super Saiyan | |
| 中林 | Miyoshi Nakabayashi | 32 | 美芳 | |
| 井野 | Masami Ino | 32 | 雅美 | |
| 奥田 | Hirotaka Okuda | 32 | ヒロタカ | |
| うしろの | Ushirono Matsuri | 32 | pen name, printed order; pun on 後の祭り | |
| 笠井 | Isao Kasai | 32 | 勲 | |
| 榎本 | Megumi Enomoto | 32 | 恵 | |
| 田里 | Eiji Tasato | 32 | 英司 | |
| 堀川 | Kazuyoshi Horikawa | 32 | 和良 | |
| 小林 | Kobayashi-kun | 32 | 小林　君 | |
| 下山 | Takeshi Shimoyama | 32 | たけし | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 耐久力 | endurance | | hits taken before losing grip | stamina |
| スピード | speed / fast / slow | | | |
| コイン | coin | | | |
| アイテムスロット | Item Slot | | the machine's sign reads ITEM SLOT | |
| セーブ | save / saving / saved | | | |
| ロード | load / loading | | | |

## Decisions from earlier batches
- 点 on the bonus tag is `PTS`, the one abbreviation: 10000 leaves 14 pixels on a fixed 48x16 plate. Spell out "points"
  anywhere else.
- `24E0`: the ＳＴＡＦＦ after the pen name is outside the sprite in the original and never shown, so it is not translated.
- `ＡＭＩＧＯ　ＳＥＭＢＡ`, `ＹＯＳＩＫＯ　ＹＯＳＨＩＤＡ` and `ＯＭＴ` keep the spelling printed in the game.
