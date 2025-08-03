"""Core data models for RunScheduler Agent"""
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


class Run(BaseModel):
    """Model for a single run"""
    id: str
    name: str
    date: date
    time: str
    distance: float
    location: str
    run_type: RunType
    status: RunStatus = RunStatus.PLANNED
    registration_url: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __init__(self, **data):
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        if 'updated_at' not in data or data['updated_at'] is None:
            data['updated_at'] = datetime.now()
        super().__init__(**data)


class CalendarEvent(BaseModel):
    """Model for calendar availability"""
    start_time: datetime
    end_time: datetime
    is_available: bool
    event_title: Optional[str] = None


class RunPlan(BaseModel):
    """Model for a complete run plan"""
    user_id: str
    target_runs: int = 10
    completed_runs: int = 0
    runs: List[Run] = []
    created_at: datetime = None
    updated_at: datetime = None
    
    def __init__(self, **data):
        if 'runs' not in data:
            data['runs'] = []
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        if 'updated_at' not in data or data['updated_at'] is None:
            data['updated_at'] = datetime.now()
        super().__init__(**data)


class UserPreferences(BaseModel):
    """Model for user preferences"""
    preferred_run_times: List[str] = ["07:00", "18:00"]
    preferred_days: List[str] = ["monday", "wednesday", "friday", "saturday"]
    max_distance: float = 15.0
    min_distance: float = 5.0
    location_preferences: List[str] = ["local park", "city center"]
    
    def __init__(self, **data):
        if 'preferred_run_times' not in data:
            data['preferred_run_times'] = ["07:00", "18:00"]
        if 'preferred_days' not in data:
            data['preferred_days'] = ["monday", "wednesday", "friday", "saturday"]
        if 'location_preferences' not in data:
            data['location_preferences'] = ["local park", "city center"]
        super().__init__(**data)
