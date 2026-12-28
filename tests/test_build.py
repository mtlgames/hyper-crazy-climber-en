import filecmp
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import disc


def test_identity(tmp_path):
    rebuilt = tmp_path / "track1.bin"
    build.build_track1(rebuilt)
    assert filecmp.cmp(build.TRACK1, rebuilt, shallow=False)


def test_repack_uses_edited_tree(tmp_path):
    # An XML source path pointing back to a pristine tree could also pass identity.
    marker = b"REPACK TEST"
    offset = 0x16C4  # first config string

    def mark(tree):
        with (tree / disc.EXE).open("r+b") as exe:
            exe.seek(offset)
            exe.write(marker)

    rebuilt = tmp_path / "marked.bin"
    build.build_track1(rebuilt, edit=mark)
    original = disc.read(disc.EXE)
    assert original[offset:offset + len(marker)] != marker
    assert disc.read(disc.EXE, rebuilt) == original[:offset] + marker + original[offset + len(marker):]


def test_cue_swaps_only_track_1():
    src = (f'FILE "{build.TRACK1.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
           'FILE "Hyper Crazy Climber (Japan) (Track 02).bin" BINARY\n  TRACK 02 AUDIO\n')
    out = build.make_cue(src).splitlines()
    assert out[0] == f'FILE "{build.OUT_BIN.name}" BINARY'
    assert out[1:3] == src.splitlines()[1:3]
    assert out[3] == 'FILE "../rom/Hyper Crazy Climber (Japan) (Track 02).bin" BINARY'


@pytest.mark.skipif(not build.CUE.exists(), reason="no dump in rom/")
def test_every_cue_track_is_hashed():
    listed = (ROOT / "rom.sha1").read_text(encoding="utf-8")
    names = [l.split('"')[1] for l in build.CUE.read_text(encoding="utf-8").splitlines() if l.startswith("FILE")]
    assert len(names) == 18
    assert all(f"rom/{n}" in listed for n in names)
