"""tim.py: read PS1 TIM images.

  python -X utf8 tools/tim.py info FILE..            mode, VRAM position, size, CLUTs
  python -X utf8 tools/tim.py png OUT_DIR FILE.. [--clut N]   one PNG per TIM, transparent as magenta
  python -X utf8 tools/tim.py sheet OUT.png FILE..   labelled contact sheet at 1x (CLUT 0)
"""
import argparse
import struct
from pathlib import Path

from PIL import Image, ImageDraw

BPP = {0: 4, 1: 8, 2: 16, 3: 24}


def read(data, off=0):
    """One TIM at off -> dict (pixels stay as raw bytes) or None."""
    magic, flags = struct.unpack_from("<II", data, off)
    if magic != 0x10 or flags & ~0xF or (flags & 7) not in BPP:
        return None
    t = {"bpp": BPP[flags & 7], "cluts": [], "clut_pos": None}
    pos = off + 8
    if flags & 8:
        size, x, y, w, h = struct.unpack_from("<IHHHH", data, pos)
        raw = struct.unpack_from(f"<{w * h}H", data, pos + 12)
        t["cluts"] = [raw[i * w:(i + 1) * w] for i in range(h)]
        t["clut_pos"] = (x, y, w, h)
        t["clut_off"] = pos + 12
        pos += size
    size, x, y, wu, h = struct.unpack_from("<IHHHH", data, pos)
    t.update(pos=(x, y), width=wu * 16 // t["bpp"], height=h, data_off=pos + 12,
             pixels=data[pos + 12:pos + size], end=pos + size)
    return t


def rgba(c):
    r, g, b = ((c >> s & 31) * 255 // 31 for s in (0, 5, 10))
    return (255, 0, 255, 255) if c == 0 else (r, g, b, 255)


def indices(t):
    """Palette indices, row major (4 and 8 bpp)."""
    n = t["width"] * t["height"]
    if t["bpp"] == 8:
        return list(t["pixels"][:n])
    out = []
    for b in t["pixels"][:n // 2]:
        out += (b & 15, b >> 4)
    return out


def image(t, clut=0):
    w, h = t["width"], t["height"]
    im = Image.new("RGBA", (w, h))
    if t["bpp"] in (4, 8):
        if t["cluts"]:
            bank = t["cluts"][min(clut, len(t["cluts"]) - 1)]
            flat = [c for row in t["cluts"] for c in row]
            if t["bpp"] == 4 and len(t["cluts"]) == 1 and len(bank) >= 16 * (clut + 1):
                bank = flat[16 * clut:16 * clut + 16]
            pal = [rgba(c) for c in bank]
        else:
            step = 255 // ((1 << t["bpp"]) - 1)
            pal = [(i * step,) * 3 + (255,) for i in range(1 << t["bpp"])]
        pal += [(255, 0, 255, 255)] * (256 - len(pal))
        im.putdata([pal[i] for i in indices(t)])
    elif t["bpp"] == 16:
        im.putdata([rgba(c) for c in struct.unpack_from(f"<{w * h}H", t["pixels"])])
    else:
        row = len(t["pixels"]) // h
        im = Image.frombytes("RGB", (w, h), t["pixels"], "raw", "RGB", row).convert("RGBA")
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["info", "png", "sheet"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--clut", type=int, default=0)
    a = ap.parse_args()
    out = None if a.cmd == "info" else Path(a.args.pop(0))
    cells = []
    for f in map(Path, a.args):
        data = f.read_bytes()
        t = read(data)
        if not t:
            print(f"{f}: not a TIM")
            continue
        if a.cmd == "info":
            c = t["clut_pos"]
            print(f"{f.parent.name}/{f.name}: {t['bpp']}bpp {t['width']}x{t['height']} at {t['pos']} "
                  f"clut {c} trailing {len(data) - t['end']}")
        elif a.cmd == "png":
            out.mkdir(parents=True, exist_ok=True)
            image(t, a.clut).save(out / f"{f.parent.name}_{f.stem}.png")
        else:
            cells.append((f"{f.parent.name}/{f.name}", image(t, a.clut)))
    if a.cmd == "sheet":
        cols = 4
        cw = max(i.width for _, i in cells)
        rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
        heights = [max(i.height for _, i in r) + 12 for r in rows]
        sheet = Image.new("RGBA", ((cw + 6) * cols, sum(heights)), (64, 64, 64, 255))
        d = ImageDraw.Draw(sheet)
        y = 0
        for r, h in zip(rows, heights):
            for i, (name, im) in enumerate(r):
                d.text((i * (cw + 6), y), name, fill=(255, 255, 0, 255))
                sheet.paste(im, (i * (cw + 6), y + 12))
            y += h
        sheet.save(out)
        print(out, sheet.size)


if __name__ == "__main__":
    main()
