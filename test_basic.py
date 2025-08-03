#!/usr/bin/env python3
"""
Basic test script to verify RunScheduler Agent works
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.models import Run, RunPlan, UserPreferences, RunStatus, RunType
    from src.run_scheduler import RunSchedulerAgent
    print("✅ All imports successful!")
    
    # Test basic functionality
    print("🧪 Testing basic functionality...")
    
    # Create agent
    agent = RunSchedulerAgent()
    print("✅ Agent created successfully!")
    
    # Set preferences
    preferences = UserPreferences(
        preferred_run_times=["07:00", "18:00"],
        preferred_days=["monday", "wednesday", "friday"],
        max_distance=15.0,
        min_distance=5.0,
        location_preferences=["Test Park"]
    )
    agent.set_user_preferences(preferences)
    print("✅ Preferences set successfully!")
    
    # Create a simple plan
    plan = agent.create_run_plan(target_runs=3)
    print(f"✅ Plan created with {len(plan.runs)} runs!")
    
    # Display summary
    agent.display_plan_summary()
    
    print("\n🎉 All tests passed! RunScheduler Agent is working correctly.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
