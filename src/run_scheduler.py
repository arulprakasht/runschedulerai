"""
Main RunScheduler Agent application
"""
import os
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv

from .models import Run, RunPlan, UserPreferences, RunStatus, RunType
from .ai_planner import AIRunPlanner
from .calendar_service import CalendarService
from .race_data_generator import RaceDataGenerator
from .sheets_service import SheetsService


class RunSchedulerAgent:
    """Main RunScheduler Agent class"""
    
    def __init__(self, config_file: str = '.env'):
        """Initialize the RunScheduler Agent"""
        load_dotenv(config_file)
        
        self.ai_planner = AIRunPlanner()
        self.calendar_service = CalendarService()
        self.race_generator = RaceDataGenerator()
        self.sheets_service = SheetsService()
        
        # Default user preferences
        self.user_preferences = UserPreferences()
        self.current_plan: Optional[RunPlan] = None
        
        print("🏃‍♂️ RunScheduler Agent initialized!")
    
    def set_user_preferences(self, preferences: UserPreferences):
        """Set user preferences for run planning"""
        self.user_preferences = preferences
        print("✅ User preferences updated")
    
    def create_run_plan(self, target_runs: int = 10) -> RunPlan:
        """Create a new run plan using AI"""
        print(f"🤖 Creating AI-powered run plan for {target_runs} runs...")
        
        self.current_plan = self.ai_planner.create_run_plan(
            self.user_preferences, target_runs
        )
        
        print(f"✅ Created plan with {len(self.current_plan.runs)} runs")
        return self.current_plan
    
    def optimize_schedule(self) -> RunPlan:
        """Optimize the current run schedule based on calendar availability"""
        if not self.current_plan:
            raise ValueError("No current plan to optimize. Create a plan first.")
        
        print("📅 Optimizing schedule based on calendar availability...")
        self.current_plan = self.ai_planner.optimize_schedule(self.current_plan)
        
        print("✅ Schedule optimized")
        return self.current_plan
    
    def register_for_race(self, run_id: str) -> bool:
        """Register for a specific race"""
        if not self.current_plan:
            print("❌ No current plan available")
            return False
        
        run = self._find_run_by_id(run_id)
        if not run:
            print(f"❌ Run with ID {run_id} not found")
            return False
        
        if run.run_type != RunType.RACE:
            print(f"❌ Run {run_id} is not a race")
            return False
        
        # Simulate registration process
        run.status = RunStatus.REGISTERED
        run.updated_at = datetime.now()
        
        # Log to sheets
        self.sheets_service.update_run_status(run_id, RunStatus.REGISTERED)
        
        print(f"✅ Registered for race: {run.name}")
        if run.registration_url:
            print(f"🔗 Registration URL: {run.registration_url}")
        
        return True
    
    def complete_run(self, run_id: str, actual_distance: Optional[float] = None,
                    notes: Optional[str] = None) -> bool:
        """Mark a run as completed and log it"""
        if not self.current_plan:
            print("❌ No current plan available")
            return False
        
        run = self._find_run_by_id(run_id)
        if not run:
            print(f"❌ Run with ID {run_id} not found")
            return False
        
        # Update run details
        run.status = RunStatus.COMPLETED
        run.updated_at = datetime.now()
        
        if actual_distance:
            run.distance = actual_distance
        
        if notes:
            run.notes = f"{run.notes or ''} | Completion notes: {notes}"
        
        # Log to sheets
        self.sheets_service.update_run_status(run_id, RunStatus.COMPLETED)
        
        # Update plan progress
        self.current_plan.completed_runs = len([
            r for r in self.current_plan.runs if r.status == RunStatus.COMPLETED
        ])
        self.current_plan.updated_at = datetime.now()
        
        print(f"✅ Completed run: {run.name}")
        print(f"📊 Progress: {self.current_plan.completed_runs}/{self.current_plan.target_runs} runs")
        
        return True
    
    def log_all_runs(self) -> bool:
        """Log all runs in the current plan to Google Sheets"""
        if not self.current_plan:
            print("❌ No current plan to log")
            return False
        
        print("📝 Logging all runs to Google Sheets...")
        
        # Create sheet if needed
        if not self.sheets_service.spreadsheet_id:
            sheet_id = self.sheets_service.create_run_tracking_sheet()
            if sheet_id:
                print(f"📊 Created new tracking sheet: {sheet_id}")
        
        # Log all runs
        logged_count = self.sheets_service.log_multiple_runs(self.current_plan.runs)
        
        print(f"✅ Logged {logged_count} runs to Google Sheets")
        return logged_count > 0
    
    def get_upcoming_runs(self, days_ahead: int = 7) -> List[Run]:
        """Get upcoming runs in the next N days"""
        if not self.current_plan:
            return []
        
        today = date.today()
        cutoff_date = today + timedelta(days=days_ahead)
        
        upcoming = [
            run for run in self.current_plan.runs
            if today <= run.date <= cutoff_date and run.status in [RunStatus.PLANNED, RunStatus.REGISTERED]
        ]
        
        return sorted(upcoming, key=lambda x: x.date)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about runs"""
        stats = self.sheets_service.get_run_statistics()
        
        if self.current_plan:
            stats.update({
                'current_plan_progress': f"{self.current_plan.completed_runs}/{self.current_plan.target_runs}",
                'completion_percentage': round((self.current_plan.completed_runs / self.current_plan.target_runs) * 100, 1),
                'upcoming_runs': len(self.get_upcoming_runs()),
                'plan_created': self.current_plan.created_at.strftime('%Y-%m-%d'),
                'plan_updated': self.current_plan.updated_at.strftime('%Y-%m-%d')
            })
        
        return stats
    
    def generate_sample_data(self) -> Dict[str, Any]:
        """Generate sample race and training data for demo purposes"""
        print("🎲 Generating sample data...")
        sample_data = self.race_generator.generate_sample_data()
        
        # Save to file for reference
        import json
        with open('sample_data.json', 'w') as f:
            json.dump(sample_data, f, indent=2, default=str)
        
        print(f"✅ Generated {sample_data['total_events']} sample events")
        print("📁 Saved to sample_data.json")
        
        return sample_data
    
    def _find_run_by_id(self, run_id: str) -> Optional[Run]:
        """Find a run by its ID"""
        if not self.current_plan:
            return None
        
        for run in self.current_plan.runs:
            if run.id == run_id:
                return run
        
        return None
    
    def display_plan_summary(self):
        """Display a summary of the current plan"""
        if not self.current_plan:
            print("❌ No current plan available")
            return
        
        print("\n" + "="*50)
        print("🏃‍♂️ RUNSCHEDULER AGENT - PLAN SUMMARY")
        print("="*50)
        print(f"Target Runs: {self.current_plan.target_runs}")
        print(f"Completed: {self.current_plan.completed_runs}")
        print(f"Remaining: {self.current_plan.target_runs - self.current_plan.completed_runs}")
        print(f"Plan Created: {self.current_plan.created_at.strftime('%Y-%m-%d %H:%M')}")
        print(f"Last Updated: {self.current_plan.updated_at.strftime('%Y-%m-%d %H:%M')}")
        
        print("\n📅 UPCOMING RUNS (Next 7 days):")
        upcoming = self.get_upcoming_runs()
        if upcoming:
            for run in upcoming:
                status_emoji = "📝" if run.status == RunStatus.PLANNED else "✅"
                print(f"{status_emoji} {run.date} {run.time} - {run.name} ({run.distance}km)")
        else:
            print("   No upcoming runs in the next 7 days")
        
        print("\n🏁 ALL RUNS:")
        for run in sorted(self.current_plan.runs, key=lambda x: x.date):
            status_emoji = {
                RunStatus.PLANNED: "📝",
                RunStatus.REGISTERED: "✅",
                RunStatus.COMPLETED: "🏆",
                RunStatus.CANCELLED: "❌"
            }.get(run.status, "❓")
            
            type_emoji = "🏃" if run.run_type == RunType.TRAINING else "🏁"
            
            print(f"{status_emoji} {type_emoji} {run.date} {run.time} - {run.name} ({run.distance}km) - {run.location}")
        
        print("="*50)


def main():
    """Main function for CLI usage"""
    agent = RunSchedulerAgent()
    
    # Demo workflow
    print("🚀 Starting RunScheduler Agent Demo...")
    
    # Set user preferences
    preferences = UserPreferences(
        preferred_run_times=["07:00", "18:00"],
        preferred_days=["monday", "wednesday", "friday", "saturday"],
        max_distance=15.0,
        min_distance=5.0,
        location_preferences=["Central Park", "Local trails"]
    )
    agent.set_user_preferences(preferences)
    
    # Create run plan
    plan = agent.create_run_plan(target_runs=10)
    
    # Optimize schedule
    agent.optimize_schedule()
    
    # Display summary
    agent.display_plan_summary()
    
    # Log to Google Sheets
    agent.log_all_runs()
    
    # Show statistics
    stats = agent.get_statistics()
    print(f"\n📊 Statistics: {stats}")
    
    print("\n🎉 Demo completed! Check your Google Sheets for logged runs.")


if __name__ == "__main__":
    main()
