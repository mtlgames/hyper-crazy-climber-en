"""cards.py: memory cards for the save screens' error messages (no user save needed).

  python -X utf8 tools/debug/cards.py [OUT_DIR]     write blank.mcd (never formatted) and full.mcd (no free block)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FRAME, SIZE = 128, 128 * 1024


def frame(data=b""):
    """A 128-byte directory frame: the last byte is the XOR of the others."""
    body = data.ljust(FRAME - 1, b"\0")
    check = 0
    for byte in body:
        check ^= byte
    return body + bytes([check])


def full():
    """A formatted card whose 15 blocks each hold a one-block save of another game."""
    card = bytearray(SIZE)
    frames = [frame(b"MC")]
    for block in range(15):
        name = b"BISLPS-99999FULL%02d" % block
        frames.append(frame((0x51).to_bytes(4, "little") + (0x2000).to_bytes(4, "little") + b"\xff\xff" + name))
    frames += [frame(b"\xff\xff\xff\xff" + bytes(4) + b"\xff\xff")] * 20  # no broken sectors
    for i, raw in enumerate(frames):
        card[i * FRAME:(i + 1) * FRAME] = raw
    card[63 * FRAME:64 * FRAME] = frame(b"MC")
    for block in range(1, 16):
        card[block * 0x2000:block * 0x2000 + 4] = b"SC\x11\x01"
    return bytes(card)


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    cards = {"blank": bytes(SIZE), "full": full()}
    for name, data in cards.items():
        (out / f"{name}.mcd").write_bytes(data)
    return {name: out / f"{name}.mcd" for name in cards}


if __name__ == "__main__":
    for path in write(Path(sys.argv[1]) if sys.argv[1:] else ROOT / "work/saves").values():
        print(path)
