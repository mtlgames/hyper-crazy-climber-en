# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- SKILL.md Step 0: `setup_repo.py --rom` hashes one file; a multi-track PS1 disc needs every .bin and the .cue added to `rom.sha1` by hand (`sha1sum rom/*`).
- platform-ps1.md: PCSX-Redux accepts a cue whose FILE lines point outside its folder (`../rom/... (Track 02).bin`), so a build needs only its own track 1. Boot to title tested; CD audio playback not yet.
