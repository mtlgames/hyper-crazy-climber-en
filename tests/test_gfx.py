import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import disc
import gfx
import tim

# Where the Japanese was: (x, y, w, h) in each file, from docs/re/graphics.md. Nothing else may change.
TEXT = {
    "CHRSEL/P_SELECT.TIM": [(24, 96, 232, 128)],
    "SLOT/SLOT_04.TIM": [(16, 6, 222, 103), (65, 118, 161, 66), (98, 226, 92, 28)],
    "SLOT/SLOT_03.TIM": [(0, 6, 21, 103)],
    "MAP/MAP_01.TIM": [(149, 145, 21, 5)],
    "MAP/MAP_02.TIM": [(173, 97, 21, 5)],
    "MAP/MAP_03.TIM": [(31, 186, 35, 14), (128, 186, 8, 14), (0, 210, 40, 14), (96, 210, 34, 14)],
    "ST_1/YAMA_A.TIM": [(190, 199, 43, 21)],
    "ST_6/CRY_A.TIM": [(216, 127, 24, 56)],
    "TITLE/BG_2_T1.TIM": [(22, 36, 234, 174)],
    "TITLE/BG_2_T2.TIM": [(0, 36, 22, 174)],
    **{f"ST_{n}/BONUS_S{n}.TIM": [(194, 3, 44, 10)] for n in range(1, 7)},
}


@pytest.fixture(scope="module")
def new():
    return gfx.redraw()


def test_only_the_text_areas_change(new):
    assert set(new) == set(TEXT)
    for path, data in new.items():
        old = disc.read(path)
        t = tim.read(old)
        start, size = t["data_off"], t["width"] * t["height"]
        assert len(data) == len(old)
        assert data[:start] == old[:start] and data[start+size:] == old[start+size:], path  # header and CLUT
        diff = (np.frombuffer(data, np.uint8, size, start) != np.frombuffer(old, np.uint8, size, start))
        diff = diff.reshape(t["height"], t["width"])
        for x, y, w, h in TEXT[path]:
            assert diff[y:y+h, x:x+w].any(), f"{path}: nothing drawn at {x},{y}"
            diff[y:y+h, x:x+w] = False
        assert not diff.any(), path


def test_redraw_is_reproducible(new):
    assert gfx.redraw() == new


def test_player_select_text_stays_inside_its_sprites(new):
    t = tim.read(new["CHRSEL/P_SELECT.TIM"])
    px = np.array(tim.indices(t)).reshape(256, 256)
    exe = disc.read(disc.EXE)
    offsets = [0xC9BAC, 0xC9C3C, 0xC9BC8, 0xC9C58, 0xC9BE4, 0xC9C74, 0xC9C00, 0xC9C90]
    for row, pos in enumerate(offsets):
        width, u, v = exe[pos], exe[pos + 6], exe[pos + 7]
        assert (u, v) == (24, 96 + 16 * row)
        assert px[v:v+16, u:u+width].any() and not px[v:v+16, u+width:].any()


def test_too_wide_text_is_refused():
    en = gfx.words()
    en["psel_bunny"] = ["Bunny the Climber", "x"]
    with pytest.raises(ValueError, match="does not fit"):
        gfx.player_select(en)
