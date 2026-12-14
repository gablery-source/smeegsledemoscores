# Demo Sports (Fake Live Games) — LEDMatrix add-on

DEMO ONLY. One plugin that fakes live games so you can show the board at a
trade show / craft fair when no real game is on. No network, no real scores.
Separate add-on — it does not modify LEDMatrix core code. Supersedes the
earlier demo-hockey plugin (kept alongside, untouched).

## Sports included

Checkbox per sport in settings; checked sports rotate.

- Pro (on by default): **NHL, NFL, MLB, NBA, MLS, La Liga** (two soccer leagues)
- Also included (off by default): **PWHL** women's hockey, **WNBA**, **NCAA hockey,
  NCAA football, NCAA basketball**

Each sport shows what its real live plugin shows:

- Hockey (NHL/PWHL/NCAA): period + clock, score, shots on goal (SOG)
- Football (NFL/NCAA): quarter + clock, score, down + distance
- Baseball (MLB): top/bottom + inning, score, outs, count, bases diamond
- Basketball (NBA/NCAA): quarter/half + clock, score
- Soccer (MLS / La Liga): half (1H/2H) + match minute, score.
  La Liga default: BAR at RMA (Real Madrid home, prominent), 1-2, 2H 63'

## Install (on the Pi)

1. Unzip `demo-sports-plugin.zip`.
2. Copy the `demo-sports/` folder into `plugin-repos/` in your LEDMatrix
   folder on the Pi.
3. Restart the display service (or reboot the Pi).
4. In the web console (http://192.168.2.118:5000) open Plugin Manager,
   find **Demo Sports (Fake Live Games)**, enable it.
5. For a show: turn the other plugins off (or set this plugin's Display
   Duration long) so the demo holds the board.

## Menu settings (web UI)

- **Show NHL / NFL / MLB / NBA / MLS / La Liga / PWHL / WNBA / NCAA…** — checkboxes. Check
  every sport you want in the rotation; unchecked sports never appear.
- **Rotation Duration (seconds per sport)** — how long each checked sport
  stays on screen before swapping to the next. Default 15.
- **Auto-Play** — OFF by default = manual control (below). ON = occasional
  fake scoring events happen by themselves.
- **Clock Speed Multiplier** — game clock speed vs real time. Default 1 = real time, counts down second by second. Raise it only if you want the game clock to run faster than real time.
- Per sport: **Away Team / Home Team** abbreviations, **Away/Home Score**,
  **Period/Quarter/Inning/Half**, **Clock Minutes/Seconds**, **Detail Line**
  (hockey SOG, football down+distance, baseball half/outs/count).
  - The **home team is drawn prominent** (gold, underlined, right side).
    Put the customer's team as Home — that's the emotional-connection hook.
  - NHL default: STL at VGK, period 2, 10:00 on the clock, Knights 2,
    Blues 1. Other sports default to close games, home team up slightly.
- **MLB Runners On Base** — three characters for 1st/2nd/3rd, `101` =
  runners on 1st and 3rd.
- **Show Team Logos / Show DEMO Label** — toggles.

### Manual control while showing somebody

With Auto-Play off, the clock still ticks like a live game, but the score
only changes when you change it. Edit a score / period / clock in the web UI
and save: the board **live-updates that game in place** — no reset, other
sports and the rotation keep going. Bump the home team's score while the
customer watches and it looks like their team just scored.

## Logos

Same mechanism as the real plugins: logos are read (never downloaded) from
`assets/sports/<league>_logos/<ABBR>.png` in the LEDMatrix folder
(`nhl_logos`, `nfl_logos`, `mlb_logos`, `nba_logos`, `mls_logos`, …).
Soccer crests (MLS and La Liga alike) cache under `soccer_logos/` —
verified in the real soccer plugin's README ("Crests download on first
sight and cache under `assets/sports/soccer_logos/`"); the demo also
tries `mls_logos/` / `laliga_logos/` first, mirroring the other leagues.
La Liga team abbreviations are ESPN's (`RMA` = Real Madrid,
`BAR` = FC Barcelona; league slug `esp.1` in the real plugin).
A team's logo file only exists if the real plugin has cached it (team has
appeared in a real game on that Pi) or you drop a PNG in that folder.
Missing logo = abbreviation drawn instead, so it always renders.

## Notes / limitations

- Not Pi-tested yet — verified locally (see TEST-REPORT.md). First test is
  on the real board.
- Fake games run to Final, hold ~8 seconds, then restart from the
  configured starting state.

## Per-sport research (real ChuckBuilds plugins, checked Dec 13, 2026)

Logo placement in the real plugins: crests pinned to the panel edges,
score/status in the centre column (soccer README: "the full-screen
scoreboard pins its crests to the panel edges"). Demo matches that:
away logo/abbreviation left edge, home right edge (gold + underlined),
score centre, status top-centre, detail bottom-centre. Crests are
downloaded on first sight by the real plugins and cached under
`assets/sports/<league>_logos/` (football README, verbatim for
`nfl_logos`/`ncaa_logos`); demo reads that same cache, never downloads.

| Sport | Real plugin live card shows | Demo shows |
|---|---|---|
| NHL / PWHL / NCAA hockey | score, period, clock, shots on goal, power play | period+clock top, score, SOG detail (add PP to detail text) |
| NFL / NCAA football | Q1-Q4/OT/HALF top line, down+distance under score (yellow, red in red zone), possession icon, 3 timeout pips per team on bottom edge | quarter+clock, score, down+distance+possession detail, timeout pips bottom corners |
| MLB | score, inning top/bottom, bases diamond, outs, count | TOP/BOT+inning, score, outs+count detail, bases diamond |
| NBA / WNBA / NCAA basketball | Q1-Q4/OT/HALF top line, score, crests + centre column | quarter/half+clock, score |
| MLS / La Liga soccer | 1H/2H/HALF/ET/PEN status, minute, score, crests at edges | half+minute, score |

Sources:
- Football: https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/football-scoreboard/README.md
- Baseball: https://github.com/ChuckBuilds/ledmatrix-plugins/tree/main/plugins/baseball-scoreboard
- Basketball: https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/basketball-scoreboard/README.md
- Soccer: https://github.com/chuckbuilds/ledmatrix-plugins/blob/HEAD/plugins/soccer-scoreboard/README.md
- Registry (sports list incl. hockey NHL & NCAA): https://github.com/ChuckBuilds/ledmatrix-plugins

WNBA is included too (real basketball plugin covers NBA/WNBA/NCAA men/NCAA
women), checkbox off by default, same as PWHL and the NCAA options.
Verified Dec 13, 2026 recheck against the real plugin READMEs:
`nfl_logos` + `ncaa_logos` (football), `nba_logos` + `wnba_logos` +
`ncaa_logos` (basketball), `soccer_logos` (MLS + La Liga),
`nhl_logos` + `ncaa_mens_logos`/`ncaa_womens_logos` (hockey; PWHL crests
ship inside the hockey plugin's own `assets/pwhl_logos/`, which the demo
also checks). `mlb_logos` follows the same pattern (not stated verbatim
in the baseball README); abbreviation fallback covers any miss.

## Remote scorekeeper feed (v1.2.0)

Score from your phone, board follows — like the real plugins pulling ESPN,
except you are the feed.

1. Upload `scorekeeper.php` (in the scorekeeper folder of the delivery zip)
   to your website root. Change the PIN at the top of the file first.
2. On your phone open `https://www.smeegs3d.com/scorekeeper.php`, enter the
   PIN, tap +/- or type the score, shots, period and clock, hit
   **Update board**. It writes `score.json` next to itself.
3. In the plugin settings turn on **Remote Scorekeeper Feed** and set
   **Remote Feed URL** to `https://www.smeegs3d.com/score.json`.
   The board checks every 5 seconds (adjustable).
4. Turn the feed off and it is back to manual/auto-play exactly as before.
   The clock only jumps when you send a new clock value; otherwise it
   keeps ticking on the board.
