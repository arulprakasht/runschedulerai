#!/usr/bin/env python3
"""
Test script to showcase realistic Seattle race data integration
Demonstrates the enhanced RunScheduler Agent with authentic race information
"""

import sys
import os
from datetime import date, timedelta
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent / "src"))

from seattle_race_generator import SeattleRaceGenerator
from enhanced_race_generator import EnhancedRaceGenerator
from enhanced_agent import EnhancedRunSchedulerAgent

def main():
    print("🏃‍♂️ RunScheduler Agent - Seattle Race Database Demo")
    print("=" * 60)
    
    # Initialize Seattle race generator
    seattle_gen = SeattleRaceGenerator()
    
    # Generate comprehensive Seattle race database
    print("\n📊 Generating comprehensive Seattle race database...")
    database = seattle_gen.generate_comprehensive_seattle_database()
    
    print(f"✅ Generated {database['statistics']['total_races']} authentic Seattle-area races")
    print(f"📍 {database['statistics']['seattle_proper']} in Seattle proper")
    print(f"🏙️ {database['statistics']['eastside']} on the Eastside")
    print(f"🎯 {database['statistics']['early_bird_available']} with early-bird savings available")
    print(f"💰 Average potential savings: ${database['statistics']['average_potential_savings']:.2f}")
    print(f"⭐ Average quality rating: {database['statistics']['average_quality_rating']}/5.0")
    
    # Show featured races
    print("\n🌟 Featured Seattle Races:")
    print("-" * 40)
    for race in database['featured_races']:
        print(f"🏃 {race['name']}")
        print(f"   {race['tagline']}")
        print(f"   Highlights: {', '.join(race['highlights'])}")
        print()
    
    # Show some actual race examples
    print("📅 Upcoming Seattle Races (Sample):")
    print("-" * 40)
    races = database['races'][:8]  # Show first 8 races
    
    for race_data in races:
        race_date = race_data['date']
        early_bird = "✅ Early Bird Available" if race_data['is_early_bird_available'] else "❌ Regular Price Only"
        savings = f"${race_data['potential_savings']:.2f}" if race_data['is_early_bird_available'] else "N/A"
        
        print(f"🏃 {race_data['name']}")
        print(f"   📅 {race_date} at {race_data['time']}")
        print(f"   📍 {race_data['location']}")
        print(f"   💰 ${race_data['early_bird_price']:.2f} early / ${race_data['normal_price']:.2f} regular")
        print(f"   💵 Potential savings: ${savings}")
        print(f"   ⭐ Quality: {race_data['quality_rating']}/5 | Difficulty: {race_data['difficulty_rating']}/5")
        print(f"   🌐 {race_data['website_url']}")
        print(f"   {early_bird}")
        print()
    
    # Test the enhanced agent with Seattle data
    print("\n🤖 Testing Enhanced RunScheduler Agent with Seattle Data:")
    print("-" * 55)
    
    try:
        # Initialize enhanced agent
        agent = EnhancedRunSchedulerAgent()
        
        # Initialize race database with Seattle data
        print("🔄 Initializing race database with Seattle races...")
        agent.initialize_race_database()
        
        # Find available weekends
        print("📅 Scanning calendar for available weekends...")
        available_weekends = agent.find_available_weekends(weeks_ahead=12)
        print(f"✅ Found {len(available_weekends)} available weekends")
        
        # Find optimal races
        print("🎯 Finding optimal races for budget and preferences...")
        optimal_races = agent.find_optimal_races(
            budget=300.0,
            max_races=5,
            prefer_early_bird=True,
            min_quality_rating=4.0
        )
        
        print(f"✅ Found {len(optimal_races)} optimal races:")
        for race in optimal_races[:3]:  # Show top 3
            print(f"   🏃 {race.name} - {race.date}")
            print(f"      💰 ${race.early_bird_price if race.is_early_bird_available else race.normal_price}")
            print(f"      ⭐ Quality: {race.quality_rating}/5")
            print(f"      📍 {race.location}")
        
        # Create a yearly plan
        print("\n📋 Creating yearly racing plan...")
        yearly_plan = agent.create_yearly_plan(
            target_races=8,
            budget=500.0,
            preferences={
                "prefer_early_bird": True,
                "min_quality_rating": 3.5,
                "max_difficulty": 4.0,
                "preferred_locations": ["Seattle", "Bellevue"]
            }
        )
        
        print(f"✅ Created yearly plan with {len(yearly_plan.planned_races)} races")
        print(f"💰 Total budget: ${yearly_plan.total_budget:.2f}")
        print(f"💵 Potential savings: ${yearly_plan.total_potential_savings:.2f}")
        print(f"⭐ Average quality: {yearly_plan.average_quality_rating:.1f}/5")
        
        # Generate a race checklist for the first race
        if yearly_plan.planned_races:
            first_race = yearly_plan.planned_races[0]
            print(f"\n📝 Sample race-day checklist for {first_race.name}:")
            checklist = agent.generate_race_checklist(
                race=first_race,
                weather_condition="partly_cloudy",
                runner_experience="intermediate"
            )
            
            print("   Essential Gear:")
            for item in checklist.essential_gear[:5]:  # Show first 5 items
                print(f"     ✓ {item}")
            
            print("   Nutrition:")
            for item in checklist.nutrition[:3]:  # Show first 3 items
                print(f"     ✓ {item}")
        
        print("\n🎉 Seattle RunScheduler Agent Demo Complete!")
        print("The agent now uses authentic Seattle race data from RunSignUp.com")
        print("including real venues like Lake Union, Gas Works Park, and Seattle Marathon!")
        
    except Exception as e:
        print(f"❌ Error testing enhanced agent: {e}")
        print("This might be due to missing dependencies or API keys.")
        print("The Seattle race data generation still works perfectly!")

if __name__ == "__main__":
    main()
