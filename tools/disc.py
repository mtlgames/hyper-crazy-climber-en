"""disc.py: read files out of the original track 1 (MODE2/2352 ISO9660) without unpacking the disc.

  python -X utf8 tools/disc.py            list every file with its size
"""
import struct
from pathlib import Path

TRACK1 = Path(__file__).resolve().parents[1] / "rom" / "Hyper Crazy Climber (Japan) (Track 01).bin"
EXE = "SLPS_002.48"
EXE_BASE = 0x8000F800  # RAM address = file offset + EXE_BASE


def sector(f, lba):
    f.seek(lba * 2352 + 24)
    return f.read(2048)


def walk(f, lba, size, prefix=""):
    data = b"".join(sector(f, lba + i) for i in range((size + 2047) // 2048))
    pos = 0
    while pos < size:
        n = data[pos]
        if n == 0:
            pos = (pos // 2048 + 1) * 2048
            continue
        ext, length = struct.unpack_from("<I4xI", data, pos + 2)
        flags, name_len = data[pos + 25], data[pos + 32]
        name = data[pos + 33:pos + 33 + name_len]
        pos += n
        if name in (b"\x00", b"\x01"):
            continue
        path = prefix + name.decode("ascii").split(";")[0]
        if flags & 2:
            yield from walk(f, ext, length, path + "/")
        else:
            yield path, ext, length


def files(track=TRACK1):
    """{path: (lba, size)}"""
    with open(track, "rb") as f:
        root = sector(f, 16)[156:190]
        ext, length = struct.unpack_from("<I4xI", root, 2)
        return {p: (a, n) for p, a, n in walk(f, ext, length)}


def read(path, track=TRACK1):
    lba, size = files(track)[path]
    with open(track, "rb") as f:
        return b"".join(sector(f, lba + i) for i in range((size + 2047) // 2048))[:size]


if __name__ == "__main__":
    for name, (lba, size) in files().items():
        print(f"{lba:7d} {size:9d} {name}")
