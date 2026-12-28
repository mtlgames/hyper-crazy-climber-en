"""Run every test file and the text lint. Serialize disc builds on a nearly full drive."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def steps():
    tests = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("test_*.py"))
    return [["-m", "pytest", "-q", t] for t in tests] + [["tools/batches.py", "lint"]]


def main():
    # Three suites can each unpack and repack an entire disc at the same time.
    if shutil.disk_usage(tempfile.gettempdir()).free < 4 * 1024**3:
        print("Less than 4 GiB of temporary space, running checks one at a time", flush=True)
        failed = False
        for step in steps():
            if step[:2] == ["-m", "pytest"]:
                step += ["-o", "tmp_path_retention_policy=failed"]
            result = subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL)
            failed |= result.returncode != 0
        return int(failed)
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
