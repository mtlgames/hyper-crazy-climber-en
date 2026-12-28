"""Build, boot and measure the marker disc without replacing the standard build."""
from concurrent.futures import ThreadPoolExecutor
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

import build
import disc
import lettering
import scan
from extract import BANKS, ROOT

OUT = ROOT / "work/qa/marker"
CUE = build.OUT / "marker.cue"
BIN = CUE.with_suffix(".bin")


def markers():
    lines = {}
    for bank in BANKS:
        for row in lettering.script(bank):
            key = row["id"]
            line = f"[{key}] The quick brown fox jumps"
            if bank == "staff" and len(lettering.STAFF[key]) == 2:
                lines[key] = tuple(f"[{key}]{tag} Mix MWgy!?"[:width]
                                   for tag, (_, width) in zip("AB", lettering.STAFF[key]))
            else:
                lines[key] = (line[:26] if bank == "config" else line,)
    return lines


def build_marker():
    lines = markers()
    build.build_track1(BIN, lambda tree: lettering.patch(tree, lines))
    cue = build.make_cue(build.CUE.read_text(encoding="utf-8"), BIN)
    CUE.write_text(cue, encoding="utf-8", newline="\r\n")
    exe = disc.read(disc.EXE, BIN)
    for key, fields in lines.items():
        pos = int(key, 16)
        if exe[pos:pos+36] != "".join(fields).ljust(32).encode("ascii") + bytes(4):
            raise ValueError(f"marker missing on disc: {key}")
    with tempfile.TemporaryDirectory(dir=build.OUT) as tmp:
        scan.check(exe, Path(tmp))
    print(f"{len(lines)} slots verified on {BIN.name}, no Japanese left in its text", flush=True)


def skill(*args):
    subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", *args], cwd=ROOT, check=True)


def warp(job):
    scene, name, *args = job
    skill("emu.py", CUE, "--out", OUT / name, "--script", "tools/debug/warp.lua",
          "--var", f"SCENE='{scene}'", "--debugger", "--frames", "14000", "--smoke", *args)


def tour():
    # No screenshots from an earlier, longer roll may contribute to this check.
    for old in (OUT / "roll").glob("f??????.png"):
        old.unlink()
    jobs = [
        ("credits", "roll", "--var", "SETTLE=6000", "--shot-every", "150"),
        ("config_sound", "glyphs", "--var", "PAGE=0", "--var", "GLYPHS=1"),
        ("save_done", "single"),
    ]
    jobs += [("config_sound", f"config{i}", "--var", f"PAGE={i}") for i in range(0, 16, 4)]
    jobs += [("save_done", f"card{i}", "--var", f"PAGE={i}") for i in (30, 33, 36, 39, 42, 44)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(warp, jobs))
    skill("emu.py", CUE, "--out", OUT / "smoke", "--route", "tools/routes/boot.txt", "--smoke")


def mask(line):
    font = np.frombuffer(lettering.font(), dtype=np.uint8).reshape(95, 9)
    rows = font[[ord(c) - 32 for c in line]].T[[0, 0, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8]]
    return np.unpackbits(rows, axis=1).astype(bool)


def pixels(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def check_line(image, line, x, y):
    grey = np.array([205, 222, 238, 238, 255, 255, 255, 238, 238, 222, 205, 172])
    ink = (image[y+2:y+14, x:x+8*len(line)] == grey[:, None, None]).all(axis=2)
    if not np.array_equal(ink, mask(line)):
        raise ValueError(f"incorrect pixels at {x},{y}: {line!r}")


def check_roll(lines, folder=OUT / "roll", proofs_dir=OUT):
    """Every staff name (as the font's ASCII codes) must appear whole, centred and shadowed in some frame of folder."""
    # The credits use a blue gradient. Find each moving label independently
    # of the background and the frame at which the ending movie completes.
    rg = [230, 222, 213, 205, 197, 189, 172, 148, 131, 106, 82, 65]
    blue = [246, 246, 246, 246, 246, 238, 230, 213, 197, 172, 148, 123]
    palette = np.array([rg, rg, blue]).T
    pending = {t: mask(t) for key in lettering.STAFF for t in lines[key]}
    proofs = set()
    for path in sorted(folder.glob("f??????.png")):
        image = pixels(path)
        for text, expected in list(pending.items()):
            w = 8 * len(text)
            x = (320 - w) // 2
            # The first lit pixel of the top row is white.
            for y in np.flatnonzero((image[:, x + expected[0].argmax()] == palette[0]).all(axis=1)):
                if y < 2 or y + 14 > len(image):
                    continue
                ink = (image[y:y+12, x:x+w] == palette[:, None, :]).all(axis=2)
                # The moving background can contain the foreground colours.
                # Require every stroke and the exposed part of its black shadow.
                shadow = np.pad(expected, ((1, 0), (1, 0)))[:-1, :-1] & ~expected
                if ink[expected].all() and not image[y:y+12, x:x+w][shadow].any():
                    del pending[text]
                    if proofs_dir and len(text) not in proofs:
                        shutil.copyfile(path, proofs_dir / f"staff{len(text)}.png")
                        proofs.add(len(text))
                    break
    if pending:
        raise ValueError(f"missing or clipped credits: {list(pending)}")


def verify():
    lines = markers()
    torture = " " + "".join(map(chr, range(32, 127)))
    image = pixels(OUT / "glyphs/final.png")
    for i in range(4):
        check_line(image, torture[i*24:i*24+24], 56, 136 + i*16)
    for bank, starts, prefix, count, x, y, step in [
        ("config", range(0, 16, 4), "config", 4, 56, 136, 16),
        ("memcard", (0, 3, 6, 9, 12, 14), "card", 3, 32, 96, 24),
    ]:
        rows = lettering.script(bank)
        for start in starts:
            page = start + (30 if bank == "memcard" else 0)
            image = pixels(OUT / f"{prefix}{page}/final.png")
            for i in range(count):
                check_line(image, lines[rows[start+i]["id"]][0], x, y + i*step)
    check_line(pixels(OUT / "single/final.png"), lines["2C08"][0], 32, 96)
    check_roll(lines)
    print("Matched all 95 glyphs, 16 help lines, 17 card lines and 24 staff sprites", flush=True)
    path = OUT / "text.tsv"
    lettering.export_boxes(path, lines)
    skill("boxes.py", path, "docs/boxes.tsv")


if __name__ == "__main__":
    build_marker()
    tour()
    verify()
