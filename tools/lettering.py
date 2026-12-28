"""English text patch for SLPS_002.48. All offsets are EXE file offsets."""
import hashlib
import json
import struct
import subprocess

import disc
from extract import BANKS, ROOT

ARMIPS = ROOT / "tools/armips/armips.exe"
# Button symbols in script/ and the ASCII codes whose glyphs draw them (fonts/climber.txt).
SYMBOLS = {"△": "^", "○": "`", "×": "{", "□": "}"}
SPRITES = 0xDF764 # width field of staff sprite 1; stride 28
# font.asm's two sites as the retail game has them: the BIOS glyph lookup function, then unreferenced code.
HOOK = 0x800B116C - disc.EXE_BASE
HOOK_ORIG = bytes.fromhex(
    "e0ffbd271c00bfaf1800beaf21f0a0032000c4af2000c28f000000000000439000000000001203002000c48f0000000001008324"
    "212060000000839000000000251843001000c3a71000c29700000000212040004cd6020c00000000211840002110600076c40208"
    "0000000021e8c0031c00bf8f1800be8f2000bd270800e00300000000")
FONT = 0x800B1820 - disc.EXE_BASE
FONT_ORIG_SHA1 = "9a763490e068e83e085484d53b8212a1b4f65599" # of 0x380 bytes
# Each row is a 256px texture. List the sprite numbers in string order and
# allocate the entire row, including the Japanese gaps, to their English names.
STAFF = {
    "242C": ((1, 16), (2, 16)),
    "2450": ((3, 16), (4, 16)),
    "2474": ((7, 18), (8, 14)),
    "2498": ((10, 32),),
    "24BC": ((12, 16), (13, 16)),
    "24E0": ((16, 32),),
    "2504": ((18, 16), (9, 16)),
    "2528": ((20, 16), (19, 16)),
    "254C": ((22, 18), (23, 14)),
    "2570": ((5, 16), (6, 16)),
    "2594": ((24, 16), (11, 16)),
    "25B8": ((15, 16), (17, 16)),
    "25DC": ((21, 32),),
    "2600": ((14, 32),),
}


def font():
    rows = (ROOT / "fonts/climber.txt").read_text(encoding="ascii").splitlines()
    if "".join(row[0] for row in rows) != "".join(map(chr, range(32, 127))):
        raise ValueError("expected printable ASCII in order")
    data = bytearray()
    for row in rows:
        glyph = bytes.fromhex(row[2:])
        # Column 7 stays blank for the one-pixel shadow even on M and W.
        if len(glyph) != 9 or max(glyph) > 127 or any(glyph) != (row[0] != " "):
            raise ValueError(f"bad 7x9 glyph: {row!r}")
        data.extend(bits << 1 for bits in glyph)
    return data


def encode(text, cells):
    raw = "".join(SYMBOLS.get(c, c) for c in text)
    if len(raw) > cells or any(not 32 <= ord(c) <= 126 for c in raw):
        raise ValueError(f"expected at most {cells} printable ASCII characters or button symbols: {text!r}")
    return raw.ljust(cells).encode("ascii")


def pack(names):
    """First fit, longest first: [(sprite, text)] into one 32-cell row per staff slot."""
    rows = [[] for _ in STAFF]
    for sprite, text in sorted(names, key=lambda n: -len(n[1])):
        for row in rows:
            if sum(cells for _, cells, _ in row) + len(text) <= 32:
                row.append((sprite, len(text), text))
                break
        else:
            raise ValueError(f"no room on the staff texture for {text!r}")
    return rows


def staff_rows(lines, packed):
    """[(sprite, cells, text)] for each texture row, in slot order. The marker keeps the retail cells; names too
    long for them are packed, since a sprite can sample any row."""
    fields = [[(sprite, cells, text) for (sprite, cells), text in zip(parts, lines[key], strict=True)]
              for key, parts in STAFF.items()]
    return pack([(sprite, text) for row in fields for sprite, _, text in row]) if packed else fields


def layout(put, orig, rows):
    for pos in range(0x1904, 0x1904 + 16 * 20, 20):
        put(pos + 8, struct.pack("<H", 56), "help x")
    widths = {}
    for row, parts in enumerate(rows):
        u = 0
        for sprite, cells, _ in parts:
            pos = SPRITES + 28 * (sprite - 1)
            width = cells * 8
            put(pos, struct.pack("<HHHBBHH", width, 16, 30, u, row * 16, 0, 485), f"sprite {sprite}")
            widths[sprite] = width
            u += width
        if u > 256:
            raise ValueError(f"staff texture {row} has width {u}")
    for i, sprite in enumerate(orig[0x2820:0x2858]):
        if sprite < 32:  # role titles use a separate texture
            put(0x273E + 4 * i, struct.pack("<H", (320 - widths[sprite]) // 2), f"roll x {i}")


def english(lang="en"):
    """The lines in script/, as patch() takes them."""
    return {row["id"]: tuple(row[lang].split("|")) for bank in BANKS for row in script(bank)}


def assemble(folder, image):
    """font.asm applied to a copy of image. folder holds font.bin."""
    target = folder / disc.EXE
    target.write_bytes(image)
    subprocess.run([ARMIPS, ROOT / "tools/asm/font.asm", "-erroronwarning"], cwd=folder, check=True)
    return target.read_bytes()


def asm_spans(folder, size):
    """[(start, end)] the assembler writes: whatever differs after assembling onto all-00 and all-FF images."""
    written = set()
    for fill in (0, 255):
        written.update(i for i, byte in enumerate(assemble(folder, bytes([fill]) * size)) if byte != fill)
    spans = []
    for i in sorted(written):
        if spans and spans[-1][1] == i:
            spans[-1][1] = i + 1
        else:
            spans.append([i, i + 1])
    return [tuple(span) for span in spans]


def patch(tree, lines, packed=False):
    """Install the hook and fixed slots. lines maps the EXE IDs to tuples of visible fields.
    packed moves the staff names to wherever they fit (see staff_rows).
    Returns every write as (offset, retail bytes, new bytes, writer), for romdiff.py --writes."""
    if not ARMIPS.exists():
        raise FileNotFoundError("run python tools/skill.py fetch_emu.py armips --version v0.11.0")
    exe = tree / disc.EXE
    orig = disc.read(disc.EXE)
    if exe.read_bytes() != orig:
        raise ValueError("patch() expects the retail executable")
    if orig[HOOK:HOOK + len(HOOK_ORIG)] != HOOK_ORIG or hashlib.sha1(orig[FONT:FONT + 0x380]).hexdigest() != FONT_ORIG_SHA1:
        raise ValueError("font.asm's hook sites do not hold the retail code")
    data, writes = bytearray(orig), []

    def put(off, new, writer):
        writes.append((off, orig[off:off + len(new)], bytes(new), writer))
        data[off:off + len(new)] = new

    # Keep assembler inputs outside the packed tree.
    folder = tree.parent
    (folder / "font.bin").write_bytes(font())
    spans = asm_spans(folder, len(orig))
    assembled = assemble(folder, orig)
    for start, end in spans:
        put(start, assembled[start:end], "font.asm")
    rows = staff_rows(lines, packed)
    layout(put, orig, rows)
    staff = dict(zip(STAFF, rows, strict=True))
    for bank in BANKS:
        for row in script(bank):
            key = row["id"]
            if bank == "staff":
                raw = b"".join(encode(t, w) for _, w, t in staff[key])
            else:
                raw = b"".join(encode(t, 26 if bank == "config" else 32) for t in lines[key])
            pos = int(key, 16)
            put(pos, raw.ljust(32, b" "), f"{bank} {key}")
    exe.write_bytes(data)
    return writes


def write_log(path, writes):
    """In romdiff.py --writes format."""
    path.write_text("".join(f"{off:X} {old.hex()} {new.hex()} {by}\n" for off, old, new, by in writes),
                    encoding="utf-8", newline="\n")


def script(bank):
    return json.loads((ROOT / "script" / f"{bank}.json").read_text(encoding="utf-8"))


def export_boxes(path, lines, packed=False):
    """Match each English field to the pixels actually sampled in the Japanese game. A packed name gets a sprite
    of its own length, so its box is the widest one."""
    original = disc.read(disc.EXE)
    with path.open("w", encoding="utf-8", newline="\n") as out:
        for bank in BANKS:
            for row in script(bank):
                key = row["id"]
                jp = row["jp"]
                if bank == "staff":
                    for index, ((sprite, cells), text) in enumerate(zip(STAFF[key], lines[key], strict=True)):
                        pos = SPRITES + (sprite - 1) * 28
                        w, u = original[pos], original[pos+6]
                        source = jp[u//16:(u+w)//16]
                        group = "staff32" if packed else f"staff{cells}"
                        print(key + "AB"[index], group, source, text, sep="\t", file=out)
                else:
                    group = bank
                    if bank == "memcard":
                        record = (int(row["ptr"][0], 16) - 16 - BANKS[bank][1]) // 20
                        group = "prompt" if record in (1, 2, 3, 7, 8, 9) else "message"
                    print(key, group, jp.rstrip("　"), lines[key][0], sep="\t", file=out)
