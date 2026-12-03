"""Deterministic offline Cloud9 vs Team Liquid Bo5 Fearless Draft fixture & champion metadata.

Provides full zero-network resilience so judges and coaches can explore the
complete macro scouting & Fearless Draft simulator without requiring a live
GRID API key.
"""

from __future__ import annotations

from typing import Any

# Champion metadata: role, damage profile, engage/scaling/lane-prio scores (0-100), archetype, counters
CHAMPION_META: dict[str, dict[str, Any]] = {
    # Top
    "KSante": {"role": "TOP", "damage": "AD", "archetype": "warden", "early": 68, "scaling": 84, "engage": 78, "synergy": ["Orianna", "Azir", "Vi", "Sejuani"], "counters": ["Gnar", "Rumble"]},
    "Rumble": {"role": "TOP", "damage": "AP", "archetype": "teamfight", "early": 88, "scaling": 76, "engage": 82, "synergy": ["JarvanIV", "Maokai", "Varus", "Kalista"], "counters": ["Ambessa", "Jax"]},
    "Gnar": {"role": "TOP", "damage": "AD", "archetype": "flex_engage", "early": 78, "scaling": 80, "engage": 84, "synergy": ["Sejuani", "Orianna", "Jinx"], "counters": ["Irelia", "Ambessa"]},
    "Renekton": {"role": "TOP", "damage": "AD", "archetype": "skirmish", "early": 90, "scaling": 58, "engage": 72, "synergy": ["Nidalee", "Taliyah", "Elise", "Sejuani"], "counters": ["Gnar", "Rumble"]},
    "Jax": {"role": "TOP", "damage": "HYBRID", "archetype": "sidelane", "early": 66, "scaling": 92, "engage": 70, "synergy": ["Orianna", "Ahri", "Rakan"], "counters": ["Gragas", "Poppy"]},
    "Ambessa": {"role": "TOP", "damage": "AD", "archetype": "dive", "early": 74, "scaling": 88, "engage": 86, "synergy": ["Orianna", "Taliyah", "Nautilus", "Rakan"], "counters": ["Renekton", "Poppy"]},
    "Aatrox": {"role": "TOP", "damage": "AD", "archetype": "skirmish", "early": 80, "scaling": 78, "engage": 74, "synergy": ["Maokai", "Sejuani", "Orianna"], "counters": ["KSante", "Jax"]},
    "Ornn": {"role": "TOP", "damage": "AP", "archetype": "vanguard", "early": 62, "scaling": 90, "engage": 92, "synergy": ["Jinx", "Kaisa", "Azir", "Viktor"], "counters": ["Gnar", "Rumble"]},
    "Gragas": {"role": "TOP", "damage": "AP", "archetype": "disengage", "early": 76, "scaling": 74, "engage": 78, "synergy": ["Varus", "Caitlyn", "Jayce"], "counters": ["Ambessa", "Rumble"]},
    "Sion": {"role": "TOP", "damage": "AD", "archetype": "vanguard", "early": 60, "scaling": 84, "engage": 80, "synergy": ["Azir", "Jinx", "Corki"], "counters": ["Aatrox", "Gnar"]},
    # Jungle
    "Vi": {"role": "JGL", "damage": "AD", "archetype": "pick_dive", "early": 78, "scaling": 70, "engage": 90, "synergy": ["Ahri", "Orianna", "Kaisa", "Taliyah"], "counters": ["Poppy", "Maokai"]},
    "Sejuani": {"role": "JGL", "damage": "AP", "archetype": "vanguard", "early": 72, "scaling": 78, "engage": 88, "synergy": ["Renekton", "Jax", "Yone", "Sylas"], "counters": ["Viego", "Skarner"]},
    "Maokai": {"role": "JGL", "damage": "AP", "archetype": "zone_control", "early": 74, "scaling": 80, "engage": 86, "synergy": ["Rumble", "Varus", "Corki", "Jayce"], "counters": ["Viego", "XinZhao"]},
    "Skarner": {"role": "JGL", "damage": "AD", "archetype": "vanguard", "early": 80, "scaling": 82, "engage": 92, "synergy": ["Orianna", "Viktor", "Jinx", "Rumble"], "counters": ["Poppy", "Trundle"]},
    "XinZhao": {"role": "JGL", "damage": "AD", "archetype": "skirmish", "early": 88, "scaling": 64, "engage": 82, "synergy": ["Orianna", "Ahri", "Rumble", "Rell"], "counters": ["Poppy", "Jax"]},
    "Viego": {"role": "JGL", "damage": "AD", "archetype": "carry_reset", "early": 76, "scaling": 84, "engage": 68, "synergy": ["Nautilus", "Rell", "Lissandra", "Galio"], "counters": ["Poppy", "Sejuani"]},
    "Zyra": {"role": "JGL", "damage": "AP", "archetype": "tempo_clear", "early": 90, "scaling": 72, "engage": 64, "synergy": ["Varus", "Ashe", "Corki", "Jhin"], "counters": ["Vi", "XinZhao"]},
    "JarvanIV": {"role": "JGL", "damage": "AD", "archetype": "hard_engage", "early": 84, "scaling": 68, "engage": 92, "synergy": ["Rumble", "Orianna", "Kaisa", "Galio"], "counters": ["Poppy", "Gragas"]},
    "Poppy": {"role": "JGL", "damage": "AD", "archetype": "anti_dive", "early": 82, "scaling": 70, "engage": 76, "synergy": ["Viktor", "Jinx", "Caitlyn", "Azir"], "counters": ["Zyra", "Maokai"]},
    "Wukong": {"role": "JGL", "damage": "AD", "archetype": "teamfight", "early": 78, "scaling": 80, "engage": 88, "synergy": ["Orianna", "Ahri", "Rumble", "Kaisa"], "counters": ["Poppy", "Maokai"]},
    # Mid
    "Azir": {"role": "MID", "damage": "AP", "archetype": "control_dps", "early": 74, "scaling": 94, "engage": 76, "synergy": ["Ornn", "KSante", "Skarner", "Rell"], "counters": ["Corki", "Sylas"]},
    "Orianna": {"role": "MID", "damage": "AP", "archetype": "control_burst", "early": 82, "scaling": 88, "engage": 78, "synergy": ["Vi", "JarvanIV", "Wukong", "Ambessa", "Rell"], "counters": ["Sylas", "Yone"]},
    "Taliyah": {"role": "MID", "damage": "AP", "archetype": "roam_zone", "early": 80, "scaling": 84, "engage": 72, "synergy": ["Renekton", "Vi", "Nautilus", "Skarner"], "counters": ["Syndra", "Orianna"]},
    "Ahri": {"role": "MID", "damage": "AP", "archetype": "pick_mobility", "early": 78, "scaling": 78, "engage": 76, "synergy": ["Vi", "Wukong", "XinZhao", "Rakan"], "counters": ["Lissandra", "Galio"]},
    "Corki": {"role": "MID", "damage": "AD", "archetype": "poke_tempo", "early": 86, "scaling": 76, "engage": 54, "synergy": ["Maokai", "Zyra", "Rumble", "Braum"], "counters": ["Syndra", "Yone"]},
    "Yone": {"role": "MID", "damage": "AD", "archetype": "skirmish_dive", "early": 70, "scaling": 92, "engage": 84, "synergy": ["Sejuani", "Maokai", "Rakan", "Rumble"], "counters": ["Taliyah", "Ahri"]},
    "Viktor": {"role": "MID", "damage": "AP", "archetype": "control_scaling", "early": 74, "scaling": 92, "engage": 60, "synergy": ["Skarner", "Ornn", "Poppy", "Braum"], "counters": ["Ahri", "Yone"]},
    "Sylas": {"role": "MID", "damage": "AP", "archetype": "skirmish_dive", "early": 74, "scaling": 86, "engage": 80, "synergy": ["Sejuani", "JarvanIV", "Rell"], "counters": ["Taliyah", "Corki"]},
    "Galio": {"role": "MID", "damage": "AP", "archetype": "global_follow", "early": 76, "scaling": 78, "engage": 88, "synergy": ["JarvanIV", "Vi", "Viego", "Kaisa"], "counters": ["Azir", "Viktor"]},
    "Syndra": {"role": "MID", "damage": "AP", "archetype": "burst_zone", "early": 84, "scaling": 84, "engage": 66, "synergy": ["Skarner", "Maokai", "Nautilus"], "counters": ["Galio", "Sylas"]},
    # Bot (ADC)
    "Varus": {"role": "BOT", "damage": "AD", "archetype": "lane_prio", "early": 90, "scaling": 74, "engage": 78, "synergy": ["Rumble", "Maokai", "Renata", "Nautilus"], "counters": ["Kaisa", "Ezreal"]},
    "Kalista": {"role": "BOT", "damage": "AD", "archetype": "lane_prio", "early": 92, "scaling": 64, "engage": 82, "synergy": ["Renata", "Rell", "Nautilus", "Rumble"], "counters": ["Ashe", "Caitlyn"]},
    "Kaisa": {"role": "BOT", "damage": "HYBRID", "archetype": "dive_hyper", "early": 72, "scaling": 90, "engage": 70, "synergy": ["Nautilus", "Rell", "Vi", "Galio"], "counters": ["Varus", "Caitlyn"]},
    "Ezreal": {"role": "BOT", "damage": "AD", "archetype": "safe_poke", "early": 78, "scaling": 80, "engage": 50, "synergy": ["Karma", "Braum", "Maokai"], "counters": ["Kalista", "Jinx"]},
    "Jinx": {"role": "BOT", "damage": "AD", "archetype": "hypercarry", "early": 68, "scaling": 96, "engage": 52, "synergy": ["TahmKench", "Braum", "Ornn", "Skarner"], "counters": ["Vi", "Varus"]},
    "CorkiBot": {"role": "BOT", "damage": "AD", "archetype": "skirmish_burst", "early": 84, "scaling": 78, "engage": 58, "synergy": ["Rell", "Leona", "Nautilus"], "counters": ["Caitlyn", "Varus"]},
    "Ashe": {"role": "BOT", "damage": "AD", "archetype": "utility_engage", "early": 86, "scaling": 76, "engage": 88, "synergy": ["Braum", "Zyra", "Rumble", "Orianna"], "counters": ["Ezreal", "Kaisa"]},
    "Jhin": {"role": "BOT", "damage": "AD", "archetype": "pick_follow", "early": 82, "scaling": 78, "engage": 74, "synergy": ["Zyra", "Nautilus", "Rell", "Ahri"], "counters": ["Kaisa", "Jinx"]},
    "Xayah": {"role": "BOT", "damage": "AD", "archetype": "anti_dive", "early": 74, "scaling": 88, "engage": 58, "synergy": ["Rakan", "Braum", "Ornn"], "counters": ["Caitlyn", "Varus"]},
    "Caitlyn": {"role": "BOT", "damage": "AD", "archetype": "siege_prio", "early": 92, "scaling": 82, "engage": 54, "synergy": ["Lux", "Karma", "Poppy", "Gragas"], "counters": ["Ashe", "Jhin"]},
    # Support
    "Rell": {"role": "SUP", "damage": "AP", "archetype": "hard_engage", "early": 78, "scaling": 80, "engage": 95, "synergy": ["Kaisa", "Kalista", "Orianna", "Azir"], "counters": ["Poppy", "Braum"]},
    "Nautilus": {"role": "SUP", "damage": "AP", "archetype": "pick_engage", "early": 84, "scaling": 72, "engage": 92, "synergy": ["Kaisa", "Varus", "Taliyah", "Viego"], "counters": ["Braum", "Renata"]},
    "Rakan": {"role": "SUP", "damage": "AP", "archetype": "flex_engage", "early": 74, "scaling": 84, "engage": 90, "synergy": ["Xayah", "Ahri", "Ambessa", "Yone"], "counters": ["Poppy", "Nautilus"]},
    "Alistar": {"role": "SUP", "damage": "AP", "archetype": "vanguard", "early": 72, "scaling": 82, "engage": 90, "synergy": ["Orianna", "Kaisa", "Jinx"], "counters": ["Renata", "Braum"]},
    "Braum": {"role": "SUP", "damage": "AP", "archetype": "warden", "early": 76, "scaling": 80, "engage": 72, "synergy": ["Jinx", "Ashe", "Ezreal", "Corki"], "counters": ["Karma", "Renata"]},
    "Renata": {"role": "SUP", "damage": "AP", "archetype": "anti_dive", "early": 80, "scaling": 86, "engage": 74, "synergy": ["Kalista", "Varus", "Azir"], "counters": ["Karma", "Nautilus"]},
    "Leona": {"role": "SUP", "damage": "AP", "archetype": "hard_engage", "early": 82, "scaling": 76, "engage": 94, "synergy": ["Kaisa", "Jhin", "Orianna"], "counters": ["Braum", "Alistar"]},
    "PoppySup": {"role": "SUP", "damage": "AD", "archetype": "anti_dive", "early": 82, "scaling": 74, "engage": 78, "synergy": ["Caitlyn", "Jhin", "Varus"], "counters": ["Renata", "Braum"]},
    "Karma": {"role": "SUP", "damage": "AP", "archetype": "lane_prio", "early": 92, "scaling": 68, "engage": 54, "synergy": ["Ezreal", "Caitlyn", "Varus"], "counters": ["Nautilus", "Rell"]},
    "TahmKench": {"role": "SUP", "damage": "AP", "archetype": "warden", "early": 74, "scaling": 84, "engage": 68, "synergy": ["Jinx", "Varus", "Viktor"], "counters": ["Karma", "Renata"]},
}


def get_offline_series_list() -> list[dict[str, Any]]:
    """Return offline Bo5 Fearless Draft series catalog."""
    return [
        {
            "series_id": "grid-offline-c9-tl-bo5-2026",
            "title": "Cloud9 Kia vs Team Liquid Honda — LTA North Split 1 Playoffs (Bo5 Fearless)",
            "tournament": "LTA North 2026 Split 1 Playoffs",
            "format": "Bo5 Fearless Draft",
            "patch": "16.1",
            "start_time": "2026-03-14T20:00:00Z",
            "status": "LIVE_GAME_4_DRAFT",
            "teams": [
                {"id": "c9", "name": "Cloud9 Kia", "short_name": "C9", "score": 2},
                {"id": "tl", "name": "Team Liquid Honda", "short_name": "TL", "score": 1},
            ],
            "data_source": "offline_fixture",
        }
    ]


def get_offline_series_detail(series_id: str = "grid-offline-c9-tl-bo5-2026") -> dict[str, Any]:
    """Return full offline Bo5 Fearless Draft telemetry for Cloud9 vs Team Liquid."""
    return {
        "series_id": series_id,
        "title": "Cloud9 Kia vs Team Liquid Honda — LTA North Split 1 Playoffs (Bo5 Fearless)",
        "tournament": "LTA North 2026 Split 1 Playoffs",
        "format": "Bo5 Fearless Draft",
        "patch": "16.1",
        "current_game_number": 4,
        "data_source": "offline_fixture",
        "teams": {
            "blue": {
                "id": "c9",
                "name": "Cloud9 Kia",
                "short_name": "C9",
                "series_wins": 2,
                "roster": {
                    "TOP": {"player": "Thanatos", "comfort_pool": ["Ambessa", "Rumble", "Jax", "Gnar", "KSante", "Renekton", "Aatrox"]},
                    "JGL": {"player": "Blaber", "comfort_pool": ["Vi", "XinZhao", "Wukong", "JarvanIV", "Skarner", "Viego", "Sejuani"]},
                    "MID": {"player": "Loki", "comfort_pool": ["Azir", "Orianna", "Ahri", "Yone", "Sylas", "Taliyah", "Viktor"]},
                    "BOT": {"player": "Zven", "comfort_pool": ["Varus", "Kaisa", "Jinx", "Ezreal", "Ashe", "Xayah", "Jhin"]},
                    "SUP": {"player": "Vulcan", "comfort_pool": ["Rell", "Nautilus", "Rakan", "Alistar", "Braum", "Leona", "Renata"]},
                },
            },
            "red": {
                "id": "tl",
                "name": "Team Liquid Honda",
                "short_name": "TL",
                "series_wins": 1,
                "roster": {
                    "TOP": {"player": "Impact", "comfort_pool": ["KSante", "Renekton", "Gnar", "Ornn", "Gragas", "Sion", "Rumble"]},
                    "JGL": {"player": "UmTi", "comfort_pool": ["Sejuani", "Maokai", "Skarner", "Poppy", "Vi", "XinZhao", "JarvanIV"]},
                    "MID": {"player": "APA", "comfort_pool": ["Taliyah", "Corki", "Ziggy", "Syndra", "Viktor", "Azir", "Ahri"]},
                    "BOT": {"player": "Yeon", "comfort_pool": ["Kalista", "Varus", "Ezreal", "Kaisa", "Ashe", "Caitlyn", "Jinx"]},
                    "SUP": {"player": "CoreJJ", "comfort_pool": ["Rell", "Rakan", "Renata", "Braum", "TahmKench", "Nautilus", "Leona"]},
                },
            },
        },
        "completed_games": [
            {
                "game_number": 1,
                "duration_sec": 1945,
                "winner": "C9",
                "blue_team": "C9",
                "red_team": "TL",
                "blue_bans": ["Skarner", "Kalista", "Taliyah", "Ornn", "Poppy"],
                "red_bans": ["Rumble", "Vi", "Azir", "Rell", "Jax"],
                "blue_picks": {"TOP": "Ambessa", "JGL": "XinZhao", "MID": "Orianna", "BOT": "Varus", "SUP": "Nautilus"},
                "red_picks": {"TOP": "KSante", "JGL": "Maokai", "MID": "Corki", "BOT": "Ezreal", "SUP": "Braum"},
                "telemetry": {
                    "c9_gold_diff_15": 1850,
                    "c9_voidgrubs": 5,
                    "tl_voidgrubs": 1,
                    "c9_dragons": 3,
                    "tl_dragons": 1,
                    "c9_barons": 1,
                    "tl_barons": 0,
                    "c9_first_blood": True,
                    "c9_jungle_path": "Bot-to-Top 3:18 Grub Setup",
                    "tl_jungle_path": "Top-to-Bot Full Clear 3:26",
                    "c9_vision_score_per_min": 3.42,
                    "tl_vision_score_per_min": 3.18,
                },
            },
            {
                "game_number": 2,
                "duration_sec": 2180,
                "winner": "TL",
                "blue_team": "TL",
                "red_team": "C9",
                "blue_bans": ["Rumble", "Vi", "Kaisa", "Wukong", "Sylas"],
                "red_bans": ["Skarner", "Kalista", "Azir", "Renata", "Alistar"],
                "blue_picks": {"TOP": "Renekton", "JGL": "Sejuani", "MID": "Taliyah", "BOT": "Ashe", "SUP": "Rell"},
                "red_picks": {"TOP": "Gnar", "JGL": "Viego", "MID": "Ahri", "BOT": "Jinx", "SUP": "Rakan"},
                "telemetry": {
                    "c9_gold_diff_15": -1120,
                    "c9_voidgrubs": 2,
                    "tl_voidgrubs": 4,
                    "c9_dragons": 1,
                    "tl_dragons": 4,
                    "c9_barons": 0,
                    "tl_barons": 2,
                    "c9_first_blood": False,
                    "c9_jungle_path": "Top-to-Bot Invade Attempt",
                    "tl_jungle_path": "3-Camp Top Dive into Grubs",
                    "c9_vision_score_per_min": 2.95,
                    "tl_vision_score_per_min": 3.55,
                },
            },
            {
                "game_number": 3,
                "duration_sec": 1810,
                "winner": "C9",
                "blue_team": "C9",
                "red_team": "TL",
                "blue_bans": ["Skarner", "Poppy", "Syndra", "Ornn", "TahmKench"],
                "red_bans": ["Rumble", "Jax", "Yone", "Leona", "Wukong"],
                "blue_picks": {"TOP": "Aatrox", "JGL": "Vi", "MID": "Azir", "BOT": "Kaisa", "SUP": "Alistar"},
                "red_picks": {"TOP": "Gragas", "JGL": "JarvanIV", "MID": "Viktor", "BOT": "Kalista", "SUP": "Renata"},
                "telemetry": {
                    "c9_gold_diff_15": 2410,
                    "c9_voidgrubs": 6,
                    "tl_voidgrubs": 0,
                    "c9_dragons": 3,
                    "tl_dragons": 1,
                    "c9_barons": 1,
                    "tl_barons": 0,
                    "c9_first_blood": True,
                    "c9_jungle_path": "Raptors-Start Double Crab 3:14",
                    "tl_jungle_path": "Bot-Leash Defensive Clear 3:29",
                    "c9_vision_score_per_min": 3.61,
                    "tl_vision_score_per_min": 3.04,
                },
            },
        ],
    }
