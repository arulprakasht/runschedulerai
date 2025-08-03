"""
Enhanced RunScheduler Agent - Cost-efficient, performance-optimized yearly race planning
Help users build a cost-efficient, performance-optimized yearly race plan using historical data, race quality, and seasonal trends.
"""
import os
import json
import csv
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any, Tuple
from dotenv import load_dotenv

from .enhanced_models import (
    Race, Run, RaceResult, YearlyPlan, UserPreferences, 
    PerformanceAnalytics, RaceChecklist, WeatherCondition,
    RunStatus, RunType
)
from .enhanced_race_generator import EnhancedRaceGenerator
from .analyzer import RunSchedulerAnalyzer
from .checklist_generator import RaceDayChecklistGenerator
from .calendar_service import CalendarService


class EnhancedRunSchedulerAgent:
    """
    Enhanced RunScheduler Agent with cost optimization and performance tracking
    
    Core mission: Help users build a cost-efficient, performance-optimized yearly race plan 
    using historical data, race quality, and seasonal trends.
    """
    
    def __init__(self, config_file: str = '.env'):
        """Initialize the Enhanced RunScheduler Agent"""
        load_dotenv(config_file)
        
        # Initialize components
        self.race_generator = EnhancedRaceGenerator()
        self.analyzer = RunSchedulerAnalyzer()
        self.checklist_generator = RaceDayChecklistGenerator()
        self.calendar_service = CalendarService()
        
        # Data storage
        self.races: List[Race] = []
        self.runs: List[Run] = []
        self.race_results: List[RaceResult] = []
        self.user_preferences = UserPreferences()
        self.current_yearly_plan: Optional[YearlyPlan] = None
        
        # File paths for data persistence
        self.races_file = "races_database.json"
        self.results_file = "race_results.csv"
        self.plans_file = "yearly_plans.json"
        
        # Load existing data
        self._load_data()
        
        print("🏃‍♂️ Enhanced RunScheduler Agent initialized!")
        print("💡 Mission: Build cost-efficient, performance-optimized yearly race plans")
    
    def _load_data(self):
        """Load existing race and results data"""
        try:
            # Load races database
            if os.path.exists(self.races_file):
                with open(self.races_file, 'r') as f:
                    races_data = json.load(f)
                    self.races = [Race(**race) for race in races_data.get('races', [])]
                print(f"📂 Loaded {len(self.races)} races from database")
            
            # Load race results
            if os.path.exists(self.results_file):
                with open(self.results_file, 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        result = RaceResult(
                            race_id=row['race_id'],
                            run_id=row['run_id'],
                            race_name=row['race_name'],
                            race_date=datetime.strptime(row['race_date'], '%Y-%m-%d').date(),
                            finish_time=row['finish_time'],
                            pace=row['pace'],
                            weather=WeatherCondition(row['weather']),
                            personal_notes=row['personal_notes'],
                            cost_paid=float(row['cost_paid']),
                            early_bird_registered=row['early_bird_registered'].lower() == 'true',
                            satisfaction_rating=float(row['satisfaction_rating'])
                        )
                        self.race_results.append(result)
                print(f"📊 Loaded {len(self.race_results)} race results")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not load existing data: {e}")
    
    def initialize_race_database(self, force_refresh: bool = False) -> Dict[str, Any]:
        """Initialize or refresh the race database with cost and quality data"""
        if not self.races or force_refresh:
            print("🎲 Generating comprehensive race database...")
            
            # Generate comprehensive race database
            race_data = self.race_generator.generate_comprehensive_race_database()
            self.races = [Race(**race) for race in race_data['races']]
            
            # Save to file
            with open(self.races_file, 'w') as f:
                json.dump(race_data, f, indent=2, default=str)
            
            print(f"✅ Generated {len(self.races)} races with cost and quality data")
            return race_data
        
        return {"races": [race.dict() for race in self.races]}
    
    def scan_calendar_for_weekends(self, months_ahead: int = 12) -> List[date]:
        """Scan calendar for available weekends (mockable)"""
        print(f"📅 Scanning calendar for available weekends ({months_ahead} months ahead)...")
        
        available_weekends = []
        current_date = date.today()
        end_date = current_date + timedelta(days=months_ahead * 30)
        
        # Mock calendar scanning - in real implementation, this would use Google Calendar API
        while current_date <= end_date:
            # Check if it's a weekend
            if current_date.weekday() >= 5:  # Saturday or Sunday
                # Mock availability check (80% chance of being available)
                mock_availability = self.calendar_service.check_availability(
                    datetime.combine(current_date, datetime.min.time()),
                    datetime.combine(current_date, datetime.max.time())
                )
                
                if mock_availability.is_available:
                    available_weekends.append(current_date)
            
            current_date += timedelta(days=1)
        
        print(f"✅ Found {len(available_weekends)} available weekends")
        return available_weekends
    
    def find_optimal_races(self, available_weekends: List[date], 
                          budget: float = 500.0, target_races: int = 6) -> List[Race]:
        """Find optimal races matching available weekends and budget constraints"""
        print(f"🔍 Finding optimal races for budget ${budget} and {target_races} target races...")
        
        # Filter races by available dates
        weekend_races = [
            race for race in self.races 
            if race.date in available_weekends
        ]
        
        # Apply budget and quality filters
        affordable_races = self.race_generator.filter_races_by_budget(
            weekend_races, budget / target_races, prefer_early_bird=True
        )
        
        quality_races = self.race_generator.filter_races_by_quality(
            affordable_races, 
            min_quality=self.user_preferences.min_race_quality,
            max_difficulty=self.user_preferences.preferred_race_difficulty
        )
        
        # Prioritize early bird opportunities
        early_bird_races = self.race_generator.find_early_bird_opportunities(quality_races, 60)
        
        # Sort by value (quality/price ratio and potential savings)
        def race_value_score(race):
            price = race.early_bird_price if race.is_early_bird_available else race.normal_price
            value_score = (race.quality_rating / price) * 100
            if race.is_early_bird_available:
                value_score += race.potential_savings
            return value_score
        
        optimal_races = sorted(quality_races, key=race_value_score, reverse=True)[:target_races * 2]
        
        print(f"✅ Found {len(optimal_races)} optimal race candidates")
        return optimal_races
    
    def create_yearly_plan(self, year: int = None, budget: float = 500.0, 
                          target_races: int = 6) -> YearlyPlan:
        """Create a cost-efficient, performance-optimized yearly race plan"""
        if year is None:
            year = date.today().year
        
        print(f"🎯 Creating yearly plan for {year} (Budget: ${budget}, Target: {target_races} races)")
        
        # Scan calendar for available weekends
        available_weekends = self.scan_calendar_for_weekends(12)
        
        # Find optimal races
        optimal_races = self.find_optimal_races(available_weekends, budget, target_races)
        
        # Create yearly plan
        yearly_plan = YearlyPlan(
            user_id="default_user",
            year=year,
            target_races=target_races,
            budget_limit=budget,
            planned_races=[race.id for race in optimal_races[:target_races]],
            min_quality_rating=self.user_preferences.min_race_quality,
            max_difficulty_rating=self.user_preferences.preferred_race_difficulty
        )
        
        # Calculate budget allocation and savings
        selected_races = optimal_races[:target_races]
        total_cost = sum([
            race.early_bird_price if race.is_early_bird_available else race.normal_price 
            for race in selected_races
        ])
        total_savings = sum([race.potential_savings for race in selected_races if race.is_early_bird_available])
        
        yearly_plan.total_budget_allocated = total_cost
        yearly_plan.total_early_bird_savings = total_savings
        
        self.current_yearly_plan = yearly_plan
        
        # Save plan
        self._save_yearly_plan(yearly_plan)
        
        print(f"✅ Created yearly plan with {len(selected_races)} races")
        print(f"💰 Total cost: ${total_cost:.2f} (Potential savings: ${total_savings:.2f})")
        
        return yearly_plan
    
    def register_for_race(self, race_id: str, use_early_bird: bool = True) -> Dict[str, Any]:
        """Register for a race and track cost savings"""
        race = next((r for r in self.races if r.id == race_id), None)
        if not race:
            return {"success": False, "error": "Race not found"}
        
        # Determine registration cost
        if use_early_bird and race.is_early_bird_available:
            cost = race.early_bird_price
            early_bird = True
            savings = race.potential_savings
        else:
            cost = race.normal_price
            early_bird = False
            savings = 0
        
        # Create run record
        run = Run(
            id=f"run_{len(self.runs) + 1:03d}",
            name=race.name,
            date=race.date,
            time=race.time,
            distance=race.distance,
            location=race.location,
            run_type=RunType.RACE,
            status=RunStatus.REGISTERED,
            race_id=race.id,
            cost_paid=cost,
            early_bird_registered=early_bird
        )
        
        self.runs.append(run)
        
        print(f"✅ Registered for {race.name}")
        print(f"💰 Cost: ${cost:.2f} {'(Early Bird)' if early_bird else ''}")
        if savings > 0:
            print(f"💵 Savings: ${savings:.2f}")
        
        return {
            "success": True,
            "race_name": race.name,
            "cost": cost,
            "early_bird": early_bird,
            "savings": savings,
            "registration_url": race.registration_url
        }
    
    def log_race_result(self, run_id: str, finish_time: str, weather: WeatherCondition,
                       personal_notes: str, satisfaction_rating: float) -> bool:
        """Log race results with comprehensive tracking"""
        run = next((r for r in self.runs if r.id == run_id), None)
        if not run or run.run_type != RunType.RACE:
            print(f"❌ Run {run_id} not found or not a race")
            return False
        
        # Update run with results
        run.actual_finish_time = finish_time
        run.actual_pace = run.calculate_pace()
        run.weather_condition = weather
        run.personal_notes = personal_notes
        run.satisfaction_rating = satisfaction_rating
        run.status = RunStatus.COMPLETED
        run.completed_at = datetime.now()
        
        # Create detailed race result record
        race_result = RaceResult(
            race_id=run.race_id,
            run_id=run.id,
            race_name=run.name,
            race_date=run.date,
            finish_time=finish_time,
            pace=run.actual_pace or "N/A",
            weather=weather,
            personal_notes=personal_notes,
            cost_paid=run.cost_paid or 0.0,
            early_bird_registered=run.early_bird_registered,
            satisfaction_rating=satisfaction_rating
        )
        
        self.race_results.append(race_result)
        
        # Save to CSV
        self._save_race_result(race_result)
        
        print(f"🏆 Logged results for {run.name}")
        print(f"⏱️ Time: {finish_time} (Pace: {run.actual_pace or 'N/A'})")
        print(f"⭐ Satisfaction: {satisfaction_rating}/5.0")
        
        return True
    
    def generate_race_checklist(self, race_id: str, weather_forecast: WeatherCondition = None) -> RaceChecklist:
        """Generate comprehensive race-day checklist"""
        race = next((r for r in self.races if r.id == race_id), None)
        if not race:
            raise ValueError(f"Race {race_id} not found")
        
        print(f"📋 Generating race checklist for {race.name}")
        
        checklist = self.checklist_generator.generate_checklist(
            race, weather_forecast, self.user_preferences.dict()
        )
        
        return checklist
    
    def analyze_performance_and_costs(self) -> PerformanceAnalytics:
        """Generate comprehensive performance and cost analysis"""
        print("📊 Analyzing performance trends and cost efficiency...")
        
        # Load data into analyzer
        self.analyzer.load_data(self.races, self.runs, self.race_results)
        
        # Generate comprehensive analytics
        analytics = self.analyzer.generate_comprehensive_analytics("default_user")
        
        return analytics
    
    def get_next_year_recommendations(self, budget: float = 500.0) -> Dict[str, Any]:
        """Get AI-powered recommendations for next year's racing plan"""
        print("🤖 Generating next year recommendations...")
        
        # Load data into analyzer
        self.analyzer.load_data(self.races, self.runs, self.race_results)
        
        # Generate recommendations
        recommendations = self.analyzer.generate_next_year_recommendations(budget, 6)
        
        return recommendations
    
    def find_early_bird_opportunities(self, days_ahead: int = 30) -> List[Race]:
        """Find races with early bird deadlines approaching"""
        print(f"🚨 Finding early bird opportunities (next {days_ahead} days)...")
        
        opportunities = self.race_generator.find_early_bird_opportunities(self.races, days_ahead)
        
        print(f"💰 Found {len(opportunities)} early bird opportunities")
        for race in opportunities[:5]:  # Show top 5
            print(f"   • {race.name} - Save ${race.potential_savings:.2f} (Deadline: {race.early_bird_deadline})")
        
        return opportunities
    
    def get_cost_savings_summary(self) -> Dict[str, Any]:
        """Get comprehensive cost savings summary"""
        self.analyzer.load_data(self.races, self.runs, self.race_results)
        cost_analysis = self.analyzer.calculate_cost_savings()
        
        # Add potential future savings
        early_bird_opportunities = self.find_early_bird_opportunities(60)
        potential_future_savings = sum([race.potential_savings for race in early_bird_opportunities])
        
        cost_analysis["potential_future_savings"] = potential_future_savings
        cost_analysis["early_bird_opportunities_count"] = len(early_bird_opportunities)
        
        return cost_analysis
    
    def _save_race_result(self, result: RaceResult):
        """Save race result to CSV file"""
        file_exists = os.path.exists(self.results_file)
        
        with open(self.results_file, 'a', newline='') as f:
            fieldnames = [
                'race_id', 'run_id', 'race_name', 'race_date', 'finish_time', 'pace',
                'weather', 'personal_notes', 'cost_paid', 'early_bird_registered',
                'satisfaction_rating', 'logged_at'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow({
                'race_id': result.race_id,
                'run_id': result.run_id,
                'race_name': result.race_name,
                'race_date': result.race_date.strftime('%Y-%m-%d'),
                'finish_time': result.finish_time,
                'pace': result.pace,
                'weather': result.weather.value,
                'personal_notes': result.personal_notes,
                'cost_paid': result.cost_paid,
                'early_bird_registered': result.early_bird_registered,
                'satisfaction_rating': result.satisfaction_rating,
                'logged_at': result.logged_at.isoformat()
            })
    
    def _save_yearly_plan(self, plan: YearlyPlan):
        """Save yearly plan to JSON file"""
        plans_data = []
        
        # Load existing plans
        if os.path.exists(self.plans_file):
            try:
                with open(self.plans_file, 'r') as f:
                    plans_data = json.load(f)
            except:
                plans_data = []
        
        # Add or update current plan
        plan_dict = plan.dict()
        plan_dict['created_at'] = plan_dict['created_at'].isoformat() if plan_dict['created_at'] else None
        plan_dict['updated_at'] = plan_dict['updated_at'].isoformat() if plan_dict['updated_at'] else None
        
        # Remove existing plan for same year
        plans_data = [p for p in plans_data if p.get('year') != plan.year]
        plans_data.append(plan_dict)
        
        # Save updated plans
        with open(self.plans_file, 'w') as f:
            json.dump(plans_data, f, indent=2, default=str)
    
    def display_yearly_plan_summary(self):
        """Display comprehensive yearly plan summary"""
        if not self.current_yearly_plan:
            print("❌ No current yearly plan available")
            return
        
        plan = self.current_yearly_plan
        selected_races = [race for race in self.races if race.id in plan.planned_races]
        
        print("\n" + "="*60)
        print("🎯 YEARLY RACE PLAN SUMMARY")
        print("="*60)
        print(f"Year: {plan.year}")
        print(f"Target Races: {plan.target_races}")
        print(f"Budget Limit: ${plan.budget_limit:.2f}")
        print(f"Allocated Budget: ${plan.total_budget_allocated:.2f}")
        print(f"Early Bird Savings: ${plan.total_early_bird_savings:.2f}")
        print(f"Budget Remaining: ${plan.budget_limit - plan.total_budget_allocated:.2f}")
        
        print(f"\n📅 SELECTED RACES ({len(selected_races)}):")
        for i, race in enumerate(selected_races, 1):
            cost = race.early_bird_price if race.is_early_bird_available else race.normal_price
            savings = f" (Save ${race.potential_savings:.2f})" if race.is_early_bird_available else ""
            print(f"{i}. {race.name}")
            print(f"   📅 {race.date} at {race.time}")
            print(f"   📍 {race.location}")
            print(f"   💰 ${cost:.2f}{savings}")
            print(f"   ⭐ Quality: {race.quality_rating}/5.0 | Difficulty: {race.difficulty_rating}/5.0")
            if race.is_early_bird_available:
                print(f"   🚨 Early Bird Deadline: {race.early_bird_deadline}")
            print()
        
        print("="*60)
    
    def export_plan_summary(self, format: str = "json") -> str:
        """Export yearly plan summary"""
        if not self.current_yearly_plan:
            return "No current plan to export"
        
        plan_data = {
            "yearly_plan": self.current_yearly_plan.dict(),
            "selected_races": [race.dict() for race in self.races if race.id in self.current_yearly_plan.planned_races],
            "cost_analysis": self.get_cost_savings_summary(),
            "exported_at": datetime.now().isoformat()
        }
        
        if format.lower() == "json":
            filename = f"yearly_plan_{self.current_yearly_plan.year}_{datetime.now().strftime('%Y%m%d')}.json"
            with open(filename, 'w') as f:
                json.dump(plan_data, f, indent=2, default=str)
            return filename
        
        return str(plan_data)


def main():
    """Demo of Enhanced RunScheduler Agent"""
    print("🚀 Enhanced RunScheduler Agent Demo")
    print("💡 Mission: Cost-efficient, performance-optimized yearly race planning")
    
    # Initialize agent
    agent = EnhancedRunSchedulerAgent()
    
    # Set user preferences for cost optimization
    preferences = UserPreferences(
        budget_per_race=75.0,
        prioritize_early_bird=True,
        min_race_quality=3.5,
        preferred_race_difficulty=3.0
    )
    agent.user_preferences = preferences
    
    # Initialize race database
    agent.initialize_race_database(force_refresh=True)
    
    # Create yearly plan
    yearly_plan = agent.create_yearly_plan(budget=450.0, target_races=6)
    
    # Display plan summary
    agent.display_yearly_plan_summary()
    
    # Show early bird opportunities
    opportunities = agent.find_early_bird_opportunities(30)
    
    # Show cost savings summary
    cost_summary = agent.get_cost_savings_summary()
    print(f"\n💰 Cost Analysis: {cost_summary}")
    
    # Generate next year recommendations
    recommendations = agent.get_next_year_recommendations(500.0)
    print(f"\n🤖 Next Year Recommendations: {recommendations}")
    
    print("\n🎉 Enhanced RunScheduler Agent demo completed!")


if __name__ == "__main__":
    main()
