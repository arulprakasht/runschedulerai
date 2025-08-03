"""
Enhanced race data generator with cost optimization and quality features
"""
import random
from datetime import datetime, timedelta, date
from typing import List, Dict, Any
from .enhanced_models import Race, WeatherCondition
from .seattle_race_generator import SeattleRaceGenerator


class EnhancedRaceGenerator:
    """Enhanced race data generator with realistic Seattle race data and cost optimization"""
    
    def __init__(self):
        self.seattle_generator = SeattleRaceGenerator()
        self.race_names = [
            "Spring City 10K", "Harbor Run Classic", "Mountain Vista Challenge", 
            "Downtown Discovery Run", "Riverside Racing Festival", "Park Loop Classic",
            "Sunrise Spectacular 10K", "Autumn Leaves Run", "Winter Warrior Challenge",
            "Coastal Breeze 10K", "Urban Adventure Race", "Trail Blazer 10K",
            "Historic District Dash", "Lakeside Lightning 10K", "Forest Path Festival",
            "Bridge to Bridge Challenge", "Charity Champions 10K", "Corporate Cup Run",
            "Student Spirit Sprint", "Veterans Victory 10K", "Family Fun Run Festival",
            "Elite Athletes Championship", "Beginner's Best 10K", "Night Owl Run",
            "Early Bird Special 10K"
        ]
        
        self.locations = [
            "Central Park, New York", "Golden Gate Park, San Francisco", 
            "Millennium Park, Chicago", "Hyde Park, London", "Stanley Park, Vancouver",
            "Balboa Park, San Diego", "Prospect Park, Brooklyn", "Griffith Park, Los Angeles",
            "Piedmont Park, Atlanta", "Discovery Park, Seattle", "Fairmount Park, Philadelphia",
            "Forest Park, Portland", "Washington Park, Portland", "Liberty Park, Salt Lake City",
            "Victory Park, Dallas", "Riverside Park, Manhattan", "Lincoln Park, Chicago",
            "Waterfront Park, Louisville", "City Park, Denver", "Memorial Park, Houston"
        ]
        
        self.organizers = [
            "City Running Club", "Marathon Events Inc", "Community Sports Foundation",
            "Elite Racing Organization", "Local Athletics Association", "Charity Run Network",
            "Corporate Wellness Group", "University Athletics", "Parks & Recreation Dept",
            "Professional Race Management", "Volunteer Running Group", "Health & Fitness Alliance"
        ]
        
        self.descriptions = [
            "A scenic route through beautiful parkland with rolling hills",
            "Fast and flat course perfect for personal records",
            "Challenging terrain with stunning city views",
            "Family-friendly event with activities for all ages",
            "Competitive race attracting elite athletes",
            "Charity fundraiser supporting local community",
            "Corporate team-building event with networking",
            "Beginner-friendly with pace groups and support",
            "Night race with illuminated course and music",
            "Historic route showcasing local landmarks"
        ]
    
    def generate_races(self, start_date: date, end_date: date, count: int = 50) -> List[Race]:
        """Generate realistic Seattle-area races with authentic data"""
        # Use Seattle race generator for authentic data
        seattle_races = self.seattle_generator.generate_seattle_races(start_date, end_date)
        
        # If we need more races than Seattle provides, supplement with generic ones
        if len(seattle_races) < count:
            additional_needed = count - len(seattle_races)
            generic_races = self._generate_generic_races(start_date, end_date, additional_needed)
            return sorted(seattle_races + generic_races, key=lambda x: x.date)
        
        # Return the requested number of Seattle races
        return sorted(seattle_races[:count], key=lambda x: x.date)
    
    def generate_premium_races(self, start_date: date, end_date: date, count: int = 10) -> List[Race]:
        """Generate high-quality premium races"""
        premium_names = [
            "Elite Championship 10K", "Premium City Classic", "Luxury Running Experience",
            "VIP Athletes Challenge", "Exclusive Harbor Run", "Premium Park Festival",
            "Elite Urban Challenge", "Luxury Trail Experience", "VIP Coastal Classic",
            "Premium Mountain Vista"
        ]
        
        races = []
        for i in range(count):
            race_date = self._random_date(start_date, end_date)
            early_bird_deadline = race_date - timedelta(days=random.randint(45, 120))
            
            if early_bird_deadline < date.today():
                early_bird_deadline = date.today() + timedelta(days=random.randint(15, 60))
            
            # Premium races have higher prices but better early bird savings
            normal_price = round(random.uniform(60.0, 120.0), 2)
            early_bird_discount = random.uniform(0.25, 0.45)  # 25-45% discount
            early_bird_price = round(normal_price * (1 - early_bird_discount), 2)
            
            race = Race(
                id=f"premium_{i+1:03d}",
                name=random.choice(premium_names),
                date=race_date,
                time=self._random_race_time(),
                distance=10.0,
                location=random.choice(self.locations),
                normal_price=normal_price,
                early_bird_price=early_bird_price,
                early_bird_deadline=early_bird_deadline,
                quality_rating=round(random.uniform(4.0, 5.0), 1),  # High quality
                difficulty_rating=round(random.uniform(2.0, 5.0), 1),
                website_url=f"https://premium-races.com/{i+1}",
                registration_url=f"https://premium-races.com/register/{i+1}",
                description=f"Premium {random.choice(self.descriptions)} with VIP amenities",
                organizer="Premium Race Management"
            )
            races.append(race)
        
        return sorted(races, key=lambda x: x.date)
    
    def generate_budget_friendly_races(self, start_date: date, end_date: date, count: int = 15) -> List[Race]:
        """Generate budget-friendly races with great early bird deals"""
        budget_names = [
            "Community Fun Run 10K", "Local Park Challenge", "Neighborhood Classic",
            "Student Special 10K", "Charity Fundraiser Run", "Volunteer Appreciation Race",
            "Family Budget Run", "Community Center Classic", "Local Heroes 10K",
            "Beginner's Budget Challenge", "Charity Champions Run", "Community Spirit 10K",
            "Local Business Support Run", "Volunteer Victory 10K", "Neighborhood Pride Race"
        ]
        
        races = []
        for i in range(count):
            race_date = self._random_date(start_date, end_date)
            early_bird_deadline = race_date - timedelta(days=random.randint(21, 60))
            
            if early_bird_deadline < date.today():
                early_bird_deadline = date.today() + timedelta(days=random.randint(7, 30))
            
            # Budget races have lower prices with good early bird savings
            normal_price = round(random.uniform(15.0, 40.0), 2)
            early_bird_discount = random.uniform(0.20, 0.40)  # 20-40% discount
            early_bird_price = round(normal_price * (1 - early_bird_discount), 2)
            
            race = Race(
                id=f"budget_{i+1:03d}",
                name=random.choice(budget_names),
                date=race_date,
                time=self._random_race_time(),
                distance=10.0,
                location=random.choice(self.locations),
                normal_price=normal_price,
                early_bird_price=early_bird_price,
                early_bird_deadline=early_bird_deadline,
                quality_rating=round(random.uniform(3.0, 4.5), 1),
                difficulty_rating=round(random.uniform(1.0, 3.5), 1),
                website_url=f"https://community-races.com/{i+1}",
                registration_url=f"https://community-races.com/register/{i+1}",
                description=f"Budget-friendly {random.choice(self.descriptions)}",
                organizer=random.choice(["Community Sports Club", "Local Running Group", "Charity Organization"])
            )
            races.append(race)
        
        return sorted(races, key=lambda x: x.date)
    
    def find_early_bird_opportunities(self, races: List[Race], days_ahead: int = 30) -> List[Race]:
        """Find races with early bird deadlines in the next N days"""
        cutoff_date = date.today() + timedelta(days=days_ahead)
        
        early_bird_races = [
            race for race in races 
            if race.is_early_bird_available and race.early_bird_deadline <= cutoff_date
        ]
        
        # Sort by potential savings (highest first)
        return sorted(early_bird_races, key=lambda x: x.potential_savings, reverse=True)
    
    def filter_races_by_budget(self, races: List[Race], max_budget: float, 
                              prefer_early_bird: bool = True) -> List[Race]:
        """Filter races that fit within budget"""
        affordable_races = []
        
        for race in races:
            price = race.early_bird_price if (prefer_early_bird and race.is_early_bird_available) else race.normal_price
            if price <= max_budget:
                affordable_races.append(race)
        
        return affordable_races
    
    def filter_races_by_quality(self, races: List[Race], min_quality: float = 3.0,
                               max_difficulty: float = 4.0) -> List[Race]:
        """Filter races by quality and difficulty preferences"""
        return [
            race for race in races 
            if race.quality_rating >= min_quality and race.difficulty_rating <= max_difficulty
        ]
    
    def _random_date(self, start_date: date, end_date: date) -> date:
        """Generate a random date between start and end dates, preferring weekends"""
        days_between = (end_date - start_date).days
        
        # Generate multiple random dates and prefer weekends
        for _ in range(10):  # Try up to 10 times to get a weekend
            random_days = random.randint(0, days_between)
            candidate_date = start_date + timedelta(days=random_days)
            
            # Weekend preference (Saturday=5, Sunday=6)
            if candidate_date.weekday() >= 5:
                return candidate_date
        
        # Fallback to any random date if no weekend found
        random_days = random.randint(0, days_between)
        return start_date + timedelta(days=random_days)
    
    def _random_race_time(self) -> str:
        """Generate realistic race start times"""
        race_times = [
            "07:00", "07:30", "08:00", "08:30", "09:00", "09:30",
            "10:00", "17:00", "18:00", "19:00"  # Some evening races
        ]
        return random.choice(race_times)
    
    def generate_comprehensive_race_database(self) -> Dict[str, Any]:
        """Generate a comprehensive race database with all race types"""
        today = date.today()
        end_date = today + timedelta(days=365)  # Next year
        
        # Generate different types of races
        regular_races = self.generate_races(today, end_date, 40)
        premium_races = self.generate_premium_races(today, end_date, 8)
        budget_races = self.generate_budget_friendly_races(today, end_date, 12)
        
        all_races = regular_races + premium_races + budget_races
        
        # Calculate statistics
        total_races = len(all_races)
        early_bird_available = len([r for r in all_races if r.is_early_bird_available])
        avg_savings = sum([r.potential_savings for r in all_races]) / total_races
        avg_quality = sum([r.quality_rating for r in all_races]) / total_races
        
        return {
            "races": [race.dict() for race in all_races],
            "statistics": {
                "total_races": total_races,
                "early_bird_available": early_bird_available,
                "average_potential_savings": round(avg_savings, 2),
                "average_quality_rating": round(avg_quality, 1),
                "price_range": {
                    "min": min([r.early_bird_price for r in all_races]),
                    "max": max([r.normal_price for r in all_races])
                }
            },
            "early_bird_opportunities": [
                race.dict() for race in self.find_early_bird_opportunities(all_races, 30)
            ],
            "generated_at": datetime.now().isoformat()
        }
