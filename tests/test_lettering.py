import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import disc
import lettering
import marker


def test_printable_font_and_padding():
    data = lettering.font()
    assert len(data) == 95 * 9
    assert data[:9] == bytes(9)
    assert not any(row & 1 for row in data)  # shadow fits
    assert len({bytes(data[i:i+9]) for i in range(0, len(data), 9)}) == 95
    assert lettering.encode("odd", 16) == b"odd" + b" " * 13
    assert lettering.encode("△○×□", 5) == b"^`{} "  # their glyphs are drawn as the buttons
    for bad in ("A" * 27, "a\nb", "A\0", "é", "Ｘ"):
        with pytest.raises(ValueError):
            lettering.encode(bad, 26)


def test_patch_ranges_and_sprites(tmp_path):
    tree = tmp_path / "files"
    tree.mkdir()
    original = disc.read(disc.EXE)
    exe = tree / disc.EXE
    exe.write_bytes(original)
    lines = marker.markers()
    lettering.patch(tree, lines)
    data = bytearray(exe.read_bytes())
    assert len(lines) == 47
    for key, fields in lines.items():
        pos = int(key, 16)
        assert data[pos:pos+36] == "".join(fields).ljust(32).encode("ascii") + bytes(4)
        data[pos:pos+32] = original[pos:pos+32]
    for i in range(16):
        pos = 0x1904 + 20*i + 8
        assert data[pos:pos+2] == b"\x38\0"
        data[pos:pos+2] = original[pos:pos+2]
    widths = {}
    for row, (key, fields) in enumerate(lettering.STAFF.items()):
        x = 0
        for (sprite, cells), text in zip(fields, lines[key], strict=True):
            pos = 0xDF764 + 28*(sprite - 1)
            w, h, page, u, v, cx, cy = struct.unpack_from("<HHHBBHH", data, pos)
            assert (w, h, page, u, v, cx, cy) == (8*cells, 16, 30, x, 16*row, 0, 485)
            assert w == 8*len(text)
            assert original[pos+7] == v
            widths[sprite] = w
            x += w
            data[pos:pos+12] = original[pos:pos+12]
        assert x == 256
    roll = original[0x2820:0x2858]
    assert set(widths) == {n for n in roll if n < 32} == set(range(1, 25))
    for i, sprite in enumerate(roll):
        if sprite in widths:
            pos = 0x273E + i*4
            assert struct.unpack_from("<H", data, pos)[0]*2 + widths[sprite] == 320
            data[pos:pos+2] = original[pos:pos+2]
    start = 0x800B1820 - disc.EXE_BASE
    hook = 0x800B116C - disc.EXE_BASE
    assert data[start:start+855] == lettering.font()
    assert data[start+855:start+0x380] == bytes(0x380-855)
    assert data[hook:hook+4] != original[hook:hook+4]
    for pos, size in ((hook, 0x84), (start, 0x380)):
        data[pos:pos+size] = original[pos:pos+size]
    assert data == original
