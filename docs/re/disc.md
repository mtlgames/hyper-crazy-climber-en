# Disc

SLPS-00248, Nichibutsu, 1996. Track 1 is data (MODE2/2352), tracks 2-18 CD audio.
`tools/mkpsxiso/.../dumpsxiso -x work/tree/files -s work/tree/layout.xml "rom/....cue"` unpacks it.

- `SLPS_002.48`: the executable; all text strings (`text.md`).
- `*/*.TIM`: all images are plain uncompressed TIMs, one image per file, no trailing data
  (`python -X utf8 tools/tim.py info|png|sheet ...`). 4bpp files carry 16 CLUTs, 8bpp files one.
- `*.BGD`, `*.CEL`: background maps and cells for the stages; `HIT/*.BGD`: not looked into (no text seen).
- `MOVIE/*.STR`: 22 MDEC movies, 320x240 at 15 fps with XA audio. `dumpsxiso` writes 2336-byte sectors;
  `$SKILL/scripts/str2352.py IN OUT` makes them readable by ffmpeg.
- `SOUND/`: sound effects (VAB).
- `TITLE/KAIHATU.DOC`: a developer's joke note, not used by the game. `TITLE/TRACK1_E.TXT`: empty.

## Identity build (verified)

The primary volume descriptor at LBA 16 counts all 177,882 sectors, including audio. Repacking just
track 1 with mkpsxiso 2.30 sets the count to 58,230. Only that sector differs (volume space size
at raw sector offset 104 and the corresponding EDC/ECC).

`tools/build.py` unpacks the original cue in a fresh temporary directory and packs the full disc.
It compares the bytes after track 1 with tracks 2–18 in cue order before trimming the temporary
image to 136,956,960 bytes. The generated cue keeps the original indexes and reads audio from `rom/`.

`python -X utf8 -m pytest -q tests/test_build.py::test_identity` compares every byte of the rebuilt
data track with the dump. `build.english` is the `edit` that `main` passes to `build_track1`: it gets
the unpacked directory containing `SLPS_002.48`, writes the redrawn TIMs and patches the EXE. Keep the
default free of edits for the identity test. `tests/test_english.py` checks that only those files'
sectors differ from the dump, and `tools/allowed.txt` lists every EXE byte that may change.

## Speech (no subtitles needed)

`tools/listen.py` (whisper small, VAD off) over all 22 movies and CD tracks 14-18 heard only its usual phantom
phrases on music (ご視聴ありがとうございました, ED, BGM, the same line on movies sharing one soundtrack). Tracks
2-13 (long BGM) and the VAB sound effects were not transcribed; listen there only if a scene turns out to talk.

## Debug menu (not run)

Function 0x80014458 prints "round_1 select o / round_2 select x / round_3 select [] / round_4 select A /
slot select r1" (strings at 0x80010AB8) and reads the pad, then dispatches through a jump table at 0x80010B20.
Nothing calls it. The warp tool (`debug.md`) did not need it.

## Earlier patches

A web search (2026-12-28) found no English or other fan translation and no community tools for this game.
The later Windows port is a separate release and was not examined.
