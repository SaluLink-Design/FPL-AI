#!/usr/bin/env python3
"""
FPL Gameweek Information Module
Provides clear gameweek detection and status information
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os

def get_current_gameweek_info(bootstrap: Dict[str, Any], fixtures: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Get detailed information about the current and next gameweek
    """
    events = bootstrap.get("events", [])
    
    # Find current gameweek
    current_gw = None
    next_gw = None
    
    for event in events:
        if event.get("is_current", False):
            current_gw = event
        elif event.get("is_next", False):
            next_gw = event
    
    # If no current/next found, find by deadline
    if not current_gw and not next_gw:
        now = datetime.now()
        for event in events:
            if event.get("finished", False):
                continue
            deadline = event.get("deadline_time")
            if deadline:
                try:
                    deadline_dt = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
                    if deadline_dt > now:
                        next_gw = event
                        break
                except:
                    continue
    
    # Determine what we're predicting for - prioritize current gameweek
    # If there's a current gameweek that hasn't finished, predict for that
    # Otherwise predict for next gameweek
    # Skip finished gameweeks even if marked as current (API inconsistency fix)
    if current_gw and not current_gw.get("finished", False):
        target_gw = current_gw
        prediction_type = "Current Gameweek"
    elif next_gw:
        target_gw = next_gw
        prediction_type = "Next Gameweek"
    else:
        target_gw = None
        prediction_type = "Upcoming Gameweek"

    # Get fixture information for target gameweek
    gw_number = target_gw["id"] if target_gw else None

    # Count fixtures in target gameweek
    gw_fixtures = []
    if gw_number:
        gw_fixtures = [fx for fx in fixtures if fx.get("event") == gw_number]
    
    return {
        "current_gameweek": current_gw,
        "next_gameweek": next_gw,
        "target_gameweek": target_gw,
        "target_gw_number": gw_number,
        "prediction_type": prediction_type,
        "fixtures_in_gw": len(gw_fixtures),
        "total_fixtures": len(fixtures),
        "season_progress": f"{len([e for e in events if e.get('finished', False)])}/{len(events)}"
    }

def format_gameweek_info(gw_info: Dict[str, Any]) -> str:
    """Format gameweek information for display"""
    if not gw_info["target_gameweek"]:
        return "🔄 Gameweek: Unable to determine current gameweek"
    
    gw = gw_info["target_gameweek"]
    lines = []
    
    lines.append(f"🎯 {gw_info['prediction_type']}: Gameweek {gw['id']}")
    lines.append(f"📅 Deadline: {gw.get('deadline_time', 'TBD')}")
    
    if gw_info['fixtures_in_gw'] > 0:
        lines.append(f"⚽ Fixtures: {gw_info['fixtures_in_gw']} matches")
    
    lines.append(f"📊 Season Progress: {gw_info['season_progress']} gameweeks")
    
    return " | ".join(lines)

# Test function to verify API response structure
def test_gameweek_detection():
    """Test function to examine actual API data structure"""
    try:
        from fpl_core import FPLDataManager
        
        data_manager = FPLDataManager()
        bootstrap = data_manager.fetch_bootstrap()
        fixtures = data_manager.fetch_fixtures()
        
        gw_info = get_current_gameweek_info(bootstrap, fixtures)
        formatted = format_gameweek_info(gw_info)
        
        print("=== Gameweek Detection Test ===")
        print(formatted)
        print()
        
        # Show some raw data for verification
        events = bootstrap.get("events", [])[:5]  # First 5 gameweeks
        print("Sample events data:")
        for event in events:
            status = []
            if event.get("is_current"): status.append("CURRENT")
            if event.get("is_next"): status.append("NEXT")
            if event.get("finished"): status.append("FINISHED")
            
            print(f"  GW{event['id']}: {event.get('name', 'N/A')} - {', '.join(status) if status else 'PENDING'}")
        
        return gw_info
        
    except Exception as e:
        print(f"Test failed: {e}")
        return None

if __name__ == "__main__":
    test_gameweek_detection()
