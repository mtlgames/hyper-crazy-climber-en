# Text

All text strings live in the executable `SLPS_002.48`. RAM address = file offset + 0x8000F800 (load 0x80010000,
header 0x800, t_size 0xF9000, entry 0x800B5874). No other file holds text strings; no compression.

## Encoding and strings (verified: decoded from the dump)

- Shift-JIS (CP932 mapping), fullwidth only. Each string is 32 bytes (16 glyphs = 256 px on a 320px screen),
  padded with ideographic spaces (0x8140), followed by a NUL and three zero bytes. No control codes.
  Each range below includes all 36 bytes per slot and ends just before the first pointer record.

| File offset | Count | What | Pointer table (RAM) |
|---|---|---|---|
| 0x16C4–0x1903 | 16 | controller type and sound test help | 0x80011104 |
| 0x242C–0x2623 | 14 | staff names (credits) | 0x80011E24 |
| 0x2A58–0x2CBB | 17 | memory card messages (one is listed twice) | 0x800124BC |
| 0x285C (64 bytes) | 1 | "ＨＹＰＥＲ　ＣＲＡＺＹ　ＣＬＩＭＢＥＲ", looks like the memory card save title | none found (guess) |

The save title is read by the BIOS memory card screen and is already English: leave it.

## Extraction (verified by `python -X utf8 -m pytest -q tests/test_extract.py`)

`python -X utf8 tools/extract.py config` prints a fresh JSON bank to stdout and leaves existing translations
alone. The three banks in `script/` follow the string viewer's order, with `config` at STR 0–15, `staff` at
16–29 and `memcard` at 30–46. Each `id` is the slot's hexadecimal EXE file offset. Each `ptr` lists the
file offsets of the pointer fields. The save failure at 2B30 has two references, 0x2D44 and 0x2DD0.
`jp` retains the original spacing. The target field defaults to `en` (`--lang` selects another).
`max` is the 32-byte payload capacity. The visible widths are in `docs/boxes.tsv`.

`tbl/jp.tbl` maps the two-byte codes present in these slots. The tests decode and re-encode each line,
rebuild all 1,692 bytes including terminators and padding, and verify all 48 pointer fields. A separate
scan at every EXE byte for 16 fullwidth codes followed by four zeros also matches the second half of the
save title at 0x287C. The test checks the full title separately. A disc-wide search for each padded line
found no copies outside the EXE. Graphics and the unused `TITLE/KAIHATU.DOC` are outside this test.

## Pointer format (verified by `tools/recon_check.py`: all 47 strings above are reached by these records)

20-byte records from the address above: `u32 0; u8 fg, bg, mode, pad; u16 x, y; u32 vram_y; char *str`
(x/y are sprite coordinates for config and card, vram_y is relative to 256, mode 1 selects 8bpp).
Absolute 32-bit pointers. Code takes the table address with
`lui`+`addiu`.

## Draw path (8bpp verified in the marker build)

- `0x800B16B0(record)`: until the first byte is NUL: draw one glyph, upload a 16x16 8bpp rect, `str += 2`, x + 8
  VRAM words. Called from 0x8005EFE8, 0x800B0318 and 0x800B361C (config, credits, memory card).
- `0x800B11F0` (8bpp) and `0x800B1460` (4bpp?) expand the glyph: 15 rows of 16 bits, left byte first, bit 7 leftmost.
- `0x800B116C(str)`: reads the two bytes and calls `Krom2RawAdd` (BIOS B0:51, stub at 0x800B5930). -1 = blank cell.
- The BIOS kanji font is used; the disc holds no font of its own for these strings.

## English (verified by `python -X utf8 tools/marker.py`)

`tools/asm/font.asm` replaces the 132-byte lookup at 0x800B116C. A high first bit still selects
`Krom2RawAdd`. Two printable ASCII bytes select two 7×9 bitmaps (see `docs/fonts.md`). The hook
interleaves their rows into a 16×15 cell at 0x800B1B78. Each slot is padded to 32 bytes with spaces,
so a final letter never consumes a NUL. No wrapping, variables, hidden breaks or paging.

`tools/lettering.py` takes an ID to tuple mapping, one string per visible field in source order.
Keep `script/`'s JP intact. `export_boxes` strips trailing fullwidth padding for config and card,
and uses the retail sprite UVs to extract just the displayed part of each staff slot.

- Config help starts at x56 (changed from 64), with 26 letters between the frame edges. Each record
  draws one line, from one to four rows at 16px intervals. Keep the lines in their original groups.
- Card messages fit 32 letters at x32. Records 1–3 and 7–9 (zero based) are two three-line prompts at
  24px intervals. All others use the one-line window, including both references to 2B30.
- Staff names use individual centred sprites. The layout in `lettering.STAFF` uses 16+16 cells on
  paired rows except 2474 and 254C (18+14). 2498, 24E0, 25DC and 2600 use a single 32-cell label.
  The trailing ＳＴＡＦＦ in 24E0 falls outside the original sprite. See `debug.md` for the schedule.
  Translate the A and B fields separately. If a full name needs more space, redistribute the 32 cells
  or repack the names across rows and check the changed layout on the roll.
- The translated names don't fit `STAFF`: seven are longer than their cells. A sprite can point at any row
  (its `v`), so the English build packs them (`lettering.pack`, `patch(..., packed=True)`): first-fit
  decreasing puts all 24 (352 letters, longest 24) in 12 of the 14 rows, so a slot no longer holds the
  names it held in Japanese. All 24 were matched pixel for pixel on the roll of the English build.
- `script/` writes the buttons as △ ○ × □. `lettering.encode` maps them to four reused ASCII glyphs.

The marker check matches foreground pixels against the font after expansion, including the last
letter and a double space. It checks the shadow on the moving credits. It exercises the string
viewer and shared layouts. It does not test every route to an error message or the Japanese TIMs.

## Free space

0x800B1820–0x800B1B9F was an RGB conversion with no references. Replacing it with BREAK instructions
at the original entry point passed all 27 cold boots (`scene_states.py regen` on the original cue
with `--var TRAP_FONT=1`, output `work/qa/trap`, all logs armed). The English patch uses this range
for font and scratch. Other game paths remain untested. The other candidates below are unverified.

- Functions with no `jal`, pointer or `lui`/`addiu` reference: about 21 KB in 36 blocks over 0x100 bytes. Largest:
  0x800C4220 (0x5BC), 0x800B7510 (0x4AC), 0x800B9C8C (0x408), 0x800BDC78 (0x3B8), 0x800C59F4 (0x3B0),
  0x800B1820 (0x380).
- The zero run at 0x8010823A is NOT free (code reads 0x8010823C and up). BSS is 0x80108AD4-0x801EAC74 (crt0 at
  0x800B5874 clears it) and the heap starts right after, so appending to the EXE does not work.
