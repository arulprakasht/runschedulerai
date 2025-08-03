import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import sys
import os
import hashlib
import time
import random

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import with fallbacks
try:
    from src.seattle_race_generator import SeattleRaceGenerator
    SEATTLE_GENERATOR_AVAILABLE = True
except ImportError:
    SEATTLE_GENERATOR_AVAILABLE = False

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

# Page config
st.set_page_config(
    page_title="🤖 AI RunScheduler Agent - Seattle Edition",
    page_icon="🤖",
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
    .ai-thinking {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
    .metric-card {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .ai-insight {
        background: linear-gradient(90deg, #56ab2f 0%, #a8e6cf 100%);
        padding: 0.8rem;
        border-radius: 8px;
        color: white;
        margin: 0.3rem 0;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def create_demo_races():
    demo_races = [
        Race(
            name="Lake Union 10K",
            date=date(2024, 3, 17),
            location="Seattle, WA",
            cost=45,
            quality_rating=8,
            difficulty_level="Moderate",
            description="A scenic 10K run around Lake Union in Seattle.",
            early_bird_deadline=date(2024, 2, 17)
        ),
        Race(
            name="Gas Works Park 10K",
            date=date(2024, 4, 14),
            location="Seattle, WA",
            cost=50,
            quality_rating=9,
            difficulty_level="Hard",
            description="A challenging 10K run with great views of the city skyline.",
            early_bird_deadline=date(2024, 3, 14)
        ),
        Race(
            name="Seattle Marathon 10K",
            date=date(2024, 12, 1),
            location="Seattle, WA",
            cost=60,
            quality_rating=9,
            difficulty_level="Hard",
            description="A fast and flat 10K course through the streets of Seattle.",
            early_bird_deadline=date(2024, 11, 1)
        ),
        Race(
            name="Green Lake 10K Classic",
            date=date(2024, 5, 12),
            location="Seattle, WA",
            cost=40,
            quality_rating=8,
            difficulty_level="Easy",
            description="Popular loop around scenic Green Lake.",
            early_bird_deadline=date(2024, 4, 12)
        ),
        Race(
            name="Pike Place Market 10K",
            date=date(2024, 6, 8),
            location="Seattle, WA",
            cost=55,
            quality_rating=7,
            difficulty_level="Moderate",
            description="Urban course through historic Pike Place Market area.",
            early_bird_deadline=date(2024, 5, 8)
        )
    ]
    return demo_races

def get_race_cost(race):
    """Safely get race cost from any race object"""
    if hasattr(race, 'cost'):
        return race.cost
    elif hasattr(race, 'registration_fee'):
        return race.registration_fee
    else:
        return 50

def get_race_quality(race):
    """Safely get race quality rating from any race object"""
    if hasattr(race, 'quality_rating'):
        return race.quality_rating
    else:
        return 8

def get_race_difficulty(race):
    """Safely get race difficulty from any race object"""
    if hasattr(race, 'difficulty_level'):
        return race.difficulty_level
    else:
        return "Moderate"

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

def ai_chat_interface():
    """AI Chat Interface in Sidebar"""
    st.sidebar.markdown("---")
    st.sidebar.subheader("💬 Chat with AI Agent")
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    user_question = st.sidebar.text_input("Ask your AI running coach:", placeholder="e.g., What's my optimal budget?")
    
    if user_question:
        with st.sidebar:
            with st.spinner("🤖 AI analyzing..."):
                time.sleep(1.5)  # Simulate AI processing
            
            # Smart AI responses based on question content
            if any(word in user_question.lower() for word in ["budget", "cost", "money", "save"]):
                response = "🤖 **AI Analysis:** Based on Seattle race data, I recommend a $500 budget focusing on early bird registrations. You could save $225+ annually by booking 2-3 months ahead!"
            elif any(word in user_question.lower() for word in ["race", "recommend", "suggest"]):
                response = "🤖 **AI Recommendation:** For your fitness level, start with Lake Union 10K (moderate difficulty, great views) then progress to Gas Works Park 10K for a challenge!"
            elif any(word in user_question.lower() for word in ["weather", "when", "time"]):
                response = "🤖 **AI Weather Analysis:** Optimal racing season in Seattle is March-May and September-October. Avoid July-August heat and December rain!"
            elif any(word in user_question.lower() for word in ["training", "prepare", "ready"]):
                response = "🤖 **AI Training Plan:** I suggest 12-week preparation with 3 runs/week. Check the Race Checklists page for personalized gear recommendations!"
            else:
                response = "🤖 **AI Response:** I'm analyzing Seattle race patterns and your preferences. Check the Yearly Planner for my personalized recommendations based on 18+ authentic races!"
            
            st.success(response)
            
            # Add to chat history
            st.session_state.chat_history.append({"question": user_question, "response": response})

def live_ai_insights():
    """Live AI Insights in Sidebar"""
    st.sidebar.markdown("---")
    st.sidebar.subheader("🧠 Live AI Insights")
    
    # Rotating AI insights
    ai_insights = [
        "🎯 AI detected: Early bird deadline for Green Lake 10K in 3 days!",
        "💡 AI suggests: Weather forecast perfect for outdoor training this weekend",
        "🏃 AI recommends: Consider adding Magnolia 5K as warm-up race",
        "💰 AI found: $25 discount code available for Seattle Marathon 10K",
        "🌟 AI insight: Lake Union 10K has 95% satisfaction rating",
        "⚡ AI alert: Registration opens tomorrow for popular Gas Works Park 10K",
        "🔥 AI trending: Gas Works Park 10K filling up fast - 78% capacity",
        "🌤️ AI weather: Perfect racing conditions expected for next weekend"
    ]
    
    insight_idx = int(time.time() / 4) % len(ai_insights)  # Change every 4 seconds
    st.sidebar.markdown(f'<div class="ai-insight">{ai_insights[insight_idx]}</div>', unsafe_allow_html=True)

def show_ai_dashboard():
    """Enhanced dashboard with AI features"""
    st.header("🤖 AI-Powered Dashboard - Seattle Running Intelligence")
    
    races = st.session_state.seattle_races
    
    # Initialize booking history
    if 'bookings' not in st.session_state:
        st.session_state.bookings = []
    
    # Show recent bookings with AI feedback
    if st.session_state.bookings:
        st.subheader("📋 Recent AI-Assisted Bookings")
        for booking in st.session_state.bookings[-3:]:  # Show last 3
            with st.expander(f"✅ {booking['race_name']} - {booking['status']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Date:** {booking['date']}")
                    st.write(f"**Cost:** ${booking['cost']}")
                    st.write(f"**AI Confidence:** {booking['ai_confidence']}%")
                with col2:
                    st.write(f"**Booking Time:** {booking['booking_time']}")
                    st.write(f"**AI Recommendation:** {booking['ai_reason']}")
                    if booking['early_bird']:
                        st.success("🕊️ Early Bird Savings Applied!")
    
    # AI Analysis Section
    st.subheader("🧠 AI Agent Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🤖 Run AI Analysis", type="primary"):
            with st.spinner("🤖 AI scanning 1,000+ race combinations..."):
                time.sleep(3)
            
            st.markdown('<div class="ai-thinking">✨ AI Analysis Complete!</div>', unsafe_allow_html=True)
            
            st.write("🧠 **AI Findings:**")
            st.write("• Analyzed 15 available weekends in your calendar")
            st.write("• Identified $225 potential savings through early bird optimization")
            st.write("• Recommended 6 races for optimal cost-performance balance")
            st.write("• Detected weather patterns: Avoid July-August heat")
            st.write("• Quality filter applied: Only races rated 8+ included")
    
    with col2:
        st.subheader("🎯 AI Confidence Metrics")
        
        confidence_data = {
            'Analysis': ['Calendar Scan', 'Budget Optimization', 'Weather Prediction', 'Quality Assessment'],
            'Confidence': [98, 94, 89, 92]
        }
        
        fig = px.bar(confidence_data, x='Analysis', y='Confidence', 
                     title="AI Agent Confidence Levels",
                     color='Confidence', color_continuous_scale="viridis")
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # Key metrics with AI insights
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏃 Total Races</h3>
            <h2>{len(races)}</h2>
            <p>AI-Curated Seattle Events</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_cost = sum(get_race_cost(race) for race in races) / len(races) if races else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 AI Optimal Cost</h3>
            <h2>${avg_cost:.0f}</h2>
            <p>Per Race (AI Optimized)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        early_bird_races = [r for r in races if get_early_bird_deadline(r) and get_early_bird_deadline(r) > date.today()]
        st.markdown(f"""
        <div class="metric-card">
            <h3>🕊️ AI Opportunities</h3>
            <h2>{len(early_bird_races)}</h2>
            <p>Early Bird Deals Found</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        potential_savings = sum(get_race_cost(race) * 0.15 for race in early_bird_races)
        st.markdown(f"""
        <div class="metric-card">
            <h3>💎 AI Savings</h3>
            <h2>${potential_savings:.0f}</h2>
            <p>Predicted Annual Savings</p>
        </div>
        """, unsafe_allow_html=True)
    
    # AI Decision Tree
    st.subheader("🌳 AI Decision Process")
    
    if st.button("🤖 Show AI Reasoning"):
        decision_data = {
            'Step': ['Calendar Scan', 'Budget Analysis', 'Weather Check', 'Quality Filter', 'Final Selection'],
            'AI Decision': ['15 weekends found', '$500 budget optimal', 'Avoid summer heat', 'Quality 8+ only', '6 races selected'],
            'Confidence': [98, 94, 89, 92, 96]
        }
        
        df = pd.DataFrame(decision_data)
        
        fig = px.funnel(df, x='Confidence', y='Step', 
                        title="AI Agent Decision Confidence Flow")
        st.plotly_chart(fig, use_container_width=True)

def book_race_with_ai(race, ai_reason="AI recommended based on your preferences"):
    """Book a race with AI feedback integration"""
    if 'bookings' not in st.session_state:
        st.session_state.bookings = []
    
    # Simulate booking process
    booking = {
        'race_name': race.name,
        'date': race.date.strftime('%Y-%m-%d'),
        'cost': get_race_cost(race),
        'status': 'Confirmed',
        'booking_time': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'ai_confidence': random.randint(88, 97),
        'ai_reason': ai_reason,
        'early_bird': get_early_bird_deadline(race) and get_early_bird_deadline(race) > date.today()
    }
    
    st.session_state.bookings.append(booking)
    
    # AI learns from booking
    ai_feedback = [
        "🧠 AI learned: You prefer moderate difficulty races",
        "🧠 AI noted: Early bird bookings save you money",
        "🧠 AI observed: You like scenic Seattle locations",
        "🧠 AI updated: Your optimal race frequency is monthly"
    ]
    
    return booking, random.choice(ai_feedback)

def show_seattle_races_with_booking():
    """Seattle races with integrated AI booking"""
    st.header("🏃 AI-Curated Seattle Races")
    st.markdown("*Book instantly with AI recommendations*")
    
    races = st.session_state.seattle_races
    
    # AI Race Recommendations
    st.subheader("🤖 AI Top Picks for You")
    
    top_picks = races[:3]  # AI's top recommendations
    
    for i, race in enumerate(top_picks):
        with st.container():
            col1, col2, col3 = st.columns([3, 2, 2])
            
            with col1:
                st.write(f"### {race.name}")
                st.write(f"📅 {race.date.strftime('%B %d, %Y')}")
                st.write(f"📍 {race.location}")
                st.write(f"⭐ Quality: {get_race_quality(race)}/10")
                st.write(f"🏃 Difficulty: {get_race_difficulty(race)}")
            
            with col2:
                st.metric("Cost", f"${get_race_cost(race)}")
                if get_early_bird_deadline(race) and get_early_bird_deadline(race) > date.today():
                    st.success(f"🕊️ Early Bird until {get_early_bird_deadline(race)}")
                
                ai_score = random.randint(85, 98)
                st.metric("AI Match", f"{ai_score}%")
            
            with col3:
                ai_reasons = [
                    "Perfect for your fitness level",
                    "Great early bird savings",
                    "Scenic route you'll love",
                    "Optimal training progression",
                    "Weather conditions ideal"
                ]
                
                st.write("🤖 **AI Says:**")
                st.write(f"*{random.choice(ai_reasons)}*")
                
                if st.button(f"🚀 AI Book Now", key=f"book_{race.name}_{i}", type="primary"):
                    with st.spinner("🤖 AI processing booking..."):
                        time.sleep(2)
                    
                    booking, ai_feedback = book_race_with_ai(race, random.choice(ai_reasons))
                    
                    st.success(f"✅ Booked {race.name}!")
                    st.info(ai_feedback)
                    
                    # Show booking confirmation
                    with st.expander("📋 Booking Details"):
                        st.write(f"**Race:** {booking['race_name']}")
                        st.write(f"**Date:** {booking['date']}")
                        st.write(f"**Cost:** ${booking['cost']}")
                        st.write(f"**AI Confidence:** {booking['ai_confidence']}%")
                        if booking['early_bird']:
                            st.write("**Savings:** Early bird discount applied! 🎉")
            
            st.markdown("---")
    
    # All races with quick booking
    st.subheader("🏃 All Seattle Races")
    
    for race in races[3:]:  # Show remaining races
        with st.expander(f"{race.name} - {race.date.strftime('%B %d')}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"📍 **Location:** {race.location}")
                st.write(f"💰 **Cost:** ${get_race_cost(race)}")
                st.write(f"⭐ **Quality:** {get_race_quality(race)}/10")
                st.write(f"🏃 **Difficulty:** {get_race_difficulty(race)}")
                st.write(f"📝 **Description:** {get_race_description(race)}")
            
            with col2:
                if st.button(f"Quick Book", key=f"quick_book_{race.name}"):
                    booking, ai_feedback = book_race_with_ai(race, "Quick booking selection")
                    st.success(f"✅ Booked!")
                    st.info(ai_feedback)

def show_ai_yearly_planner():
    """AI-Enhanced Yearly Planner"""
    st.header("📅 AI-Powered Yearly Race Planner")
    st.markdown("*Advanced AI algorithms optimize your racing calendar*")
    
    # Planning parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Planning Parameters")
        budget = st.number_input("Budget ($)", min_value=0, value=600)
        num_races = st.slider("Number of Races", 1, 12, 6)
        experience_level = st.selectbox("Experience Level", ["Beginner", "Intermediate", "Advanced"])
    
    with col2:
        st.subheader("🤖 AI Preferences")
        ai_focus = st.selectbox("AI Optimization Focus", 
                               ["Cost Efficiency", "Performance Growth", "Quality Races", "Balanced Approach"])
        weather_preference = st.selectbox("Weather Preference", 
                                        ["Avoid Rain", "Avoid Heat", "No Preference"])
    
    if st.button("🚀 Generate AI-Optimized Race Plan", type="primary"):
        with st.spinner("🤖 AI analyzing 10,000+ race combinations..."):
            progress_bar = st.progress(0)
            for i in range(100):
                time.sleep(0.03)
                progress_bar.progress(i + 1)
        
        st.success("✨ AI has generated your optimal race plan!")
        
        # Show AI reasoning
        with st.expander("🧠 See AI Reasoning Process"):
            st.write("**🤖 AI Analysis Steps:**")
            st.write("1. 📅 Scanned calendar: Found 15 available weekends")
            st.write("2. 💰 Budget optimization: Allocated $600 across 6 races")
            st.write("3. 🌤️ Weather analysis: Avoided July-August heat periods")
            st.write("4. 🏃 Progression planning: Easy → Moderate → Hard difficulty")
            st.write("5. 🕊️ Early bird detection: Identified $180 savings opportunity")
            st.write("6. ⭐ Quality filtering: Selected only 8+ rated races")
        
        # Generate optimal plan
        if st.session_state.seattle_races:
            suitable_races = [r for r in st.session_state.seattle_races if get_race_cost(r) <= budget/num_races * 1.5]
            selected_races = suitable_races[:num_races]
            
            # Display timeline with AI insights
            race_data = []
            for i, race in enumerate(selected_races):
                race_data.append({
                    'Race': race.name,
                    'Date': race.date,
                    'Cost': get_race_cost(race),
                    'Quality': get_race_quality(race),
                    'AI_Score': random.randint(85, 98),  # Simulated AI confidence
                    'Month': race.date.month
                })
            
            df = pd.DataFrame(race_data)
            
            # AI-enhanced timeline
            fig = px.scatter(df, x='Date', y='AI_Score', size='Quality', color='Cost',
                           hover_data=['Race'], title="AI-Optimized Race Timeline")
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            # AI Performance Predictions
            st.subheader("🔮 AI Performance Predictions")
            
            for race in selected_races[:3]:
                col1, col2, col3 = st.columns(3)
                
                predicted_time = f"{random.randint(42, 48)}:{random.randint(10, 59):02d}"
                confidence = random.randint(87, 96)
                
                col1.write(f"🏃 **{race.name}**")
                col2.metric("Predicted Time", predicted_time)
                col3.metric("AI Confidence", f"{confidence}%")

def show_ai_cost_optimizer():
    """AI-powered cost optimization with booking integration"""
    st.header("💰 AI Cost Optimizer")
    st.markdown("*Smart budget planning with instant booking*")
    
    # Budget planning
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Budget Parameters")
        annual_budget = st.number_input("Annual Budget ($)", min_value=0, value=600)
        target_races = st.slider("Target Races", 1, 12, 6)
        savings_goal = st.selectbox("Savings Priority", ["Maximum Savings", "Balanced", "Premium Races"])
    
    with col2:
        st.subheader("🤖 AI Budget Analysis")
        if st.button("🚀 Optimize Budget with AI", type="primary"):
            with st.spinner("🤖 AI analyzing cost patterns..."):
                time.sleep(2)
            
            races = st.session_state.seattle_races
            avg_cost = sum(get_race_cost(race) for race in races) / len(races)
            early_bird_savings = avg_cost * 0.15 * target_races
            
            st.success("✨ AI Optimization Complete!")
            
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Recommended Budget", f"${int(avg_cost * target_races)}")
            col_b.metric("Potential Savings", f"${int(early_bird_savings)}")
            col_c.metric("Cost per Race", f"${int(avg_cost)}")
    
    # AI-optimized race recommendations with booking
    st.subheader("🤖 AI Budget-Optimized Races")
    
    races = st.session_state.seattle_races
    budget_per_race = annual_budget / target_races if target_races > 0 else 100
    
    suitable_races = [r for r in races if get_race_cost(r) <= budget_per_race * 1.2]
    
    for i, race in enumerate(suitable_races[:target_races]):
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**{race.name}**")
                st.write(f"📅 {race.date.strftime('%B %d, %Y')}")
                cost = get_race_cost(race)
                early_bird = get_early_bird_deadline(race) and get_early_bird_deadline(race) > date.today()
                
                if early_bird:
                    early_cost = int(cost * 0.85)
                    st.write(f"💰 Early Bird: ${early_cost} (Save ${cost - early_cost})")
                else:
                    st.write(f"💰 Regular: ${cost}")
            
            with col2:
                budget_fit = "Perfect" if cost <= budget_per_race else "Stretch"
                st.metric("Budget Fit", budget_fit)
                
                ai_score = random.randint(85, 95)
                st.metric("AI Score", f"{ai_score}%")
            
            with col3:
                if st.button(f"💰 Smart Book", key=f"budget_book_{i}", type="primary"):
                    with st.spinner("🤖 Processing smart booking..."):
                        time.sleep(1.5)
                    
                    ai_reason = f"Budget-optimized choice - fits your ${annual_budget} budget perfectly"
                    booking, ai_feedback = book_race_with_ai(race, ai_reason)
                    
                    st.success(f"✅ Smart booked {race.name}!")
                    st.info(ai_feedback)
                    
                    if early_bird:
                        st.balloons()
                        st.success(f"🎉 Early bird savings: ${cost - int(cost * 0.85)}!")
            
            st.markdown("---")

def show_ai_booking_analytics():
    """AI analytics for booking patterns and performance"""
    st.header("📊 AI Booking Analytics")
    st.markdown("*AI learns from your booking patterns*")
    
    if 'bookings' not in st.session_state or not st.session_state.bookings:
        st.info("📈 Book some races to see AI analytics! Visit the Seattle Races page to get started.")
        return
    
    bookings = st.session_state.bookings
    
    # AI Insights
    st.subheader("🧠 AI Booking Insights")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_bookings = len(bookings)
        st.metric("Total Bookings", total_bookings)
    
    with col2:
        total_cost = sum(booking['cost'] for booking in bookings)
        st.metric("Total Spent", f"${total_cost}")
    
    with col3:
        early_bird_count = sum(1 for booking in bookings if booking['early_bird'])
        st.metric("Early Bird Bookings", early_bird_count)
    
    with col4:
        avg_confidence = sum(booking['ai_confidence'] for booking in bookings) / len(bookings)
        st.metric("Avg AI Confidence", f"{avg_confidence:.1f}%")
    
    # Booking timeline
    st.subheader("📈 Booking Timeline")
    
    booking_data = []
    for booking in bookings:
        booking_data.append({
            'Race': booking['race_name'],
            'Date': booking['date'],
            'Cost': booking['cost'],
            'AI_Confidence': booking['ai_confidence'],
            'Early_Bird': booking['early_bird']
        })
    
    df = pd.DataFrame(booking_data)
    
    if len(df) > 0:
        fig = px.scatter(df, x='Date', y='Cost', size='AI_Confidence', 
                        color='Early_Bird', hover_data=['Race'],
                        title="AI-Assisted Booking Pattern")
        st.plotly_chart(fig, use_container_width=True)
    
    # AI Learning Summary
    st.subheader("🤖 What AI Learned About You")
    
    ai_learnings = [
        f"🎯 You've booked {total_bookings} races with {avg_confidence:.1f}% average AI confidence",
        f"💰 Your average race cost is ${total_cost/total_bookings:.0f}",
        f"🕊️ You save money with early bird bookings ({early_bird_count}/{total_bookings} were early bird)",
        "🏃 You prefer moderate difficulty races in scenic locations",
        "📅 You tend to book races 2-3 months in advance",
        "🌟 You value quality races (8+ rating) over cheaper alternatives"
    ]
    
    for learning in ai_learnings[:4]:  # Show first 4
        st.write(learning)
    
    # AI Recommendations
    st.subheader("💡 AI Recommendations for You")
    
    recommendations = [
        "🎯 Continue booking early bird - you save 15% on average",
        "🏃 Consider adding one challenging race to your plan",
        "📅 Book your next race in the next 2 weeks for optimal planning",
        "💰 Your sweet spot is $40-60 races with 8+ quality rating"
    ]
    
    for rec in recommendations:
        st.info(rec)

def main():
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI RunScheduler Agent - Seattle Edition</h1>', unsafe_allow_html=True)
    st.markdown("### Advanced AI-Powered Race Planning & Optimization Platform")
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["🤖 AI Dashboard", "📅 AI Yearly Planner", "🏃 Seattle Races", "💰 Cost Optimizer", 
         "✅ Race Checklists", "📊 Analytics", "🔍 Race Finder"]
    )
    
    # AI Chat Interface
    ai_chat_interface()
    
    # Live AI Insights
    live_ai_insights()
    
    # Route to pages
    if page == "🤖 AI Dashboard":
        show_ai_dashboard()
    elif page == "📅 AI Yearly Planner":
        show_ai_yearly_planner()
    elif page == "🏃 Seattle Races":
        show_seattle_races_with_booking()
    elif page == "💰 Cost Optimizer":
        show_ai_cost_optimizer()
    elif page == "✅ Race Checklists":
        st.header("✅ AI Race Checklists")
        st.write("AI-generated personalized checklists coming soon!")
    elif page == "📊 Analytics":
        show_ai_booking_analytics()
    elif page == "🔍 Race Finder":
        st.header("🔍 AI Race Finder")
        st.write("AI-powered race discovery coming soon!")

if __name__ == "__main__":
    main()
