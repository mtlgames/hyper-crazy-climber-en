"""gfx.py: redraw the Japanese TIMs in English. Wording comes from script/graphics.json.

  python -X utf8 tools/gfx.py [OUT_DIR]     write <name>.jp.png and <name>.en.png, plus zoomed side-by-side crops
                                            c1.png .. c8.png (default work/gfx/en)

redraw() returns {disc path: new file bytes}. Each file keeps its size, header and CLUT; only pixels inside the
rectangles passed to Art.open() may change, and text wider than its rectangle raises.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import disc
import lettering
import tim

ROOT = Path(__file__).resolve().parents[1]
BOLD = ROOT / "fonts/LiberationSans-Bold.ttf"

# Hand-drawn capitals for the places too small for fonts/climber.txt.
PLATE = {  # 4x4, stage map plate; like the original letters, one white row below the black frame
    "S": "1111 1100 0011 1111", "L": "1100 1100 1100 1111", "O": "1111 1001 1001 1111", "T": "1111 0110 0110 0110"}
SIGN = {  # 5x7, wooden sign
    "F": "11111 10000 10000 11110 10000 10000 10000", "A": "01110 10001 10001 11111 10001 10001 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "I": "111 010 010 010 010 010 111",
    "N": "10001 11001 11001 10101 10011 10011 10001", "G": "01110 10001 10000 10111 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "K": "10001 10010 10100 11000 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "!": "1 1 1 1 1 0 1"}
ROAD = {  # 13x9, vertical road sign
    "A": "0000111110000 0001111111000 0001110111000 0011100011100 0011100011100 "
         "0111111111110 0111111111110 1110000000111 1110000000111",
    "H": "1110000000111 1110000000111 1110000000111 1111111111111 1111111111111 "
         "1110000000111 1110000000111 1110000000111 1110000000111",
    "E": "1111111111111 1111111111111 1110000000000 1111111111000 1111111111000 "
         "1110000000000 1110000000000 1111111111111 1111111111111",
    "D": "1111111110000 1111111111100 1110000011110 1110000000111 1110000000111 "
         "1110000000111 1110000011110 1111111111100 1111111110000"}
BONUS = {  # 10 rows; the letters sit on the baseline of the digits
    "1": "011 111 111 011 011 011 011 011 011 011",
    "0": "01110 11111 11011 11011 11011 11011 11011 11011 11111 01110",
    "P": "0000 0000 0000 1110 1111 1101 1101 1111 1100 1100",
    "T": "0000 0000 0000 1111 1111 0110 0110 0110 0110 0110",
    "S": "0000 0000 0000 0111 1111 1100 1111 0011 1111 1110"}


def words():
    rows = json.loads((ROOT / "script/graphics.json").read_text(encoding="utf-8"))
    return {row["id"]: row["en"].split("|") for row in rows}


class Art:
    """One TIM, or two drawn side by side, as 15-bit colours. 0 is transparent."""

    def __init__(self, *parts):
        """parts: (disc path, x, y, w, h), placed left to right."""
        self.parts, self.rects = [], []
        for path, x, y, w, h in parts:
            data = disc.read(path)
            t = tim.read(data)
            pal = np.array(t["cluts"][0], dtype=np.uint16)
            idx = np.array(tim.indices(t), dtype=np.uint8).reshape(t["height"], t["width"])
            self.parts.append((path, data, t, pal, idx, (x, y, w, h)))
        self.pal = self.parts[0][3]
        self.px = np.hstack([pal[idx][y:y+h, x:x+w] for _, _, _, pal, idx, (x, y, w, h) in self.parts])
        self.jp = self.px.copy()
        self.rng = np.random.default_rng(1996)

    def open(self, x, y, w, h):
        """Allow changes in this rectangle, and return it as a view."""
        self.rects.append((x, y, w, h))
        return self.px[y:y+h, x:x+w]

    def files(self):
        changed = self.px != self.jp
        allowed = np.zeros_like(changed)
        for x, y, w, h in self.rects:
            allowed[y:y+h, x:x+w] = True
        if (changed & ~allowed).any():
            raise ValueError(f"{self.parts[0][0]}: drew outside the declared rectangles")
        out, left = {}, 0
        for path, data, t, pal, idx, (x, y, w, h) in self.parts:
            new = idx.copy()
            part = changed[:, left:left+w]
            view = new[y:y+h, x:x+w]
            view[part] = nearest(pal, self.px[:, left:left+w][part])
            left += w
            raw = bytearray(data)
            raw[t["data_off"]:t["data_off"] + new.size] = new.tobytes()
            out[path] = bytes(raw)
        return out


def rgb(c):
    c = np.asarray(c, dtype=np.int32)
    return np.stack([c & 31, c >> 5 & 31, c >> 10 & 31], axis=-1)


def pack(c, like=0):
    """8-bit RGB to a 15-bit colour that keeps the semi-transparency flag of `like`. Never the transparent 0."""
    c = np.clip(np.round(np.asarray(c, dtype=float) * 31 / 255), 0, 31).astype(np.int32)
    v = c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10
    v = np.where(v == 0, 1 << 10, v)
    return (v | np.asarray(like, dtype=np.int32) & 0x8000).astype(np.uint16)


def nearest(pal, colours):
    """Palette indices; transparent stays transparent, and equal colours prefer the same semi-transparency flag."""
    out = np.zeros(len(colours), dtype=np.uint8)
    solid = np.flatnonzero(pal)
    for c in np.unique(colours):
        if c:
            far = ((rgb(pal[solid]) - rgb(c)) ** 2).sum(axis=1) * 2 + (pal[solid] >> 15 != c >> 15)
            out[colours == c] = solid[far.argmin()]
        else:
            out[colours == c] = np.flatnonzero(pal == 0)[0]
    return out


def grow(mask, n=1):
    for _ in range(n):
        p = np.pad(mask, 1)
        mask = np.any([p[1+dy:p.shape[0]-1+dy, 1+dx:p.shape[1]-1+dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
    return mask


def fill_rows(view, mask, rng, run=7):
    """Brushed metal: cover the mask with short runs of clean pixels from the same row, or from the nearest row that
    has enough of them (a handful of pixels would repeat as a visible pattern)."""
    src = view.copy()
    enough = min(40, (~mask).sum(axis=1).max())
    rich = np.flatnonzero((~mask).sum(axis=1) >= enough)
    for y, (row, bad) in enumerate(zip(view, mask)):
        near = rich[abs(rich - y).argmin()]
        clean = src[near][~mask[near]]
        shade = rgb(clean)[:, 0]
        clean = clean[abs(shade - np.median(shade)) <= 1]  # no stray highlights from the ink's edge
        todo = np.flatnonzero(bad)
        for i in range(0, len(todo), run):
            part = todo[i:i+run]
            start = rng.integers(0, len(clean) - run)
            row[part] = clean[start:start + len(part)]


def fill_near(view, mask, rng, step=1, want=6, donors=True):
    """Cover the mask with clean pixels close by, only from donors; step=2 keeps a 2x2 dither in phase."""
    src = view.copy()
    clean = ~mask & donors
    for y, x in np.argwhere(mask):
        reach = 4 * step
        while True:  # look in a small window first, so a large picture stays quick
            top, left = max(0, y - reach), max(0, x - reach)
            ys, xs = np.nonzero(clean[top:y + reach + 1, left:x + reach + 1])
            ys, xs = ys + top, xs + left
            ok = ((ys - y) % step == 0) & ((xs - x) % step == 0)
            if ok.sum() >= want or reach > max(mask.shape):
                break
            reach *= 2
        ys, xs = ys[ok], xs[ok]
        k = rng.choice(np.argsort((ys - y) ** 2 + (xs - x) ** 2, kind="stable")[:want])
        view[y, x] = src[ys[k], xs[k]]


# ---- lettering ----
def pixel(text, space=4, gap=1):
    """fonts/climber.txt in proportional spacing, 12 rows high."""
    cols = []
    for word in text.split(" "):
        if cols:
            cols.append(np.zeros((12, space - gap), bool))
        for c in word:
            m = glyph_rows(c)
            cols += [m[:, np.flatnonzero(m.any(axis=0))[0]:np.flatnonzero(m.any(axis=0))[-1] + 1],
                     np.zeros((12, gap), bool)]
    return np.hstack(cols[:-1])


def glyph_rows(char):
    font = np.frombuffer(bytes(lettering.font()), dtype=np.uint8).reshape(95, 9)
    rows = font[ord(char) - 32][[0, 0, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8]]
    return np.unpackbits(rows[:, None], axis=1).astype(bool)


def small(text, glyphs, gap=1):
    cols = []
    for c in text:
        m = np.array([[b == "1" for b in row] for row in glyphs[c].split()])
        cols += [m, np.zeros((len(m), gap), bool)]
    return np.hstack(cols[:-1])


def outline_font(text, size, width=None, height=None, angle=0, track=0):
    """Liberation Sans Bold as 0..1 coverage, cropped to its ink, then stretched to width x height."""
    f = ImageFont.truetype(str(BOLD), size * 4)
    w = int(sum(f.getlength(c) + track * 4 for c in text)) + 40
    im = Image.new("L", (w, size * 8))
    x = 20
    for c in text:
        ImageDraw.Draw(im).text((x, size), c, font=f, fill=255)
        x += f.getlength(c) + track * 4
    im = im.crop(im.getbbox())
    im = im.resize((width or round(im.width / 4), height or round(im.height / 4)), Image.LANCZOS)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    return np.asarray(im, dtype=float) / 255


def stamp(view, mask, x, y, colour):
    """Boolean mask in one colour, or one colour per row."""
    h, w = mask.shape
    if x < 0 or y < 0 or x + w > view.shape[1] or y + h > view.shape[0]:
        raise ValueError(f"{w}x{h} at {x},{y} does not fit {view.shape[1]}x{view.shape[0]}")
    colour = np.broadcast_to(np.asarray(colour, dtype=np.uint16).reshape(-1, 1), (h, w))
    view[y:y+h, x:x+w][mask] = colour[mask]


def outlined(view, mask, x, y, fill, edge):
    """A one-pixel outline round the mask; x, y is the mask itself."""
    stamp(view, grow(np.pad(mask, 1)), x - 1, y - 1, edge)
    stamp(view, mask, x, y, fill)


def blend(view, cover, x, y, colour):
    """Antialiased: mix an 8-bit RGB colour (one, or one per row) into the picture."""
    h, w = cover.shape
    if x < 0 or y < 0 or x + w > view.shape[1] or y + h > view.shape[0]:
        raise ValueError(f"{w}x{h} at {x},{y} does not fit {view.shape[1]}x{view.shape[0]}")
    part = view[y:y+h, x:x+w]
    old = rgb(part) * 255 / 31
    colour = np.asarray(colour, dtype=float)
    colour = colour.reshape(-1, 1, 3)
    a = cover[..., None]
    mixed = pack(old * (1 - a) + colour * a, part)
    part[cover > 0.04] = mixed[cover > 0.04]


# ---- the pictures ----
def player_select(en):
    art = Art(("CHRSEL/P_SELECT.TIM", 0, 0, 256, 256))
    # The sprite widths in the EXE (descriptors at 0xC9BAC and 0xC9C3C), in the order of the texture rows.
    widths = [224, 151, 80, 176, 48, 224, 64, 224]
    lines = en["psel_intro"] + en["psel_climber"] + en["psel_bunny"] + en["psel_robot"]
    for i, (w, line) in enumerate(zip(widths, lines, strict=True)):
        art.open(24, 96 + 16 * i, 232, 16)[:] = 0
        stamp(art.px[96 + 16*i:112 + 16*i, 24:24 + w], pixel(line), 1, 2, art.pal[1])
    return art


HUES = {"red": (36, 37, 38, 39, 40), "yellow": (48, 49, 51, 52, 54), "green": (80, 65, 66, 67, 68),
        "blue": (80, 81, 82, 83, 84)}
WORDS = {"Welcome": "yellow", "Item": "red", "Slot!": "red", "1": "green", "1UP!": "green", "coin": "yellow",
         "play": "red", "slot": "yellow", "machine.": "yellow", "pictures": "yellow", "matching": "yellow",
         "win": "red", "items": "yellow", "Insert": "red", "OK": "red", "Quit": "red"}
STEPS = [0, 1, 1, 2, 2, 3, 4, 4, 3, 3, 3, 3]


def slot(en):
    # The panel is one picture cut across two files.
    art = Art(("SLOT/SLOT_04.TIM", 0, 0, 238, 192), ("SLOT/SLOT_03.TIM", 0, 0, 34, 192))
    pal = art.pal

    def write(view, line, x, y, first=None):
        for n, word in enumerate(line.split(" ")):
            hue = HUES[first if first and n == 0 else WORDS.get(word, "blue")]
            m = pixel(word, gap=2)
            outlined(view, m, x, y, pal[[hue[s] for s in STEPS]], pal[6])
            x += m.shape[1] + 7

    def clean(*rect):
        view = art.open(*rect)
        c = rgb(view) * 255 // 31
        metal = (c.max(axis=2) - c.min(axis=2) < 4) & (c[..., 0] >= 0xB4) & (c[..., 0] <= 0xDE)
        fill_rows(view, grow(~metal), art.rng)
        return view

    write(clean(16, 6, 243, 20), en["slot_title"][0], 4, 4)
    body = clean(21, 31, 229, 78)
    for i, line in enumerate(en["slot_help"]):
        write(body, line, 4, 3 + 20 * i)
    for i, (key, hue) in enumerate((("slot_coin", "green"), ("slot_ok", "red"), ("slot_quit", "blue"))):
        write(clean(65, 118 + 24 * i, 161, 18), en[key][0], 4, 3, hue)
    return art


def slot_miss(en):
    art = Art(("SLOT/SLOT_04.TIM", 96, 224, 96, 32))
    view = art.open(2, 2, 92, 28)
    view[:] = art.pal[81]
    rows = [31, 31, 29, 29, 27, 27, 25, 25, 23, 23, 21, 21, 8, 10, 10, 12, 12, 15, 15, 17, 17, 19, 19]
    mask = outline_font(en["slot_miss"][0], 32, width=82, height=23, track=2) > 0.5
    outlined(view, mask, 5, 2, art.pal[rows], art.pal[5])
    return art


def map_footer(en):
    # The two halves of the strip are stacked in the texture.
    left, right = (Art(("MAP/MAP_03.TIM", 0, y, 136, 18)) for y in (184, 208))
    strip = np.hstack([left.px, right.px])
    pal = left.pal
    ramp = [2, 0, 0, 1, 1, 1, 2, 2, 3, 3, 4, 4]
    for key, x, w, first in (("map_ok", 31, 35, 144), ("map_save", 128, 48, 149), ("map_quit", 232, 34, 154)):
        view = strip[2:16, x:x+w]
        view[:] = pal[81]
        mask = pixel(en[key][0], gap=2)
        colours = [2] + [first + r for r in ramp[1:]]
        outlined(view, mask, 2, 1, pal[colours], pal[1])
    for art, part in ((left, strip[:, :136]), (right, strip[:, 136:])):
        for x, w in (((31, 35), (128, 8)) if art is left else ((0, 40), (96, 34))):
            art.open(x, 2, w, 14)
        art.px[:] = part
    return left, right


def map_plates(en):
    out = []
    for path, x, y, paper in (("MAP/MAP_01.TIM", 149, 145, 130), ("MAP/MAP_02.TIM", 173, 97, 2)):
        art = Art((path, x, y, 21, 5))
        view = art.open(0, 0, 21, 5)
        view[:] = art.pal[paper]
        stamp(view, small(en["map_slot"][0], PLATE), 1, 1, art.pal[1])
        out.append(art)
    return out


def bonus(en, stage):
    art = Art((f"ST_{stage}/BONUS_S{stage}.TIM", 192, 0, 48, 16))
    view = art.open(2, 3, 44, 10)
    view[:] = art.pal[31]
    stamp(view, small("10000" + en["bonus"][0], BONUS), 1, 0, art.pal[[21, 20, 19, 18, 17, 30, 29, 28, 27, 26]])
    return art


def wood_sign(en):
    art = Art(("ST_1/YAMA_A.TIM", 176, 188, 80, 52))
    view = art.open(14, 11, 43, 21)
    dark = rgb(view).sum(axis=2) * 255 / 31 / 3 < 88
    # The board's own dark edge, bottom right and lower left, stays.
    dark[:, :1] = False
    dark[19:, 24:] = False
    dark[10:, :4] = False
    fill_near(view, dark | grow(dark) & (rgb(view).sum(axis=2) < 40), art.rng, donors=rgb(view).sum(axis=2) >= 40)
    ink = art.pal[178]
    for line, x, y in zip(en["sign_rocks"], (1, 6), (3, 12), strict=True):
        mask = small(line, SIGN)
        for col in range(mask.shape[1]):  # follow the tilt of the board
            stamp(view, mask[:, col:col+1], x + col, y - (x + col) // 15, ink)
    return art


def road_sign(en):
    art = Art(("ST_6/CRY_A.TIM", 200, 96, 56, 160))
    view = art.open(16, 31, 24, 56)
    light = rgb(view)[..., 0] > 6
    light[50:, :16] = False  # the torn edge
    light[:46] |= rgb(view)[:46, :, 2] < 18
    fill_near(view, grow(light), art.rng, step=2, donors=rgb(view)[..., 2] >= 18)
    for i, c in enumerate(en["sign_ahead"][0]):
        stamp(view, small(c, ROAD), 5, 1 + 10 * i, art.pal[235])
    return art


def teaser(en):
    art = Art(("TITLE/BG_2_T1.TIM", 0, 0, 256, 240), ("TITLE/BG_2_T2.TIM", 0, 0, 64, 240))

    # Find the letters by their strong colours, then take in the shadow down and to the right of them.
    sheet = art.open(44, 36, 234, 174)
    r, g, b = np.moveaxis(rgb(sheet), -1, 0)
    ink = (sheet == 0) | (b - r >= 8) | (g >= 15) | (r - b >= 8) | (g - r >= 3)
    ink = grow(ink)
    text = ink.copy()
    for d in range(1, 7):
        text[d:, d:] |= ink[:-d, :-d]
    stamp_area = Image.new("L", (320, 240))
    ImageDraw.Draw(stamp_area).polygon([(20, 143), (100, 112), (109, 135), (31, 165)], fill=1)
    ImageDraw.Draw(stamp_area).rectangle((270, 176, 300, 210), fill=1)  # the right-hand owl ball
    keep = np.asarray(stamp_area)[36:210, 44:278] == 1
    text &= ~keep
    donors = sheet.copy()
    donors[keep] = 0
    fill_near(donors, text | (donors == 0), art.rng, want=12)
    sheet[text] = donors[text]

    def shadowed(view, cover, x, y, fill, edge):
        halo = grow(np.pad(cover > 0.4, 2), 2)
        blend(view, halo * 0.75, x + 1, y + 1, (16, 4, 20))
        blend(view, halo.astype(float), x - 2, y - 2, edge)
        blend(view, cover, x, y, fill)

    for i, line in enumerate(en["teaser_1"]):
        m = outline_font(line, 29)
        shadowed(sheet, m, 114 - m.shape[1] // 2, 5 + 36 * i, (24, 24, 214), (189, 189, 214))
    m = outline_font(en["teaser_3"][0], 19, width=140)
    shadowed(sheet, m, 72, 106, (189, 0, 41), (255, 164, 0))
    m = outline_font(en["teaser_4"][0], 18, width=206)
    shadowed(sheet, m, 9, 147, (57, 222, 115), (16, 66, 41))
    # The stamp is a plate turned 19 degrees; its red letters go, the gold stays.
    plate = art.open(22, 112, 86, 54)
    yy, xx = np.mgrid[0:54, 0:86]
    s, c = np.sin(np.radians(19)), np.cos(np.radians(19))
    u, v = (xx - 43) * c - (yy - 27) * s, (xx - 43) * s + (yy - 27) * c
    inside = (abs(u) < 38.5) & (abs(v) < 8.5)
    part = rgb(plate)
    gold = plate[inside & (part[..., 1] > 15) & (part[..., 0] - part[..., 1] < 10)]
    light = np.argsort(rgb(gold).sum(axis=1), kind="stable")
    plate[inside] = art.rng.choice(gold[light[len(gold) * 2 // 5:len(gold) * 3 // 5]], inside.sum())
    m = outline_font(en["teaser_2"][0], 13, width=66, height=10, angle=19)
    blend(plate, m, 43 - m.shape[1] // 2, 27 - m.shape[0] // 2, (206, 0, 0))
    return art


def arts():
    en = words()
    return [player_select(en), slot(en), slot_miss(en), *map_footer(en), *map_plates(en),
            *(bonus(en, n) for n in range(1, 7)), wood_sign(en), road_sign(en), teaser(en)]


def merge(old, a, b):
    """Two edits of one file touch different pixels."""
    return bytes(y if y != o else x for o, x, y in zip(old, a, b, strict=True))


def redraw():
    out = {}
    for art in arts():
        for path, data in art.files().items():
            out[path] = merge(disc.read(path), out[path], data) if path in out else data
    return out


CROPS = [  # what to look at: name, box, zoom
    ("CHRSEL_P_SELECT", (0, 90, 256, 230), 4), ("SLOT_SLOT_04", (0, 0, 240, 256), 4),
    ("MAP_MAP_03", (0, 180, 140, 230), 6), ("ST_1_YAMA_A", (176, 188, 256, 240), 10),
    ("ST_6_CRY_A", (200, 96, 256, 256), 6), ("ST_3_BONUS_S3", (190, 0, 242, 18), 14),
    ("TITLE_BG_2_T1", (0, 0, 256, 240), 4), ("MAP_MAP_02", (160, 70, 208, 106), 12)]


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work/gfx/en"
    out.mkdir(parents=True, exist_ok=True)
    pairs = {}
    for path, data in redraw().items():
        name = path.replace("/", "_").removesuffix(".TIM")
        pairs[name] = [tim.image(tim.read(d)).convert("RGB") for d in (disc.read(path), data)]
        for im, tag in zip(pairs[name], ("jp", "en")):
            im.save(out / f"{name}.{tag}.png")
        print(path)
    for n, (name, box, zoom) in enumerate(CROPS, 1):
        size = ((box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom)
        sheet = Image.new("RGB", (size[0] * 2 + 8, size[1]))
        for i, im in enumerate(pairs[name]):
            sheet.paste(im.crop(box).resize(size, Image.NEAREST), (i * (size[0] + 8), 0))
        sheet.save(out / f"c{n}.png")


if __name__ == "__main__":
    main()
