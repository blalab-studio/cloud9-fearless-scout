"""Build a zero-sleep, zero-login Static Space bundle (Hugging Face Spaces / GitHub Pages).

Embeds the deterministic Cloud9 vs Team Liquid Bo5 Fearless Draft fixture and
pure-JS mirror of `draft_engine.py` into a self-contained `index.html`, while
preserving the exact verbatim Riot Games legal disclaimer and Powered by GRID
attribution.
"""

from __future__ import annotations

import json
from pathlib import Path

from cloud9_fearless_scout.draft_engine import build_scouting_report
from cloud9_fearless_scout.fixtures import (
    CHAMPION_META,
    get_offline_series_detail,
    get_offline_series_list,
)

BASE_DIR = Path(__file__).resolve().parent


def build_static_bundle(out_dir: Path) -> Path:
    src_html = (BASE_DIR / "app_dashboard.html").read_text(encoding="utf-8")
    series_list = get_offline_series_list()
    series_detail = get_offline_series_detail()
    scouting = build_scouting_report(series_detail)

    shim = (
        "\n  <script>\n"
        f"    const STATIC_CHAMPION_META = {json.dumps(CHAMPION_META)};\n"
        f"    const STATIC_SERIES_LIST = {json.dumps(series_list)};\n"
        f"    const STATIC_SERIES_DETAIL = {json.dumps(series_detail)};\n"
        f"    const STATIC_SCOUTING = {json.dumps(scouting)};\n"
        """    const STATIC_ROLES = ["TOP", "JGL", "MID", "BOT", "SUP"];

    function _scoreComp(picks, oppPicks) {
      if (!picks.length) return {early:50, scaling:50, engage:50, synergy_bonus:0, counter_bonus:0, damage_balance:0, total:50};
      const metas = picks.map(c => STATIC_CHAMPION_META[c]).filter(Boolean);
      if (!metas.length) return {early:50, scaling:50, engage:50, synergy_bonus:0, counter_bonus:0, damage_balance:0, total:50};
      const early = metas.reduce((a, m) => a + m.early, 0) / metas.length;
      const scaling = metas.reduce((a, m) => a + m.scaling, 0) / metas.length;
      const engage = metas.reduce((a, m) => a + m.engage, 0) / metas.length;
      let synHits = 0, cntHits = 0;
      for (const c of picks) {
        const m = STATIC_CHAMPION_META[c]; if (!m) continue;
        for (const a of picks) if (a !== c && (m.synergy || []).includes(a)) synHits++;
        for (const o of oppPicks) {
          const om = STATIC_CHAMPION_META[o];
          if (om && (om.counters || []).includes(c)) cntHits++;
          if ((m.counters || []).includes(o)) cntHits--;
        }
      }
      const dmgs = new Set(metas.map(m => m.damage));
      const dmgBal = (dmgs.has("AD") && (dmgs.has("AP") || dmgs.has("HYBRID"))) ? 4.0 : (metas.length >= 3 ? -2.5 : 0.0);
      const synB = Math.min(12.0, synHits * 2.5);
      const cntB = Math.max(-8.0, Math.min(10.0, cntHits * 3.0));
      const total = +(0.34 * early + 0.34 * scaling + 0.32 * engage + synB + cntB + dmgBal).toFixed(2);
      return {early:+early.toFixed(1), scaling:+scaling.toFixed(1), engage:+engage.toFixed(1), synergy_bonus:+synB.toFixed(1), counter_bonus:+cntB.toFixed(1), damage_balance:+dmgBal.toFixed(1), total};
    }

    function _computePoolStress(unavailableSet) {
      const out = {};
      for (const side of ["blue", "red"]) {
        const team = STATIC_SERIES_DETAIL.teams[side];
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

    function _simulateStatic(req) {
      const side = (req.target_side || "blue").toLowerCase();
      const role = (req.target_role || "MID").toUpperCase();
      const lockedSet = new Set(STATIC_SCOUTING.fearless_lockouts.locked_champions);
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
      const baseA = _scoreComp(ally, opp), baseO = _scoreComp(opp, ally);
      const baseWP = +(50 + Math.max(-22, Math.min(22, (baseA.total - baseO.total) * 0.85))).toFixed(1);
      const roleInfo = STATIC_SERIES_DETAIL.teams[side].roster[role];
      const comfort = new Set(roleInfo.comfort_pool);
      const oppComfort = new Set(STATIC_SERIES_DETAIL.teams[side === "blue" ? "red" : "blue"].roster[role].comfort_pool);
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
        series_id: STATIC_SERIES_DETAIL.series_id,
        game_number: 4,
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
        pool_stress: _computePoolStress(taken),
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
      if (u === "/api/series") {
        return new Response(JSON.stringify({data_source:"offline_fixture", series: STATIC_SERIES_LIST}), {status:200, headers:{"Content-Type":"application/json"}});
      }
      if (u.startsWith("/api/series/") && u.endsWith("/scouting")) {
        return new Response(JSON.stringify(STATIC_SCOUTING), {status:200, headers:{"Content-Type":"application/json"}});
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

    frontmatter = (
        "---\n"
        "title: Cloud9 Fearless Scout\n"
        "emoji: ☁️\n"
        "colorFrom: blue\n"
        "colorTo: indigo\n"
        "sdk: static\n"
        "pinned: false\n"
        "license: mit\n"
        "---\n\n"
    )
    readme = frontmatter + (BASE_DIR / "README.md").read_text(encoding="utf-8")
    (out_dir / "README.md").write_text(readme, encoding="utf-8")
    return out_dir


if __name__ == "__main__":
    dst = Path(r"c:\Users\kelvi\Downloads\HUNT\hf-space-cloud9-static")
    build_static_bundle(dst)
    print("BUILT STATIC SPACE:", [p.name for p in sorted(dst.iterdir())], "index.html:", (dst / "index.html").stat().st_size, "bytes")
