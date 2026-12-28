"""recon_check.py: phase 1's proof. Re-reads the original disc and verifies what docs/re/ records about the text:
every documented string is 32 bytes of Shift-JIS reached by its pointer table, and every TIM parses. Then checks
the graphics survey names every image group it claims. Exit 1 on any mismatch."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rom  # noqa: E402
import disc  # noqa: E402
import tim  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# first string's file offset, one past the last slot, string count, pointer table's first record (RAM)
TABLES = {"config": (0x16C4, 0x1900, 16, 0x80011104), "staff": (0x242C, 0x2620, 14, 0x80011E24),
          "memcard": (0x2A58, 0x2CB8, 17, 0x800124BC)}
SURVEY = ["P_SELECT", "SLOT_04", "SLOT_03", "MAP_03", "MAP_01", "BONUS_S", "YAMA_A", "CRY_A", "BG_2_T1"]


def check_table(exe, name, lo, hi, count, table):
    ptrs = set()
    for rec in range(table, table + 40 * 20, 20):
        ptr = struct.unpack_from("<I", exe, rec - disc.EXE_BASE + 16)[0]
        if lo <= ptr - disc.EXE_BASE < hi:
            ptrs.add(ptr - disc.EXE_BASE)
    assert len(ptrs) == count, f"{name}: {len(ptrs)} strings reached from the table, expected {count}"
    for off in ptrs:
        raw = exe[off:off + 33]
        assert raw[32] == 0 and 0 not in raw[:32], f"{name}: {off:#x} is not a 32-byte string"
        raw[:32].decode("cp932")


def main():
    check_rom.check()
    exe = disc.read(disc.EXE)
    for name, spec in TABLES.items():
        check_table(exe, name, *spec)
    images = [p for p in disc.files() if p.endswith(".TIM")]
    bad = [p for p in images if not tim.read(disc.read(p))]
    assert not bad, f"not readable as TIM: {bad}"
    survey = (ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")
    missing = [s for s in SURVEY if s not in survey]
    assert not missing, f"graphics survey lacks {missing}"
    print(f"recon ok: {sum(s[2] for s in TABLES.values())} strings, {len(images)} TIMs")


if __name__ == "__main__":
    main()
