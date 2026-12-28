"""Japanese left in a built SLPS_002.48: the skill's jp_left.py over the whole file, the three text banks and the
strings the 48 pointer fields reach."""
import struct
import subprocess
import sys
from pathlib import Path

import disc
from extract import BANKS

ROOT = Path(__file__).resolve().parents[1]
STRICT = ["--kanji-runs", "--min", "2", "--halfwidth"]


def jp_left(*args):
    result = subprocess.run([sys.executable, "-X", "utf8", ROOT / "tools/skill.py", "jp_left.py", *args],
                            cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(f"Japanese left ({' '.join(map(str, args))}):\n{result.stdout}{result.stderr}")


def check(exe, work):
    """exe is the built file's bytes; work is a scratch folder. Raises on any hit."""
    path, slots = work / "scan.exe", work / "slots.txt"
    path.write_bytes(exe)
    targets = []
    for _, records, count in BANKS.values():
        for field in range(records + 16, records + 20 * count, 20):
            targets.append((field, struct.unpack_from("<I", exe, field)[0] - disc.EXE_BASE))
    if len(targets) != 48:
        raise ValueError(f"expected 48 text pointers, got {len(targets)}")
    slots.write_text("".join(f"{field:X} {target:X}\n" for field, target in targets), encoding="utf-8")
    banks = [f"--range={start:X}-{end - 1:X}" for start, end, _ in BANKS.values()]
    jp_left(path, "--sjis")
    jp_left(path, "--sjis", *banks, *STRICT)
    jp_left(path, "--sjis", "--slots", slots, *STRICT)
