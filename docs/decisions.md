# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D7 are the owner's standing answers for unattended runs, given with the run's prompt.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-28 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). |
| D2 | 2026-12-28 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-28 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-28 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first, abbreviate only as a flagged last resort. |
| D5 | 2026-12-28 | Graphics text left in Japanese | none (default), list | None: translate all of it (titles, menus, banners, cards). The Japanese logo stays only if it has no official English version; the title screen's logo already reads "Hyper Crazy Climber". |
| D6 | 2026-12-28 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint without asking. |
| D7 | 2026-12-28 | Review agent | claude, codex, opencode, antigravity | codex, set by the harness; a different agent in a later run's prompt wins. |

Release defaults selected under D6 for the unattended run on 2026-12-29:

| # | Scope | Choice and reason |
|---|---|---|
| D8 | Small bonus plate | Use `10000 PTS` under D4. The full word exceeds the 48-pixel plate. |
| D9 | Existing English | Keep the original closing thanks, like the original English job titles. Both discs show the same artwork. The sound test uses “○ button plays a track.” to match the card controls. |
| D10 | Staff readings | Follow D2 where no confirmed reading is available. Document uncertain readings so corrections can be made. |

The owner's ruling after playing the build:

| # | Date | Question | Decision and reason |
|---|---|---|---|
| D11 | 2026-12-29 | Publish 1.0? | Yes. The owner ran one human QA session on the 1.0 build, filed no reports, said "all good" and asked to publish. D8 and D10 had been pointed out beforehand and drew no objection. |
