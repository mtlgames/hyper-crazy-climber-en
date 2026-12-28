"""build.py: build/hyper-crazy-climber_en.cue from the dump in rom/.

Only track 1 (data) is ever changed; the cue points at the untouched audio tracks in rom/.
Phase 0 state: track 1 is copied as is. The unpack/repack and text insertion go in build_track1()."""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom"
CUE = ROM / "Hyper Crazy Climber (Japan).cue"
TRACK1 = ROM / "Hyper Crazy Climber (Japan) (Track 01).bin"
OUT = ROOT / "build"
OUT_BIN = OUT / "hyper-crazy-climber_en.bin"
OUT_CUE = OUT / "hyper-crazy-climber_en.cue"


def build_track1(dst):
    shutil.copyfile(TRACK1, dst)


def make_cue(text):
    """The original cue with track 1 replaced by our .bin and the audio tracks read from ../rom/."""
    def repl(m):
        return f'FILE "{OUT_BIN.name}"' if m[1] == TRACK1.name else f'FILE "../rom/{m[1]}"'
    return re.sub(r'FILE "([^"]+)"', repl, text)


def main():
    check_rom.check()
    OUT.mkdir(exist_ok=True)
    build_track1(OUT_BIN)
    OUT_CUE.write_text(make_cue(CUE.read_text(encoding="utf-8")), encoding="utf-8", newline="\r\n")
    print(f"built {OUT_CUE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
