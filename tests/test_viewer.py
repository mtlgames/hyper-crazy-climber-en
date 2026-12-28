"""The string viewer's staff strings (IDs 16-29) on the English, retail and marker discs. Boots the emulator."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import disc
import lettering
import marker


def shown(tmp_path, cue):
    """Per staff slot, what warp.lua puts in the box: [(RAM address, 32 bytes)]."""
    out = tmp_path / "run"
    result = subprocess.run(
        [sys.executable, "-X", "utf8", ROOT / "tools/skill.py", "emu.py", cue, "--out", out,
         "--script", "tools/debug/warp.lua", "--var", "SCENE='title'", "--var", "STAFF_DUMP=1", "--debugger",
         "--frames", "14000"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stdout + result.stderr
    slots = {}
    for line in (out / "log.txt").read_text(encoding="utf-8").splitlines():
        words = line.partition("STAFF ")[2].split()
        if words:
            slots[int(words[0])] = [(int(a, 16), bytes.fromhex(h)) for a, h in (w.split(":") for w in words[1:])]
    assert sorted(slots) == list(range(1, 15)), slots
    return [slots[i] for i in range(1, 15)]


def cue_for(tmp_path, edit):
    track = tmp_path / "track1.bin"
    build.build_track1(track, edit)
    audio = os.path.relpath(build.ROM, tmp_path).replace("\\", "/")
    path = tmp_path / "disc.cue"
    text = build.make_cue(build.CUE.read_text(encoding="utf-8"), track).replace("../rom/", audio + "/")
    path.write_text(text, encoding="utf-8", newline="\r\n")
    return path


def test_english_shows_all_24_names(tmp_path):
    lines = lettering.english()
    slots = shown(tmp_path, cue_for(tmp_path, build.english))
    seen = 0
    for (key, fields), boxes in zip(lettering.STAFF.items(), slots, strict=True):
        names = [name.replace("○", "`") for name in lines[key]]
        assert len(names) == len(fields)
        text = [raw.decode("ascii").rstrip() for _, raw in boxes]
        if len(boxes) == 1:  # the pair shares the box
            assert text[0].split() == " ".join(names).split(), key
        else:
            assert text == names, key
        seen += len(names)
    assert seen == 24


@pytest.mark.parametrize("name", ["retail", "marker"])
def test_other_discs_show_the_slot_row(tmp_path, name):
    if name == "retail":
        cue, exe = build.CUE, disc.read(disc.EXE)
    else:
        cue = cue_for(tmp_path, lambda tree: lettering.patch(tree, marker.markers()) and None)
        exe = disc.read(disc.EXE, tmp_path / "track1.bin")
    for key, boxes in zip(lettering.STAFF, shown(tmp_path, cue), strict=True):
        pos = int(key, 16)
        assert boxes == [(disc.EXE_BASE + pos, exe[pos:pos + 32])], key
