"""Demo Sports plugin for LEDMatrix (ChuckBuilds) - unified show/demo mode.

DEMO ONLY: fakes live games for trade-show demos. One plugin, checkbox per
sport; checked sports rotate. Pro sports: NHL, NFL, MLB, NBA, MLS and La Liga soccer.
Also PWHL and NCAA hockey/football/basketball. Each sport shows the info its
real live plugin shows (hockey period/clock/shots, football quarter/clock/
down+distance, baseball inning/outs/count/bases, basketball quarter/clock,
soccer half/minute). Logos are read (never downloaded) from the same cache
the real plugins use: assets/sports/<league>_logos/<ABBR>.png under the
LEDMatrix install; missing logo -> abbreviation drawn instead. Home team is
drawn prominent (gold, underlined) for the show-table emotional hook.
Manual control by default: clock ticks, score only changes when you change
it in settings (live-updates, no reset). Auto-play toggle adds occasional
scoring events. No network, no real scores. Separate add-on; does not
modify LEDMatrix core code.
"""
import json, logging, os, random, time, urllib.request
from typing import Any, Dict, Optional
from PIL import Image, ImageDraw
try:
    from src.plugin_system.base_plugin import BasePlugin
except Exception:
    BasePlugin = object  # type: ignore
logger = logging.getLogger(__name__)

LEAGUES = {'nhl': ('NHL', 'hockey', ['nhl_logos'], 'STL', 'VGK', 1, 2, 2, 10, 0, 'SOG 14-17', True), 'nfl': ('NFL', 'football', ['nfl_logos'], 'CHI', 'GB', 14, 17, 3, 8, 24, '2ND+6 HOME BALL', True), 'mlb': ('MLB', 'baseball', ['mlb_logos'], 'CHC', 'MIL', 3, 4, 7, 1, 0, 'BOT 1 OUT 2-1', True), 'nba': ('NBA', 'basketball', ['nba_logos'], 'CHI', 'MIL', 78, 82, 3, 5, 12, '', True), 'wnba': ('WNBA', 'basketball', ['wnba_logos'], 'NY', 'MIN', 68, 71, 4, 3, 45, '', False),
 'mls': ('MLS', 'soccer', ['mls_logos', 'soccer_logos'], 'CHI', 'MIN', 1, 2, 2, 67, 0, '', True), 'laliga': ('LA LIGA', 'soccer', ['laliga_logos', 'soccer_logos'], 'BAR', 'RMA', 1, 2, 2, 63, 0, '', True), 'pwhl': ('PWHL', 'hockey', ['pwhl_logos', 'nhl_logos'], 'TOR', 'MIN', 1, 2, 2, 10, 0, 'SOG 12-15', False), 'ncaa_hockey': ('NCAA HKY', 'hockey', ['ncaa_mens_logos', 'ncaa_womens_logos', 'ncaa_hockey_logos'], 'MIN', 'WISC', 1, 2, 2, 10, 0, 'SOG 13-16', False), 'ncaa_football': ('NCAA FB', 'football', ['ncaa_logos', 'ncaa_football_logos'], 'MICH', 'WISC', 14, 17, 3, 8, 24, '2ND+6 HOME BALL', False), 'ncaa_basketball': ('NCAA BB', 'basketball', ['ncaa_basketball_logos', 'ncaa_logos'], 'MICH', 'WISC', 58, 61, 2, 8, 0, '', False)}
ORDER = list(LEAGUES.keys())
PERIODS = {"hockey": 3, "football": 4, "basketball": 4, "soccer": 2, "baseball": 9}
PERIOD_LEN = {"hockey": 20*60, "football": 15*60, "basketball": 12*60}
SCORE_EVENTS = {"hockey": [1], "soccer": [1], "baseball": [1],
                "football": [7, 7, 3], "basketball": [2, 2, 2, 3]}
# Rough auto-play scoring rate: one event per N game-seconds.
EVENT_EVERY = {"hockey": 900, "soccer": 1800, "baseball": 1200,
               "football": 600, "basketball": 45}

# Tiny 3x5 pixel font (rows top->bottom, '#' = lit). Scaled up at draw time,
# so it stays crisp on an LED panel and needs no font files.
_FONT = {
    "0": (".#.", "#.#", "#.#", "#.#", ".#."), "1": (".#.", "##.", ".#.", ".#.", "###"),
    "2": ("##.", "..#", ".#.", "#..", "###"), "3": ("##.", "..#", ".#.", "..#", "##."),
    "4": ("#.#", "#.#", "###", "..#", "..#"), "5": ("###", "#..", "##.", "..#", "##."),
    "6": (".#.", "#..", "##.", "#.#", ".#."), "7": ("###", "..#", ".#.", ".#.", ".#."),
    "8": (".#.", "#.#", ".#.", "#.#", ".#."), "9": (".#.", "#.#", ".##", "..#", ".#."),
    "A": (".#.", "#.#", "###", "#.#", "#.#"), "B": ("##.", "#.#", "##.", "#.#", "##."),
    "C": (".##", "#..", "#..", "#..", ".##"), "D": ("##.", "#.#", "#.#", "#.#", "##."),
    "E": ("###", "#..", "##.", "#..", "###"), "F": ("###", "#..", "##.", "#..", "#.."),
    "G": (".##", "#..", "#.#", "#.#", ".#."), "H": ("#.#", "#.#", "###", "#.#", "#.#"),
    "I": ("###", ".#.", ".#.", ".#.", "###"), "J": ("..#", "..#", "..#", "#.#", ".#."),
    "K": ("#.#", "#.#", "##.", "#.#", "#.#"), "L": ("#..", "#..", "#..", "#..", "###"),
    "M": ("#.#", "###", "###", "#.#", "#.#"), "N": ("#.#", "##.", "#.#", ".##", "#.#"),
    "O": (".#.", "#.#", "#.#", "#.#", ".#."), "P": ("##.", "#.#", "##.", "#..", "#.."),
    "Q": (".#.", "#.#", "#.#", "##.", ".##"), "R": ("##.", "#.#", "##.", "#.#", "#.#"),
    "S": (".##", "#..", ".#.", "..#", "##."), "T": ("###", ".#.", ".#.", ".#.", ".#."),
    "U": ("#.#", "#.#", "#.#", "#.#", ".#."), "V": ("#.#", "#.#", "#.#", "#.#", ".#."),
    "W": ("#.#", "#.#", "###", "###", "#.#"), "X": ("#.#", "#.#", ".#.", "#.#", "#.#"),
    "Y": ("#.#", "#.#", ".#.", ".#.", ".#."), "Z": ("###", "..#", ".#.", "#..", "###"),
    ":": ("...", ".#.", "...", ".#.", "..."), "-": ("...", "...", "###", "...", "..."),
    " ": ("...", "...", "...", "...", "..."), "/": ("..#", "..#", ".#.", "#..", "#.."),
    "!": (".#.", ".#.", ".#.", "...", ".#."), "+": ("...", ".#.", "###", ".#.", "..."),
    "'": (".#.", ".#.", "...", "...", "..."), ".": ("...", "...", "...", "...", ".#."),
}


def _text_w(text, scale):
    return len(text) * 4 * scale - scale if text else 0


def _draw_text(draw, x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = _FONT.get(ch, _FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, px in enumerate(row):
                if px == "#":
                    draw.rectangle(
                        [cx + col_i * scale, y + row_i * scale,
                         cx + col_i * scale + scale - 1, y + row_i * scale + scale - 1],
                        fill=color)
        cx += 4 * scale
    return cx


def _center(draw, cx, y, text, scale, color):
    _draw_text(draw, int(cx - _text_w(text, scale) / 2), y, text, scale, color)




class DemoSportsPlugin(BasePlugin):
    def __init__(self, plugin_id, config, display_manager, cache_manager=None, plugin_manager=None):
        try:
            super().__init__(plugin_id, config, display_manager, cache_manager, plugin_manager)
        except Exception:
            pass
        self.plugin_id = plugin_id
        self.config = config or {}
        self.display_manager = display_manager
        self.logger = getattr(self, "logger", logger)
        self.display_duration = self._cfg_float("display_duration", 300)
        self._rng = random.Random()
        self._last_tick = self._now()
        self._rotate_since = self._now()
        self._index = 0
        self._logo_cache = {}
        self.games = {k: self._start_state(k) for k in ORDER}
        self._remote_last_poll = 0.0
        self._remote_last = {}

    def _now(self):
        return time.monotonic()

    def _cfg(self, k, d):
        return self.config.get(k, d)

    def _cfg_float(self, k, d):
        try:
            v = float(self.config.get(k, d))
            return v if v == v and abs(v) != float("inf") else d
        except (TypeError, ValueError):
            return d

    def _cfg_bool(self, k, d):
        v = self.config.get(k, d)
        if isinstance(v, str):
            return v.strip().lower() in ("1", "true", "yes", "on")
        return bool(v)

    def _cfg_int(self, k, d, lo, hi):
        try:
            return max(lo, min(hi, int(float(self.config.get(k, d)))))
        except (TypeError, ValueError):
            return d

    # ---- state -----------------------------------------------------------
    def _start_state(self, key):
        label, kind, dirs, away, home, asc, hsc, per, cmin, csec, detail, on = LEAGUES[key]
        g = {
            "away": str(self._cfg(key+"_away_team", away))[:4].upper(),
            "home": str(self._cfg(key+"_home_team", home))[:4].upper(),
            "away_score": self._cfg_int(key+"_away_score", asc, 0, 999),
            "home_score": self._cfg_int(key+"_home_score", hsc, 0, 999),
            "period": self._cfg_int(key+"_period", per, 1, 12),
            "detail": str(self._cfg(key+"_detail", detail))[:18].upper(),
            "final": False, "final_since": None, "flash_until": 0.0, "flash_team": None,
            "base_timer": 0.0,
        }
        m = self._cfg_int(key+"_clock_minutes", cmin, 0, 99)
        s = self._cfg_int(key+"_clock_seconds", csec, 0, 59)
        g["clock"] = float(m*60+s)
        if kind in PERIOD_LEN and g["clock"] <= 0:
            g["clock"] = float(PERIOD_LEN[kind])
        return g

    def active_leagues(self):
        act = [k for k in ORDER if self._cfg_bool("show_"+k, LEAGUES[k][11])]
        return act or ["nhl"]

    def current_league(self):
        act = self.active_leagues()
        return act[self._index % len(act)]

    def on_config_change(self, new_config):
        """Live-update changed settings in place; no full reset.

        Changing a score/period/clock/team in the web UI updates that game
        on the board immediately; other sports and the rotation keep going.
        Compares effective values (config value or league default) so a UI
        save that merely materializes defaults does not reset live games.
        """
        old, self.config = self.config, (new_config or {})
        self.display_duration = self._cfg_float("display_duration", 300)
        self._logo_cache = {}
        field_map = {"away_team": "away", "home_team": "home",
                     "away_score": "away_score", "home_score": "home_score",
                     "period": "period", "detail": "detail"}
        for key in ORDER:
            label, kind, dirs, away, home, asc, hsc, per, cmin, csec, detail, on = LEAGUES[key]
            eff_old = {"away_team": away, "home_team": home, "away_score": asc,
                       "home_score": hsc, "period": per, "clock_minutes": cmin,
                       "clock_seconds": csec, "detail": detail}
            changed = [f for f in eff_old
                       if old.get(key+"_"+f, eff_old[f]) != self.config.get(key+"_"+f, eff_old[f])]
            if not changed:
                continue
            fresh = self._start_state(key)
            g = self.games[key]
            for f in changed:
                if f in ("clock_minutes", "clock_seconds"):
                    g["clock"] = fresh["clock"]
                else:
                    g[field_map[f]] = fresh[field_map[f]]
            if kind == "soccer" and "period" in changed and not (
                    "clock_minutes" in changed or "clock_seconds" in changed):
                # Keep half and minute consistent when only the half is edited.
                if g["period"] <= 1 and g["clock"] >= 45*60:
                    g["clock"] = 0.0
                elif g["period"] >= 2 and g["clock"] < 45*60:
                    g["clock"] = 45*60.0
            # A score-only edit on a finished game just corrects the final;
            # clock/period/team edits put the game back in play.
            if set(changed) - {"away_score", "home_score", "detail"}:
                g["final"] = False
                g["final_since"] = None
        act = self.active_leagues()
        self._index %= len(act)

    # ---- logos (same cache as the real plugins) --------------------------
    def _logo_dirs(self, key):
        dirs = []
        override = str(self._cfg("logo_dir", "") or "").strip()
        here = os.path.dirname(os.path.abspath(__file__))
        core_root = os.path.dirname(os.path.dirname(here))
        for name in LEAGUES[key][2]:
            if override:
                dirs.append(os.path.join(override, name))
            dirs.append(os.path.join(core_root, "assets", "sports", name))
            dirs.append(os.path.join(os.getcwd(), "assets", "sports", name))
            dirs.append(os.path.join(here, "assets", name))
            # PWHL crests ship inside the hockey-scoreboard plugin folder.
            dirs.append(os.path.join(os.path.dirname(here),
                                     "hockey-scoreboard", "assets", name))
        return dirs

    def _team_logo(self, key, abbr, box):
        if not self._cfg_bool("show_logos", True):
            return None
        ck = (key, abbr, box)
        if ck in self._logo_cache:
            return self._logo_cache[ck]
        logo = None
        for folder in self._logo_dirs(key):
            for name in ("%s.png" % abbr, "%s.png" % abbr.lower(), "%s.PNG" % abbr, "%s.jpg" % abbr):
                path = os.path.join(folder, name)
                if os.path.isfile(path):
                    try:
                        with Image.open(path) as src:
                            img = src.convert("RGBA")
                        img.load()
                        img.thumbnail(box, Image.LANCZOS)
                        logo = img.copy()
                    except Exception as e:
                        self.logger.warning("demo-sports: bad logo %s: %s", path, e)
                    break
            if logo is not None:
                break
        if logo is None:
            self.logger.info("demo-sports: no cached %s logo for %s; abbreviation drawn", key, abbr)
        self._logo_cache[ck] = logo
        return logo


    # ---- remote scorekeeper feed ---------------------------------------
    def _poll_remote(self, now):
        """Read score JSON from the scorekeeper web page, if enabled.

        Feed format (flat, one game):
          {"league":"nhl","away":"STL","home":"VGK","away_score":1,
           "home_score":2,"period":2,"clock_seconds":600,
           "shots_away":14,"shots_home":17,"detail":"SOG 14-17"}
        or {"games":{"nhl":{...},"nfl":{...}}}. Only fields present are
        applied; clock is applied only when its value changes, so the
        board clock keeps ticking between scorekeeper updates.
        """
        if not self._cfg_bool("remote_feed_enabled", False):
            return
        poll = max(2.0, self._cfg_float("remote_poll_seconds", 5))
        if now - self._remote_last_poll < poll:
            return
        self._remote_last_poll = now
        url = str(self._cfg("remote_feed_url", "") or "").strip()
        if not url:
            return
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LEDMatrix-DemoSports"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as e:
            self.logger.warning("demo-sports: remote feed %s failed: %s", url, e)
            return
        games = data.get("games") if isinstance(data, dict) else None
        if not isinstance(games, dict):
            league = str(data.get("league", "nhl")).lower() if isinstance(data, dict) else "nhl"
            games = {league: data} if isinstance(data, dict) else {}
        for key, upd in games.items():
            key = str(key).lower()
            if key not in self.games or not isinstance(upd, dict):
                continue
            g = self.games[key]
            last = self._remote_last.setdefault(key, {})
            for field in ("away", "home"):
                if field in upd:
                    g[field] = str(upd[field])[:4].upper()
            for field in ("away_score", "home_score", "period"):
                if field in upd:
                    try:
                        g[field] = max(0, min(999, int(float(upd[field]))))
                    except (TypeError, ValueError):
                        pass
            if "detail" in upd:
                g["detail"] = str(upd["detail"])[:18].upper()
            elif "shots_away" in upd and "shots_home" in upd:
                g["detail"] = "SOG %s-%s" % (upd["shots_away"], upd["shots_home"])
            if "clock_seconds" in upd and upd["clock_seconds"] != last.get("clock_seconds"):
                try:
                    g["clock"] = max(0.0, float(upd["clock_seconds"]))
                    g["final"] = False
                    g["final_since"] = None
                except (TypeError, ValueError):
                    pass
            last.update(upd)

    # ---- simulation -------------------------------------------------------
    def _advance(self):
        now = self._now()
        elapsed = min(now - self._last_tick, 5.0)
        self._last_tick = now
        # Rotation between checked sports.
        rot = max(3.0, self._cfg_float("rotation_seconds", 15))
        if now - self._rotate_since >= rot:
            self._index = (self._index + 1) % len(self.active_leagues())
            self._rotate_since = now
        self._poll_remote(now)
        if elapsed <= 0:
            return
        speed = max(0.1, self._cfg_float("clock_speed", 1))
        gs = elapsed * speed
        auto = self._cfg_bool("auto_play", False)
        for key in self.active_leagues():
            self._advance_game(key, gs, auto, now)

    def _advance_game(self, key, gs, auto, now):
        kind = LEAGUES[key][1]
        g = self.games[key]
        if g["final"]:
            if g["final_since"] and now - g["final_since"] >= 8:
                self.games[key] = self._start_state(key)
            return
        if kind == "soccer":
            g["clock"] += gs
            g["period"] = 1 if g["clock"] < 45*60 else 2
            if g["clock"] >= 90*60:
                self._finish(key, now)
        elif kind == "baseball":
            g["base_timer"] += gs
            if auto and g["base_timer"] >= 240:  # ~half inning
                g["base_timer"] = 0.0
                if g["detail"].startswith("BOT"):
                    if g["period"] >= 9 and g["away_score"] != g["home_score"]:
                        self._finish(key, now)
                    else:  # tied after 9+ -> extra innings
                        g["period"] += 1
                        g["detail"] = "TOP 0 OUT 0-0"
                else:
                    if g["period"] >= 9 and g["home_score"] > g["away_score"]:
                        self._finish(key, now)  # home already ahead: no bottom half
                    else:
                        g["detail"] = "BOT 0 OUT 0-0"
        else:
            g["clock"] -= gs
            if g["clock"] <= 0:
                maxp = 2 if key == "ncaa_basketball" else PERIODS[kind]
                if g["period"] >= maxp:
                    g["clock"] = 0
                    self._finish(key, now)
                else:
                    g["period"] += 1
                    plen = 20*60 if key == "ncaa_basketball" else PERIOD_LEN[kind]
                    g["clock"] = float(plen)
        if auto and not g["final"]:
            if self._rng.random() < gs / EVENT_EVERY[kind]:
                self._score(key, now)
            if kind == "hockey" and self._rng.random() < gs / 40.0:
                self._bump_shots(g)

    def _finish(self, key, now):
        g = self.games[key]
        g["final"] = True
        g["final_since"] = now
        if g["away_score"] == g["home_score"] and LEAGUES[key][1] != "soccer":
            g["home_score"] += 1  # home team wins the demo, no ties

    def _score(self, key, now):
        g = self.games[key]
        pts = self._rng.choice(SCORE_EVENTS[LEAGUES[key][1]])
        team = "home" if self._rng.random() < 0.55 else "away"
        g[team+"_score"] += pts
        g["flash_team"] = team
        g["flash_until"] = now + 3.0

    def _bump_shots(self, g):
        # detail like "SOG 14-17"
        try:
            a, h = g["detail"].split()[1].split("-")
            a, h = int(a), int(h)
        except Exception:
            a, h = 0, 0
        if self._rng.random() < 0.5:
            a += 1
        else:
            h += 1
        g["detail"] = "SOG %d-%d" % (a, h)

    # ---- rendering ---------------------------------------------------------
    def _status(self, key, g):
        kind = LEAGUES[key][1]
        label = LEAGUES[key][0]
        if g["final"]:
            return label + " FINAL"
        if kind == "baseball":
            return "%s %s%d" % (label, "BOT" if g["detail"].startswith("BOT") else "TOP", g["period"])
        if kind == "soccer":
            return "%s %dH %d'" % (label, g["period"], int(g["clock"]//60))
        m, s = divmod(int(max(g["clock"], 0)), 60)
        maxp = 2 if key == "ncaa_basketball" else PERIODS[kind]
        if g["period"] > maxp:
            plabel = "OT" if g["period"] == maxp + 1 else "OT%d" % (g["period"] - maxp)
            return "%s %s %d:%02d" % (label, plabel, m, s)
        plabel = "P" if kind == "hockey" else ("H" if key == "ncaa_basketball" else "Q")
        return "%s %s%d %d:%02d" % (label, plabel, g["period"], m, s)

    def _detail(self, key, g):
        kind = LEAGUES[key][1]
        if g["final"]:
            return ""
        if kind == "baseball":
            parts = g["detail"].split()
            return " ".join(parts[1:]) if len(parts) > 1 else g["detail"]
        return g["detail"]

    def render(self, width, height, league=None):
        self._advance()
        key = league or self.current_league()
        g = self.games[key]
        img = Image.new("RGB", (width, height), (0, 0, 0))
        d = ImageDraw.Draw(img)
        tall = height >= 48
        s = 2 if tall else 1
        big = 3 if tall else 2
        white, gold, cyan = (255,255,255), (255,190,40), (60,200,255)
        red, grey, yellow = (255,60,60), (150,150,150), (255,220,0)
        status = self._status(key, g)
        while s > 1 and _text_w(status, s) > width - 4:
            s -= 1
        # Shift long status lines (e.g. LA LIGA) right so they clear the DEMO tag.
        status_cx = max(width/2, 17 + _text_w(status, s)/2)
        _center(d, status_cx, 1 if not tall else 3, status, s, gold if g["final"] else white)
        if self._cfg_bool("show_demo_label", True):
            _draw_text(d, 1, 1, "DEMO", 1, red)
        mid_y = 20 if tall else 8
        score = "%d-%d" % (g["away_score"], g["home_score"])
        while big > 1 and _text_w(score, big) > width - 56:
            big -= 1
        _center(d, width/2, mid_y, score, big, white)
        logo_box = (30, height-4) if tall else (26, height-2)
        away_logo = self._team_logo(key, g["away"], logo_box)
        home_logo = self._team_logo(key, g["home"], logo_box)
        if away_logo is not None:
            img.paste(away_logo, (1, (height-away_logo.height)//2), away_logo)
        else:
            _draw_text(d, 2, mid_y, g["away"], big, cyan)
        # Home team prominent: gold, underlined, right side.
        if home_logo is not None:
            hx = width - 1 - home_logo.width
            img.paste(home_logo, (hx, (height-home_logo.height)//2), home_logo)
            d.rectangle([hx, height-2, width-2, height-1], fill=gold)
        else:
            hw = _text_w(g["home"], big)
            hx = width - 2 - hw
            _draw_text(d, hx, mid_y, g["home"], big, gold)
            d.rectangle([hx, mid_y + 5*big + 1, hx+hw-1, mid_y + 5*big + 2], fill=gold)
        detail = self._detail(key, g)
        if self._now() < g["flash_until"] and not g["final"]:
            _center(d, width/2, height-(13 if tall else 8), "SCORE!", s, red)
        elif detail:
            ds = s
            while ds > 1 and _text_w(detail, ds) > width - 4:
                ds -= 1
            _center(d, width/2, height-(12 if tall else 7), detail, ds, yellow if LEAGUES[key][1]=="football" else grey)
        if LEAGUES[key][1] == "football" and not g["final"]:
            for i in range(3):  # timeout pips, white=remaining (demo: away 2, home 3)
                d.rectangle([2+i*5, height-3, 4+i*5, height-1], fill=white if i < 2 else grey)
                d.rectangle([width-5-i*5, height-3, width-3-i*5, height-1], fill=white)
        if LEAGUES[key][1] == "baseball" and not g["final"]:
            self._draw_bases(d, width, height, g)
        return img

    def _draw_bases(self, d, width, height, g):
        # Runners from detail suffix like "BOT 1 OUT 2-1" + config bases string.
        bases = str(self._cfg("mlb_bases", "101"))[:3].ljust(3, "0")
        cx, cy, r = 12, height-7, 3
        pts = [(cx, cy-r*2), (cx-r*2, cy), (cx+r*2, cy)]  # 2nd, 3rd, 1st
        order = [bases[1], bases[2], bases[0]]
        for (x, y), filled in zip(pts, order):
            color = (255,220,0) if filled == "1" else (90,90,90)
            d.polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], fill=color)

    # ---- LEDMatrix interface ------------------------------------------------
    def update(self):
        self._advance()

    def get_update_interval(self):
        return 1

    def _panel_size(self):
        dm = self.display_manager
        matrix = getattr(dm, "matrix", None)
        w = getattr(matrix, "width", None) or getattr(dm, "width", None)
        h = getattr(matrix, "height", None) or getattr(dm, "height", None)
        if not w or not h:
            img = getattr(dm, "image", None)
            if img is not None:
                w, h = img.size
        return int(w or 128), int(h or 32)

    def display(self, force_clear=False, display_mode=None):
        try:
            w, h = self._panel_size()
            frame = self.render(w, h)
            dm = self.display_manager
            if force_clear and hasattr(dm, "clear"):
                dm.clear()
            if hasattr(dm, "image") and dm.image is not None:
                dm.image.paste(frame, (0, 0))
            elif hasattr(dm, "draw_image"):
                dm.draw_image(frame, 0, 0)
            if hasattr(dm, "update_display"):
                dm.update_display()
            return True
        except Exception as e:
            self.logger.error("demo-sports display error: %s", e, exc_info=True)
            return False

    def get_vegas_content(self):
        try:
            w, h = self._panel_size()
            return [self.render(w, h)]
        except Exception:
            return []
