# Synopsis - Hyper Crazy Climber

An arcade climbing game with no story text and no dialogue. The player picks one of three climbers and scales seven
stages chosen on an island map, dodging falling objects; coins buy plays on an item slot machine. The movies have no
speech. All Japanese is help text, system messages, staff names and lettering inside pictures.

Context a reader can't see from the lines:
- Each config and staff line is one fixed slot. Config help shows 1 to 4 lines at once, 26 letters wide: 16C4-16E8,
  170C-1754 (type 1), 1778-17C0 (type 2), 17E4-182C (type 3), 1850-18BC (sound test), 18E0 (the EXIT entry).
- Card messages are 32 letters wide and shown alone, except two three-line prompts: 2A7C-2AC4 and 2B54-2B9C.
- △ ○ × □ are drawn as button symbols. `|` separates two names in one staff slot, or lines of a picture.
- Text already English in the game: PLAYER SELECT, CONFIGURATION, CONTROLLER TYPE, SOUND TEST, EXIT, SAVE, CONTINUE,
  QUIT (a window with the choices QUIT and EXIT), STAGE MAP, ITEM SLOT, 1UP, the credit role titles.
- `24E0` ends in ＳＴＡＦＦ, but the credits sprite stops before it: the word is never shown, so the English leaves it out.
- `bonus` is drawn after 10000 on a plate with 44 pixels inside: PTS is a ruled exception (glossary).
- 耐久力 is how many hits a climber takes before losing grip.
- `sign_ahead` is on a vertical sign under an up arrow. Its middle is torn off and only `!!` is left at the bottom,
  so the reader never learns what lies ahead. The arrow, the tear and the `!!` stay as drawn.
- `slot_coin`, `slot_ok` and `slot_quit` follow a drawn △, ○ and × icon. The map lines follow `=`.
- `teaser_*` is an unused "coming soon" picture.

## Menus and play
scripts: config.json memcard.json graphics.json

## Credits
scripts: staff.json
