"""tour.py: the phase 8 screen tour. Every screen from a cold boot, on the English build and the original disc.

  python -X utf8 tools/tour.py [en] [jp] [NAME ..]     default: both discs, every job

Runs land in work/qa/runs/<disc>/<job>/ (with textcover.py logs), sheets in work/qa/tour/ and work/qa/tour_jp/ under
the same names, two frames a sheet at the game's own size (vqa.py enlarges them). A job whose disc, tools and options
are unchanged is skipped. After the English runs, every help line, card message and staff name is compared with
script/ pixel by pixel, and the centred pictures are measured. Exit 1 if a run or a check fails.
"""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/debug"))
import build
import cards
import lettering
import marker
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool

QA = ROOT / "work/qa"
DISCS = {"en": build.OUT_CUE, "jp": build.CUE}
SHEETS = {"en": QA / "tour", "jp": QA / "tour_jp"}
LUA = [ROOT / "tools/debug/warp.lua", ROOT / "tools/debug/textlog.lua"]

# job: (scene, {Lua variable: value}, frames to shoot after the screen is entered; the last frame is always shot)
JOBS = {name: (name, {}, ()) for name in """title title_menu load config config_type config_type1 config_type2 config_type3
        config_sound player_select player_bunny player_robot player_climber map map_half map_open map_save map_time slot game_over movies teaser ending
        stage1 stage2 stage3 stage4 stage5 stage6 stage7 sign_rocks sign_ahead""".split()}
JOBS |= {
    "save_done": ("save_done", {}, (420, 890)),
    "card_blank": ("save_done", {}, (500, 715)),
    "card_full": ("save_done", {}, (450, 650)),
    "load_done": ("load_done", {}, (400, 890)),
    "slot_miss": ("slot_miss", {}, (700,)),
    "stage_clear": ("stage_clear", {}, (90,)),
    "bonus": ("bonus", {}, (270,)),
    "bonus_points": ("bonus_points", {}, (1000, 1400)),
    "bonus_prize": ("bonus_prize", {}, (1000,)),
    "bonus_lost": ("bonus_lost", {}, (700, 1000)),
    "credits": ("credits", {"SETTLE": 6000}, ()),
    # The largest numbers beside the redrawn pictures.
    "max_stage": ("stage1", {"MAX": 1}, ()),
    "max_slot": ("slot_miss", {"MAX": 1}, (700,)),
    "max_bonus": ("bonus_points", {"MAX": 1}, ()),
}
JOBS |= {f"bonus_stage{n}": ("bonus_points", {"STAGE": n}, ()) for n in range(2, 7)}  # each stage has its own tag file
MESSAGES = [30, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46]  # one-line card windows, by string viewer number
JOBS |= {f"message{n}": ("save_done", {"STR": n}, ()) for n in MESSAGES}
JOBS |= {f"prompt{n}": ("save_done", {"PAGE": n}, ()) for n in (31, 37)}
# Close-ups of the redrawn pictures (last frame, four times the size), as x,y,w,h: sheet <job>.zoom.png.
ZOOM = {"bonus_points": "150,84,60,24", "slot_miss": "106,132,108,36", "sign_rocks": "150,94,60,36",
        "sign_ahead": "160,52,40,80", "map": "24,204,272,24", "map_half": "136,112,52,44", "map_time": "136,112,52,44",
        "slot": "36,26,248,186", "player_select": "30,166,260,64", "player_climber": "30,166,260,64",
        "player_bunny": "30,166,260,64", "player_robot": "30,166,260,64", "teaser": "20,32,264,184"} | {f"bonus_stage{n}": "150,84,60,24" for n in range(2, 7)}
AFTER = {"load_done": "save_done"}  # loads the card that run saved

# job: (shot, first string viewer number, lines, x, y of the first line, line height)
LINES = {"config": ("final", 15, 1, 56, 136, 16), "config_type": ("final", 0, 2, 56, 136, 16),
         "config_type1": ("final", 2, 3, 56, 136, 16), "config_type2": ("final", 5, 3, 56, 136, 16),
         "config_type3": ("final", 8, 3, 56, 136, 16), "config_sound": ("final", 11, 4, 56, 136, 16),
         "save_done": ("final", 42, 1, 32, 96, 24), "card_blank": ("t0500", 31, 3, 32, 96, 24),
         "prompt31": ("final", 31, 3, 32, 96, 24), "prompt37": ("final", 37, 3, 32, 96, 24),
         "card_full": ("t0650", 37, 3, 32, 96, 24)}
LINES |= {f"message{n}": ("final", n, 1, 32, 96, 24) for n in MESSAGES}


def run_dir(lang, name):
    return QA / "runs" / lang / name


def card(lang, name):
    if name in AFTER:
        return run_dir(lang, AFTER[name]) / "memcard1.mcd"
    return {"card_blank": ROOT / "work/saves/blank.mcd", "card_full": ROOT / "work/saves/full.mcd"}.get(name)


def command(lang, name):
    scene, variables, snaps = JOBS[name]
    cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", DISCS[lang], "--out", run_dir(lang, name), "--debugger",
           "--frames", "14000", "--var", f"SCENE='{scene}'"]
    for lua in LUA:
        cmd += ["--script", lua]
    for key, value in variables.items():
        cmd += ["--var", f"{key}={value}"]
    if snaps:
        cmd += ["--var", "SNAP={%s}" % ",".join(map(str, snaps))]
    if name == "credits":
        cmd += ["--shot-every", "150"]
    if card(lang, name):
        cmd += ["--sav", card(lang, name)]
    return [str(c) for c in cmd]


def run(lang, name):
    out = run_dir(lang, name)
    shutil.rmtree(out, ignore_errors=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    code = run_cmd(command(lang, name), out.parent / f"{name}.log", 300)
    if code == 0 and "WARP" not in (out / "log.txt").read_text(encoding="utf-8"):
        code = 1  # never reached the scene
    if code == 0:
        shutil.copyfile(build.OUT / "strings.tsv", out / "strings.tsv")
        sheets(lang, name)
    return code


def shots(lang, name):
    out = run_dir(lang, name)
    if name == "credits":
        # The roll starts about 2,600 frames after the ending is entered.
        first = int((out / "log.txt").read_text(encoding="utf-8").partition(" frame ")[2].split()[0]) + 2600
        return [p for p in sorted(out.glob("f??????.png")) if int(p.stem[1:]) >= first]
    return sorted(out.glob("t????.png")) + [out / "final.png"]


def sheets(lang, name):
    folder = SHEETS[lang]
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f"{name}.*.png"):
        old.unlink()
    frames = shots(lang, name)
    for i in range(0, len(frames), 2):
        subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/sheet.py", *frames[i:i+2], "--cols", "1", "--div", "1",
                        "--out", folder / f"{name}.{i // 2 + 1:02d}.png"], check=True, capture_output=True)
    if name in ZOOM:
        subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/sheet.py", frames[-1], "--crop", ZOOM[name],
                        "--zoom", "4", "--out", folder / f"{name}.zoom.png"], check=True, capture_output=True)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def tour(lang, names):
    cue = DISCS[lang]
    disc_hash = digest(build.OUT_BIN if lang == "en" else build.TRACK1) + digest(cue)
    tools = "".join(digest(p) for p in [*LUA, ROOT / "tools/debug/cards.py", Path(__file__)])

    def key(name):
        return hashlib.sha1(f"{disc_hash}{tools}{JOBS[name]}".encode()).hexdigest()

    results = {}
    for wave in ([n for n in names if n not in AFTER], [n for n in names if n in AFTER]):
        results |= run_pool(wave, lambda n: run(lang, n), key=key, marker=lambda n: run_dir(lang, n) / "done",
                            cost=lambda n: JOBS[n][1].get("SETTLE", 0) + max(JOBS[n][2], default=0))
    return {f"{lang} {name}": result for name, result in results.items()}


def check_text(names):
    """The drawn glyphs against script/ (marker.py's pixel match). Returns the faults."""
    lines = lettering.english()
    ids = [row["id"] for bank in lettering.BANKS for row in lettering.script(bank)]
    faults = []
    for name in names:
        try:
            if name == "credits":
                staff = {key: tuple(lettering.encode(t, 32).decode().rstrip() for t in lines[key]) for key in lettering.STAFF}
                marker.check_roll(staff, run_dir("en", name), None)
            elif name in LINES:
                shot, first, count, x, y, step = LINES[name]
                image = marker.pixels(run_dir("en", name) / f"{shot}.png")
                for i in range(count):
                    text = lettering.encode(lines[ids[first + i]][0], 32).decode().rstrip()
                    marker.check_line(image, text, x, y + i * step)
        except (OSError, ValueError) as error:
            faults.append(f"{name}: {error}")
    return faults


def main():
    args = sys.argv[1:]
    langs = [a for a in args if a in DISCS] or list(DISCS)
    names = [a for a in args if a not in DISCS] or list(JOBS)
    if unknown := set(names) - set(JOBS):
        sys.exit(f"no such job: {', '.join(sorted(unknown))}")
    names += [AFTER[n] for n in names if n in AFTER and AFTER[n] not in names]
    cards.write(ROOT / "work/saves")
    failed = []
    for lang in langs:
        print(f"{lang}: {DISCS[lang]}", flush=True)
        results = tour(lang, names)
        failed += [f"{name}: {result}" for name, result in results.items() if result.startswith("FAIL")]
        print(f"  {len(results)} jobs, {sum(r == 'skipped' for r in results.values())} unchanged", flush=True)
    if "en" in langs:
        failed += check_text(names)
        print(f"text: {sum(n in LINES for n in names)} screens and {'the' if 'credits' in names else 'no'} credit roll "
              "compared with script/", flush=True)
    print("\n".join(failed) or "tour ok")
    return int(bool(failed))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
