"""Build a zero-sleep, zero-login Static Space bundle (v3 Pro-Coach).

Embeds all 5 deterministic Pro-Esports Bo5 Fearless Draft fixtures (including Game 5 Silver Scrapes
with 40 locked champions) and a pure-JS 1:1 mirror of `draft_engine.py` v3 (Real-Time Win-Prob &
Comp Archetype Engine, Damage Profile, Lane Matchups, Next-Game Hard-Fearless Lockout Forecaster,
and 1-Click Coach Tactical Brief export) into a self-contained `index.html`, preserving the exact
verbatim Riot Games legal disclaimer and Powered by GRID attribution.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cloud9_fearless_scout.draft_engine import build_scouting_report
from cloud9_fearless_scout.fixtures import (
    CHAMPION_META,
    get_offline_series_detail,
    get_offline_series_list,
)

BASE_DIR = Path(__file__).resolve().parent

STATIC_SPACE_README = """---
title: Cloud9 Fearless Scout
emoji: ☁️
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
---

# Cloud9 Fearless Scout v3 — Pro-Coach Static War-Room Workbench

**League of Legends Macro Scouting, Real-Time Win-Prob Engine & Hard Fearless Lockout Forecaster**  
Built for the **Cloud9 x JetBrains Hackathon 2026** (Category 2: LoL Macro Scouting & Fearless Draft + Best AI-Powered Workflow Story).

**Powered by GRID** • MIT Licensed • Zero-Login Public Static Web App

---

## Official Links
- **Live Zero-Login App (this Space):** https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html
- **Full Source Code, FastAPI + 2-Stage GRID GraphQL Backend & 18/18 Pytest Suite (GitHub):** https://github.com/blalab-studio/cloud9-fearless-scout
- **2:38 Public Demo Video (YouTube):** https://youtu.be/TDqwwXmeomA

---

## Live Backend vs. Zero-Setup Static Space Clarity

This Hugging Face Static Space hosts the **zero-login, zero-cold-start browser workbench** (`index.html`) so coaches and judges can test every v3 Pro-Coach feature immediately with zero credentials or server wake-up latency:

1. **5 Real Pro Bo5 Series Scenarios** — including **Cloud9 Kia vs Team Liquid Honda** (Game 4 with 30 globally locked champions), **Cloud9 Kia vs FlyQuest** (Game 5 Silver Scrapes with 40 locked champions), **Gen.G vs T1**, **G2 vs Fnatic**, and **Team Liquid vs FlyQuest**, pre-compiled into the deterministic client-side engine.
2. **Real-Time Draft Win-Probability & Comp-Archetype Engine** — dynamically recomputes Blue vs Red Win Probability (`0–100%`), Comp Archetype Tags (`Hard Dive / Engage`, `Front-to-Back Scaling`, `Poke / Siege`, `1-3-1 Split-Push`), Damage Profile (`AD / AP / Hybrid`), 6-axis Comp Radar (`Early / Scaling / Engage / Peel / Waveclear / Synergy`), and Lane Matchup edges on every single pick/ban or **Evaluate Draft** click.
3. **Next-Game Hard-Fearless Lockout Forecaster ("What-If Stress Test")** — simulates locking current Game N picks permanently into Game N+1, highlights per-team role attrition risk (`LOW / MEDIUM / CRITICAL`), and recommends concrete Phase-1 pinch bans against the opponent's tightest role pools.
4. **1-Click Export Coach Tactical Brief (`.md` / Printable HTML)** — generates a clean, timestamped Bo5 Fearless Scouting & Draft Plan for the current live draft state with instant `.md` download, clipboard copy, or printable HTML view.

> **Looking for the Live 2-Stage GRID GraphQL Backend?**  
> The full Python FastAPI server (`server.py`), official 2-stage GRID GraphQL client (`grid_client.py` targeting `central-data` + `live-data-feed/series-state`), deterministic draft engine (`draft_engine.py`), Docker/Render/Fly.io configs, `.junie/guidelines.md`, and `18/18 pytest` suite are all open-source in our GitHub repository:  
> **https://github.com/blalab-studio/cloud9-fearless-scout**

---

## Attribution & Legal Disclaimer

**Powered by GRID** — Esports data integration designed for the official GRID Central Data and Live Data Feed Series State GraphQL APIs.

Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
"""


def build_static_bundle(out_dir: Path) -> Path:
    src_html = (BASE_DIR / "app_dashboard.html").read_text(encoding="utf-8")
    series_list = get_offline_series_list()
    series_details = {s["series_id"]: get_offline_series_detail(s["series_id"]) for s in series_list}
    scoutings = {sid: build_scouting_report(det) for sid, det in series_details.items()}
    champions_payload = {
        "count": len(CHAMPION_META),
        "champions": [
            {"name": name, **meta}
            for name, meta in sorted(CHAMPION_META.items(), key=lambda kv: (kv[1]["role"], kv[0]))
        ],
    }

    shim = (
        "\n  <script>\n"
        f"    const STATIC_CHAMPION_META = {json.dumps(CHAMPION_META)};\n"
        f"    const STATIC_CHAMPIONS_LIST = {json.dumps(champions_payload)};\n"
        f"    const STATIC_SERIES_LIST = {json.dumps(series_list)};\n"
        f"    const STATIC_SERIES_DETAILS = {json.dumps(series_details)};\n"
        f"    const STATIC_SCOUTINGS = {json.dumps(scoutings)};\n"
        """    const STATIC_ROLES = ["TOP", "JGL", "MID", "BOT", "SUP"];
    const _PEEL_ARCH = new Set(["warden", "disengage", "anti_dive", "utility_engage", "vanguard"]);
    const _CLEAR_ARCH = new Set(["control_dps", "control_burst", "control_scaling", "poke_tempo", "roam_zone", "burst_zone", "siege_prio", "lane_prio", "hypercarry", "tempo_clear", "zone_control"]);
    const _DIVE_ARCH = new Set(["dive", "pick_dive", "skirmish_dive", "hard_engage", "pick_engage", "dive_hyper", "global_follow"]);
    const _POKE_ARCH = new Set(["poke_tempo", "safe_poke", "siege_prio", "zone_control", "lane_prio"]);
    const _SPLIT_ARCH = new Set(["sidelane", "skirmish", "skirmish_dive", "carry_reset"]);

    function _classifyArchetype(metas, early, scaling, engage) {
      if (!metas.length) return "Unassigned";
      const a = metas.map(m => m.archetype);
      const diveC = a.filter(x => _DIVE_ARCH.has(x)).length;
      const pokeC = a.filter(x => _POKE_ARCH.has(x)).length;
      const splitC = a.filter(x => _SPLIT_ARCH.has(x)).length;
      const peelC = a.filter(x => _PEEL_ARCH.has(x)).length;
      if (diveC >= 2 || (engage >= 84 && early >= 77)) return "Hard Dive / Engage";
      if (pokeC >= 2) return "Poke / Siege";
      if (splitC >= 2 && scaling >= 82) return "1-3-1 Split-Push";
      if (peelC >= 1 && scaling >= 83) return "Front-to-Back Scaling";
      if (early >= 83) return "Early Tempo / Pick";
      return "Front-to-Back Teamfight";
    }

    function _damageProfile(metas) {
      if (!metas.length) return {physical_pct:50, magic_pct:50, hybrid_true_pct:0};
      const n = metas.length;
      const ad = metas.filter(m => m.damage === "AD").length;
      const ap = metas.filter(m => m.damage === "AP").length;
      const hyb = metas.filter(m => m.damage === "HYBRID").length;
      const phys = Math.round(100 * ad / n);
      let magic = Math.round(100 * ap / n);
      const hybPct = hyb > 0 ? Math.max(0, 100 - phys - magic) : 0;
      if (hyb === 0 && phys + magic !== 100) magic = 100 - phys;
      return {physical_pct: phys, magic_pct: magic, hybrid_true_pct: hybPct};
    }

    function _scoreComp(picks, oppPicks) {
      const emptyProf = {physical_pct:50, magic_pct:50, hybrid_true_pct:0};
      if (!picks.length) return {early:50, scaling:50, engage:50, peel:50, push_clear:50, synergy_bonus:0, counter_bonus:0, damage_balance:0, damage_profile:emptyProf, archetype_tag:"Unassigned", synergy_pairs:[], counter_flags:[], total:50};
      const metas = picks.map(c => STATIC_CHAMPION_META[c]).filter(Boolean);
      if (!metas.length) return {early:50, scaling:50, engage:50, peel:50, push_clear:50, synergy_bonus:0, counter_bonus:0, damage_balance:0, damage_profile:emptyProf, archetype_tag:"Unassigned", synergy_pairs:[], counter_flags:[], total:50};
      const early = metas.reduce((a, m) => a + m.early, 0) / metas.length;
      const scaling = metas.reduce((a, m) => a + m.scaling, 0) / metas.length;
      const engage = metas.reduce((a, m) => a + m.engage, 0) / metas.length;
      const peel = metas.reduce((a, m) => a + (_PEEL_ARCH.has(m.archetype) ? Math.min(96, 74 + m.engage * 0.22) : (54 + m.scaling * 0.18)), 0) / metas.length;
      const pushClear = metas.reduce((a, m) => a + (_CLEAR_ARCH.has(m.archetype) ? Math.min(96, 76 + m.early * 0.20) : (52 + m.early * 0.22)), 0) / metas.length;
      let synHits = 0, cntHits = 0;
      const synPairs = [], seenPairs = new Set(), cntFlags = [];
      for (const c of picks) {
        const m = STATIC_CHAMPION_META[c]; if (!m) continue;
        for (const a of picks) {
          if (a !== c && (m.synergy || []).includes(a)) {
            synHits++;
            const pairKey = [c, a].sort().join(" + ");
            if (!seenPairs.has(pairKey)) { seenPairs.add(pairKey); synPairs.push(pairKey); }
          }
        }
        for (const o of oppPicks) {
          const om = STATIC_CHAMPION_META[o];
          if (om && (om.counters || []).includes(c)) { cntHits++; cntFlags.push(c + " counters " + o); }
          if ((m.counters || []).includes(o)) { cntHits--; cntFlags.push(c + " pressured by " + o); }
        }
      }
      const dmgs = new Set(metas.map(m => m.damage));
      const dmgBal = (dmgs.has("AD") && (dmgs.has("AP") || dmgs.has("HYBRID"))) ? 4.0 : (metas.length >= 3 ? -2.5 : 0.0);
      const synB = Math.min(12.0, synHits * 2.5);
      const cntB = Math.max(-8.0, Math.min(10.0, cntHits * 3.0));
      const total = +(0.34 * early + 0.34 * scaling + 0.32 * engage + synB + cntB + dmgBal).toFixed(2);
      return {
        early:+early.toFixed(1), scaling:+scaling.toFixed(1), engage:+engage.toFixed(1),
        peel:+peel.toFixed(1), push_clear:+pushClear.toFixed(1),
        synergy_bonus:+synB.toFixed(1), counter_bonus:+cntB.toFixed(1), damage_balance:+dmgBal.toFixed(1),
        damage_profile: _damageProfile(metas),
        archetype_tag: _classifyArchetype(metas, early, scaling, engage),
        synergy_pairs: synPairs, counter_flags: cntFlags, total
      };
    }

    function _computeLaneMatchups(blueList, redList) {
      const bMap = {}, rMap = {};
      for (const c of blueList) if (STATIC_CHAMPION_META[c]) bMap[STATIC_CHAMPION_META[c].role] = c;
      for (const c of redList) if (STATIC_CHAMPION_META[c]) rMap[STATIC_CHAMPION_META[c].role] = c;
      const out = [];
      for (const role of STATIC_ROLES) {
        const bc = bMap[role], rc = rMap[role];
        if (!bc && !rc) continue;
        if (bc && rc) {
          const bm = STATIC_CHAMPION_META[bc], rm = STATIC_CHAMPION_META[rc];
          let d = (bm.early - rm.early) * 0.55 + (bm.scaling - rm.scaling) * 0.45;
          if ((rm.counters || []).includes(bc)) d += 9;
          if ((bm.counters || []).includes(rc)) d -= 9;
          out.push({role, blue:bc, red:rc, edge: d >= 3 ? "BLUE" : (d <= -3 ? "RED" : "EVEN"), delta:+d.toFixed(1)});
        } else {
          out.push({role, blue:bc || "Open", red:rc || "Open", edge:"OPEN", delta:0});
        }
      }
      return out;
    }

    function _computePoolStress(detail, unavailableSet) {
      const out = {};
      for (const side of ["blue", "red"]) {
        const team = detail.teams[side];
        const roles = [], vals = [];
        for (const role of STATIC_ROLES) {
          const info = team.roster[role];
          const pool = info.comfort_pool.filter(c => STATIC_CHAMPION_META[c]);
          const rem = pool.filter(c => !unavailableSet.has(c));
          const dep = pool.filter(c => unavailableSet.has(c));
          const ratio = pool.length ? dep.length / pool.length : 0;
          const cpsi = Math.min(100, +(ratio * 100 + (rem.length <= 2 ? 18 : 0)).toFixed(1));
          vals.push(cpsi);
          roles.push({role, player: info.player, comfort_total: pool.length, remaining_count: rem.length, remaining_champions: rem, depleted_champions: dep, cpsi, risk_level: cpsi >= 70 ? "CRITICAL" : (cpsi >= 45 ? "ELEVATED" : "STABLE")});
        }
        out[side] = {team_name: team.name, short_name: team.short_name, avg_cpsi: +(vals.reduce((a,b)=>a+b,0)/Math.max(vals.length,1)).toFixed(1), roles};
      }
      return out;
    }

    function _forecastNextGame(detail, lockedSet, blueList, redList) {
      const curG = detail.current_game_number || 4;
      const nextG = Math.min(5, curG + 1);
      const isFinal = curG >= 5;
      const projLocked = new Set([...lockedSet, ...blueList, ...redList]);
      const projStress = _computePoolStress(detail, projLocked);
      const summarize = (side) => {
        const ts = projStress[side];
        const sorted = [...ts.roles].sort((a, b) => (a.remaining_count - b.remaining_count) || (b.cpsi - a.cpsi));
        const risk = sorted.some(r => r.remaining_count <= 2) ? "CRITICAL" : (sorted.some(r => r.remaining_count === 3) ? "MEDIUM" : "LOW");
        const w = sorted.slice(0, 2);
        const wDesc = w.map(r => r.role + " (" + r.player + ": " + r.remaining_count + " left)").join(", ");
        const headline = "Locking current Game " + curG + " picks leaves " + ts.team_name + " with " + w[0].remaining_count + " S-tier comfort pick(s) in " + w[0].role + " and " + w[1].remaining_count + " in " + w[1].role + " for " + (isFinal ? "post-Game 5 tiebreak/scrim review" : ("Game " + nextG)) + " (Attrition Risk: " + risk + ").";
        return {team_name: ts.team_name, short_name: ts.short_name, avg_cpsi: ts.avg_cpsi, attrition_risk: risk, weakest_roles: wDesc, headline, roles: ts.roles};
      };
      const blueSum = summarize("blue"), redSum = summarize("red");
      const pinches = [];
      for (const [dir, oppSum] of [["blue_bans_against_red", redSum], ["red_bans_against_blue", blueSum]]) {
        const tight = [...oppSum.roles].sort((a, b) => (a.remaining_count - b.remaining_count) || (b.cpsi - a.cpsi));
        for (const r of tight.slice(0, 2)) {
          if (r.remaining_champions.length) {
            const recs = r.remaining_champions.slice(0, 2);
            pinches.push({
              direction: dir, target_team: oppSum.short_name, role: r.role, player: r.player,
              remaining_before_ban: r.remaining_count, recommended_bans: recs,
              impact: "Drops " + oppSum.short_name + " " + r.role + " to " + Math.max(0, r.remaining_count - recs.length) + " comfort pick(s)"
            });
          }
        }
      }
      return {
        current_game_number: curG, next_game_number: nextG, is_final_game: isFinal,
        current_locked_count: lockedSet.size, newly_locked_count: projLocked.size - lockedSet.size,
        projected_total_locked: projLocked.size, blue: blueSum, red: redSum, pinch_ban_targets: pinches
      };
    }

    function _simulateStatic(req) {
      const sid = req.series_id || STATIC_SERIES_LIST[0].series_id;
      const detail = STATIC_SERIES_DETAILS[sid] || STATIC_SERIES_DETAILS[STATIC_SERIES_LIST[0].series_id];
      const scouting = STATIC_SCOUTINGS[sid] || STATIC_SCOUTINGS[STATIC_SERIES_LIST[0].series_id];
      const side = (req.target_side || "blue").toLowerCase();
      const role = (req.target_role || "MID").toUpperCase();
      const lockedSet = new Set(scouting.fearless_lockouts.locked_champions);
      const bansSet = new Set(req.current_bans || []);
      const blueList = req.blue_picks || [];
      const redList = req.red_picks || [];
      const violations = [];
      for (const p of [...blueList, ...redList]) {
        if (lockedSet.has(p)) violations.push({champion: p, reason: "FEARLESS_LOCKOUT_VIOLATION"});
        if (bansSet.has(p)) violations.push({champion: p, reason: "BANNED_CHAMPION_VIOLATION"});
      }
      const taken = new Set([...lockedSet, ...bansSet, ...blueList, ...redList]);
      const ally = side === "blue" ? blueList : redList;
      const opp = side === "blue" ? redList : blueList;
      const blueComp = _scoreComp(blueList, redList), redComp = _scoreComp(redList, blueList);
      const blueWP = +(50 + Math.max(-24, Math.min(24, (blueComp.total - redComp.total) * 0.85))).toFixed(1);
      const redWP = +(100 - blueWP).toFixed(1);
      const baseWP = side === "blue" ? blueWP : redWP;
      const roleInfo = detail.teams[side].roster[role];
      const comfort = new Set(roleInfo.comfort_pool);
      const oppComfort = new Set(detail.teams[side === "blue" ? "red" : "blue"].roster[role].comfort_pool);
      const cands = [];
      for (const [champ, meta] of Object.entries(STATIC_CHAMPION_META)) {
        if (meta.role !== role || taken.has(champ)) continue;
        const simA = _scoreComp([...ally, champ], opp), simO = _scoreComp(opp, [...ally, champ]);
        const simWP = +(50 + Math.max(-24, Math.min(24, (simA.total - simO.total) * 0.85))).toFixed(1);
        const score = +(simA.total + (comfort.has(champ) ? 6 : 0) + (oppComfort.has(champ) ? 4.5 : 0)).toFixed(2);
        const reasons = [];
        if (comfort.has(champ)) reasons.push("Signature comfort pick for " + roleInfo.player);
        if (oppComfort.has(champ)) reasons.push("Denies opponent remaining Fearless comfort pool");
        const synA = ally.filter(a => (meta.synergy || []).includes(a));
        if (synA.length) reasons.push("High teamfight synergy with " + synA.join(", "));
        const cntO = opp.filter(o => ((STATIC_CHAMPION_META[o] || {}).counters || []).includes(champ));
        if (cntO.length) reasons.push("Direct lane/skirmish counter into " + cntO.join(", "));
        if (!reasons.length) reasons.push("Strong " + meta.archetype.replace("_", " ") + " profile (" + meta.damage + " damage balance)");
        cands.push({champion: champ, role, damage: meta.damage, archetype: meta.archetype, composite_score: score, projected_win_prob_pct: simWP, win_prob_delta_pct: +(simWP - baseWP).toFixed(1), comfort_pick: comfort.has(champ), denies_opponent: oppComfort.has(champ), reasons});
      }
      cands.sort((a, b) => b.composite_score - a.composite_score);
      return {
        series_id: detail.series_id,
        game_number: detail.current_game_number || 4,
        target_side: side,
        target_role: role,
        legal_draft: violations.length === 0,
        violations,
        locked_champions: [...lockedSet].sort(),
        locked_count: lockedSet.size,
        current_bans: [...bansSet].sort(),
        blue_picks: blueList,
        red_picks: redList,
        baseline_win_prob_pct: baseWP,
        blue_win_prob_pct: blueWP,
        red_win_prob_pct: redWP,
        blue_composition: blueComp,
        red_composition: redComp,
        lane_matchups: _computeLaneMatchups(blueList, redList),
        pool_stress: _computePoolStress(detail, taken),
        next_game_forecast: _forecastNextGame(detail, lockedSet, blueList, redList),
        recommendations: cands.slice(0, req.top_k || 5),
        available_role_pool_count: cands.length,
      };
    }

    const _origFetch = window.fetch.bind(window);
    window.fetch = async (url, opts) => {
      const u = String(url);
      if (u === "/api/health") {
        return new Response(JSON.stringify({status:"ok", data_mode:"offline_fixture", login_required:false, attribution:"Powered by GRID"}), {status:200, headers:{"Content-Type":"application/json"}});
      }
      if (u === "/api/champions") {
        return new Response(JSON.stringify(STATIC_CHAMPIONS_LIST), {status:200, headers:{"Content-Type":"application/json"}});
      }
      if (u === "/api/series") {
        return new Response(JSON.stringify({data_source:"offline_fixture", series: STATIC_SERIES_LIST}), {status:200, headers:{"Content-Type":"application/json"}});
      }
      if (u.startsWith("/api/series/") && u.endsWith("/scouting")) {
        const sid = decodeURIComponent(u.slice("/api/series/".length, -"/scouting".length));
        const sc = STATIC_SCOUTINGS[sid] || STATIC_SCOUTINGS[STATIC_SERIES_LIST[0].series_id];
        return new Response(JSON.stringify(sc), {status:200, headers:{"Content-Type":"application/json"}});
      }
      if (u === "/api/fearless/simulate") {
        const body = JSON.parse((opts && opts.body) || "{}");
        return new Response(JSON.stringify(_simulateStatic(body)), {status:200, headers:{"Content-Type":"application/json"}});
      }
      return _origFetch(url, opts);
    };
  </script>
"""
    )

    marker = "  <script>\n    let activeSeriesId"
    assert marker in src_html, "Expected dashboard script marker not found"
    out_html = src_html.replace(marker, shim + "\n" + marker, 1)

    assert "Cloud9 Fearless Scout isn't endorsed by Riot Games" in out_html
    assert "Powered by GRID" in out_html

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(out_html, encoding="utf-8")
    (out_dir / "LICENSE").write_text((BASE_DIR / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8")
    (out_dir / "README.md").write_text(STATIC_SPACE_README, encoding="utf-8")
    return out_dir


if __name__ == "__main__":
    dst = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (BASE_DIR / "dist_static")
    build_static_bundle(dst)
    print(
        "BUILT STATIC SPACE v3:",
        [p.name for p in sorted(dst.iterdir())],
        "index.html:",
        (dst / "index.html").stat().st_size,
        "bytes",
    )
