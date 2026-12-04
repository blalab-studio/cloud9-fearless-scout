"""Fearless Draft engine & League of Legends macro scouting analytics.

Core Invariant (Hard Fearless Draft):
    Any champion picked by EITHER team in Games 1..(N-1) is globally locked out
    for the rest of the Bo5 series. All simulations, legality checks, and draft
    recommendations enforce this rule strictly.
"""

from __future__ import annotations

from typing import Any

from .fixtures import CHAMPION_META

ROLES = ("TOP", "JGL", "MID", "BOT", "SUP")


def extract_fearless_lockouts(series_detail: dict[str, Any], up_to_game: int | None = None) -> dict[str, Any]:
    """Collect every globally locked champion from completed prior games."""
    locked_by_game: list[dict[str, Any]] = []
    locked_set: set[str] = set()
    locked_by_role: dict[str, list[str]] = {r: [] for r in ROLES}

    for g in series_detail.get("completed_games", []):
        gnum = int(g.get("game_number", 0))
        if up_to_game is not None and gnum >= up_to_game:
            continue
        game_champs: list[str] = []
        for side_key in ("blue_picks", "red_picks"):
            picks = g.get(side_key) or {}
            for role, champ in picks.items():
                if champ:
                    locked_set.add(champ)
                    game_champs.append(champ)
                    norm_role = role.upper()
                    if norm_role in locked_by_role and champ not in locked_by_role[norm_role]:
                        locked_by_role[norm_role].append(champ)
        locked_by_game.append(
            {
                "game_number": gnum,
                "winner": g.get("winner"),
                "champions": game_champs,
            }
        )

    return {
        "locked_champions": sorted(locked_set),
        "locked_count": len(locked_set),
        "locked_by_game": locked_by_game,
        "locked_by_role": locked_by_role,
    }


def compute_pool_stress(series_detail: dict[str, Any], locked_champions: set[str], extra_bans: set[str] | None = None) -> dict[str, Any]:
    """Compute Champion Pool Stress Index (CPSI: 0-100) per player & team."""
    unavailable = set(locked_champions) | set(extra_bans or set())
    result: dict[str, Any] = {}

    for side in ("blue", "red"):
        team = (series_detail.get("teams") or {}).get(side) or {}
        roster = team.get("roster") or {}
        role_stress: list[dict[str, Any]] = []
        stress_values: list[float] = []

        for role in ROLES:
            info = roster.get(role) or {"player": role, "comfort_pool": []}
            pool = [c for c in info.get("comfort_pool", []) if c in CHAMPION_META]
            remaining = [c for c in pool if c not in unavailable]
            depleted = [c for c in pool if c in unavailable]
            ratio = (len(depleted) / len(pool)) if pool else 0.0
            # Amplify stress non-linearly once <= 2 comfort picks remain
            cpsi = min(100.0, round(ratio * 100.0 + (18.0 if len(remaining) <= 2 else 0.0), 1))
            stress_values.append(cpsi)
            role_stress.append(
                {
                    "role": role,
                    "player": info.get("player", role),
                    "comfort_total": len(pool),
                    "remaining_count": len(remaining),
                    "remaining_champions": remaining,
                    "depleted_champions": depleted,
                    "cpsi": cpsi,
                    "risk_level": "CRITICAL" if cpsi >= 70 else ("ELEVATED" if cpsi >= 45 else "STABLE"),
                }
            )

        result[side] = {
            "team_name": team.get("name", side.upper()),
            "short_name": team.get("short_name", side.upper()),
            "avg_cpsi": round(sum(stress_values) / max(len(stress_values), 1), 1),
            "roles": role_stress,
        }

    return result


def build_scouting_report(series_detail: dict[str, Any]) -> dict[str, Any]:
    """Generate macro scouting KPIs, objective conversion, and tactical callouts."""
    games = series_detail.get("completed_games", [])
    n = max(len(games), 1)
    lockouts = extract_fearless_lockouts(series_detail)
    pool_stress = compute_pool_stress(series_detail, set(lockouts["locked_champions"]))

    avg_gd15 = round(sum(g["telemetry"]["c9_gold_diff_15"] for g in games) / n)
    c9_grubs = sum(g["telemetry"]["c9_voidgrubs"] for g in games)
    tl_grubs = sum(g["telemetry"]["tl_voidgrubs"] for g in games)
    c9_drakes = sum(g["telemetry"]["c9_dragons"] for g in games)
    tl_drakes = sum(g["telemetry"]["tl_dragons"] for g in games)
    c9_barons = sum(g["telemetry"]["c9_barons"] for g in games)
    tl_barons = sum(g["telemetry"]["tl_barons"] for g in games)
    fb_rate = round(100.0 * sum(1 for g in games if g["telemetry"]["c9_first_blood"]) / n, 1)
    c9_vpm = round(sum(g["telemetry"]["c9_vision_score_per_min"] for g in games) / n, 2)
    tl_vpm = round(sum(g["telemetry"]["tl_vision_score_per_min"] for g in games) / n, 2)

    grub_share = round(100.0 * c9_grubs / max(c9_grubs + tl_grubs, 1), 1)
    drake_share = round(100.0 * c9_drakes / max(c9_drakes + tl_drakes, 1), 1)

    # Compute Game-by-Game Fearless Pool Attrition Curve (Game 1 -> Current Game)
    attrition_curve: list[dict[str, Any]] = []
    cur_g = int(series_detail.get("current_game_number", len(games) + 1))
    for g_step in range(1, cur_g + 1):
        sub_lock = extract_fearless_lockouts(series_detail, up_to_game=g_step)
        sub_stress = compute_pool_stress(series_detail, set(sub_lock["locked_champions"]))
        blue_rem = sum(r["remaining_count"] for r in sub_stress["blue"]["roles"])
        red_rem = sum(r["remaining_count"] for r in sub_stress["red"]["roles"])
        attrition_curve.append(
            {
                "game_number": g_step,
                "locked_count": sub_lock["locked_count"],
                "blue_remaining": blue_rem,
                "red_remaining": red_rem,
                "blue_avg_cpsi": sub_stress["blue"]["avg_cpsi"],
                "red_avg_cpsi": sub_stress["red"]["avg_cpsi"],
            }
        )

    blue_short = pool_stress["blue"]["short_name"]
    red_short = pool_stress["red"]["short_name"]
    red_roles = sorted(pool_stress["red"]["roles"], key=lambda r: r["cpsi"], reverse=True)
    top_target = red_roles[0] if red_roles else None

    callouts = [
        {
            "severity": "HIGH",
            "tag": "OBJECTIVE TEMPO",
            "headline": f"{blue_short} controls early Voidgrubs ({grub_share}% share: {c9_grubs}-{tl_grubs}) with {avg_gd15:+d} avg GD@15.",
            "action": "Prioritize level-6 skirmish jungle + prio mid to lock first 3 Grubs before 6:30 and snowball side-lane towers.",
        },
        {
            "severity": "HIGH",
            "tag": "FEARLESS PINCH",
            "headline": (
                f"Target {red_short} {top_target['role']} ({top_target['player']}): "
                f"CPSI {top_target['cpsi']}/100 ({top_target['remaining_count']} comfort picks left)."
                if top_target
                else f"Monitor {red_short} comfort pool exhaustion entering Game {cur_g}."
            ),
            "action": (
                f"Ban 1-2 of {', '.join(top_target['remaining_champions'][:2])} in Phase 1 to force an off-meta comfort drop."
                if top_target and top_target["remaining_champions"]
                else "Focus Phase 1 bans on high-prio engage junglers."
            ),
        },
        {
            "severity": "MEDIUM",
            "tag": "LOSS PATTERN (G2)",
            "headline": f"Vision dips in losses ({blue_short} avg {c9_vpm} vs {red_short} {tl_vpm} VPM) when bot-side wave priority is conceded pre-Dragon.",
            "action": "Pair scaling Bot carry with river-control Support (Braum/Leona/PoppySup) if drafting weakside Bot.",
        },
    ]

    return {
        "series_id": series_detail["series_id"],
        "title": series_detail["title"],
        "tournament": series_detail["tournament"],
        "format": series_detail["format"],
        "patch": series_detail["patch"],
        "current_game_number": cur_g,
        "data_source": series_detail["data_source"],
        "teams": series_detail["teams"],
        "macro_kpis": {
            "games_analyzed": len(games),
            "c9_avg_gold_diff_15": avg_gd15,
            "c9_voidgrub_share_pct": grub_share,
            "c9_dragon_share_pct": drake_share,
            "c9_baron_total": c9_barons,
            "tl_baron_total": tl_barons,
            "c9_first_blood_pct": fb_rate,
            "c9_vision_per_min": c9_vpm,
            "tl_vision_per_min": tl_vpm,
        },
        "games": games,
        "fearless_lockouts": lockouts,
        "pool_stress": pool_stress,
        "pool_attrition_curve": attrition_curve,
        "coach_callouts": callouts,
    }


def _score_composition(picks: list[str], opponent_picks: list[str]) -> dict[str, Any]:
    if not picks:
        return {"early": 50.0, "scaling": 50.0, "engage": 50.0, "synergy_bonus": 0.0, "counter_bonus": 0.0, "damage_balance": 0.0, "total": 50.0}

    metas = [CHAMPION_META[c] for c in picks if c in CHAMPION_META]
    if not metas:
        return {"early": 50.0, "scaling": 50.0, "engage": 50.0, "synergy_bonus": 0.0, "counter_bonus": 0.0, "damage_balance": 0.0, "total": 50.0}

    early = sum(m["early"] for m in metas) / len(metas)
    scaling = sum(m["scaling"] for m in metas) / len(metas)
    engage = sum(m["engage"] for m in metas) / len(metas)

    synergy_hits = 0
    for c in picks:
        meta = CHAMPION_META.get(c)
        if not meta:
            continue
        for ally in picks:
            if ally != c and ally in meta.get("synergy", []):
                synergy_hits += 1

    counter_hits = 0
    for c in picks:
        meta = CHAMPION_META.get(c)
        if not meta:
            continue
        for opp in opponent_picks:
            opp_meta = CHAMPION_META.get(opp)
            if opp_meta and c in opp_meta.get("counters", []):
                counter_hits += 1
            if opp in meta.get("counters", []):
                counter_hits -= 1

    dmg_types = {m["damage"] for m in metas}
    damage_balance = 4.0 if ("AD" in dmg_types and ("AP" in dmg_types or "HYBRID" in dmg_types)) else (-2.5 if len(metas) >= 3 else 0.0)

    synergy_bonus = min(12.0, synergy_hits * 2.5)
    counter_bonus = max(-8.0, min(10.0, counter_hits * 3.0))
    total = 0.34 * early + 0.34 * scaling + 0.32 * engage + synergy_bonus + counter_bonus + damage_balance

    return {
        "early": round(early, 1),
        "scaling": round(scaling, 1),
        "engage": round(engage, 1),
        "synergy_bonus": round(synergy_bonus, 1),
        "counter_bonus": round(counter_bonus, 1),
        "damage_balance": round(damage_balance, 1),
        "total": round(total, 2),
    }


def simulate_fearless_draft(
    series_detail: dict[str, Any],
    target_side: str = "blue",
    target_role: str = "MID",
    current_bans: list[str] | None = None,
    blue_picks: list[str] | None = None,
    red_picks: list[str] | None = None,
    extra_prior_picks: list[str] | None = None,
    top_k: int = 5,
) -> dict[str, Any]:
    """Run Fearless Draft simulation with strict lockout enforcement & ranked recommendations."""
    side = target_side.lower()
    if side not in ("blue", "red"):
        raise ValueError("target_side must be 'blue' or 'red'")
    role = target_role.upper()
    if role not in ROLES:
        raise ValueError(f"target_role must be one of {ROLES}")

    lockouts = extract_fearless_lockouts(series_detail)
    locked_set = set(lockouts["locked_champions"]) | set(extra_prior_picks or [])
    bans_set = set(current_bans or [])
    blue_list = list(blue_picks or [])
    red_list = list(red_picks or [])

    # Enforce hard Fearless Draft legality check on any submitted current-game picks
    violations: list[dict[str, str]] = []
    for p in blue_list + red_list:
        if p in locked_set:
            violations.append({"champion": p, "reason": "FEARLESS_LOCKOUT_VIOLATION"})
        if p in bans_set:
            violations.append({"champion": p, "reason": "BANNED_CHAMPION_VIOLATION"})

    already_taken = locked_set | bans_set | set(blue_list) | set(red_list)

    ally_picks = blue_list if side == "blue" else red_list
    opp_picks = red_list if side == "blue" else blue_list

    base_ally = _score_composition(ally_picks, opp_picks)
    base_opp = _score_composition(opp_picks, ally_picks)
    base_win_prob = round(50.0 + max(-22.0, min(22.0, (base_ally["total"] - base_opp["total"]) * 0.85)), 1)

    team_roster = ((series_detail.get("teams") or {}).get(side) or {}).get("roster") or {}
    role_info = team_roster.get(role) or {"player": role, "comfort_pool": []}
    comfort_set = set(role_info.get("comfort_pool", []))

    opp_side = "red" if side == "blue" else "blue"
    opp_roster = ((series_detail.get("teams") or {}).get(opp_side) or {}).get("roster") or {}
    opp_comfort = set((opp_roster.get(role) or {}).get("comfort_pool", []))

    candidates: list[dict[str, Any]] = []
    for champ, meta in CHAMPION_META.items():
        if meta["role"] != role:
            continue
        if champ in already_taken:
            continue

        sim_ally = _score_composition(ally_picks + [champ], opp_picks)
        sim_opp = _score_composition(opp_picks, ally_picks + [champ])
        sim_win_prob = round(50.0 + max(-24.0, min(24.0, (sim_ally["total"] - sim_opp["total"]) * 0.85)), 1)
        wp_delta = round(sim_win_prob - base_win_prob, 1)

        comfort_bonus = 6.0 if champ in comfort_set else 0.0
        deny_bonus = 4.5 if champ in opp_comfort else 0.0
        composite_score = round(sim_ally["total"] + comfort_bonus + deny_bonus, 2)

        reasons: list[str] = []
        if champ in comfort_set:
            reasons.append(f"Signature comfort pick for {role_info.get('player', role)}")
        if champ in opp_comfort:
            reasons.append("Denies opponent remaining Fearless comfort pool")
        synergy_allies = [a for a in ally_picks if a in meta.get("synergy", [])]
        if synergy_allies:
            reasons.append(f"High teamfight synergy with {', '.join(synergy_allies)}")
        countered_opps = [o for o in opp_picks if champ in (CHAMPION_META.get(o) or {}).get("counters", [])]
        if countered_opps:
            reasons.append(f"Direct lane/skirmish counter into {', '.join(countered_opps)}")
        if not reasons:
            reasons.append(f"Strong {meta['archetype'].replace('_', ' ')} profile ({meta['damage']} damage balance)")

        candidates.append(
            {
                "champion": champ,
                "role": role,
                "damage": meta["damage"],
                "archetype": meta["archetype"],
                "composite_score": composite_score,
                "projected_win_prob_pct": sim_win_prob,
                "win_prob_delta_pct": wp_delta,
                "comfort_pick": champ in comfort_set,
                "denies_opponent": champ in opp_comfort,
                "reasons": reasons,
            }
        )

    candidates.sort(key=lambda c: c["composite_score"], reverse=True)
    pool_stress = compute_pool_stress(series_detail, locked_set, bans_set | set(blue_list) | set(red_list))

    return {
        "series_id": series_detail["series_id"],
        "game_number": series_detail.get("current_game_number", 4),
        "target_side": side,
        "target_role": role,
        "legal_draft": len(violations) == 0,
        "violations": violations,
        "locked_champions": sorted(locked_set),
        "locked_count": len(locked_set),
        "current_bans": sorted(bans_set),
        "blue_picks": blue_list,
        "red_picks": red_list,
        "baseline_win_prob_pct": base_win_prob,
        "blue_composition": _score_composition(blue_list, red_list),
        "red_composition": _score_composition(red_list, blue_list),
        "pool_stress": pool_stress,
        "recommendations": candidates[:top_k],
        "available_role_pool_count": len(candidates),
    }
