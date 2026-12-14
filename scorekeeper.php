<?php
// Smeeg's LED scoreboard - phone scorekeeper page.
// Upload this file to your website root (smeegs3d.com or smeegsrepairs.com).
// It writes score.json next to itself; the demo plugin on the Pi reads that
// file when "Remote Scorekeeper Feed" is turned on in its settings.
// CHANGE THE PIN below before using it.
$PIN = "change-me";
$FILE = __DIR__ . "/score.json";

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    if (($_POST["pin"] ?? "") !== $PIN) { http_response_code(403); exit("Wrong PIN"); }
    $data = [
        "league"        => preg_replace('/[^a-z_]/', '', strtolower($_POST["league"] ?? "nhl")),
        "away"          => strtoupper(substr(trim($_POST["away"] ?? ""), 0, 4)),
        "home"          => strtoupper(substr(trim($_POST["home"] ?? ""), 0, 4)),
        "away_score"    => max(0, intval($_POST["away_score"] ?? 0)),
        "home_score"    => max(0, intval($_POST["home_score"] ?? 0)),
        "period"        => max(1, intval($_POST["period"] ?? 1)),
        "clock_seconds" => max(0, intval($_POST["clock_min"] ?? 0) * 60 + intval($_POST["clock_sec"] ?? 0)),
        "shots_away"    => max(0, intval($_POST["shots_away"] ?? 0)),
        "shots_home"    => max(0, intval($_POST["shots_home"] ?? 0)),
        "updated"       => date("c"),
    ];
    file_put_contents($FILE, json_encode($data), LOCK_EX);
    header("Location: " . $_SERVER["PHP_SELF"] . "?saved=1");
    exit;
}
$cur = file_exists($FILE) ? json_decode(file_get_contents($FILE), true) : [];
$v = function($k, $d="") use ($cur) { return htmlspecialchars($cur[$k] ?? $d); };
$clock = intval($cur["clock_seconds"] ?? 600);
?>
<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scorekeeper</title>
<style>body{font-family:sans-serif;font-size:20px;max-width:480px;margin:auto;padding:12px}
input,select{font-size:20px;padding:8px;width:90px}button{font-size:22px;padding:10px 18px}
.row{display:flex;gap:8px;align-items:center;margin:10px 0}.big{width:100%;padding:16px}</style>
<h2>Scorekeeper</h2>
<?php if (isset($_GET["saved"])) echo "<p><b>Saved - board updates in a few seconds.</b></p>"; ?>
<form method="post">
<div class="row">PIN <input name="pin" type="password" required></div>
<div class="row">League <select name="league">
<?php foreach (["nhl","nfl","mlb","nba","mls","laliga","pwhl","wnba","ncaa_hockey","ncaa_football","ncaa_basketball"] as $l)
  echo "<option" . (($cur["league"] ?? "nhl") === $l ? " selected" : "") . ">$l</option>"; ?>
</select></div>
<div class="row">Away <input name="away" value="<?=$v('away','STL')?>">
 <button type="button" onclick="bump('away_score',-1)">-</button>
 <input name="away_score" id="away_score" type="number" value="<?=$v('away_score',0)?>">
 <button type="button" onclick="bump('away_score',1)">+</button></div>
<div class="row">Home <input name="home" value="<?=$v('home','VGK')?>">
 <button type="button" onclick="bump('home_score',-1)">-</button>
 <input name="home_score" id="home_score" type="number" value="<?=$v('home_score',0)?>">
 <button type="button" onclick="bump('home_score',1)">+</button></div>
<div class="row">Period <input name="period" type="number" value="<?=$v('period',1)?>">
 Clock <input name="clock_min" type="number" value="<?=intdiv($clock,60)?>"> :
 <input name="clock_sec" type="number" value="<?=$clock%60?>"></div>
<div class="row">Shots away <input name="shots_away" type="number" value="<?=$v('shots_away',0)?>">
 home <input name="shots_home" type="number" value="<?=$v('shots_home',0)?>"></div>
<button class="big" type="submit">Update board</button>
</form>
<script>function bump(id,d){var e=document.getElementById(id);e.value=Math.max(0,parseInt(e.value||0)+d);}</script>
