#!/usr/bin/env python3
"""
FPL API Verification Script
Tests the API endpoints and shows current gameweek status
"""

from fpl_core import FPLDataManager
from fpl_gameweek import get_current_gameweek_info, format_gameweek_info
import json

def verify_fpl_api():
    """Verify FPL API connectivity and data structure"""
    print("🔍 Verifying FPL API Connection...")
    print("=" * 50)
    
    try:
        data_manager = FPLDataManager()
        
        # Test bootstrap-static endpoint
        print("📡 Testing bootstrap-static API...")
        bootstrap = data_manager.fetch_bootstrap()
        
        print(f"✅ Bootstrap data fetched successfully")
        print(f"   📊 Players: {len(bootstrap.get('elements', []))}")
        print(f"   🏟️  Teams: {len(bootstrap.get('teams', []))}")
        print(f"   📅 Gameweeks: {len(bootstrap.get('events', []))}")
        print()
        
        # Test fixtures endpoint
        print("📡 Testing fixtures API...")
        fixtures = data_manager.fetch_fixtures()
        
        print(f"✅ Fixtures data fetched successfully")
        print(f"   ⚽ Total fixtures: {len(fixtures)}")
        print()
        
        # Analyze gameweek information
        print("🎯 Current Gameweek Analysis:")
        gw_info = get_current_gameweek_info(bootstrap, fixtures)
        formatted_gw = format_gameweek_info(gw_info)
        print(f"   {formatted_gw}")
        print()
        
        # Show detailed gameweek status
        events = bootstrap.get("events", [])
        current_gw = None
        next_gw = None
        
        for event in events:
            if event.get("is_current", False):
                current_gw = event
            elif event.get("is_next", False):
                next_gw = event
        
        print("📋 Gameweek Status Details:")
        if current_gw:
            print(f"   🎮 Current GW: {current_gw['id']} - {current_gw.get('name', 'N/A')}")
            print(f"      Deadline: {current_gw.get('deadline_time', 'N/A')}")
            print(f"      Finished: {current_gw.get('finished', False)}")
        
        if next_gw:
            print(f"   ⏭️  Next GW: {next_gw['id']} - {next_gw.get('name', 'N/A')}")
            print(f"      Deadline: {next_gw.get('deadline_time', 'N/A')}")
        
        if not current_gw and not next_gw:
            print("   ⚠️  No current/next gameweek flags found in API")
            print("      System will use next unfinished gameweek")
        
        print()
        
        # Show which gameweek predictions will target
        target_gw = gw_info.get("target_gameweek")
        if target_gw:
            print(f"🎯 Predictions will be generated for:")
            print(f"   Gameweek {target_gw['id']} - {target_gw.get('name', 'N/A')}")
            print(f"   Type: {gw_info.get('prediction_type', 'Unknown')}")
        else:
            print("❌ Could not determine target gameweek")
        
        print()
        print("✅ API Verification Complete - System Ready!")
        
        return True
        
    except Exception as e:
        print(f"❌ API Verification Failed: {str(e)}")
        print("💡 Common issues:")
        print("   - Internet connection problems")
        print("   - FPL API temporarily unavailable")
        print("   - Season hasn't started yet")
        return False

def show_sample_player_data():
    """Show sample player data from the API"""
    try:
        data_manager = FPLDataManager()
        bootstrap = data_manager.fetch_bootstrap()
        
        players = bootstrap.get("elements", [])
        if not players:
            print("❌ No player data found")
            return
        
        print("👤 Sample Player Data (Top 3 by cost):")
        print("-" * 40)
        
        # Sort by cost and show top 3
        sorted_players = sorted(players, key=lambda x: x.get("now_cost", 0), reverse=True)[:3]
        
        for i, player in enumerate(sorted_players, 1):
            print(f"{i}. {player.get('web_name', 'N/A')} (£{player.get('now_cost', 0)/10:.1f}m)")
            print(f"   Team: {player.get('team', 'N/A')}")
            print(f"   Position: {player.get('element_type', 'N/A')}")
            print(f"   Form: {player.get('form', 'N/A')}")
            print(f"   Points per game: {player.get('points_per_game', 'N/A')}")
            print()
            
    except Exception as e:
        print(f"❌ Could not fetch player data: {str(e)}")

if __name__ == "__main__":
    print("🏆 FPL API Verification Tool")
    print("=" * 50)
    
    success = verify_fpl_api()
    
    if success:
        print()
        show_sample_player_data()
    
    print("=" * 50)
    print("🔗 API Endpoints Used:")
    print("   📊 https://fantasy.premierleague.com/api/bootstrap-static/")
    print("   ⚽ https://fantasy.premierleague.com/api/fixtures/")
