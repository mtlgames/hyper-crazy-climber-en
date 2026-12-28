"""The disc build.py ships: English in, and nothing else changed."""
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import disc
import gfx
import lettering
import scan
from extract import BANKS, SLOT_BYTES

SECTOR = 2352


@pytest.fixture(scope="module")
def build_result(tmp_path_factory):
    path = tmp_path_factory.mktemp("english") / "track1.bin"
    writes = []
    build.build_track1(path, lambda tree: writes.extend(build.english(tree)))
    return path, writes


@pytest.fixture(scope="module")
def built(build_result):
    return build_result[0]


def test_only_the_patched_files_change(built):
    redrawn = gfx.redraw()
    listing = disc.files()
    assert disc.files(built) == listing  # same names, places and sizes
    for path, data in redrawn.items():
        assert disc.read(path, built) == data, path
    allowed = set()
    for path in [disc.EXE, *redrawn]:
        lba, size = listing[path]
        allowed.update(range(lba, lba + (size + 2047) // 2048))
    assert built.stat().st_size == build.TRACK1.stat().st_size
    with built.open("rb") as new, build.TRACK1.open("rb") as old:
        changed = []
        for lba in range(built.stat().st_size // SECTOR):
            if new.read(SECTOR) != old.read(SECTOR) and lba not in allowed:
                changed.append(lba)
    assert not changed


def romdiff(tmp_path, new_exe, writes):
    """The two gates, run apart so neither can authorise a byte for the other: {name: CompletedProcess}."""
    old, new, log = tmp_path / "old.exe", tmp_path / "new.exe", tmp_path / "writes.txt"
    old.write_bytes(disc.read(disc.EXE))
    new.write_bytes(new_exe)
    lettering.write_log(log, writes)
    ranges = [line.split()[0] for line in (ROOT / "tools/allowed.txt").read_text(encoding="utf-8").splitlines()
              if line and not line.startswith("#")]
    return {name: subprocess.run([sys.executable, ROOT / "tools/romdiff.py", old, new, *args],
                                 capture_output=True, text=True)
            for name, args in (("ranges", ranges), ("writes", ["--writes", log]))}


def test_exe_writes_stay_in_the_allowed_ranges(build_result, tmp_path):
    built, writes = build_result
    for name, result in romdiff(tmp_path, disc.read(disc.EXE, built), writes).items():
        assert result.returncode == 0, name + result.stdout + result.stderr


# A string terminator, a scroll tick, and a descriptor byte past the 12 the build writes.
@pytest.mark.parametrize("offset", [0x16E4, 0x273C, 0xDF770])
def test_a_stray_write_fails_both_gates(build_result, tmp_path, offset):
    built, writes = build_result
    exe = bytearray(disc.read(disc.EXE, built))
    exe[offset] ^= 1
    for name, result in romdiff(tmp_path, exe, writes).items():
        assert result.returncode == 1, name


def test_every_slot_keeps_its_terminator(built):
    exe = disc.read(disc.EXE, built)
    slots = [pos for start, end, _ in BANKS.values() for pos in range(start, end, SLOT_BYTES)]
    assert len(slots) == 47
    assert not [hex(pos) for pos in slots if exe[pos + 32:pos + SLOT_BYTES] != bytes(4)]


def test_no_japanese_left_in_the_text(built, tmp_path):
    scan.check(disc.read(disc.EXE, built), tmp_path)


def test_every_line_is_on_the_disc(built):
    exe = disc.read(disc.EXE, built)
    lines = lettering.english()
    for key, fields in lines.items():
        if key not in lettering.STAFF:
            pos = int(key, 16)
            assert exe[pos:pos+32] == lettering.encode(fields[0], 32), key
    # Each staff sprite must sample exactly its own name from whichever row it was packed into.
    slots = list(lettering.STAFF)
    for key, parts in lettering.STAFF.items():
        for (sprite, _), name in zip(parts, lines[key], strict=True):
            w, _, _, u, v, _, _ = struct.unpack_from("<HHHBBHH", exe, 0xDF764 + 28 * (sprite - 1))
            row = int(slots[v // 16], 16)
            assert exe[row + u//8:row + (u + w)//8] == name.encode("ascii"), name


def test_english_fits_the_boxes(tmp_path):
    rows = (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines()
    if not all((ROOT / row.split("\t")[3]).exists() for row in rows if row and not row.startswith("#")):
        pytest.skip("box proof shots are not in this clone: run tools/marker.py")
    path = tmp_path / "en.tsv"
    lettering.export_boxes(path, lettering.english(), packed=True)
    result = subprocess.run([sys.executable, "-X", "utf8", ROOT / "tools/boxes.py", path, ROOT / "docs/boxes.tsv",
                             "--root", ROOT], capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stdout + result.stderr
