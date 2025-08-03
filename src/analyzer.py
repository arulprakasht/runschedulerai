"""
Performance and cost analyzer for RunScheduler Agent
Computes cost savings, performance trends, satisfaction metrics, and yearly recommendations
"""
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
import statistics

from .enhanced_models import (
    Race, Run, RaceResult, PerformanceAnalytics, 
    WeatherCondition, RunStatus, YearlyPlan
)


class RunSchedulerAnalyzer:
    """
    Analyzer for computing cost savings, performance trends, 
    satisfaction metrics, and next year suggestions
    """
    
    def __init__(self):
        self.races: List[Race] = []
        self.completed_runs: List[Run] = []
        self.race_results: List[RaceResult] = []
    
    def load_data(self, races: List[Race], runs: List[Run], results: List[RaceResult] = None):
        """Load race and performance data for analysis"""
        self.races = races
        self.completed_runs = [run for run in runs if run.status == RunStatus.COMPLETED]
        self.race_results = results or []
    
    def calculate_cost_savings(self) -> Dict[str, float]:
        """Calculate total cost savings from early bird registrations"""
        total_spent = 0.0
        total_saved = 0.0
        early_bird_count = 0
        total_races = 0
        
        for run in self.completed_runs:
            if run.run_type.value == "race" and run.cost_paid:
                total_races += 1
                total_spent += run.cost_paid
                
                if run.early_bird_registered:
                    early_bird_count += 1
                    # Find the corresponding race to calculate savings
                    race = next((r for r in self.races if r.id == run.race_id), None)
                    if race:
                        savings = race.normal_price - run.cost_paid
                        total_saved += max(0, savings)
        
        early_bird_success_rate = (early_bird_count / total_races * 100) if total_races > 0 else 0
        average_cost_per_race = total_spent / total_races if total_races > 0 else 0
        
        return {
            "total_spent": round(total_spent, 2),
            "total_saved": round(total_saved, 2),
            "average_cost_per_race": round(average_cost_per_race, 2),
            "early_bird_success_rate": round(early_bird_success_rate, 1),
            "total_races": total_races,
            "early_bird_registrations": early_bird_count
        }
    
    def analyze_performance_trends(self) -> Dict[str, Any]:
        """Analyze performance trends over time"""
        if not self.completed_runs:
            return {"error": "No completed runs to analyze"}
        
        # Extract pace data
        pace_data = []
        dates = []
        
        for run in sorted(self.completed_runs, key=lambda x: x.date):
            if run.actual_pace and run.run_type.value == "race":
                try:
                    # Convert pace (MM:SS) to seconds for analysis
                    pace_parts = run.actual_pace.split(':')
                    pace_seconds = int(pace_parts[0]) * 60 + int(pace_parts[1])
                    pace_data.append(pace_seconds)
                    dates.append(run.date)
                except:
                    continue
        
        if len(pace_data) < 2:
            return {"error": "Insufficient pace data for trend analysis"}
        
        # Calculate improvement
        first_pace = pace_data[0]
        last_pace = pace_data[-1]
        improvement_seconds = first_pace - last_pace
        improvement_percentage = (improvement_seconds / first_pace) * 100
        
        # Find best and worst performances
        best_pace_seconds = min(pace_data)
        worst_pace_seconds = max(pace_data)
        
        # Convert back to MM:SS format
        def seconds_to_pace(seconds):
            minutes = seconds // 60
            secs = seconds % 60
            return f"{minutes:02d}:{secs:02d}"
        
        return {
            "total_races_analyzed": len(pace_data),
            "first_race_pace": seconds_to_pace(first_pace),
            "latest_race_pace": seconds_to_pace(last_pace),
            "best_pace": seconds_to_pace(best_pace_seconds),
            "worst_pace": seconds_to_pace(worst_pace_seconds),
            "improvement_seconds": improvement_seconds,
            "improvement_percentage": round(improvement_percentage, 2),
            "average_pace": seconds_to_pace(int(statistics.mean(pace_data))),
            "pace_consistency": round(statistics.stdev(pace_data), 2) if len(pace_data) > 1 else 0
        }
    
    def analyze_seasonal_performance(self) -> Dict[str, Any]:
        """Analyze performance by season and month"""
        monthly_performance = defaultdict(list)
        seasonal_performance = defaultdict(list)
        
        season_map = {
            12: "Winter", 1: "Winter", 2: "Winter",
            3: "Spring", 4: "Spring", 5: "Spring",
            6: "Summer", 7: "Summer", 8: "Summer",
            9: "Fall", 10: "Fall", 11: "Fall"
        }
        
        for run in self.completed_runs:
            if run.actual_pace and run.run_type.value == "race":
                try:
                    pace_parts = run.actual_pace.split(':')
                    pace_seconds = int(pace_parts[0]) * 60 + int(pace_parts[1])
                    
                    month = run.date.month
                    season = season_map[month]
                    
                    monthly_performance[month].append(pace_seconds)
                    seasonal_performance[season].append(pace_seconds)
                except:
                    continue
        
        # Calculate averages
        monthly_averages = {}
        for month, paces in monthly_performance.items():
            if paces:
                avg_seconds = statistics.mean(paces)
                monthly_averages[month] = f"{int(avg_seconds//60):02d}:{int(avg_seconds%60):02d}"
        
        seasonal_averages = {}
        for season, paces in seasonal_performance.items():
            if paces:
                avg_seconds = statistics.mean(paces)
                seasonal_averages[season] = f"{int(avg_seconds//60):02d}:{int(avg_seconds%60):02d}"
        
        # Find best performing months/seasons
        best_month = min(monthly_performance.items(), 
                        key=lambda x: statistics.mean(x[1]) if x[1] else float('inf'),
                        default=(None, []))[0]
        
        best_season = min(seasonal_performance.items(),
                         key=lambda x: statistics.mean(x[1]) if x[1] else float('inf'),
                         default=(None, []))[0]
        
        return {
            "monthly_averages": monthly_averages,
            "seasonal_averages": seasonal_averages,
            "best_performing_month": best_month,
            "best_performing_season": best_season,
            "races_per_month": {month: len(paces) for month, paces in monthly_performance.items()},
            "races_per_season": {season: len(paces) for season, paces in seasonal_performance.items()}
        }
    
    def analyze_satisfaction_metrics(self) -> Dict[str, Any]:
        """Analyze race satisfaction and quality metrics"""
        satisfaction_scores = []
        quality_ratings = []
        weather_performance = defaultdict(list)
        
        for run in self.completed_runs:
            if run.run_type.value == "race":
                if run.satisfaction_rating:
                    satisfaction_scores.append(run.satisfaction_rating)
                
                # Find corresponding race for quality rating
                race = next((r for r in self.races if r.id == run.race_id), None)
                if race:
                    quality_ratings.append(race.quality_rating)
                
                # Weather impact analysis
                if run.weather_condition and run.actual_pace:
                    try:
                        pace_parts = run.actual_pace.split(':')
                        pace_seconds = int(pace_parts[0]) * 60 + int(pace_parts[1])
                        weather_performance[run.weather_condition.value].append(pace_seconds)
                    except:
                        continue
        
        # Calculate satisfaction metrics
        avg_satisfaction = statistics.mean(satisfaction_scores) if satisfaction_scores else 0
        avg_quality = statistics.mean(quality_ratings) if quality_ratings else 0
        
        # Weather impact analysis
        weather_impact = {}
        for weather, paces in weather_performance.items():
            if paces:
                avg_pace = statistics.mean(paces)
                weather_impact[weather] = f"{int(avg_pace//60):02d}:{int(avg_pace%60):02d}"
        
        # Find best and worst rated races
        best_races = [run.name for run in self.completed_runs 
                     if run.satisfaction_rating and run.satisfaction_rating >= 4.5]
        worst_races = [run.name for run in self.completed_runs 
                      if run.satisfaction_rating and run.satisfaction_rating <= 2.5]
        
        return {
            "average_satisfaction": round(avg_satisfaction, 2),
            "average_race_quality": round(avg_quality, 2),
            "total_races_rated": len(satisfaction_scores),
            "weather_performance_impact": weather_impact,
            "best_rated_races": best_races,
            "worst_rated_races": worst_races,
            "satisfaction_distribution": {
                "5_stars": len([s for s in satisfaction_scores if s >= 4.5]),
                "4_stars": len([s for s in satisfaction_scores if 3.5 <= s < 4.5]),
                "3_stars": len([s for s in satisfaction_scores if 2.5 <= s < 3.5]),
                "2_stars": len([s for s in satisfaction_scores if 1.5 <= s < 2.5]),
                "1_star": len([s for s in satisfaction_scores if s < 1.5])
            }
        }
    
    def generate_next_year_recommendations(self, budget: float = 500.0, 
                                         target_races: int = 6) -> Dict[str, Any]:
        """Generate recommendations for next year's racing plan"""
        
        # Analyze current performance to set goals
        performance_analysis = self.analyze_performance_trends()
        seasonal_analysis = self.analyze_seasonal_performance()
        satisfaction_analysis = self.analyze_satisfaction_metrics()
        cost_analysis = self.calculate_cost_savings()
        
        recommendations = {
            "budget_recommendations": self._generate_budget_recommendations(cost_analysis, budget),
            "performance_goals": self._generate_performance_goals(performance_analysis),
            "seasonal_strategy": self._generate_seasonal_strategy(seasonal_analysis),
            "race_selection_criteria": self._generate_race_criteria(satisfaction_analysis),
            "early_bird_strategy": self._generate_early_bird_strategy(cost_analysis),
            "recommended_race_count": self._recommend_race_count(target_races),
            "improvement_focus_areas": self._generate_improvement_areas(performance_analysis, satisfaction_analysis)
        }
        
        return recommendations
    
    def _generate_budget_recommendations(self, cost_analysis: Dict, budget: float) -> Dict[str, Any]:
        """Generate budget-related recommendations"""
        current_avg_cost = cost_analysis.get("average_cost_per_race", 50)
        early_bird_rate = cost_analysis.get("early_bird_success_rate", 0)
        
        recommended_per_race = budget / 6  # Assuming 6 races
        
        return {
            "total_budget": budget,
            "recommended_per_race_budget": round(recommended_per_race, 2),
            "current_average_cost": current_avg_cost,
            "potential_annual_savings": round(cost_analysis.get("total_saved", 0) * 2, 2),
            "early_bird_improvement_needed": max(0, 80 - early_bird_rate),  # Target 80% early bird rate
            "budget_efficiency_tips": [
                "Focus on early bird registrations for 25-40% savings",
                "Consider budget-friendly community races (quality 3.0+)",
                "Plan race calendar 3-6 months in advance",
                "Set up early bird deadline reminders"
            ]
        }
    
    def _generate_performance_goals(self, performance_analysis: Dict) -> Dict[str, Any]:
        """Generate performance improvement goals"""
        if "error" in performance_analysis:
            return {"target_improvement": "5% pace improvement", "focus": "Build consistent race experience"}
        
        current_improvement = performance_analysis.get("improvement_percentage", 0)
        target_improvement = 5.0  # 5% improvement target
        
        return {
            "current_improvement_rate": f"{current_improvement:.1f}%",
            "target_improvement": f"{target_improvement}%",
            "consistency_goal": "Reduce pace variation by 10%",
            "performance_tips": [
                "Maintain consistent training schedule",
                "Focus on race-specific preparation",
                "Track weather impact on performance",
                "Set realistic pace goals for each race"
            ]
        }
    
    def _generate_seasonal_strategy(self, seasonal_analysis: Dict) -> Dict[str, Any]:
        """Generate seasonal racing strategy"""
        best_season = seasonal_analysis.get("best_performing_season")
        best_month = seasonal_analysis.get("best_performing_month")
        
        return {
            "optimal_racing_season": best_season or "Spring/Fall",
            "best_performing_month": best_month or "October",
            "recommended_race_distribution": {
                "Spring": 2,
                "Summer": 1,
                "Fall": 2,
                "Winter": 1
            },
            "seasonal_tips": [
                "Schedule key races during peak performance months",
                "Use summer for training and preparation",
                "Consider weather conditions in race selection",
                "Plan recovery periods between intense racing seasons"
            ]
        }
    
    def _generate_race_criteria(self, satisfaction_analysis: Dict) -> Dict[str, Any]:
        """Generate race selection criteria based on satisfaction"""
        avg_satisfaction = satisfaction_analysis.get("average_satisfaction", 3.5)
        avg_quality = satisfaction_analysis.get("average_race_quality", 3.5)
        
        return {
            "minimum_quality_rating": max(3.0, avg_quality - 0.5),
            "target_satisfaction": min(5.0, avg_satisfaction + 0.5),
            "selection_criteria": [
                f"Quality rating: {max(3.0, avg_quality - 0.5):.1f}+ stars",
                "Early bird availability preferred",
                "Weekend scheduling preferred",
                "Reasonable travel distance",
                "Good weather probability"
            ],
            "race_variety_recommendations": [
                "Mix of competitive and fun runs",
                "Include 1-2 destination races",
                "Balance flat and challenging courses",
                "Consider different race sizes"
            ]
        }
    
    def _generate_early_bird_strategy(self, cost_analysis: Dict) -> Dict[str, Any]:
        """Generate early bird registration strategy"""
        current_rate = cost_analysis.get("early_bird_success_rate", 0)
        
        return {
            "current_early_bird_rate": f"{current_rate:.1f}%",
            "target_rate": "80%",
            "strategy_tips": [
                "Set calendar reminders 3 months before target races",
                "Research and shortlist races in January",
                "Register for key races immediately when registration opens",
                "Join race mailing lists for early notifications",
                "Consider race packages for multiple events"
            ],
            "potential_annual_savings": round(cost_analysis.get("total_saved", 0) * 2, 2)
        }
    
    def _recommend_race_count(self, target_races: int) -> Dict[str, Any]:
        """Recommend optimal number of races"""
        return {
            "recommended_count": target_races,
            "distribution": {
                "key_races": 2,  # Main goal races
                "training_races": 2,  # Preparation races
                "fun_races": 2  # Enjoyment/variety races
            },
            "spacing_recommendations": [
                "4-6 weeks between key races",
                "2-3 weeks minimum between any races",
                "Plan recovery weeks after key races",
                "Consider seasonal training cycles"
            ]
        }
    
    def _generate_improvement_areas(self, performance_analysis: Dict, 
                                  satisfaction_analysis: Dict) -> List[str]:
        """Generate specific improvement focus areas"""
        areas = []
        
        # Performance-based recommendations
        if "error" not in performance_analysis:
            consistency = performance_analysis.get("pace_consistency", 0)
            if consistency > 30:  # High variation in pace
                areas.append("Focus on consistent pacing strategy")
            
            improvement = performance_analysis.get("improvement_percentage", 0)
            if improvement < 2:
                areas.append("Increase training intensity for better race performance")
        
        # Satisfaction-based recommendations
        avg_satisfaction = satisfaction_analysis.get("average_satisfaction", 3.5)
        if avg_satisfaction < 4.0:
            areas.append("Research race reviews and quality ratings before registration")
            areas.append("Consider race logistics and organization quality")
        
        # Weather-based recommendations
        weather_impact = satisfaction_analysis.get("weather_performance_impact", {})
        if weather_impact:
            areas.append("Develop weather-specific race strategies")
        
        # General recommendations
        areas.extend([
            "Maintain detailed race logs for better analysis",
            "Set specific, measurable goals for each race",
            "Build a support network of fellow runners"
        ])
        
        return areas[:5]  # Return top 5 recommendations
    
    def generate_comprehensive_analytics(self, user_id: str) -> PerformanceAnalytics:
        """Generate comprehensive analytics report"""
        cost_analysis = self.calculate_cost_savings()
        performance_analysis = self.analyze_performance_trends()
        seasonal_analysis = self.analyze_seasonal_performance()
        satisfaction_analysis = self.analyze_satisfaction_metrics()
        
        # Extract key metrics
        best_pace = performance_analysis.get("best_pace") if "error" not in performance_analysis else None
        worst_pace = performance_analysis.get("worst_pace") if "error" not in performance_analysis else None
        improvement = performance_analysis.get("improvement_percentage", 0) if "error" not in performance_analysis else 0
        
        return PerformanceAnalytics(
            user_id=user_id,
            analysis_date=date.today(),
            average_pace=performance_analysis.get("average_pace") if "error" not in performance_analysis else None,
            pace_improvement=improvement,
            best_race_time=best_pace,
            worst_race_time=worst_pace,
            total_spent=cost_analysis["total_spent"],
            total_saved=cost_analysis["total_saved"],
            average_cost_per_race=cost_analysis["average_cost_per_race"],
            early_bird_success_rate=cost_analysis["early_bird_success_rate"],
            average_satisfaction=satisfaction_analysis["average_satisfaction"],
            best_rated_races=satisfaction_analysis["best_rated_races"],
            worst_rated_races=satisfaction_analysis["worst_rated_races"],
            best_performing_months=seasonal_analysis.get("best_performing_month", []) if isinstance(seasonal_analysis.get("best_performing_month"), list) else [seasonal_analysis.get("best_performing_month")] if seasonal_analysis.get("best_performing_month") else [],
            recommended_improvements=[
                "Focus on early bird registrations",
                "Maintain consistent training schedule",
                "Track weather impact on performance"
            ]
        )
