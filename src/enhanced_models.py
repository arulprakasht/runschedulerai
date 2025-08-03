"""
Enhanced data models for RunScheduler Agent with cost optimization and performance tracking
"""
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel
from enum import Enum


class RunType(str, Enum):
    TRAINING = "training"
    RACE = "race"
    RECOVERY = "recovery"


class RunStatus(str, Enum):
    PLANNED = "planned"
    REGISTERED = "registered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class WeatherCondition(str, Enum):
    SUNNY = "sunny"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    WINDY = "windy"
    HOT = "hot"
    COLD = "cold"
    PERFECT = "perfect"


class Race(BaseModel):
    """Enhanced model for a race with cost and quality information"""
    id: str
    name: str
    date: date
    time: str
    distance: float
    location: str
    
    # Enhanced fields for cost optimization
    normal_price: float
    early_bird_price: float
    early_bird_deadline: date
    
    # Quality and rating fields
    quality_rating: float  # 1-5 scale
    difficulty_rating: float  # 1-5 scale (1=easy, 5=very challenging)
    
    # Additional race information
    website_url: Optional[str] = None
    registration_url: Optional[str] = None
    description: Optional[str] = None
    organizer: Optional[str] = None
    
    # Calculated fields
    is_early_bird_available: bool = False
    potential_savings: float = 0.0
    
    def __init__(self, **data):
        super().__init__(**data)
        # Calculate early bird availability and savings
        today = date.today()
        self.is_early_bird_available = today <= self.early_bird_deadline
        self.potential_savings = self.normal_price - self.early_bird_price


class Run(BaseModel):
    """Enhanced model for a planned/completed run"""
    id: str
    name: str
    date: date
    time: str
    distance: float
    location: str
    run_type: RunType
    status: RunStatus = RunStatus.PLANNED
    
    # Race-specific fields (if this is a race)
    race_id: Optional[str] = None
    cost_paid: Optional[float] = None
    early_bird_registered: bool = False
    
    # Completion tracking
    actual_finish_time: Optional[str] = None  # Format: "HH:MM:SS"
    actual_pace: Optional[str] = None  # Format: "MM:SS" per km
    weather_condition: Optional[WeatherCondition] = None
    personal_notes: Optional[str] = None
    satisfaction_rating: Optional[float] = None  # 1-5 scale
    
    # Timestamps
    created_at: datetime = None
    updated_at: datetime = None
    completed_at: Optional[datetime] = None
    
    def __init__(self, **data):
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        if 'updated_at' not in data or data['updated_at'] is None:
            data['updated_at'] = datetime.now()
        super().__init__(**data)
    
    def calculate_pace(self) -> Optional[str]:
        """Calculate pace from finish time and distance"""
        if not self.actual_finish_time or not self.distance:
            return None
        
        try:
            # Parse finish time (HH:MM:SS)
            time_parts = self.actual_finish_time.split(':')
            total_seconds = int(time_parts[0]) * 3600 + int(time_parts[1]) * 60 + int(time_parts[2])
            
            # Calculate pace per km in seconds
            pace_seconds = total_seconds / self.distance
            
            # Convert to MM:SS format
            pace_minutes = int(pace_seconds // 60)
            pace_seconds_remainder = int(pace_seconds % 60)
            
            return f"{pace_minutes:02d}:{pace_seconds_remainder:02d}"
        except:
            return None


class RaceResult(BaseModel):
    """Model for logged race results"""
    race_id: str
    run_id: str
    race_name: str
    race_date: date
    finish_time: str  # HH:MM:SS
    pace: str  # MM:SS per km
    weather: WeatherCondition
    personal_notes: str
    cost_paid: float
    early_bird_registered: bool
    satisfaction_rating: float  # 1-5 scale
    logged_at: datetime = None
    
    def __init__(self, **data):
        if 'logged_at' not in data or data['logged_at'] is None:
            data['logged_at'] = datetime.now()
        super().__init__(**data)


class CalendarEvent(BaseModel):
    """Model for calendar availability"""
    start_time: datetime
    end_time: datetime
    is_available: bool
    event_title: Optional[str] = None
    is_weekend: bool = False
    
    def __init__(self, **data):
        super().__init__(**data)
        # Determine if this is a weekend
        if hasattr(self, 'start_time') and self.start_time:
            self.is_weekend = self.start_time.weekday() >= 5  # Saturday=5, Sunday=6


class RaceChecklist(BaseModel):
    """Model for race-day checklist"""
    race_id: str
    race_name: str
    race_date: date
    
    # Gear checklist
    gear_items: List[str] = []
    
    # Nutrition and hydration
    nutrition_plan: List[str] = []
    
    # Timing and logistics
    timing_plan: List[str] = []
    
    # Weather-specific items
    weather_gear: List[str] = []
    
    # Custom notes
    custom_items: List[str] = []
    
    def __init__(self, **data):
        if 'gear_items' not in data:
            data['gear_items'] = [
                "Running shoes", "Running socks", "Shorts/tights", "Running shirt",
                "Sports bra (if applicable)", "GPS watch", "Race bib", "Safety pins"
            ]
        if 'nutrition_plan' not in data:
            data['nutrition_plan'] = [
                "Pre-race meal (2-3 hours before)", "Water bottle", "Energy gel/snack",
                "Post-race recovery snack"
            ]
        if 'timing_plan' not in data:
            data['timing_plan'] = [
                "Wake up time", "Breakfast time", "Leave for race", "Arrive at venue",
                "Warm-up time", "Race start time"
            ]
        super().__init__(**data)


class YearlyPlan(BaseModel):
    """Model for yearly racing plan with cost and performance optimization"""
    user_id: str
    year: int
    target_races: int = 6
    budget_limit: float = 500.0
    
    # Selected races
    planned_races: List[str] = []  # Race IDs
    
    # Cost tracking
    total_budget_allocated: float = 0.0
    total_early_bird_savings: float = 0.0
    
    # Performance goals
    target_improvement_percentage: float = 5.0  # % improvement in pace
    preferred_race_months: List[int] = []  # Month numbers (1-12)
    
    # Quality preferences
    min_quality_rating: float = 3.0
    max_difficulty_rating: float = 4.0
    
    created_at: datetime = None
    updated_at: datetime = None
    
    def __init__(self, **data):
        if 'preferred_race_months' not in data:
            data['preferred_race_months'] = [4, 5, 6, 9, 10, 11]  # Spring and fall
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        if 'updated_at' not in data or data['updated_at'] is None:
            data['updated_at'] = datetime.now()
        super().__init__(**data)


class UserPreferences(BaseModel):
    """Enhanced model for user preferences"""
    # Basic preferences
    preferred_run_times: List[str] = ["07:00", "18:00"]
    preferred_days: List[str] = ["monday", "wednesday", "friday", "saturday"]
    max_distance: float = 15.0
    min_distance: float = 5.0
    location_preferences: List[str] = ["local park", "city center"]
    
    # Cost preferences
    budget_per_race: float = 50.0
    prioritize_early_bird: bool = True
    max_travel_distance: float = 100.0  # km
    
    # Performance preferences
    target_pace_improvement: float = 5.0  # % per year
    preferred_race_difficulty: float = 3.0  # 1-5 scale
    
    # Quality preferences
    min_race_quality: float = 3.0
    preferred_race_size: str = "medium"  # small, medium, large
    
    def __init__(self, **data):
        if 'preferred_run_times' not in data:
            data['preferred_run_times'] = ["07:00", "18:00"]
        if 'preferred_days' not in data:
            data['preferred_days'] = ["monday", "wednesday", "friday", "saturday"]
        if 'location_preferences' not in data:
            data['location_preferences'] = ["local park", "city center"]
        super().__init__(**data)


class PerformanceAnalytics(BaseModel):
    """Model for performance analytics and insights"""
    user_id: str
    analysis_date: date
    
    # Performance metrics
    average_pace: Optional[str] = None
    pace_improvement: Optional[float] = None  # % change
    best_race_time: Optional[str] = None
    worst_race_time: Optional[str] = None
    
    # Cost metrics
    total_spent: float = 0.0
    total_saved: float = 0.0
    average_cost_per_race: float = 0.0
    early_bird_success_rate: float = 0.0  # % of races registered early
    
    # Satisfaction metrics
    average_satisfaction: float = 0.0
    best_rated_races: List[str] = []
    worst_rated_races: List[str] = []
    
    # Seasonal insights
    best_performing_months: List[int] = []
    worst_performing_months: List[int] = []
    
    # Recommendations
    recommended_races: List[str] = []
    recommended_improvements: List[str] = []
    
    def __init__(self, **data):
        if 'analysis_date' not in data:
            data['analysis_date'] = date.today()
        super().__init__(**data)
