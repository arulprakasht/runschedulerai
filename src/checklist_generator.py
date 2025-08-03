"""
Race-day checklist generator for RunScheduler Agent
Generates personalized checklists based on race details, weather, and user preferences
"""
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from .enhanced_models import Race, RaceChecklist, WeatherCondition


class RaceDayChecklistGenerator:
    """Generate comprehensive race-day checklists"""
    
    def __init__(self):
        self.base_gear_items = [
            "Running shoes (broken in, not new)",
            "Running socks (moisture-wicking, no cotton)",
            "Running shorts or tights",
            "Technical running shirt",
            "Sports bra (if applicable)",
            "GPS watch or fitness tracker",
            "Race bib with safety pins",
            "Timing chip (if separate)",
            "ID and emergency contact info"
        ]
        
        self.base_nutrition = [
            "Pre-race meal (2-3 hours before)",
            "Light snack (30-60 minutes before)",
            "Water bottle",
            "Sports drink (if race > 1 hour)",
            "Energy gel or chews (for longer races)",
            "Post-race recovery snack",
            "Electrolyte replacement"
        ]
        
        self.base_timing = [
            "Wake up time (2-3 hours before race)",
            "Breakfast time (2-3 hours before race)",
            "Final bathroom break",
            "Leave for race venue",
            "Arrive at venue (45-60 minutes early)",
            "Packet pickup (if not done earlier)",
            "Warm-up routine (15-20 minutes)",
            "Final gear check",
            "Line up at start (10-15 minutes early)"
        ]
        
        self.weather_gear = {
            WeatherCondition.SUNNY: [
                "Sunglasses", "Sunscreen (SPF 30+)", "Hat or visor",
                "Light-colored clothing", "Extra water"
            ],
            WeatherCondition.RAINY: [
                "Waterproof jacket", "Hat with brim", "Waterproof shoes",
                "Extra socks", "Plastic bag for phone", "Towel for after"
            ],
            WeatherCondition.COLD: [
                "Thermal base layer", "Running gloves", "Warm hat",
                "Disposable outer layer", "Warm-up clothes", "Hand warmers"
            ],
            WeatherCondition.HOT: [
                "Ice towel", "Extra electrolytes", "Cooling vest",
                "Light colors only", "Frozen water bottle", "Cooling spray"
            ],
            WeatherCondition.WINDY: [
                "Wind-resistant jacket", "Secure hat", "Eye protection",
                "Layered clothing", "Secure bib attachment"
            ]
        }
    
    def generate_checklist(self, race: Race, weather_forecast: Optional[WeatherCondition] = None,
                          user_preferences: Optional[Dict] = None) -> RaceChecklist:
        """Generate a comprehensive race-day checklist"""
        
        # Start with base checklist
        checklist = RaceChecklist(
            race_id=race.id,
            race_name=race.name,
            race_date=race.date
        )
        
        # Customize gear based on race distance and conditions
        gear_items = self.base_gear_items.copy()
        
        # Add distance-specific items
        if race.distance >= 10.0:
            gear_items.extend([
                "Blister prevention (tape/bandages)",
                "Extra energy gel",
                "Personal hydration system"
            ])
        
        # Add weather-specific gear
        if weather_forecast and weather_forecast in self.weather_gear:
            gear_items.extend(self.weather_gear[weather_forecast])
        
        # Customize nutrition based on race time and distance
        nutrition_plan = self.base_nutrition.copy()
        
        # Early morning race adjustments
        race_time = datetime.strptime(race.time, "%H:%M").time()
        if race_time.hour < 9:
            nutrition_plan.insert(0, "Light dinner night before")
            nutrition_plan.append("Coffee/caffeine (if usual routine)")
        
        # Generate timing plan based on race start time
        timing_plan = self._generate_timing_plan(race)
        
        # Add user-specific customizations
        custom_items = []
        if user_preferences:
            custom_items.extend(user_preferences.get("custom_checklist_items", []))
        
        # Set all items in checklist
        checklist.gear_items = gear_items
        checklist.nutrition_plan = nutrition_plan
        checklist.timing_plan = timing_plan
        checklist.weather_gear = self.weather_gear.get(weather_forecast, []) if weather_forecast else []
        checklist.custom_items = custom_items
        
        return checklist
    
    def _generate_timing_plan(self, race: Race) -> List[str]:
        """Generate detailed timing plan based on race start time"""
        race_datetime = datetime.combine(race.date, datetime.strptime(race.time, "%H:%M").time())
        
        timing_plan = []
        
        # Calculate key times working backwards from race start
        arrive_time = race_datetime - timedelta(minutes=60)
        leave_time = arrive_time - timedelta(minutes=30)  # Assume 30 min travel
        breakfast_time = race_datetime - timedelta(hours=2, minutes=30)
        wake_time = breakfast_time - timedelta(minutes=30)
        
        timing_plan.extend([
            f"Wake up: {wake_time.strftime('%H:%M')}",
            f"Breakfast: {breakfast_time.strftime('%H:%M')}",
            f"Final preparations: {leave_time.strftime('%H:%M')}",
            f"Leave for venue: {leave_time.strftime('%H:%M')}",
            f"Arrive at venue: {arrive_time.strftime('%H:%M')}",
            f"Packet pickup/check-in: {arrive_time.strftime('%H:%M')}",
            f"Warm-up start: {(race_datetime - timedelta(minutes=20)).strftime('%H:%M')}",
            f"Line up at start: {(race_datetime - timedelta(minutes=10)).strftime('%H:%M')}",
            f"Race start: {race.time}"
        ])
        
        return timing_plan
    
    def generate_pre_race_week_checklist(self, race: Race) -> Dict[str, List[str]]:
        """Generate a week-before-race preparation checklist"""
        
        week_before = {
            "7 days before": [
                "Confirm race registration and details",
                "Check weather forecast",
                "Plan race outfit and test it",
                "Reduce training intensity (taper)",
                "Ensure adequate sleep"
            ],
            "3-4 days before": [
                "Pick up race packet (if available)",
                "Finalize transportation plan",
                "Prepare race gear and lay out",
                "Increase carbohydrate intake",
                "Stay hydrated"
            ],
            "1-2 days before": [
                "Complete rest or very light exercise",
                "Avoid new foods or activities",
                "Prepare race day nutrition",
                "Set multiple alarms",
                "Visualize race strategy"
            ],
            "Night before": [
                "Eat familiar, carb-rich dinner",
                "Lay out all race gear",
                "Charge GPS watch and phone",
                "Set race day playlist",
                "Get to bed early (8+ hours sleep)"
            ]
        }
        
        return week_before
    
    def generate_post_race_checklist(self, race: Race) -> List[str]:
        """Generate post-race recovery and logging checklist"""
        
        return [
            "Cool down walk (10-15 minutes)",
            "Stretch major muscle groups",
            "Hydrate immediately",
            "Eat recovery snack within 30 minutes",
            "Change into dry clothes",
            "Take finisher photo",
            "Collect race swag/medal",
            "Log race results and experience",
            "Rate race satisfaction (1-5 stars)",
            "Note weather conditions",
            "Record any issues or highlights",
            "Plan recovery activities",
            "Schedule celebration meal",
            "Share results with friends/family",
            "Begin planning next race (if desired)"
        ]
    
    def customize_checklist_for_experience_level(self, checklist: RaceChecklist, 
                                               experience_level: str) -> RaceChecklist:
        """Customize checklist based on runner's experience level"""
        
        if experience_level.lower() == "beginner":
            # Add beginner-specific items
            checklist.gear_items.extend([
                "Backup safety pins",
                "Band-aids for hot spots",
                "Emergency contact card",
                "Cash for emergencies"
            ])
            
            checklist.custom_items.extend([
                "Arrive extra early to reduce stress",
                "Find bathroom locations upon arrival",
                "Locate medical tent",
                "Review course map",
                "Set conservative pace goal"
            ])
            
        elif experience_level.lower() == "advanced":
            # Add performance-focused items
            checklist.gear_items.extend([
                "Pace band or watch with target splits",
                "Racing flats (if using)",
                "Compression gear",
                "Performance nutrition"
            ])
            
            checklist.custom_items.extend([
                "Review course elevation profile",
                "Plan race strategy and splits",
                "Identify key competitors",
                "Prepare for different race scenarios"
            ])
        
        return checklist
    
    def generate_travel_race_checklist(self, race: Race, travel_distance_km: float) -> Dict[str, List[str]]:
        """Generate additional checklist items for races requiring travel"""
        
        travel_checklist = {
            "Travel preparation": [
                "Book accommodation near race venue",
                "Research local restaurants for pre/post race meals",
                "Plan arrival 1-2 days before race",
                "Pack extra gear in case of loss",
                "Research local running stores"
            ],
            "Packing essentials": [
                "All race gear in carry-on (if flying)",
                "Backup running shoes",
                "Familiar foods and snacks",
                "Extra race day outfit",
                "Local weather appropriate clothing"
            ],
            "Day before race": [
                "Light shakeout run to test legs",
                "Visit race expo if available",
                "Confirm transportation to start line",
                "Eat at familiar chain restaurant",
                "Get adequate sleep despite new environment"
            ]
        }
        
        if travel_distance_km > 500:  # Long distance travel
            travel_checklist["Travel preparation"].extend([
                "Consider time zone adjustment",
                "Plan hydration during travel",
                "Arrange airport/station pickup"
            ])
        
        return travel_checklist
    
    def generate_weather_specific_strategy(self, weather: WeatherCondition, 
                                         race: Race) -> Dict[str, Any]:
        """Generate weather-specific race strategy and tips"""
        
        strategies = {
            WeatherCondition.HOT: {
                "pacing_strategy": "Start conservatively, expect 10-15% slower pace",
                "hydration": "Drink at every aid station, pour water on head/neck",
                "clothing": "Light colors, minimal coverage, moisture-wicking fabric",
                "timing": "Arrive as late as safely possible to minimize heat exposure",
                "safety": "Watch for heat exhaustion signs, don't push through dizziness"
            },
            WeatherCondition.COLD: {
                "pacing_strategy": "Start slightly faster to warm up quickly",
                "clothing": "Layer system, disposable outer layer for start",
                "warm_up": "Extended indoor warm-up, keep moving at start",
                "gear": "Gloves and hat essential, consider hand/foot warmers",
                "safety": "Watch for hypothermia, keep extremities covered"
            },
            WeatherCondition.RAINY: {
                "pacing_strategy": "Expect slower pace, focus on safety over speed",
                "footwear": "Shoes with good traction, consider trail shoes",
                "clothing": "Water-resistant but breathable, avoid cotton",
                "safety": "Extra caution on turns and downhills, shorter strides",
                "gear": "Waterproof phone protection, extra grip for water bottles"
            },
            WeatherCondition.WINDY: {
                "pacing_strategy": "Adjust effort based on wind direction, draft when possible",
                "clothing": "Form-fitting to reduce drag, secure all loose items",
                "strategy": "Work harder into headwind, recover with tailwind",
                "safety": "Extra attention to balance, secure race bib well",
                "mental": "Expect effort to feel harder, focus on effort not pace"
            }
        }
        
        return strategies.get(weather, {
            "strategy": "Standard race approach",
            "note": "Weather conditions appear favorable for racing"
        })
    
    def export_checklist_to_text(self, checklist: RaceChecklist) -> str:
        """Export checklist to formatted text for printing or sharing"""
        
        text = f"""
RACE DAY CHECKLIST
==================
Race: {checklist.race_name}
Date: {checklist.race_date}
Race ID: {checklist.race_id}

GEAR CHECKLIST
--------------
"""
        for item in checklist.gear_items:
            text += f"☐ {item}\n"
        
        text += f"""
NUTRITION PLAN
--------------
"""
        for item in checklist.nutrition_plan:
            text += f"☐ {item}\n"
        
        text += f"""
TIMING SCHEDULE
---------------
"""
        for item in checklist.timing_plan:
            text += f"☐ {item}\n"
        
        if checklist.weather_gear:
            text += f"""
WEATHER-SPECIFIC GEAR
--------------------
"""
            for item in checklist.weather_gear:
                text += f"☐ {item}\n"
        
        if checklist.custom_items:
            text += f"""
CUSTOM ITEMS
------------
"""
            for item in checklist.custom_items:
                text += f"☐ {item}\n"
        
        text += f"""
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
        
        return text
