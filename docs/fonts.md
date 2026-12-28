# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/climber.txt` | Drawn for this project | MIT, same as repo | yes | Configuration, memory card and staff names | 7×9 dots in an 8px cell. The hook repeats rows 0, 3 and 6 for a 12px face. |

The first column is the literal printable ASCII character, including space. After a space, nine hexadecimal
bytes give the rows from top to bottom, bit 6 on the left. `tools/lettering.py` checks the width, reserves
one column for the shadow and builds the 855-byte font. The marker run shows all glyphs in
`work/qa/marker/glyphs/final.png`.
