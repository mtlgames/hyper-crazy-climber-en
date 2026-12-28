"""check.py: the one-command check (the pre-commit hook runs it): every test file and the text lint. The steps are
independent, so they run side by side. Exit 1 if any fails."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def steps():
    tests = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("test_*.py"))
    return [["-m", "pytest", "-q", t] for t in tests] + [["tools/batches.py", "lint"]]


def main():
    procs = [(s, subprocess.Popen([sys.executable, "-X", "utf8", *s], cwd=ROOT, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8"))
             for s in steps()]
    failed = 0
    for step, p in procs:
        out, _ = p.communicate()
        print(f"== {' '.join(step)}: {'ok' if p.returncode == 0 else f'FAILED ({p.returncode})'}\n{out.rstrip()}")
        failed |= p.returncode != 0
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
