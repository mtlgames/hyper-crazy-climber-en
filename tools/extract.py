"""Print one script bank from the original disc without writing over translations."""
import argparse
import json
import struct
from pathlib import Path

import check_rom
import disc
from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
TEXT_BYTES = 32
SLOT_BYTES = 36
# First slot, first record (= end of slots), number of 20-byte records. All offsets in SLPS_002.48.
BANKS = {
    "config": (0x16C4, 0x1904, 16),
    "staff": (0x242C, 0x2624, 14),
    "memcard": (0x2A58, 0x2CBC, 18),
}


def pointers(exe, bank):
    """Map each slot to every pointer field referring to it, including the shared failure message."""
    start, end, count = BANKS[bank]
    refs = {off: [] for off in range(start, end, SLOT_BYTES)}
    for pos in range(end + 16, end + 20 * count, 20):
        target = struct.unpack_from("<I", exe, pos)[0] - disc.EXE_BASE
        if target not in refs:
            raise ValueError(f"{bank}: pointer at {pos:#x} misses slot boundaries ({target:#x})")
        refs[target].append(pos)
    for off, positions in refs.items():
        if not positions:
            raise ValueError(f"{bank}: unreferenced slot at {off:#x}")
    return refs


def extract(exe, bank, lang="en"):
    if not lang or lang in {"id", "ptr", "jp", "max", "box", "status", "notes"}:
        raise ValueError(f"invalid target language field: {lang!r}")
    codec = Table.load(ROOT / "tbl/jp.tbl")
    entries = []
    for off, refs in pointers(exe, bank).items():
        slot = exe[off:off + SLOT_BYTES]
        raw = slot[:TEXT_BYTES]
        if 0 in raw or slot[TEXT_BYTES:] != bytes(SLOT_BYTES - TEXT_BYTES):
            raise ValueError(f"{bank}: invalid slot at {off:#x}")
        jp, used = codec.decode(raw, length=TEXT_BYTES)
        if used != TEXT_BYTES or codec.encode(jp) != raw or jp != raw.decode("cp932"):
            raise ValueError(f"{bank}: check tbl/jp.tbl for slot at {off:#x}")
        entries.append({
            "id": f"{off:04X}",
            "ptr": [f"0x{pos:04X}" for pos in refs],
            "jp": jp,
            lang: "",
            "max": TEXT_BYTES,
            "box": bank,
            "status": "new",
            "notes": "",
        })
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", choices=BANKS)
    parser.add_argument("--lang", default="en", help="target language field (default en)")
    args = parser.parse_args()
    check_rom.check()
    entries = extract(disc.read(disc.EXE), args.bank, args.lang)
    print(json.dumps(entries, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
