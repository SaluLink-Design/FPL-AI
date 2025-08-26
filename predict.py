import os
from typing import List, Dict, Any

import pandas as pd

from fpl_ai.data import fetch_bootstrap, fetch_fixtures, build_team_maps, compute_next_fixture_difficulty_per_team
from fpl_ai.scoring import compute_player_score, DEFAULT_WEIGHTS
from fpl_ai.squad import build_candidate_list, select_squad, POSITION_MAP


def main() -> None:
    cache_dir = os.path.join(os.path.dirname(__file__), "data_cache")
    bootstrap = fetch_bootstrap(cache_dir)
    fixtures = fetch_fixtures(cache_dir)
    team_id_to_name, team_id_to_short = build_team_maps(bootstrap)
    team_next_diff = compute_next_fixture_difficulty_per_team(fixtures)

    players: List[Dict[str, Any]] = bootstrap.get("elements", [])
    # Add score into dict for sorting later
    for p in players:
        p["__score"] = compute_player_score(p, team_next_diff, DEFAULT_WEIGHTS)

    candidates = build_candidate_list(players, team_id_to_short)
    best_xi, bench = select_squad(candidates)

    # Captain = highest score in Best XI, Vice = second highest
    best_xi_sorted = sorted(best_xi, key=lambda x: -x.score)
    captain = best_xi_sorted[0] if best_xi_sorted else None
    vice = best_xi_sorted[1] if len(best_xi_sorted) > 1 else None

    def fmt_player(p):
        suffix = ""
        if captain and p.id == captain.id:
            suffix = " [C]"
        elif vice and p.id == vice.id:
            suffix = " [VC]"
        return f"{p.web_name} ({p.team_short_name}){suffix}"

    # Group XI by position for display
    xi_by_pos: Dict[int, List[str]] = {1: [], 2: [], 3: [], 4: []}
    for p in best_xi:
        xi_by_pos[p.position].append(fmt_player(p))

    print("=== FPL Suggested XI ===")
    print(f"GK: {', '.join(xi_by_pos[1])}")
    print(f"DEF: {', '.join(xi_by_pos[2])}")
    print(f"MID: {', '.join(xi_by_pos[3])}")
    print(f"FWD: {', '.join(xi_by_pos[4])}")
    print()
    print("Bench: " + ", ".join(fmt_player(p) for p in bench))

    # Simple transfer targets: top-scoring non-selected players per position
    selected_ids = {p.id for p in best_xi + bench}
    transfer_in = [c for c in candidates if c.id not in selected_ids][:5]
    transfer_out = sorted(best_xi + bench, key=lambda x: x.score)[:5]

    print()
    print("Top Transfer Targets:")
    print("IN → " + ", ".join(f"{p.web_name} ({p.team_short_name})" for p in transfer_in[:3]))
    print("OUT → " + ", ".join(f"{p.web_name} ({p.team_short_name})" for p in transfer_out[:3]))


if __name__ == "__main__":
    main()


