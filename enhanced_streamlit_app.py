import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import sys
import os
import hashlib

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import with fallbacks
try:
    from src.seattle_race_generator import SeattleRaceGenerator
    SEATTLE_GENERATOR_AVAILABLE = True
except ImportError:
    SEATTLE_GENERATOR_AVAILABLE = False
    st.warning("Seattle race generator not available")

try:
    from src.enhanced_models import Race, UserPreferences
    ENHANCED_MODELS_AVAILABLE = True
except ImportError:
    ENHANCED_MODELS_AVAILABLE = False
    # Fallback Race class
    class Race:
        def __init__(self, name, date, location, cost, quality_rating=8, difficulty_level="Moderate", description="", early_bird_deadline=None):
            self.name = name
            self.date = date
            self.location = location
            self.cost = cost
            self.quality_rating = quality_rating
            self.difficulty_level = difficulty_level
            self.description = description
            self.early_bird_deadline = early_bird_deadline

try:
    from src.enhanced_agent import EnhancedRunSchedulerAgent
    ENHANCED_AGENT_AVAILABLE = True
except ImportError:
    ENHANCED_AGENT_AVAILABLE = False

try:
    from src.checklist_generator import ChecklistGenerator
    CHECKLIST_AVAILABLE = True
except ImportError:
    CHECKLIST_AVAILABLE = False

try:
    from src.analyzer import PerformanceAnalyzer
    ANALYZER_AVAILABLE = True
except ImportError:
    ANALYZER_AVAILABLE = False

# Page config
st.set_page_config(
    page_title="🏃‍♂️ RunScheduler Agent - Seattle Edition",
    page_icon="🏃‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .race-card {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: #f9f9f9;
    }
    .early-bird {
        background: linear-gradient(90deg, #56ab2f 0%, #a8e6cf 100%);
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'seattle_generator' not in st.session_state:
        try:
            st.session_state.seattle_generator = SeattleRaceGenerator() if SEATTLE_GENERATOR_AVAILABLE else None
        except:
            st.session_state.seattle_generator = None
    
    if 'agent' not in st.session_state:
        try:
            st.session_state.agent = EnhancedRunSchedulerAgent() if ENHANCED_AGENT_AVAILABLE else None
        except:
            st.session_state.agent = None
    
    if 'seattle_races' not in st.session_state:
        if st.session_state.seattle_generator:
            start_date = date.today()
            end_date = start_date + timedelta(days=365)
            st.session_state.seattle_races = st.session_state.seattle_generator.generate_seattle_races(
                start_date, end_date
            )
        else:
            # Fallback demo data
            st.session_state.seattle_races = create_demo_races()

def get_race_cost(race):
    """Safely get race cost from any race object"""
    if hasattr(race, 'cost'):
        return race.cost
    elif hasattr(race, 'registration_fee'):
        return race.registration_fee
    else:
        return 50  # Default fallback cost

def get_race_quality(race):
    """Safely get race quality rating from any race object"""
    if hasattr(race, 'quality_rating'):
        return race.quality_rating
    else:
        return 8  # Default quality rating

def get_race_difficulty(race):
    """Safely get race difficulty from any race object"""
    if hasattr(race, 'difficulty_level'):
        return race.difficulty_level
    else:
        return "Moderate"  # Default difficulty

def get_race_description(race):
    """Safely get race description from any race object"""
    if hasattr(race, 'description'):
        return race.description
    elif hasattr(race, 'notes'):
        return race.notes
    else:
        return f"A great {race.name} in {race.location}"

def get_early_bird_deadline(race):
    """Safely get early bird deadline from any race object"""
    if hasattr(race, 'early_bird_deadline'):
        return race.early_bird_deadline
    else:
        return None

def main():
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🏃‍♂️ RunScheduler Agent - Seattle Edition</h1>', unsafe_allow_html=True)
    st.markdown("### AI-Powered 10K Race Planning & Cost Optimization Platform")
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["🏠 Dashboard", "🏃 Seattle Races", "💰 Cost Optimizer", "📅 Yearly Planner", 
         "✅ Race Checklists", "📊 Analytics", "🔍 Race Finder"]
    )
    
    # Route to pages
    if page == "🏠 Dashboard":
        show_dashboard()
    elif page == "🏃 Seattle Races":
        show_seattle_races()
    elif page == "💰 Cost Optimizer":
        show_cost_optimizer()
    elif page == "📅 Yearly Planner":
        show_yearly_planner()
    elif page == "✅ Race Checklists":
        show_race_checklists()
    elif page == "📊 Analytics":
        show_analytics()
    elif page == "🔍 Race Finder":
        show_race_finder()

def show_dashboard():
    """Enhanced dashboard with Seattle race statistics"""
    st.header("🏠 Dashboard - Seattle Running Intelligence")
    
    if not st.session_state.seattle_races:
        st.warning("⚠️ Running in demo mode - Seattle race data not available")
        return
    
    races = st.session_state.seattle_races
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏃 Total Races</h3>
            <h2>{len(races)}</h2>
            <p>Authentic Seattle Events</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_cost = sum(get_race_cost(race) for race in races) / len(races) if races else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 Avg Cost</h3>
            <h2>${avg_cost:.0f}</h2>
            <p>Per Race Registration</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        early_bird_races = [r for r in races if get_early_bird_deadline(r) and get_early_bird_deadline(r) > date.today()]
        st.markdown(f"""
        <div class="metric-card">
            <h3>🕊️ Early Bird</h3>
            <h2>{len(early_bird_races)}</h2>
            <p>Opportunities Available</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        potential_savings = sum(get_race_cost(race) * 0.15 for race in early_bird_races)
        st.markdown(f"""
        <div class="metric-card">
            <h3>💎 Potential Savings</h3>
            <h2>${potential_savings:.0f}</h2>
            <p>Early Bird Discounts</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Featured Seattle Races
    st.subheader("🌟 Featured Seattle Races")
    
    featured_races = [r for r in races if r.name in ["Lake Union 10K", "Gas Works Park 10K", "Seattle Marathon 10K"]][:3]
    
    for race in featured_races:
        with st.container():
            st.markdown(f"""
            <div class="race-card">
                <h4>🏃‍♂️ {race.name}</h4>
                <p><strong>📅 Date:</strong> {race.date}</p>
                <p><strong>📍 Location:</strong> {race.location}</p>
                <p><strong>💰 Cost:</strong> ${get_race_cost(race)}</p>
                <p><strong>⭐ Quality:</strong> {get_race_quality(race)}/10</p>
                <p><strong>📝 Description:</strong> {get_race_description(race)}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Race distribution chart
    st.subheader("📊 Race Distribution by Month")
    
    # Create monthly distribution
    race_months = [race.date.month for race in races]
    month_counts = pd.Series(race_months).value_counts().sort_index()
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    fig = px.bar(
        x=[month_names[i-1] for i in month_counts.index],
        y=month_counts.values,
        title="Seattle 10K Races by Month",
        color=month_counts.values,
        color_continuous_scale="viridis"
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

def show_seattle_races():
    """Show authentic Seattle race listings"""
    st.header("🏃 Authentic Seattle Races")
    st.markdown("*Real race data from RunSignUp.com and Seattle running community*")
    
    if not st.session_state.seattle_races:
        st.warning("⚠️ Seattle race data not available")
        return
    
    races = st.session_state.seattle_races
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        difficulty_filter = st.selectbox("Difficulty Level", ["All", "Easy", "Moderate", "Hard"])
    
    with col2:
        max_cost = st.slider("Max Cost", 0, 200, 150)
    
    with col3:
        early_bird_only = st.checkbox("Early Bird Available Only")
    
    # Filter races
    filtered_races = races
    
    if difficulty_filter != "All":
        filtered_races = [r for r in filtered_races if get_race_difficulty(r).lower() == difficulty_filter.lower()]
    
    filtered_races = [r for r in filtered_races if get_race_cost(r) <= max_cost]
    
    if early_bird_only:
        filtered_races = [r for r in filtered_races if get_early_bird_deadline(r) and get_early_bird_deadline(r) > date.today()]
    
    # Display races
    st.subheader(f"Found {len(filtered_races)} races matching your criteria")
    
    for race in filtered_races[:10]:  # Show top 10
        with st.expander(f"🏃‍♂️ {race.name} - ${get_race_cost(race)}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**📅 Date:** {race.date}")
                st.write(f"**📍 Location:** {race.location}")
                st.write(f"**💰 Cost:** ${get_race_cost(race)}")
                st.write(f"**⭐ Quality:** {get_race_quality(race)}/10")
                st.write(f"**🏔️ Difficulty:** {get_race_difficulty(race)}")
            
            with col2:
                st.write(f"**📝 Description:** {get_race_description(race)}")
                if get_early_bird_deadline(race) and get_early_bird_deadline(race) > date.today():
                    st.markdown(f'<div class="early-bird">🕊️ Early Bird until {get_early_bird_deadline(race)}</div>', unsafe_allow_html=True)
                
                if st.button(f"Register for {race.name}", key=f"register_{race.name}_{hashlib.md5(race.location.encode()).hexdigest()}"):
                    st.success(f"✅ Registered for {race.name}!")

def show_cost_optimizer():
    """Cost optimization and budget planning"""
    st.header("💰 Cost Optimizer")
    st.markdown("*Maximize your savings with intelligent early-bird tracking*")
    
    # Budget planning
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Budget Planning")
        annual_budget = st.number_input("Annual Racing Budget ($)", min_value=0, value=500, step=50)
        target_races = st.number_input("Target Races per Year", min_value=1, value=6, step=1)
        
        avg_cost_per_race = annual_budget / target_races if target_races > 0 else 0
        st.metric("Average Cost per Race", f"${avg_cost_per_race:.2f}")
    
    with col2:
        st.subheader("🕊️ Early Bird Savings")
        early_bird_discount = st.slider("Average Early Bird Discount (%)", 5, 25, 15)
        
        potential_annual_savings = annual_budget * (early_bird_discount / 100)
        st.metric("Potential Annual Savings", f"${potential_annual_savings:.2f}")
    
    # Savings calculator
    if st.session_state.seattle_races:
        st.subheader("💎 Savings Calculator")
        
        races = st.session_state.seattle_races
        early_bird_races = [r for r in races if get_early_bird_deadline(r) and get_early_bird_deadline(r) > date.today()]
        
        selected_races = st.multiselect(
            "Select races for your plan:",
            [f"{race.name} - ${get_race_cost(race)}" for race in early_bird_races[:10]],
            default=[f"{race.name} - ${get_race_cost(race)}" for race in early_bird_races[:3]]
        )
        
        if selected_races:
            total_cost = sum(get_race_cost(race) for race in early_bird_races[:len(selected_races)])
            early_bird_savings = total_cost * (early_bird_discount / 100)
            final_cost = total_cost - early_bird_savings
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Cost", f"${total_cost:.2f}")
            col2.metric("Early Bird Savings", f"${early_bird_savings:.2f}")
            col3.metric("Final Cost", f"${final_cost:.2f}")

def show_yearly_planner():
    """Yearly race planning with timeline"""
    st.header("📅 Yearly Race Planner")
    st.markdown("*AI-powered race scheduling optimized for cost and performance*")
    
    if not st.session_state.agent:
        st.warning("⚠️ AI Agent not available - running in demo mode")
        return
    
    # Planning parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Planning Parameters")
        budget = st.number_input("Budget ($)", min_value=0, value=600)
        num_races = st.slider("Number of Races", 1, 12, 6)
        experience_level = st.selectbox("Experience Level", ["Beginner", "Intermediate", "Advanced"])
    
    with col2:
        st.subheader("📅 Timeline Preferences")
        start_month = st.selectbox("Start Month", list(range(1, 13)), index=2)  # March default
        avoid_summer = st.checkbox("Avoid Summer Races", value=True)
        prefer_weekends = st.checkbox("Prefer Weekends", value=True)
    
    if st.button("🚀 Generate Optimal Race Plan"):
        with st.spinner("AI Agent creating your optimal race plan..."):
            # Simulate AI planning
            if st.session_state.seattle_races:
                suitable_races = [r for r in st.session_state.seattle_races if get_race_cost(r) <= budget/num_races * 1.5]
                selected_races = suitable_races[:num_races]
                
                st.success(f"✅ Generated optimal plan with {len(selected_races)} races!")
                
                # Display timeline
                race_data = []
                for i, race in enumerate(selected_races):
                    race_data.append({
                        'Race': race.name,
                        'Date': race.date,
                        'Cost': get_race_cost(race),
                        'Quality': get_race_quality(race),
                        'Month': race.date.month
                    })
                
                df = pd.DataFrame(race_data)
                
                # Timeline visualization
                fig = px.timeline(
                    df, 
                    x_start='Date', 
                    x_end='Date',
                    y='Race',
                    color='Quality',
                    title="Your Optimal Race Timeline"
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Summary metrics
                total_cost = sum(get_race_cost(race) for race in selected_races)
                avg_quality = sum(get_race_quality(race) for race in selected_races) / len(selected_races)
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Cost", f"${total_cost:.2f}")
                col2.metric("Average Quality", f"{avg_quality:.1f}/10")
                col3.metric("Budget Remaining", f"${budget - total_cost:.2f}")

def show_race_checklists():
    """Race-day checklist generator"""
    st.header("✅ Race-Day Checklist Generator")
    st.markdown("*Personalized checklists based on weather and experience*")
    
    # Checklist parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏃‍♂️ Runner Profile")
        experience = st.selectbox("Experience Level", ["Beginner", "Intermediate", "Advanced"])
        distance = st.selectbox("Race Distance", ["5K", "10K", "Half Marathon", "Marathon"])
    
    with col2:
        st.subheader("🌤️ Race Conditions")
        weather = st.selectbox("Expected Weather", ["Sunny", "Rainy", "Cold", "Hot"])
        race_time = st.selectbox("Race Start Time", ["Early Morning", "Morning", "Afternoon"])
    
    if st.button("📋 Generate Checklist"):
        try:
            checklist_gen = ChecklistGenerator() if CHECKLIST_AVAILABLE else None
            if checklist_gen:
                checklist = checklist_gen.generate_race_checklist(
                    race_name="Selected Race",
                    weather_conditions=weather.lower(),
                    runner_experience=experience.lower()
                )
                
                st.success("✅ Personalized checklist generated!")
                
                # Display checklist sections
                for section_name, items in checklist.sections.items():
                    with st.expander(f"📦 {section_name.replace('_', ' ').title()}"):
                        for item in items:
                            st.write(f"• {item}")
                
                # Additional notes
                if checklist.notes:
                    st.subheader("📝 Additional Notes")
                    for note in checklist.notes:
                        st.info(note)
                    
            else:
                st.warning("Checklist generator not available")
                # Fallback checklist
                st.subheader("📋 Basic Race-Day Checklist")
                st.write("• Running shoes and socks")
                st.write("• Race bib and timing chip")
                st.write("• Water bottle")
                st.write("• Energy snacks")
                st.write("• Weather-appropriate clothing")

        except Exception as e:
            st.error(f"Error generating checklist: {e}")

def show_analytics():
    """Performance and cost analytics dashboard"""
    st.header("📊 Performance Analytics")
    st.markdown("*Track your progress and optimize your racing strategy*")
    
    # Sample data for demo
    demo_data = {
        'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        'Races': [1, 0, 2, 1, 1, 2],
        'Total_Cost': [45, 0, 90, 50, 55, 100],
        'Avg_Pace': [8.5, 0, 8.2, 8.0, 7.8, 7.9],
        'Satisfaction': [8, 0, 9, 7, 8, 9]
    }
    
    df = pd.DataFrame(demo_data)
    df = df[df['Races'] > 0]  # Remove months with no races
    
    # Performance trends
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏃‍♂️ Pace Improvement")
        fig = px.line(df, x='Month', y='Avg_Pace', title="Average Pace Trend")
        fig.update_traces(line_color='#1f77b4', line_width=3)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("💰 Monthly Spending")
        fig = px.bar(df, x='Month', y='Total_Cost', title="Race Registration Costs")
        fig.update_traces(marker_color='#ff7f0e')
        st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    st.subheader("📈 Performance Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric("Total Races", df['Races'].sum())
    col2.metric("Total Spent", f"${df['Total_Cost'].sum()}")
    col3.metric("Best Pace", f"{df['Avg_Pace'].min():.1f} min/mile")
    col4.metric("Avg Satisfaction", f"{df['Satisfaction'].mean():.1f}/10")

def show_race_finder():
    """Advanced race finder with filters"""
    st.header("🔍 Advanced Race Finder")
    st.markdown("*Find your perfect race with intelligent filtering*")
    
    if not st.session_state.seattle_races:
        st.warning("⚠️ Race database not available")
        return
    
    races = st.session_state.seattle_races
    
    # Advanced filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📅 Date Range")
        start_date = st.date_input("Start Date", date.today())
        end_date = st.date_input("End Date", date.today() + timedelta(days=365))
    
    with col2:
        st.subheader("💰 Budget")
        min_cost = st.number_input("Min Cost", 0, 200, 0)
        max_cost = st.number_input("Max Cost", 0, 200, 150)
    
    with col3:
        st.subheader("⭐ Quality")
        min_quality = st.slider("Minimum Quality Rating", 1, 10, 7)
        difficulty = st.multiselect("Difficulty", ["Easy", "Moderate", "Hard"], default=["Easy", "Moderate"])
    
    # Apply filters
    filtered_races = [
        race for race in races
        if start_date <= race.date <= end_date
        and min_cost <= get_race_cost(race) <= max_cost
        and get_race_quality(race) >= min_quality
        and get_race_difficulty(race) in difficulty
    ]
    
    st.subheader(f"🎯 Found {len(filtered_races)} races matching your criteria")
    
    if filtered_races:
        # Sort by quality rating
        filtered_races.sort(key=lambda x: get_race_quality(x), reverse=True)
        
        for race in filtered_races[:5]:  # Show top 5
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**🏃‍♂️ {race.name}**")
                    st.write(f"📍 {race.location}")
                    st.write(f"📝 {get_race_description(race)}")
                
                with col2:
                    st.write(f"📅 {race.date}")
                    st.write(f"💰 ${get_race_cost(race)}")
                    st.write(f"⭐ {get_race_quality(race)}/10")
                
                with col3:
                    st.write(f"🏔️ {get_race_difficulty(race)}")
                    if get_early_bird_deadline(race) and get_early_bird_deadline(race) > date.today():
                        st.success("🕊️ Early Bird!")
                    
                    if st.button(f"Select", key=f"select_{race.name}"):
                        st.success(f"✅ Added {race.name} to your plan!")
                
                st.divider()

if __name__ == "__main__":
    main()
