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


def test_english_shows_all_24_names(tmp_path, english_cue):
    lines = lettering.english()
    slots = shown(tmp_path, english_cue)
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


def roll(tmp_path, cue, *variables):
    """What the credit roll samples once its rows are uploaded: {sprite: (w, h, page, u, v, cx, cy, text)} and
    [(sprite, x)] for its 56 entries."""
    out = tmp_path / "run"
    args = [arg for var in ("SCENE='credits'", "ROLL_DUMP=1", *variables) for arg in ("--var", var)]
    result = subprocess.run(
        [sys.executable, "-X", "utf8", ROOT / "tools/skill.py", "emu.py", cue, "--out", out,
         "--script", "tools/debug/warp.lua", *args, "--debugger", "--frames", "14000"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stdout + result.stderr
    sprites, entries = {}, []
    for line in (out / "log.txt").read_text(encoding="utf-8").splitlines():
        if "SPRITE " in line:
            words = line.partition("SPRITE ")[2].split()
            sprites[int(words[0])] = (*map(int, words[1:8]), bytes.fromhex(words[8]).decode("ascii"))
        elif "ROLL " in line:
            entries.append(tuple(map(int, line.partition("ROLL ")[2].split()))[1:])
    assert sorted(sprites) == list(range(1, 25)) and len(entries) == 56, result.stdout
    return sprites, entries


@pytest.fixture(scope="module")
def english_cue(tmp_path_factory):
    return cue_for(tmp_path_factory.mktemp("viewer"), build.english)


def viewer_texts(number):
    """What sprites 1-24 should show for --var STR=16 (both names in turn, or one with FIELD) and STR=38."""
    lines = lettering.english()
    pair, message = lines["242C"], lines["2B78"][0].rstrip()
    return {"16": [pair[i % 2] for i in range(24)], "16a": [pair[0]] * 24, "16b": [pair[1]] * 24,
            "38": [message] * 24}[number]


@pytest.mark.parametrize("case, variables", [
    ("roll", ()), ("16", ("STR=16",)), ("16a", ("STR=16", "FIELD=1")), ("16b", ("STR=16", "FIELD=2")),
    ("38", ("STR=38",)),
])
def test_english_credit_sprites(tmp_path, english_cue, case, variables):
    if case == "roll":  # the control: every sprite shows its own name
        lines = lettering.english()
        names = {sprite: name for key, parts in lettering.STAFF.items()
                 for (sprite, _), name in zip(parts, lines[key], strict=True)}
        texts = [names[sprite].replace("○", "`") for sprite in range(1, 25)]
    else:
        texts = viewer_texts(case)
        if case == "38":
            assert len(texts[0]) == 30  # as wide as any line the viewer has
    sprites, entries = roll(tmp_path, english_cue, *variables)
    for sprite, text in enumerate(texts, 1):
        w, h, page, u, v, cx, cy, shows = sprites[sprite]
        assert (w, h, page, cx, cy) == (8 * len(text), 16, 30, 0, 485), sprite
        assert u % 8 == 0 and v % 16 == 0 and u + w <= 256 and v < 14 * 16, sprite
        assert shows == text, sprite
    assert all(x == (320 - sprites[sprite][0]) // 2 for sprite, x in entries if sprite in sprites)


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
