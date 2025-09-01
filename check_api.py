#!/usr/bin/env python3
"""Check current FPL API status"""

import urllib.request
import json
from datetime import datetime

def check_fpl_api():
    try:
        # Fetch bootstrap data
        req = urllib.request.Request("https://fantasy.premierleague.com/api/bootstrap-static/")
        req.add_header('User-Agent', 'FPL-Debug/1.0')
        
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        events = data.get("events", [])
        
        print("=== LIVE FPL API STATUS ===")
        print(f"Fetched at: {datetime.now().isoformat()}")
        print(f"Total gameweeks: {len(events)}")
        print()
        
        # Check first 6 gameweeks
        for event in events[:6]:
            gw_id = event.get("id", "N/A")
            name = event.get("name", "N/A")
            finished = event.get("finished", False)
            is_current = event.get("is_current", False)
            is_next = event.get("is_next", False)
            deadline = event.get("deadline_time", "N/A")
            
            status = []
            if finished: status.append("FINISHED")
            if is_current: status.append("CURRENT")
            if is_next: status.append("NEXT")
            if not status: status.append("PENDING")
            
            print(f"GW{gw_id}: {name}")
            print(f"  API Status: {', '.join(status)}")
            print(f"  Deadline: {deadline}")
            print(f"  Finished: {finished}")
            print()
        
        # Count finished
        finished_count = sum(1 for e in events if e.get("finished", False))
        print(f"Finished gameweeks: {finished_count}/{len(events)}")
        
        # Show what our logic would pick
        current_gw = None
        next_gw = None
        
        for event in events:
            if event.get("is_current", False):
                current_gw = event
            elif event.get("is_next", False):
                next_gw = event
        
        print()
        print("=== OUR DETECTION LOGIC ===")
        if current_gw:
            print(f"Would target: GW{current_gw['id']} (Current)")
        elif next_gw:
            print(f"Would target: GW{next_gw['id']} (Next)")
        else:
            print("No current/next gameweek found")
            
    except Exception as e:
        print(f"Error checking API: {e}")

if __name__ == "__main__":
    check_fpl_api()
