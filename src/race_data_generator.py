"""
Race data generator for creating mock race events
"""
import random
from datetime import datetime, timedelta, date
from typing import List, Dict, Any
from .models import Run, RunType, RunStatus


class RaceDataGenerator:
    """Generate mock race data for testing and demo purposes"""
    
    def __init__(self):
        self.race_names = [
            "City Marathon", "Park Run 10K", "Sunrise 5K", "Trail Challenge",
            "Harbor Run", "Mountain Vista 10K", "Downtown Dash", "River Path Run",
            "Forest Loop", "Coastal Classic", "Urban Adventure", "Hill Climb Challenge",
            "Lakeside Sprint", "Bridge to Bridge", "Historic District Run"
        ]
        
        self.locations = [
            "Central Park", "Golden Gate Park", "Millennium Park", "Hyde Park",
            "Balboa Park", "Prospect Park", "Griffith Park", "Lincoln Park",
            "Piedmont Park", "Discovery Park", "Fairmount Park", "Forest Park",
            "Washington Park", "Liberty Park", "Victory Park"
        ]
        
        self.training_types = [
            "Easy Run", "Tempo Run", "Interval Training", "Long Run",
            "Recovery Jog", "Hill Repeats", "Fartlek", "Track Workout"
        ]
    
    def generate_race_events(self, start_date: date, end_date: date, 
                           count: int = 20) -> List[Run]:
        """Generate mock race events between start and end dates"""
        races = []
        
        for i in range(count):
            race_date = self._random_date(start_date, end_date)
            race_time = self._random_time()
            
            race = Run(
                id=f"race_{i+1:03d}",
                name=random.choice(self.race_names),
                date=race_date,
                time=race_time,
                distance=self._random_race_distance(),
                location=random.choice(self.locations),
                run_type=RunType.RACE,
                status=RunStatus.PLANNED,
                registration_url=f"https://example-races.com/register/{i+1}",
                notes=f"Generated race event #{i+1}"
            )
            races.append(race)
        
        return sorted(races, key=lambda x: x.date)
    
    def generate_training_runs(self, start_date: date, end_date: date,
                             count: int = 30) -> List[Run]:
        """Generate mock training runs"""
        training_runs = []
        
        for i in range(count):
            run_date = self._random_date(start_date, end_date)
            run_time = self._random_time()
            
            run = Run(
                id=f"training_{i+1:03d}",
                name=random.choice(self.training_types),
                date=run_date,
                time=run_time,
                distance=self._random_training_distance(),
                location=random.choice(self.locations),
                run_type=RunType.TRAINING,
                status=RunStatus.PLANNED,
                notes=f"Generated training run #{i+1}"
            )
            training_runs.append(run)
        
        return sorted(training_runs, key=lambda x: x.date)
    
    def _random_date(self, start_date: date, end_date: date) -> date:
        """Generate a random date between start and end dates"""
        days_between = (end_date - start_date).days
        random_days = random.randint(0, days_between)
        return start_date + timedelta(days=random_days)
    
    def _random_time(self) -> str:
        """Generate a random time for runs (typically morning or evening)"""
        time_slots = [
            "06:00", "06:30", "07:00", "07:30", "08:00",
            "17:00", "17:30", "18:00", "18:30", "19:00"
        ]
        return random.choice(time_slots)
    
    def _random_race_distance(self) -> float:
        """Generate random race distance (5K, 10K, half marathon, etc.)"""
        distances = [5.0, 10.0, 15.0, 21.1, 42.2]  # 5K, 10K, 15K, Half Marathon, Marathon
        return random.choice(distances)
    
    def _random_training_distance(self) -> float:
        """Generate random training distance"""
        return round(random.uniform(3.0, 15.0), 1)
    
    def generate_sample_data(self) -> Dict[str, Any]:
        """Generate a complete sample dataset"""
        today = date.today()
        end_date = today + timedelta(days=90)  # Next 3 months
        
        races = self.generate_race_events(today, end_date, 15)
        training_runs = self.generate_training_runs(today, end_date, 25)
        
        return {
            "races": [race.dict() for race in races],
            "training_runs": [run.dict() for run in training_runs],
            "generated_at": datetime.now().isoformat(),
            "total_events": len(races) + len(training_runs)
        }
