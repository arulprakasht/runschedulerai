#!/usr/bin/env python3
"""
Test script for Enhanced RunScheduler Agent
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.enhanced_models import Race, Run, UserPreferences, WeatherCondition
    from src.enhanced_race_generator import EnhancedRaceGenerator
    from src.analyzer import RunSchedulerAnalyzer
    from src.checklist_generator import RaceDayChecklistGenerator
    from src.enhanced_agent import EnhancedRunSchedulerAgent
    
    print("✅ All enhanced imports successful!")
    
    # Test enhanced functionality
    print("\n🧪 Testing Enhanced RunScheduler Agent...")
    
    # Create enhanced agent
    agent = EnhancedRunSchedulerAgent()
    print("✅ Enhanced agent created successfully!")
    
    # Test race database generation
    race_data = agent.initialize_race_database(force_refresh=True)
    print(f"✅ Generated {len(agent.races)} races with cost and quality data!")
    
    # Test early bird opportunities
    opportunities = agent.find_early_bird_opportunities(30)
    print(f"✅ Found {len(opportunities)} early bird opportunities!")
    
    # Test yearly plan creation
    yearly_plan = agent.create_yearly_plan(budget=400.0, target_races=5)
    print(f"✅ Created yearly plan with {yearly_plan.target_races} races!")
    
    # Test checklist generation
    if agent.races:
        checklist = agent.generate_race_checklist(agent.races[0].id, WeatherCondition.SUNNY)
        print(f"✅ Generated race checklist with {len(checklist.gear_items)} gear items!")
    
    # Display summary
    agent.display_yearly_plan_summary()
    
    print("\n🎉 All enhanced tests passed! RunScheduler Agent is ready for cost-efficient race planning.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
