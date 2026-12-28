# Hyper Crazy Climber English translation

An unofficial English fan translation of **Hyper Crazy Climber** (PlayStation, Nichibutsu, 1996).
Pick a climber, scale seven stages and spend your coins on the item slot machine.

## Playing version 1.0

You need your own dump of [Hyper Crazy Climber (Japan), SLPS-00248](http://redump.org/discs/quicksearch/hyper-crazy-climber/),
split into a cue sheet and 18 BIN tracks. Only the first track changes. The [full list of SHA-1s](rom.sha1)
identifies the original tracks. This repository contains no pre-patched disc images.

| Track 1 (MODE2/2352) | Bytes | CRC32 | MD5 | SHA-1 |
|---|---:|---|---|---|
| Japanese | 136,956,960 | `45C3CF78` | `1ee17d7c28bfd4f0906316f7f33965a7` | `b0541f6b7cef410f3255cb075b61cdde832855cd` |
| English 1.0 | 136,956,960 | `E462CA9B` | `f5959564fa54514ac05f3ae11bed468c` | `d3af99544b5964e054ddf8d468668bfc94b36276` |

1. Extract the patch ZIP. Make a separate folder for the English game. Copy the original cue sheet and tracks 02–18 into it.
2. Use [xdelta3](https://github.com/jmacd/xdelta-gpl/releases) to apply the `.xdelta` to
   `Hyper Crazy Climber (Japan) (Track 01).bin`. Save the output in the English folder under that same filename.
   The [patch instructions](docs/release/README.md) include the command.
3. Cold boot the **cue sheet** in the English folder. A Japanese savestate can restore the old text and graphics.
   Tested with PCSX-Redux qa-3 and the Japanese SCPH-5500 BIOS.

**Found a bug?** [Report untranslated text, typos, overflow or crashes](../../issues/new/choose). Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Menus and system messages | Controller and sound help, memory card messages and prompts translated. |
| Graphics | Player select, stage map, slot machine, signs, bonus tag and unused teaser translated. The title was already in English. |
| Dialogue and name entry | The game has neither. |
| Movies and audio | No movie dialogue to subtitle. Audio unchanged. |
| Credits | Staff names romanized. Original English role titles and closing message preserved. |

### Known issues

Some Japanese staff names have several possible readings. Corrections are welcome. The small bonus tag uses
`10000 PTS` to fit its 48 pixels. The original English closing message still says “Thank You For Your Playing.”
See the [playtest notes](docs/bugs.md) for coverage.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build from source

Use Windows x64 and Python 3.12+. The commands below use the translate-retro-game skill via
`tools/skill.py`. Set `TRANSLATE_SKILL` to its folder if installed elsewhere. You can also unpack the
Windows builds of mkpsxiso v2.30 and armips v0.11.0 under `tools/` as described in [AGENTS.md](AGENTS.md).

```sh
git clone https://github.com/mtlgames/hyper-crazy-climber-en.git
cd hyper-crazy-climber-en
python -m pip install Pillow numpy pytest
python -X utf8 tools/skill.py fetch_emu.py mkpsxiso --version v2.30
python -X utf8 tools/skill.py fetch_emu.py armips --version v0.11.0
# Put Hyper Crazy Climber (Japan).cue and all 18 tracks in rom/
python -X utf8 tools/build.py
python -X utf8 tools/check.py
```

Open `build/hyper-crazy-climber_en.cue`. Keep the audio tracks in `rom/` because this cue refers to them.
The release command in [AGENTS.md](AGENTS.md) also requires the local QA evidence and xdelta3.

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Hyper Crazy Climber © 1996 Nihon Bussan Co., Ltd. This independent project includes Japanese text for comparison.
Share only the patch. Please do not distribute patched disc images.

English translation and tools by minhnhattonthat (MIT), with extensive AI assistance including OpenAI Codex
for translation review, testing and release preparation. See [font credits and licences](docs/fonts.md).
