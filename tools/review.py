"""review.py: phase 6 reviews by the review agent (docs/decisions.md D7), all at once.

  python -X utf8 tools/review.py [batch] [menus] [credits] [art]     default: all four

Prompts carry the brief, glossary, synopsis and text, since the reviewer only reads. Reports: work/review/<name>.md.
The story reports go into the gate with `qa_gate.py verdict`. Run `batches.py chapters` and `gfx.py` first.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from skill import SKILL
from extract import ROOT

AGENT = "codex"
OUT = ROOT / "work/review"
CHAPTERS = {"menus": "01_menus_and_play", "credits": "02_credits"}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def brief(name):
    with open(f"{SKILL}/assets/{name}-brief.md", encoding="utf-8") as f:
        return f.read()


def prompt(name):
    """(prompt, images)"""
    shared = f"\n# glossary.md\n{read('glossary.md')}\n# docs/synopsis.md\n{read('docs/synopsis.md')}\n"
    note = ("Hyper Crazy Climber (PS1), Japanese to English. Everything you need is in this prompt: no style reference "
            "or translator report exists, since there is no dialogue. Report in the brief's format, ending with "
            "### Assessment. Suggested English must fit the slot widths given in the synopsis.\n")
    if name == "art":
        images = sorted((ROOT / "work/gfx/en").glob("c?.png"))
        return ("You are a read-only reviewer of redrawn game graphics. " + note.split(" Report in")[0] +
                "\nEach image shows the Japanese original on the left and the English redraw on the right, enlarged. "
                "Magenta is transparent. The slot panel and the teaser continue in a second file, so text cut at the "
                "right edge of those two is expected. Report leftover Japanese, traces of old text, damaged "
                "artwork, misspelled or unreadable letters, and wording that differs from the list. The remains above "
                "the !! at the bottom of the road sign are kept on purpose. Use the headings ### Issues, #### Critical, "
                "#### Important, #### Minor, then ### Assessment with ok or issue and one sentence.\n\n"
                + read("script/graphics.json")), images
    if name == "batch":
        text = (OUT / "b001.txt").read_text(encoding="utf-8") + "\n# graphics\n" + read("script/graphics.json")
        return brief("reviewer") + note + shared + "\n# pairs file\n" + text, []
    text = read(f"work/qa/story/chapters/{CHAPTERS[name]}.txt")
    return brief("story-reviewer") + note + shared + "\n# chapter file\n" + text, []


def run(name):
    text, images = prompt(name)
    args = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/review_agent.py", AGENT, "--out", str(OUT / f"{name}.md")]
    for image in images:
        args += ["--image", str(image)]
    p = subprocess.run(args, input=text, text=True, encoding="utf-8", capture_output=True, cwd=ROOT)
    return name, p.returncode, p.stderr[-600:]


def main():
    names = sys.argv[1:] or ["batch", "menus", "credits", "art"]
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(run, names))
    for name, code, err in results:
        print(f"== {name}: exit {code}\n{(OUT / f'{name}.md').read_text(encoding='utf-8') if code == 0 else err}")
    return int(any(code for _, code, _ in results))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
