"""recon_check.py: phase 1's proof. Re-reads the original disc and verifies what docs/re/ records about the text:
every documented string is 32 bytes of Shift-JIS reached by its pointer table, and every TIM parses. Then checks
the graphics survey names every image group it claims. Exit 1 on any mismatch."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rom  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import tim  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SURVEY = ["P_SELECT", "SLOT_04", "SLOT_03", "MAP_03", "MAP_01", "BONUS_S", "YAMA_A", "CRY_A", "BG_2_T1"]


def main():
    check_rom.check()
    exe = disc.read(disc.EXE)
    counts = {name: len(extract.extract(exe, name)) for name in extract.BANKS}
    assert counts == {"config": 16, "staff": 14, "memcard": 17}, counts
    images = [p for p in disc.files() if p.endswith(".TIM")]
    bad = [p for p in images if not tim.read(disc.read(p))]
    assert not bad, f"not readable as TIM: {bad}"
    survey = (ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")
    missing = [s for s in SURVEY if s not in survey]
    assert not missing, f"graphics survey lacks {missing}"
    print(f"recon ok: {sum(counts.values())} strings, {len(images)} TIMs")


if __name__ == "__main__":
    main()
