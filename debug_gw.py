#!/usr/bin/env python3
"""Debug gameweek status"""

try:
    from fpl_core import FPLDataManager
    from fpl_gameweek import get_current_gameweek_info
    
    # Fetch data
    data_manager = FPLDataManager()
    bootstrap = data_manager.fetch_bootstrap()
    fixtures = data_manager.fetch_fixtures()
    
    # Get events
    events = bootstrap.get("events", [])
    
    print("=== GAMEWEEK STATUS DEBUG ===")
    print(f"Total events: {len(events)}")
    print()
    
    # Check first 5 gameweeks
    for i, event in enumerate(events[:5]):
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
        print(f"  Status: {', '.join(status)}")
        print(f"  Deadline: {deadline}")
        print(f"  Finished: {finished}")
        print()
    
    # Check gameweek info logic
    gw_info = get_current_gameweek_info(bootstrap, fixtures)
    target_gw = gw_info.get("target_gameweek")
    
    print("=== DETECTION RESULT ===")
    if target_gw:
        print(f"Target GW: {target_gw['id']}")
        print(f"Prediction Type: {gw_info.get('prediction_type')}")
    else:
        print("No target gameweek found!")
    
    # Count finished gameweeks
    finished_count = sum(1 for e in events if e.get("finished", False))
    print(f"Finished gameweeks: {finished_count}/{len(events)}")
    
except Exception as e:
    print(f"Error: {e}")
