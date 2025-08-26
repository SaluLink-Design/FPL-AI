from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


POSITION_MAP = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}


@dataclass
class PlayerPick:
    id: int
    web_name: str
    team: int
    team_short_name: str
    position: int
    cost: float
    score: float


def build_candidate_list(players: List[Dict[str, Any]],
                         team_id_to_short_name: Dict[int, str]) -> List[PlayerPick]:
    candidates: List[PlayerPick] = []
    for p in players:
        try:
            candidates.append(
                PlayerPick(
                    id=p["id"],
                    web_name=p.get("web_name") or p.get("second_name") or str(p["id"]),
                    team=p["team"],
                    team_short_name=team_id_to_short_name.get(p["team"], ""),
                    position=p["element_type"],
                    cost=float(p.get("now_cost", 0)) / 10.0,
                    score=float(p.get("__score", 0.0)),
                )
            )
        except Exception:
            continue
    candidates.sort(key=lambda x: (-x.score, x.cost))
    return candidates


def select_squad(candidates: List[PlayerPick],
                 budget_m: float = 100.0,
                 max_per_team: int = 3) -> Tuple[List[PlayerPick], List[PlayerPick]]:
    # Greedy by position with simple constraints. Good baseline; can be improved later.
    required = {1: 2, 2: 5, 3: 5, 4: 3}
    selected: List[PlayerPick] = []
    team_counts: Dict[int, int] = {}
    spent = 0.0

    # Ensure minimum per position first
    for pos in [1, 2, 3, 4]:
        pos_needed = required[pos]
        for cand in [c for c in candidates if c.position == pos]:
            if pos_needed == 0:
                break
            if team_counts.get(cand.team, 0) >= max_per_team:
                continue
            if spent + cand.cost > budget_m:
                continue
            selected.append(cand)
            spent += cand.cost
            team_counts[cand.team] = team_counts.get(cand.team, 0) + 1
            pos_needed -= 1

    # If any position unmet (rare if budget too tight), try fill with cheapest
    for pos in [1, 2, 3, 4]:
        while sum(1 for s in selected if s.position == pos) < required[pos]:
            cheap = None
            for cand in [c for c in sorted(candidates, key=lambda x: x.cost) if c.position == pos]:
                if cand in selected:
                    continue
                if team_counts.get(cand.team, 0) >= max_per_team:
                    continue
                if spent + cand.cost > budget_m:
                    continue
                cheap = cand
                break
            if cheap is None:
                break
            selected.append(cheap)
            spent += cheap.cost
            team_counts[cheap.team] = team_counts.get(cheap.team, 0) + 1

    # Select Best XI: 1 GK, 3 DEF, 4 MID, 3 FWD as a common shape if possible; else highest scores
    def pick_best_xi(picks: List[PlayerPick]) -> List[PlayerPick]:
        xi: List[PlayerPick] = []
        by_pos = {1: [], 2: [], 3: [], 4: []}
        for p in picks:
            by_pos[p.position].append(p)
        for k in by_pos:
            by_pos[k].sort(key=lambda x: -x.score)

        # Try 3-4-3
        need = {1: 1, 2: 3, 3: 4, 4: 3}
        for pos, cnt in need.items():
            xi.extend(by_pos[pos][:cnt])
        if len(xi) == 11:
            return xi
        # Fallback: top 11 by score
        return sorted(picks, key=lambda x: -x.score)[:11]

    best_xi = pick_best_xi(selected)
    bench = [p for p in selected if p not in best_xi]
    bench.sort(key=lambda x: -x.score)
    return best_xi, bench


