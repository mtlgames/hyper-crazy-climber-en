# Text

All text strings live in the executable `SLPS_002.48`. RAM address = file offset + 0x8000F800 (load 0x80010000,
header 0x800, t_size 0xF9000, entry 0x800B5874). No other file holds text strings; no compression.

## Encoding and strings (verified: decoded from the dump)

- Shift-JIS, fullwidth only. Each string is 32 bytes (16 glyphs = 256 px, the screen width), padded with
  ideographic spaces (0x8140), then NUL-terminated in a 36-byte slot. No control codes.

| File offset | Count | What | Pointer table (RAM) |
|---|---|---|---|
| 0x16C4-0x1900 | 16 | controller type and sound test help | 0x80011104 |
| 0x242C-0x2620 | 14 | staff names (credits) | 0x80011E24 |
| 0x2A58-0x2CB8 | 17 | memory card messages (one is listed twice) | 0x800124BC |
| 0x285C (64 bytes) | 1 | "ＨＹＰＥＲ　ＣＲＡＺＹ　ＣＬＩＭＢＥＲ", looks like the memory card save title | none found (guess) |

The save title is read by the BIOS memory card screen and is already English: leave it.

## Pointer format (verified by `tools/recon_check.py`: all 47 strings above are reached by these records)

20-byte records from the address above: `u32 0; u8 fg, bg, mode, pad; u16 x, y; u32 vram_y; char *str`
(field meanings other than the pointer are a guess). Absolute 32-bit pointers. Code takes the table address with
`lui`+`addiu`.

## Draw path (static disassembly; guess until a breakpoint hits)

- `0x800B16B0(record)`: until the first byte is NUL: draw one glyph, upload a 16x16 8bpp rect, `str += 2`, x + 8
  VRAM words. Called from 0x8005EFE8, 0x800B0318 and 0x800B361C (config, credits, memory card).
- `0x800B11F0` (8bpp) and `0x800B1460` (4bpp?) expand the glyph: 15 rows of 16 bits, left byte first, bit 7 leftmost.
- `0x800B116C(str)`: reads the two bytes and calls `Krom2RawAdd` (BIOS B0:51, stub at 0x800B5930). -1 = blank cell.
- The BIOS kanji font is used; the disc holds no font of its own for these strings.

## Plan for English (decide in phase 5)

Hook `0x800B116C`: when the first byte is below 0x80, compose a 16x15 bitmap from two 8x15 glyphs of our own font
into a 30-byte buffer and return it; else call `Krom2RawAdd`. Strings stay in place as plain ASCII, **32 characters
per line**, padded with spaces to an even length (a lone last letter would consume the NUL and read on).

## Free space (all guesses: trap-fill and tour before use)

- Functions with no `jal`, pointer or `lui`/`addiu` reference: about 21 KB in 36 blocks over 0x100 bytes. Largest:
  0x800C4220 (0x5BC), 0x800B7510 (0x4AC), 0x800B9C8C (0x408), 0x800BDC78 (0x3B8), 0x800C59F4 (0x3B0),
  0x800B1820 (0x380).
- The zero run at 0x8010823A is NOT free (code reads 0x8010823C and up). BSS is 0x80108AD4-0x801EAC74 (crt0 at
  0x800B5874 clears it) and the heap starts right after, so appending to the EXE does not work.
- A font of the 95 printable ASCII glyphs at 8 px x 11 rows needs about 1 KB.
