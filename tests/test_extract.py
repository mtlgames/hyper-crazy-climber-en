import json
import re
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom
import disc
import extract
from tbl import Table


@pytest.fixture(scope="module")
def exe():
    check_rom.check()
    return disc.read(disc.EXE)


def script(name):
    return json.loads((ROOT / "script" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("bank,start,table,slots,records", [
    ("config", 0x16C4, 0x80011104, 16, 16),
    ("staff", 0x242C, 0x80011E24, 14, 14),
    ("memcard", 0x2A58, 0x800124BC, 17, 18),
])
def test_roundtrip_and_coverage(exe, bank, start, table, slots, records):
    codec = Table.load(ROOT / "tbl/jp.tbl")
    end = table - disc.EXE_BASE
    rows = script(bank)
    assert len(rows) == slots
    assert [int(row["id"], 16) for row in rows] == list(range(start, end, 36))
    rebuilt = bytearray()
    pointers = []
    for row, fresh in zip(rows, extract.extract(exe, bank), strict=True):
        # Translations, workflow status and notes can change independently of the dump.
        for key in ("id", "ptr", "jp", "box", "max"):
            assert row[key] == fresh[key]
        assert isinstance(row["en"], str)
        off = int(row["id"], 16)
        raw = exe[off:off + 32]
        assert codec.decode(raw, length=32) == (row["jp"], 32)
        assert len(row["jp"]) == 16
        assert codec.encode(row["jp"]) == raw == row["jp"].encode("cp932")
        rebuilt.extend(codec.encode(row["jp"]) + bytes(4))
        for ptr in row["ptr"]:
            pos = int(ptr, 16)
            assert struct.unpack_from("<I", exe, pos)[0] == disc.EXE_BASE + off
            pointers.append(pos)
    assert rebuilt == exe[start:end]
    assert sorted(pointers) == [end + 20 * i + 16 for i in range(records)]


def test_fullwidth_slots_in_original_exe(exe):
    # Search at every byte, independently of the record tables and character map.
    pattern = rb"(?=(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){16}\x00{4})"
    candidates = {m.start() for m in re.finditer(pattern, exe)}
    # The final 32 bytes of the 64-byte save title also match the slot pattern.
    title = "ＨＹＰＥＲ　ＣＲＡＺＹ　ＣＬＩＭＢＥＲ".ljust(32, "\u3000")
    assert exe[0x285C:0x289C] == title.encode("cp932")
    offsets = {int(row["id"], 16) for bank in extract.BANKS for row in script(bank)}
    assert len(offsets) == 47
    assert candidates == offsets | {0x287C}


def test_shared_message_and_bad_pointer(exe):
    rows = [row for row in script("memcard") if row["id"] == "2B30"]
    assert len(rows) == 1
    assert rows[0]["ptr"] == ["0x2D44", "0x2DD0"]
    # A stray reference into a string must fail even if all 47 slots still have a pointer.
    damaged = bytearray(exe)
    struct.pack_into("<I", damaged, 0x2DD0, disc.EXE_BASE + 0x2B32)
    with pytest.raises(ValueError, match="slot boundaries"):
        extract.extract(damaged, "memcard")


def test_target_field_cannot_hide_source(exe):
    row = extract.extract(exe, "config", lang="fr")[0]
    assert row["fr"] == "" and "en" not in row
    assert row["jp"] == script("config")[0]["jp"]
    with pytest.raises(ValueError, match="target language"):
        extract.extract(exe, "config", lang="jp")
