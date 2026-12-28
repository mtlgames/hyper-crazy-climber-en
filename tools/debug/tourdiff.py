"""tourdiff.py: where the English tour shots differ from the Japanese ones (after tools/tour.py).

  python -X utf8 tools/debug/tourdiff.py [JOB ..]     per shot: share of changed pixels and their box x,y,w,h

Both discs run on the same frames, so a change outside the redrawn text is a fault (or a lost frame: say which).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RUNS = Path(__file__).resolve().parents[2] / "work/qa/runs"


def main():
    for job in sorted(p.name for p in (RUNS / "en").iterdir() if p.is_dir() and (not sys.argv[1:] or p.name in sys.argv[1:])):
        out = []
        for en in sorted((RUNS / "en" / job).glob("*.png")):
            jp = RUNS / "jp" / job / en.name
            if not jp.exists():
                out.append(f"{en.stem} only in English")
                continue
            a, b = (np.asarray(Image.open(p).convert("RGB")) for p in (en, jp))
            if a.shape != b.shape:
                out.append(f"{en.stem} size {a.shape} {b.shape}")
                continue
            ys, xs = np.nonzero((a != b).any(axis=2))
            if len(ys):
                x, y = xs.min(), ys.min()
                out.append(f"{en.stem} {len(ys) / a[..., 0].size:.1%} {x},{y},{xs.max() - x + 1},{ys.max() - y + 1}")
        print(f"{job}: {'; '.join(out) or 'identical'}")


if __name__ == "__main__":
    main()
