#!/usr/bin/env python3
"""
Complete FPL AI Suggestion Generator
Self-contained implementation with built-in HTTP client and data processing
"""

import json
import os
import time
import urllib.request
import urllib.parse
import urllib.error
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple, Optional
from datetime import datetime

# Configuration
FPL_BOOTSTRAP_URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
FPL_FIXTURES_URL = "https://fantasy.premierleague.com/api/fixtures/"
CACHE_MAX_AGE = 6 * 60 * 60  # 6 hours

# Updated scoring weights - Final Weighting Model
DEFAULT_WEIGHTS = {
    "predicted_points": 0.45,
    "fixture": 0.20,
    "value_per_m": 0.15,
    "rotation_risk": 0.15,
    "form": 0.05,
}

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
    form: float
    predicted_points: float
    fixture_difficulty: int
    value_per_m: float
    rotation_security: float

class FPLDataManager:
    """Handles FPL data fetching and caching"""
    
    def __init__(self, cache_dir: str = "data_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def _fetch_url(self, url: str, timeout: int = 20) -> Dict[str, Any]:
        """Fetch data from URL using urllib"""
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'FPL-AI-Tool/1.0')
            
            with urllib.request.urlopen(req, timeout=timeout) as response:
                data = response.read().decode('utf-8')
                return json.loads(data)
        except Exception as e:
            raise Exception(f"Failed to fetch {url}: {str(e)}")
    
    def _read_cache(self, cache_path: str) -> Optional[Any]:
        """Read cached data if still valid"""
        if not os.path.exists(cache_path):
            return None
        
        try:
            age_seconds = time.time() - os.path.getmtime(cache_path)
            if age_seconds > CACHE_MAX_AGE:
                return None
            
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    
    def _write_cache(self, cache_path: str, data: Any) -> None:
        """Write data to cache"""
        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass  # Fail silently on cache write errors
    
    def fetch_bootstrap(self) -> Dict[str, Any]:
        """Fetch bootstrap-static data with caching"""
        cache_path = os.path.join(self.cache_dir, "bootstrap-static.json")
        cached = self._read_cache(cache_path)
        
        if cached is not None:
            return cached
        
        data = self._fetch_url(FPL_BOOTSTRAP_URL)
        self._write_cache(cache_path, data)
        return data
    
    def fetch_fixtures(self) -> List[Dict[str, Any]]:
        """Fetch fixtures data with caching"""
        cache_path = os.path.join(self.cache_dir, "fixtures.json")
        cached = self._read_cache(cache_path)
        
        if cached is not None:
            return cached
        
        data = self._fetch_url(FPL_FIXTURES_URL)
        self._write_cache(cache_path, data)
        return data

class FPLAnalyzer:
    """Core FPL analysis and scoring logic"""
    
    def __init__(self, weights: Dict[str, float] = None):
        self.weights = weights or DEFAULT_WEIGHTS.copy()
        self.data_manager = FPLDataManager()
    
    def safe_float(self, value: Any) -> float:
        """Safely convert value to float"""
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0
    
    def build_team_maps(self, bootstrap: Dict[str, Any]) -> Tuple[Dict[int, str], Dict[int, str]]:
        """Build team ID to name mappings"""
        team_id_to_name = {}
        team_id_to_short_name = {}
        
        for team in bootstrap.get("teams", []):
            team_id_to_name[team["id"]] = team["name"]
            team_id_to_short_name[team["id"]] = team["short_name"]
        
        return team_id_to_name, team_id_to_short_name
    
    def compute_fixture_difficulty(self, fixtures: List[Dict[str, Any]]) -> Dict[int, int]:
        """Compute next fixture difficulty for each team"""
        team_next_diff = {}
        
        # Filter fixtures with valid event (gameweek)
        valid_fixtures = [fx for fx in fixtures if fx.get("event") is not None]
        if not valid_fixtures:
            return team_next_diff
        
        # Find next gameweek
        min_event = min(fx["event"] for fx in valid_fixtures)
        next_gw_fixtures = [fx for fx in valid_fixtures if fx["event"] == min_event]
        
        for fixture in next_gw_fixtures:
            home_id = fixture["team_h"]
            away_id = fixture["team_a"]
            home_diff = fixture.get("team_h_difficulty", 3)
            away_diff = fixture.get("team_a_difficulty", 3)
            
            # Use minimum difficulty if team has multiple fixtures
            if home_id not in team_next_diff:
                team_next_diff[home_id] = home_diff
            else:
                team_next_diff[home_id] = min(team_next_diff[home_id], home_diff)
            
            if away_id not in team_next_diff:
                team_next_diff[away_id] = away_diff
            else:
                team_next_diff[away_id] = min(team_next_diff[away_id], away_diff)
        
        return team_next_diff
    
    def calculate_player_score(self, player: Dict[str, Any], team_next_diff: Dict[int, int]) -> Tuple[float, Dict[str, float]]:
        """Calculate weighted score for a player"""
        form = self.safe_float(player.get("form", 0))
        points_per_game = self.safe_float(player.get("points_per_game", 0))
        
        # Predicted points: blend of form and PPG
        predicted_points = 0.6 * form + 0.4 * points_per_game
        
        # Fixture difficulty score (lower difficulty = higher score)
        team_id = player.get("team")
        diff = team_next_diff.get(team_id, 3)
        fixture_score = max(0.0, 6.0 - float(diff))
        
        # Value per million
        cost = self.safe_float(player.get("now_cost", 0)) / 10.0
        value_per_m = (predicted_points / cost) if cost > 0 else 0.0

        # Rotation Risk / Minutes Security (higher = better security, less rotation risk)
        minutes = self.safe_float(player.get("minutes", 0))
        chance_playing = self.safe_float(player.get("chance_of_playing_next_round", 100)) / 100.0

        # Normalize minutes to 0-10 scale (assuming max ~900 minutes per season so far)
        minutes_score = min(10.0, minutes / 90.0)  # Each 90min = 1 point, cap at 10

        # Combine minutes security with chance of playing (both 0-10 scale)
        rotation_security = (0.7 * minutes_score) + (0.3 * chance_playing * 10.0)

        # Calculate final weighted score
        final_score = (
            self.weights["predicted_points"] * predicted_points +
            self.weights["fixture"] * fixture_score +
            self.weights["value_per_m"] * value_per_m +
            self.weights["rotation_risk"] * rotation_security +
            self.weights["form"] * form
        )

        components = {
            "form": form,
            "predicted_points": predicted_points,
            "fixture_score": fixture_score,
            "value_per_m": value_per_m,
            "rotation_security": rotation_security,
            "final_score": final_score
        }
        
        return final_score, components
    
    def build_candidate_list(self, players: List[Dict[str, Any]], team_id_to_short_name: Dict[int, str], team_next_diff: Dict[int, int]) -> List[PlayerPick]:
        """Build list of player candidates with scores"""
        candidates = []
        
        for player in players:
            try:
                score, components = self.calculate_player_score(player, team_next_diff)
                
                candidate = PlayerPick(
                    id=player["id"],
                    web_name=player.get("web_name") or player.get("second_name") or str(player["id"]),
                    team=player["team"],
                    team_short_name=team_id_to_short_name.get(player["team"], "UNK"),
                    position=player["element_type"],
                    cost=self.safe_float(player.get("now_cost", 0)) / 10.0,
                    score=score,
                    form=components["form"],
                    predicted_points=components["predicted_points"],
                    fixture_difficulty=team_next_diff.get(player["team"], 3),
                    value_per_m=components["value_per_m"],
                    rotation_security=components["rotation_security"]
                )
                candidates.append(candidate)
            except Exception:
                continue
        
        # Sort by score (descending) then by cost (ascending)
        candidates.sort(key=lambda x: (-x.score, x.cost))
        return candidates

class FPLSquadBuilder:
    """Builds optimal FPL squads following rules"""
    
    def __init__(self, budget: float = 100.0, max_per_team: int = 3):
        self.budget = budget
        self.max_per_team = max_per_team
        self.position_requirements = {1: 2, 2: 5, 3: 5, 4: 3}  # GK, DEF, MID, FWD
    
    def select_squad(self, candidates: List[PlayerPick]) -> Tuple[List[PlayerPick], List[PlayerPick]]:
        """Select 15-player squad following FPL rules"""
        selected = []
        team_counts = {}
        spent = 0.0
        
        # First pass: Fill minimum requirements per position
        for position in [1, 2, 3, 4]:
            needed = self.position_requirements[position]
            position_candidates = [c for c in candidates if c.position == position]
            
            for candidate in position_candidates:
                if needed == 0:
                    break
                
                # Check constraints
                if team_counts.get(candidate.team, 0) >= self.max_per_team:
                    continue
                if spent + candidate.cost > self.budget:
                    continue
                
                selected.append(candidate)
                spent += candidate.cost
                team_counts[candidate.team] = team_counts.get(candidate.team, 0) + 1
                needed -= 1
        
        # Second pass: Fill any remaining positions with cheapest valid options
        for position in [1, 2, 3, 4]:
            current_count = sum(1 for s in selected if s.position == position)
            required_count = self.position_requirements[position]
            
            while current_count < required_count:
                position_candidates = [c for c in sorted(candidates, key=lambda x: x.cost) 
                                     if c.position == position and c not in selected]
                
                found = False
                for candidate in position_candidates:
                    if team_counts.get(candidate.team, 0) >= self.max_per_team:
                        continue
                    if spent + candidate.cost > self.budget:
                        continue
                    
                    selected.append(candidate)
                    spent += candidate.cost
                    team_counts[candidate.team] = team_counts.get(candidate.team, 0) + 1
                    current_count += 1
                    found = True
                    break
                
                if not found:
                    break
        
        # Select Best XI using optimal formation
        best_xi = self._select_best_xi(selected)
        bench = [p for p in selected if p not in best_xi]
        bench.sort(key=lambda x: -x.score)
        
        return best_xi, bench
    
    def _select_best_xi(self, squad: List[PlayerPick]) -> List[PlayerPick]:
        """Select best XI from 15-player squad"""
        xi = []
        by_position = {1: [], 2: [], 3: [], 4: []}
        
        # Group by position and sort by score
        for player in squad:
            by_position[player.position].append(player)
        
        for position in by_position:
            by_position[position].sort(key=lambda x: -x.score)
        
        # Try optimal formation (1-3-4-3)
        optimal_formation = {1: 1, 2: 3, 3: 4, 4: 3}
        
        for position, count in optimal_formation.items():
            available = by_position[position][:count]
            xi.extend(available)
        
        # If we don't have enough players for optimal formation, take best available
        if len(xi) < 11:
            all_available = []
            for player in squad:
                if player not in xi:
                    all_available.append(player)
            all_available.sort(key=lambda x: -x.score)
            xi.extend(all_available[:11-len(xi)])
        
        return xi[:11]

class FPLPredictor:
    """Main prediction engine"""
    
    def __init__(self, weights: Dict[str, float] = None):
        self.analyzer = FPLAnalyzer(weights)
        self.squad_builder = FPLSquadBuilder()
    
    def generate_predictions(self) -> Dict[str, Any]:
        """Generate complete FPL predictions"""
        try:
            # Fetch data
            bootstrap = self.analyzer.data_manager.fetch_bootstrap()
            fixtures = self.analyzer.data_manager.fetch_fixtures()

            # Get gameweek information
            from fpl_gameweek import get_current_gameweek_info
            gameweek_info = get_current_gameweek_info(bootstrap, fixtures)

            # Build team mappings
            team_id_to_name, team_id_to_short_name = self.analyzer.build_team_maps(bootstrap)

            # Calculate fixture difficulties
            team_next_diff = self.analyzer.compute_fixture_difficulty(fixtures)
            
            # Analyze players
            players = bootstrap.get("elements", [])
            candidates = self.analyzer.build_candidate_list(players, team_id_to_short_name, team_next_diff)
            
            # Build squad
            best_xi, bench = self.squad_builder.select_squad(candidates)
            
            # Select captain and vice-captain
            best_xi_sorted = sorted(best_xi, key=lambda x: -x.score)
            captain = best_xi_sorted[0] if best_xi_sorted else None
            vice_captain = best_xi_sorted[1] if len(best_xi_sorted) > 1 else None
            
            # Generate transfer recommendations
            selected_ids = {p.id for p in best_xi + bench}
            transfer_in = [c for c in candidates if c.id not in selected_ids][:5]
            transfer_out = sorted(best_xi + bench, key=lambda x: x.score)[:5]
            
            # Calculate total cost
            total_cost = sum(p.cost for p in best_xi + bench)
            
            return {
                "success": True,
                "gameweek_info": gameweek_info,
                "best_xi": best_xi,
                "bench": bench,
                "captain": captain,
                "vice_captain": vice_captain,
                "transfer_in": transfer_in[:3],
                "transfer_out": transfer_out[:3],
                "total_cost": total_cost,
                "remaining_budget": 100.0 - total_cost,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def format_predictions(self, predictions: Dict[str, Any]) -> str:
        """Format predictions for display"""
        if not predictions["success"]:
            return f"❌ Prediction failed: {predictions['error']}"
        
        output = []
        output.append("=== FPL AI Squad Suggestions ===")

        # Display gameweek information
        gw_info = predictions.get("gameweek_info", {})
        if gw_info and gw_info.get("target_gameweek"):
            from fpl_gameweek import format_gameweek_info
            gw_display = format_gameweek_info(gw_info)
            output.append(gw_display)

        output.append("")
        
        # Group Best XI by position
        xi_by_position = {1: [], 2: [], 3: [], 4: []}
        for player in predictions["best_xi"]:
            xi_by_position[player.position].append(player)
        
        # Format players with captain/vice-captain tags
        def format_player(p):
            suffix = ""
            if predictions["captain"] and p.id == predictions["captain"].id:
                suffix = " [C]"
            elif predictions["vice_captain"] and p.id == predictions["vice_captain"].id:
                suffix = " [VC]"
            return f"{p.web_name} ({p.team_short_name}){suffix}"
        
        # Display formation
        output.append("🥅 GK: " + ", ".join(format_player(p) for p in xi_by_position[1]))
        output.append("🛡️  DEF: " + ", ".join(format_player(p) for p in xi_by_position[2]))
        output.append("⚽ MID: " + ", ".join(format_player(p) for p in xi_by_position[3]))
        output.append("🏃 FWD: " + ", ".join(format_player(p) for p in xi_by_position[4]))
        output.append("")
        
        # Bench
        output.append("���� Bench: " + ", ".join(format_player(p) for p in predictions["bench"]))
        output.append("")
        
        # Transfer suggestions
        output.append("📈 Top Transfer Targets:")
        output.append("IN → " + ", ".join(f"{p.web_name} ({p.team_short_name})" for p in predictions["transfer_in"]))
        output.append("OUT → " + ", ".join(f"{p.web_name} ({p.team_short_name})" for p in predictions["transfer_out"]))
        output.append("")
        
        # Budget info
        output.append(f"💰 Total Cost: £{predictions['total_cost']:.1f}m")
        output.append(f"💵 Remaining: £{predictions['remaining_budget']:.1f}m")
        output.append("")
        
        # Timestamp
        output.append(f"🕒 Generated: {predictions['timestamp']}")
        
        return "\n".join(output)

# Export main classes for use in other modules
__all__ = ['FPLPredictor', 'FPLAnalyzer', 'FPLSquadBuilder', 'FPLDataManager', 'PlayerPick']
