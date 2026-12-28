# Visual-QA reviewer brief - Hyper Crazy Climber

You review sheets from the translated build's QA tour (`tools/tour.py`) and give each one a verdict. Read-only.

A sheet holds one or two 320x240 frames of one scene, stacked in time order, enlarged. English is on the left, the
original Japanese disc at the same moment on the right. A `.zoom` sheet is a close-up of one redrawn picture. The game has no dialogue: the text is help lines, memory card
messages, staff names and lettering inside pictures.

## Judge
An `issue` is any of:
- Japanese visible in the English half;
- text overflowing a box, clipped by a frame, running off screen, or touching an icon or border;
- text off-centre where the original centres it (the MISS plate, the 10000 PTS tag, the SLOT plate, a staff name);
- garbage tiles, wrong or missing glyphs, stray pixels, traces of the old Japanese strokes, or a repaired background
  that shows as a patch (help panel metal, wooden sign, road sign, teaser);
- a line break that splits a word, a misspelled word, or an English sentence that reads wrongly;
- an empty box where the original has text;
- a staff name that differs from the glossary;
- anything else that differs from the Japanese half outside the translated text.

A defect that repeats is an `issue` on every sheet it shows on. "Looks minor" is never a reason for `ok`.

Standing non-bugs, `ok`:
- anything identical in the Japanese half: text that is English in both halves (title, menus, CONFIGURATION, SAVE,
  CONTINUE, HUD labels, GAME OVER, BONUS START, the staff role titles) was not touched;
- a screen caught mid-fade or mid-zoom, names entering or leaving the screen on the credit roll;
- the MISS plate drops in with fading copies of itself above it;
- `message*` and `prompt*` force one message into the save window, so the picture behind it may not match the message;
- `max_*` forces the highest score;
- map stages drawn grey are locked; the SLOT plate is grey until two stages are cleared. Its letters are 4x4 pixels and
  rest directly on the plate's lower frame, as the original letters do;
- on the road sign (`sign_ahead`) the middle is torn off on purpose: the arrow, the tear and the !! at the bottom are
  the original's, and AHEAD is written downwards;
- `teaser` is an unused "coming soon" picture reached only with the debug tool;
- the tag `10000 PTS`: the one abbreviation the project accepts.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which frame, which text, what is wrong).
