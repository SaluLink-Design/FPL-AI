import json
import os
import time
from typing import Any, Dict, List, Tuple

import requests


FPL_BOOTSTRAP_URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
FPL_FIXTURES_URL = "https://fantasy.premierleague.com/api/fixtures/"


def _read_cache(cache_path: str, max_age_seconds: int) -> Any:
    if not os.path.exists(cache_path):
        return None
    try:
        age_seconds = time.time() - os.path.getmtime(cache_path)
        if age_seconds > max_age_seconds:
            return None
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _write_cache(cache_path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(data, f)


def fetch_bootstrap(cache_dir: str, max_age_seconds: int = 6 * 60 * 60) -> Dict[str, Any]:
    cache_path = os.path.join(cache_dir, "bootstrap-static.json")
    cached = _read_cache(cache_path, max_age_seconds)
    if cached is not None:
        return cached
    resp = requests.get(FPL_BOOTSTRAP_URL, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    _write_cache(cache_path, data)
    return data


def fetch_fixtures(cache_dir: str, max_age_seconds: int = 6 * 60 * 60) -> List[Dict[str, Any]]:
    cache_path = os.path.join(cache_dir, "fixtures.json")
    cached = _read_cache(cache_path, max_age_seconds)
    if cached is not None:
        return cached
    resp = requests.get(FPL_FIXTURES_URL, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    _write_cache(cache_path, data)
    return data


def build_team_maps(bootstrap: Dict[str, Any]) -> Tuple[Dict[int, str], Dict[int, str]]:
    team_id_to_name: Dict[int, str] = {}
    team_id_to_short_name: Dict[int, str] = {}
    for t in bootstrap.get("teams", []):
        team_id_to_name[t["id"]] = t["name"]
        team_id_to_short_name[t["id"]] = t["short_name"]
    return team_id_to_name, team_id_to_short_name


def compute_next_fixture_difficulty_per_team(fixtures: List[Dict[str, Any]]) -> Dict[int, int]:
    team_next_diff: Dict[int, int] = {}
    # Find the earliest "event" (gameweek) in the future and take that fixture difficulty per team.
    # If "event" is null for some fixtures (unassigned), we skip them.
    # Difficulty from the perspective of the team: home_team_difficulty for home team, away_team_difficulty for away team.
    # If multiple fixtures in earliest gw (e.g., doubles), pick the minimum difficulty.
    fixtures_with_event = [fx for fx in fixtures if fx.get("event") is not None]
    if not fixtures_with_event:
        return team_next_diff
    min_event = min(fx["event"] for fx in fixtures_with_event)
    next_gw_fixtures = [fx for fx in fixtures_with_event if fx["event"] == min_event]
    for fx in next_gw_fixtures:
        home_id = fx["team_h"]
        away_id = fx["team_a"]
        home_diff = fx.get("team_h_difficulty")
        away_diff = fx.get("team_a_difficulty")
        if home_diff is not None:
            if home_id not in team_next_diff:
                team_next_diff[home_id] = home_diff
            else:
                team_next_diff[home_id] = min(team_next_diff[home_id], home_diff)
        if away_diff is not None:
            if away_id not in team_next_diff:
                team_next_diff[away_id] = away_diff
            else:
                team_next_diff[away_id] = min(team_next_diff[away_id], away_diff)
    return team_next_diff


