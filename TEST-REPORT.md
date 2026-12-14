# Demo Sports plugin — TEST REPORT

Date: Dec 13, 2026. Built locally, then double-checked with a second,
independent verification pass (fresh script, not the build code).
**Not Pi-tested.** First real test is on Smeegs' board at home.

## What was built

One unified demo/show plugin (`demo-sports/`) superseding demo-hockey
(kept intact alongside). Checkbox per sport; checked sports rotate every
`rotation_seconds` (default 15). Pro sports on by default: NHL, NFL, MLB,
NBA, MLS, La Liga (added Dec 13, 2026 at Smeegs' request; default
BAR 1-2 RMA, 2H 63', Real Madrid home/prominent). Women's/college
kept in, off by default: PWHL, WNBA, NCAA
hockey, NCAA football, NCAA basketball. Manual control default
(auto-play off): clock ticks, score changes only via settings, and
changing score/period/clock in the web UI live-updates that game in place
with no reset of other sports or the rotation. Auto-play toggle adds
occasional fake scoring events. NHL default STL at VGK, P2, 10:00,
Knights 2 Blues 1; other sports close games, home team up slightly.
Home team drawn prominent (gold, underlined, right edge).
Separate add-on only; no LEDMatrix core code modified.

## Per-sport research (real ChuckBuilds plugins, GitHub, Dec 13 2026)

Logo placement: real plugins pin crests to the panel edges with
score/status in the centre column (soccer README: "the full-screen
scoreboard pins its crests to the panel edges"). Demo matches: away
left edge, home right edge, score centre, status top-centre, detail
bottom-centre. Crests are downloaded on first sight by the real plugins
and cached under `assets/sports/<league>_logos/` (football README
verbatim for `nfl_logos` and `ncaa_logos`); demo reads that same cache
and never downloads. Missing logo file = abbreviation drawn.

| Sport | Real live card shows | Demo shows |
|---|---|---|
| NHL/PWHL/NCAA hockey | score, period, clock, shots on goal, power play | P+clock, score, SOG detail |
| NFL/NCAA football | Q1-Q4/OT/HALF top, down+distance under score (yellow/red-zone), possession icon, 3 timeout pips/team bottom edge | Q+clock, score, down+distance+possession detail, timeout pips |
| MLB | score, inning top/bottom, bases, outs, count | TOP/BOT+inning, score, outs+count, bases diamond |
| NBA/WNBA/NCAA basketball | Q1-Q4/OT/HALF top, score, crests+centre column | Q/H+clock, score |
| MLS / La Liga soccer | 1H/2H/HALF/ET/PEN, minute, score, crests at edges | half+minute, score |

Sources:
- https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/football-scoreboard/README.md
- https://github.com/ChuckBuilds/ledmatrix-plugins/tree/main/plugins/baseball-scoreboard
- https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/basketball-scoreboard/README.md
- https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/soccer-scoreboard/README.md
- https://github.com/ChuckBuilds/ledmatrix-plugins (registry; hockey = NHL & NCAA)

## Second-pass verification (independent script)

Method: fresh Python script importing the shipped manager.py, asserting
behaviour with a monkeypatched clock; JSON parsed directly; renders
checked pixel-wise; zip listed. Results:

| # | Check | Method | Result |
|---|---|---|---|
| 1 | Syntax/import | import manager.py | PASS |
| 2 | JSON schema + manifest | parse both; every league has show_/team/score/period/clock/detail props; auto_play default off; rotation default 15 | PASS (99 properties) |
| 3 | Defaults | instantiate, assert NHL STL 1-2 VGK P2 clock 600s; pro defaults home-leading; active = nhl,nfl,mlb,nba,mls | PASS |
| 4 | Rotation timing | fake clock, 15s setting: held at 14s, swapped by 16s | PASS (nhl -> nfl) |
| 5 | Manual update, no reset | on_config_change NHL score 2->3, clock 10:00->5:30; NBA state asserted untouched | PASS |
| 6 | Auto-play sim | seeded RNG, 60x clock, run to Final | PASS (NHL 1-2 -> 3-4 Final) |
| 7 | Manual mode | auto off, 60 steps at 60x: score stayed 1-2, clock advanced | PASS |
| 8 | Logo fallback + cache load | unknown team -> None (abbreviation); synthetic nhl_logos/VGK.png via logo_dir loads, fitted to box | PASS |
| 9 | Render all leagues | 10 leagues x 128x32 + 128x64, exact size, non-blank pixels | PASS (20 renders) |
| 10 | Preview files | 5 pro sports x 2 sizes present, exact dimensions | PASS (10 files) |
| 11 | Zip contents | list zip; manager/manifest/schema/README/TEST-REPORT present | PASS |

Overall: **PASS, 11/11**, re-run after final packaging.

## La Liga addition (Dec 13, 2026, v1.1.0)

Mirrored the MLS implementation: `laliga` league entry (soccer kind),
`show_laliga` checkbox on by default, per-league team/score/half/minute/
detail settings cloned from the MLS schema block (99 -> 108 properties),
rotation/manual/auto-play/home-prominent behaviour identical. Default
BAR (FC Barcelona, away) 1-2 RMA (Real Madrid, home), 2nd half, 63'.

Logo path: **verified** from the real soccer-scoreboard README
(github.com/chuckbuilds/ledmatrix-plugins, soccer plugin): La Liga is
slug `esp.1`, ESPN abbreviations `RMA`/`BAR`, and "Crests download on
first sight and cache under `assets/sports/soccer_logos/`" — one shared
soccer cache, not per-league. Demo tries `laliga_logos/` first (inferred,
mirroring `mls_logos/`), then the verified `soccer_logos/`; abbreviation
fallback if neither has the file.

Re-verification after the addition (fresh script, monkeypatched clock):
**17/17 PASS** — JSON/schema (108 props, every league complete),
defaults + active rotation order nhl,nfl,mlb,nba,mls,laliga, rotation
timing through La Liga, manual live update with no reset of other
sports, manual-mode score frozen while minute advanced, auto-play sim
to Final, logo abbreviation fallback, synthetic `soccer_logos/RMA.png`
cache load, renders of all 11 leagues at 128x32 + 128x64 (22 renders),
La Liga previews at exact dimensions. Visual check of the previews
caught the long "LA LIGA 2H 63'" status overlapping the DEMO tag at
128x64; status line now shifts right to clear it, previews regenerated
and re-checked. Still **not Pi-tested**.

## Issues found during checking, fixed, re-verified

1. Preview pass: pixel-font "N" read as K/H at panel size. Glyph redrawn
   with diagonal; previews regenerated and visually re-checked.
2. Preview pass: MLB bases diamond overlapped the home abbreviation.
   Moved to bottom-left; re-rendered and visually re-checked.
3. Preview pass: NHL preview clock showed 9:59 instead of the 10:00
   default (render ticked). Preview generation now freezes the clock;
   regenerated previews show P2 10:00.
4. Clarification pass: WNBA added (real basketball plugin covers it;
   women's options kept in per Smeegs), football timeout pips and
   possession text added to match the real football card. Full
   verification re-run after these changes: PASS.

## Limitations

- **Not Pi-tested.** Plugin Manager pickup, web-UI rendering of the
  108-property schema, and on-panel look are unverified until installed
  on the real board.
- Logo files must already be cached by the real plugins
  (`assets/sports/<league>_logos/<ABBR>.png`) or dropped in manually;
  otherwise abbreviations show. Exact cache folder names beyond
  NFL/NCAA football (`nfl_logos`, `ncaa_logos`, documented) follow the
  same pattern and are inferred, with fallbacks tried per league.
- Demo layout matches the real cards' information and crest placement,
  not their exact fonts/colours.
- Fake games restart from configured start state after Final (~8s hold).

## Recheck / audit (Dec 13, 2026, v1.1.1)

Fresh-eyes audit while Smeegs drove home to test first try. Full
manager.py / config_schema.json / manifest.json read; logo cache paths
re-verified against the real ChuckBuilds READMEs (hockey, football,
baseball, basketball, soccer); independent simulation script with a
monkeypatched clock and fake display manager.

Bugs found and fixed:
1. **CRASH: `on_config_change` KeyError on team fields** — it wrote
   state keys `away_team`/`home_team` that don't exist (state uses
   `away`/`home`). Any web-UI save touching teams — or merely
   materializing schema defaults over a partial config — would raise.
   Fixed with a field map, and change detection now compares effective
   values (config or league default), so a defaults-only save no
   longer resets live clocks/scores. Score-only edits on a finished
   game now correct the final instead of restarting it.
2. **Missing font glyphs `+`, `'`, `.`** — NFL detail rendered
   "2ND 6" and soccer "63 " with blanks. Glyphs added; previews
   regenerated and visually checked (`2ND+6`, `63'` now render).
3. **Wrong NCAA hockey logo folder** — code tried `ncaa_hockey_logos`;
   real hockey plugin caches under `ncaa_mens_logos` /
   `ncaa_womens_logos` (README verbatim). Fixed. PWHL crests ship
   inside the hockey plugin's `assets/pwhl_logos/`; demo now checks
   that sibling folder too. Verified: `nfl_logos`/`ncaa_logos`
   (football), `nba_logos`/`wnba_logos`/`ncaa_logos` (basketball),
   `soccer_logos` (MLS + La Liga), `nhl_logos` (hockey). `mlb_logos`
   follows the pattern, not stated verbatim in the baseball README.
4. **Bad config values could crash init/update** — `float()` on
   display_duration/rotation_seconds/clock_speed and truthy string
   `"false"` for toggles. Now parsed defensively (`_cfg_float` /
   `_cfg_bool`).
5. **Baseball auto-play never went to extra innings** and always
   played the bottom of the 9th. Tied after 9+ now goes extras; home
   already ahead after the top half finishes without a bottom half.
6. **OT periods labelled P4/Q5** — now `OT`/`OT2` like the real
   plugins. Soccer half-only edit now keeps minute consistent.
7. **Long status/detail/score text could overflow** at 128x64 —
   scale now shrinks to fit. Corrupt logo files fully load inside the
   try block (lazy PIL load could have raised later at paste time).
8. Schema `enabled` default flipped to true (matching the real
   plugins) so enabling in Plugin Manager is enough first try.

Verification: **181/181 checks PASS** — schema/manifest consistency
(every code-read key in schema, defaults match league table), active
defaults (NHL/NFL/MLB/NBA/MLS/La Liga on; PWHL/WNBA/NCAA off), NHL
STL 1-2 VGK P2 10:00 and La Liga BAR 1-2 RMA 2H 63' defaults, all 11
leagues rendered at 128x32 + 128x64, clock countdown/period/final/
restart, soccer minute + final at 90, 15s rotation, manual live score
update with other sports and clock untouched, auto-play to Final,
edge cases (0-0, 128-131, OT, 11th inning, 90', 4-char teams), bad
config types, corrupt + good logo handling, display() into a fake
display manager at both sizes, baseball extras, OT label.

Still not Pi-tested. Remaining first-install unknowns: exact
BasePlugin/display-manager API on Smeegs' LEDMatrix version (code
defends with try/except and multiple display paths), whether his Pi
has cached logos for the default teams (abbreviation fallback if
not), and `mlb_logos` folder name.
