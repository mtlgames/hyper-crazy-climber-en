"""build.py: build/hyper-crazy-climber_en.cue from the dump in rom/.

Rebuild the entire disc so the ISO volume size includes CD audio. Keep only track 1
and point the cue at the untouched audio tracks in rom/."""
import os
import re
import subprocess
import sys
import tempfile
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
ISO_TOOLS = ROOT / "tools" / "mkpsxiso" / "mkpsxiso-2.30-win64"


def split_track1(image):
    """Check the split against the original audio before discarding the temporary CDDA."""
    tracks = re.findall(r'^FILE "([^"]+)"', CUE.read_text(encoding="utf-8"), re.MULTILINE)
    size = TRACK1.stat().st_size
    with image.open("r+b") as disc:
        disc.seek(size)
        for name in tracks[1:]:
            with (ROM / name).open("rb") as audio:
                while chunk := audio.read(1024 * 1024):
                    if disc.read(len(chunk)) != chunk:
                        raise ValueError(f"disc layout or audio changed at {name}")
        if disc.read(1):
            raise ValueError("extra data after final audio track")
        disc.truncate(size)


def build_track1(dst, edit=None):
    """With no edit callback the unpacked tree must roundtrip byte for byte."""
    check_rom.check()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        # Keep the XML and its relative source paths together, isolated from work/tree.
        subprocess.run([ISO_TOOLS / "dumpsxiso.exe", "-q", "-x", "files", "-s", "layout.xml", CUE],
                       cwd=tmp, check=True)
        if edit is not None:
            edit(Path(tmp) / "files")
        subprocess.run([ISO_TOOLS / "mkpsxiso.exe", "-q", "-y", "-o", "disc.bin", "-c", "disc.cue",
                        "layout.xml"], cwd=tmp, check=True)
        image = Path(tmp) / "disc.bin"
        split_track1(image)
        os.replace(image, dst)


def make_cue(text, track=OUT_BIN):
    """The original cue with track 1 replaced by our .bin and the audio tracks read from ../rom/."""
    def repl(m):
        return f'FILE "{track.name}"' if m[1] == TRACK1.name else f'FILE "../rom/{m[1]}"'
    return re.sub(r'FILE "([^"]+)"', repl, text)


def english(tree):
    """The edit for build_track1: the redrawn TIMs, then the English text in the executable."""
    import gfx  # Pillow and NumPy: not needed for an identity build
    import lettering

    for path, data in gfx.redraw().items():
        target = tree / path
        if target.stat().st_size != len(data):
            raise ValueError(f"{path}: redraw changed the file size")
        target.write_bytes(data)
    return lettering.patch(tree, lettering.english(), packed=True)


def export_strings():
    """For the QA gates: strings.tsv (id, RAM address the game reads the string from) and text.tsv (id, group, jp, en)."""
    import disc
    import lettering

    rows = [(bank, row) for bank in lettering.BANKS for row in lettering.script(bank)]
    strings = "".join(f"{row['id']}\t{int(row['id'], 16) + disc.EXE_BASE:08X}\n" for _, row in rows)
    text = "id\tgroup\tjp\ten\n" + "".join(f"{row['id']}\t{bank}\t{row['jp']}\t{row['en']}\n" for bank, row in rows)
    (OUT / "strings.tsv").write_text(strings, encoding="utf-8", newline="\n")
    (OUT / "text.tsv").write_text(text, encoding="utf-8", newline="\n")


def main():
    build_track1(OUT_BIN, english)
    export_strings()
    OUT_CUE.write_text(make_cue(CUE.read_text(encoding="utf-8")), encoding="utf-8", newline="\r\n")
    print(f"built {OUT_CUE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
