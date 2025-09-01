from typing import Dict, Any


DEFAULT_WEIGHTS = {
    "predicted_points": 0.45,
    "fixture": 0.20,
    "value_per_m": 0.15,
    "rotation_risk": 0.15,
    "form": 0.05,
}


def safe_float(value: Any) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


def compute_player_score(player: Dict[str, Any],
                         team_next_diff: Dict[int, int],
                         weights: Dict[str, float] = None) -> float:
    if weights is None:
        weights = DEFAULT_WEIGHTS

    form = safe_float(player.get("form", 0))
    points_per_game = safe_float(player.get("points_per_game", 0))

    # Simple proxy for predicted points for the coming week: blend of form and ppg
    predicted_points = 0.6 * form + 0.4 * points_per_game

    # Fixture difficulty: map 1..5 to a score where lower difficulty yields higher score
    team_id = player.get("team")
    diff = team_next_diff.get(team_id, 3)  # default neutral difficulty
    fixture_score = max(0.0, 6.0 - float(diff))  # 5->1, 4->2, 3->3, 2->4, 1->5

    cost = safe_float(player.get("now_cost", 0)) / 10.0  # now_cost is in tenths of £m
    value_per_m = (predicted_points / cost) if cost > 0 else 0.0

    final_score = (
        weights["form"] * form
        + weights["predicted_points"] * predicted_points
        + weights["fixture"] * fixture_score
        + weights["value_per_m"] * value_per_m
    )
    return final_score
