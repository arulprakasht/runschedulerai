"""
AI-powered run planning service using LangChain and OpenAI
"""
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.schema import BaseOutputParser
import json

from .models import Run, RunPlan, UserPreferences, RunType, RunStatus
from .calendar_service import CalendarService
from .race_data_generator import RaceDataGenerator


class RunPlanOutputParser(BaseOutputParser):
    """Parser for AI-generated run plans"""
    
    def parse(self, text: str) -> Dict[str, Any]:
        """Parse the AI output into structured data"""
        try:
            # Try to extract JSON from the response
            start_idx = text.find('{')
            end_idx = text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback parsing if no JSON found
                return {"error": "Could not parse AI response", "raw_text": text}
        except json.JSONDecodeError:
            return {"error": "Invalid JSON in AI response", "raw_text": text}


class AIRunPlanner:
    """AI-powered service for planning runs"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            print("Warning: No OpenAI API key found. Using mock AI responses.")
            self.llm = None
        else:
            self.llm = OpenAI(temperature=0.7, openai_api_key=self.api_key)
        
        self.calendar_service = CalendarService()
        self.race_generator = RaceDataGenerator()
        self.output_parser = RunPlanOutputParser()
        
        # Initialize prompt template
        self.planning_prompt = PromptTemplate(
            input_variables=["user_preferences", "available_races", "calendar_availability", "target_runs"],
            template="""
You are an expert running coach and event planner. Create a personalized 10K run training and racing plan.

User Preferences:
{user_preferences}

Available Races:
{available_races}

Calendar Availability:
{calendar_availability}

Target: Plan {target_runs} runs (mix of training and races)

Create a JSON response with the following structure:
{{
    "recommended_runs": [
        {{
            "name": "Run name",
            "date": "YYYY-MM-DD",
            "time": "HH:MM",
            "distance": 10.0,
            "location": "Location name",
            "run_type": "training|race",
            "priority": "high|medium|low",
            "reasoning": "Why this run is recommended"
        }}
    ],
    "training_tips": ["tip1", "tip2", "tip3"],
    "overall_strategy": "Brief description of the training strategy"
}}

Focus on:
1. Building up to 10K distance gradually
2. Mix of easy runs, tempo runs, and races
3. Respecting calendar availability
4. Balancing training load
5. Including recovery time
"""
        )
        
        if self.llm:
            self.planning_chain = LLMChain(
                llm=self.llm,
                prompt=self.planning_prompt,
                output_parser=self.output_parser
            )
    
    def create_run_plan(self, user_preferences: UserPreferences, 
                       target_runs: int = 10) -> RunPlan:
        """Create a comprehensive run plan using AI"""
        
        # Get available races for the next 3 months
        today = date.today()
        end_date = today + timedelta(days=90)
        available_races = self.race_generator.generate_race_events(today, end_date, 20)
        
        # Get calendar availability (mock for now)
        calendar_info = self._get_calendar_summary(user_preferences)
        
        if self.llm:
            # Use AI to generate the plan
            ai_response = self.planning_chain.run(
                user_preferences=user_preferences.dict(),
                available_races=[race.dict() for race in available_races[:10]],
                calendar_availability=calendar_info,
                target_runs=target_runs
            )
            
            if "error" not in ai_response:
                runs = self._convert_ai_response_to_runs(ai_response)
            else:
                print(f"AI planning failed: {ai_response.get('error')}")
                runs = self._create_fallback_plan(user_preferences, available_races, target_runs)
        else:
            # Use fallback planning without AI
            runs = self._create_fallback_plan(user_preferences, available_races, target_runs)
        
        return RunPlan(
            user_id="default_user",
            target_runs=target_runs,
            runs=runs
        )
    
    def _get_calendar_summary(self, preferences: UserPreferences) -> str:
        """Get a summary of calendar availability"""
        today = datetime.now()
        availability_summary = []
        
        for i in range(7):  # Next 7 days
            check_date = today + timedelta(days=i)
            day_name = check_date.strftime("%A").lower()
            
            if day_name in [day.lower() for day in preferences.preferred_days]:
                available_slots = self.calendar_service.get_available_slots(
                    check_date, preferences.preferred_run_times
                )
                if available_slots:
                    availability_summary.append(f"{day_name}: Available at {[slot.start_time.strftime('%H:%M') for slot in available_slots]}")
                else:
                    availability_summary.append(f"{day_name}: No available slots")
        
        return "; ".join(availability_summary)
    
    def _convert_ai_response_to_runs(self, ai_response: Dict[str, Any]) -> List[Run]:
        """Convert AI response to Run objects"""
        runs = []
        recommended_runs = ai_response.get("recommended_runs", [])
        
        for i, run_data in enumerate(recommended_runs):
            try:
                run = Run(
                    id=f"ai_planned_{i+1:03d}",
                    name=run_data.get("name", f"Planned Run {i+1}"),
                    date=datetime.strptime(run_data["date"], "%Y-%m-%d").date(),
                    time=run_data.get("time", "07:00"),
                    distance=float(run_data.get("distance", 10.0)),
                    location=run_data.get("location", "Local area"),
                    run_type=RunType.RACE if run_data.get("run_type") == "race" else RunType.TRAINING,
                    status=RunStatus.PLANNED,
                    notes=run_data.get("reasoning", "AI-planned run")
                )
                runs.append(run)
            except (KeyError, ValueError) as e:
                print(f"Error parsing AI run data: {e}")
                continue
        
        return runs
    
    def _create_fallback_plan(self, preferences: UserPreferences, 
                            available_races: List[Run], target_runs: int) -> List[Run]:
        """Create a fallback plan without AI"""
        runs = []
        today = date.today()
        
        # Add some races (30% of target)
        race_count = max(1, target_runs // 3)
        suitable_races = [race for race in available_races if race.distance <= preferences.max_distance][:race_count]
        runs.extend(suitable_races)
        
        # Add training runs to reach target
        training_needed = target_runs - len(runs)
        
        for i in range(training_needed):
            run_date = today + timedelta(days=(i + 1) * 3)  # Every 3 days
            
            run = Run(
                id=f"fallback_{i+1:03d}",
                name=f"Training Run {i+1}",
                date=run_date,
                time=preferences.preferred_run_times[0],
                distance=min(preferences.max_distance, 10.0),
                location=preferences.location_preferences[0] if preferences.location_preferences else "Local area",
                run_type=RunType.TRAINING,
                status=RunStatus.PLANNED,
                notes="Fallback planned run"
            )
            runs.append(run)
        
        return sorted(runs, key=lambda x: x.date)
    
    def optimize_schedule(self, run_plan: RunPlan) -> RunPlan:
        """Optimize the run schedule based on calendar availability"""
        optimized_runs = []
        
        for run in run_plan.runs:
            # Check if the scheduled time is available
            run_datetime = datetime.combine(run.date, datetime.strptime(run.time, "%H:%M").time())
            end_time = run_datetime + timedelta(hours=2)  # Assume 2-hour window
            
            availability = self.calendar_service.check_availability(run_datetime, end_time)
            
            if availability.is_available:
                optimized_runs.append(run)
            else:
                # Try to reschedule to an available time
                available_slots = self.calendar_service.get_available_slots(
                    run_datetime, ["06:00", "07:00", "18:00", "19:00"]
                )
                
                if available_slots:
                    # Reschedule to first available slot
                    new_time = available_slots[0].start_time.strftime("%H:%M")
                    run.time = new_time
                    run.notes = f"{run.notes} (Rescheduled due to conflict)"
                
                optimized_runs.append(run)
        
        run_plan.runs = optimized_runs
        run_plan.updated_at = datetime.now()
        return run_plan
