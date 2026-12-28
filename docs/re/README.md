# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `disc.md` | disc layout, file formats, audio, debug menu, prior patches | verified from the dump; debug menu use is a guess |
| `text.md` | EXE text, font, records, draw path, free space, plan | all 47 slots and 48 references verified against the disc, free space untested |
| `graphics.md` | every Japanese element drawn as graphics | static sweep of all TIMs and movies; most seen on screen with the warps |
| `debug.md` | main state machine, warp tool, scene list, string viewer | verified by `scene_states.py regen` |
