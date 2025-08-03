"""
Streamlit Web UI for RunScheduler Agent
"""
import streamlit as st
import pandas as pd
import json
from datetime import datetime, date, timedelta
import plotly.express as px
import plotly.graph_objects as go

from src.run_scheduler import RunSchedulerAgent
from src.models import UserPreferences, RunStatus, RunType


def init_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = RunSchedulerAgent()
    if 'plan_created' not in st.session_state:
        st.session_state.plan_created = False


def main():
    """Main Streamlit app"""
    st.set_page_config(
        page_title="RunScheduler Agent",
        page_icon="🏃‍♂️",
        layout="wide"
    )
    
    init_session_state()
    
    # Header
    st.title("🏃‍♂️ RunScheduler Agent")
    st.subheader("AI-Powered 10K Run Planning & Tracking")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Dashboard", "Create Plan", "Manage Runs", "Statistics", "Settings"]
    )
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Create Plan":
        show_create_plan()
    elif page == "Manage Runs":
        show_manage_runs()
    elif page == "Statistics":
        show_statistics()
    elif page == "Settings":
        show_settings()


def show_dashboard():
    """Show main dashboard"""
    st.header("📊 Dashboard")
    
    agent = st.session_state.agent
    
    if not agent.current_plan:
        st.warning("No active plan found. Please create a plan first!")
        if st.button("Create New Plan"):
            st.session_state.page = "Create Plan"
            st.rerun()
        return
    
    # Plan overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Target Runs", 
            agent.current_plan.target_runs,
            help="Total number of runs planned"
        )
    
    with col2:
        st.metric(
            "Completed", 
            agent.current_plan.completed_runs,
            delta=f"{agent.current_plan.completed_runs - (agent.current_plan.target_runs - len(agent.current_plan.runs))}"
        )
    
    with col3:
        remaining = agent.current_plan.target_runs - agent.current_plan.completed_runs
        st.metric("Remaining", remaining)
    
    with col4:
        if agent.current_plan.target_runs > 0:
            progress = (agent.current_plan.completed_runs / agent.current_plan.target_runs) * 100
        else:
            progress = 0
        st.metric("Progress", f"{progress:.1f}%")
    
    # Progress bar
    st.progress(progress / 100)
    
    # Upcoming runs
    st.subheader("📅 Upcoming Runs (Next 7 Days)")
    upcoming_runs = agent.get_upcoming_runs(7)
    
    if upcoming_runs:
        upcoming_df = pd.DataFrame([
            {
                "Date": run.date,
                "Time": run.time,
                "Name": run.name,
                "Distance (km)": run.distance,
                "Type": run.run_type.value.title(),
                "Status": run.status.value.title(),
                "Location": run.location
            }
            for run in upcoming_runs
        ])
        st.dataframe(upcoming_df, use_container_width=True)
    else:
        st.info("No upcoming runs in the next 7 days")
    
    # Quick actions
    st.subheader("🚀 Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📝 Log All Runs to Sheets"):
            with st.spinner("Logging runs..."):
                if agent.log_all_runs():
                    st.success("✅ Runs logged successfully!")
                else:
                    st.error("❌ Failed to log runs")
    
    with col2:
        if st.button("📅 Optimize Schedule"):
            with st.spinner("Optimizing schedule..."):
                agent.optimize_schedule()
                st.success("✅ Schedule optimized!")
    
    with col3:
        if st.button("🎲 Generate Sample Data"):
            with st.spinner("Generating sample data..."):
                data = agent.generate_sample_data()
                st.success(f"✅ Generated {data['total_events']} events!")


def show_create_plan():
    """Show plan creation page"""
    st.header("🤖 Create AI-Powered Run Plan")
    
    agent = st.session_state.agent
    
    # User preferences form
    with st.form("preferences_form"):
        st.subheader("👤 User Preferences")
        
        col1, col2 = st.columns(2)
        
        with col1:
            target_runs = st.number_input("Target Number of Runs", min_value=1, max_value=50, value=10)
            max_distance = st.number_input("Maximum Distance (km)", min_value=1.0, max_value=50.0, value=15.0)
            min_distance = st.number_input("Minimum Distance (km)", min_value=1.0, max_value=20.0, value=5.0)
        
        with col2:
            preferred_times = st.multiselect(
                "Preferred Run Times",
                ["06:00", "06:30", "07:00", "07:30", "08:00", "17:00", "17:30", "18:00", "18:30", "19:00"],
                default=["07:00", "18:00"]
            )
            
            preferred_days = st.multiselect(
                "Preferred Days",
                ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
                default=["monday", "wednesday", "friday", "saturday"]
            )
            
            locations = st.text_area(
                "Preferred Locations (one per line)",
                value="Central Park\nLocal trails\nCity center"
            ).split('\n')
        
        submitted = st.form_submit_button("🚀 Create Plan")
        
        if submitted:
            # Set preferences
            preferences = UserPreferences(
                preferred_run_times=preferred_times,
                preferred_days=preferred_days,
                max_distance=max_distance,
                min_distance=min_distance,
                location_preferences=[loc.strip() for loc in locations if loc.strip()]
            )
            
            agent.set_user_preferences(preferences)
            
            # Create plan
            with st.spinner("🤖 Creating AI-powered run plan..."):
                plan = agent.create_run_plan(target_runs)
                st.session_state.plan_created = True
            
            with st.spinner("📅 Optimizing schedule..."):
                agent.optimize_schedule()
            
            st.success(f"✅ Created plan with {len(plan.runs)} runs!")
            
            # Show plan summary
            st.subheader("📋 Plan Summary")
            runs_df = pd.DataFrame([
                {
                    "ID": run.id,
                    "Date": run.date,
                    "Time": run.time,
                    "Name": run.name,
                    "Distance (km)": run.distance,
                    "Type": run.run_type.value.title(),
                    "Status": run.status.value.title(),
                    "Location": run.location
                }
                for run in sorted(plan.runs, key=lambda x: x.date)
            ])
            
            st.dataframe(runs_df, use_container_width=True)


def show_manage_runs():
    """Show run management page"""
    st.header("🏃‍♂️ Manage Runs")
    
    agent = st.session_state.agent
    
    if not agent.current_plan:
        st.warning("No active plan found. Please create a plan first!")
        return
    
    # Tabs for different actions
    tab1, tab2, tab3 = st.tabs(["All Runs", "Register for Race", "Complete Run"])
    
    with tab1:
        st.subheader("📋 All Runs")
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All"] + [status.value.title() for status in RunStatus]
            )
        
        with col2:
            type_filter = st.selectbox(
                "Filter by Type",
                ["All"] + [run_type.value.title() for run_type in RunType]
            )
        
        with col3:
            date_filter = st.selectbox(
                "Filter by Date",
                ["All", "Past", "Today", "Future", "This Week", "This Month"]
            )
        
        # Apply filters
        filtered_runs = agent.current_plan.runs
        
        if status_filter != "All":
            filtered_runs = [r for r in filtered_runs if r.status.value.title() == status_filter]
        
        if type_filter != "All":
            filtered_runs = [r for r in filtered_runs if r.run_type.value.title() == type_filter]
        
        # Date filtering
        today = date.today()
        if date_filter == "Past":
            filtered_runs = [r for r in filtered_runs if r.date < today]
        elif date_filter == "Today":
            filtered_runs = [r for r in filtered_runs if r.date == today]
        elif date_filter == "Future":
            filtered_runs = [r for r in filtered_runs if r.date > today]
        elif date_filter == "This Week":
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            filtered_runs = [r for r in filtered_runs if week_start <= r.date <= week_end]
        elif date_filter == "This Month":
            filtered_runs = [r for r in filtered_runs if r.date.month == today.month and r.date.year == today.year]
        
        # Display filtered runs
        if filtered_runs:
            runs_df = pd.DataFrame([
                {
                    "ID": run.id,
                    "Date": run.date,
                    "Time": run.time,
                    "Name": run.name,
                    "Distance (km)": run.distance,
                    "Type": run.run_type.value.title(),
                    "Status": run.status.value.title(),
                    "Location": run.location,
                    "Notes": run.notes or ""
                }
                for run in sorted(filtered_runs, key=lambda x: x.date)
            ])
            
            st.dataframe(runs_df, use_container_width=True)
        else:
            st.info("No runs match the selected filters")
    
    with tab2:
        st.subheader("✅ Register for Race")
        
        # Get available races
        races = [run for run in agent.current_plan.runs 
                if run.run_type == RunType.RACE and run.status == RunStatus.PLANNED]
        
        if races:
            race_options = {f"{race.name} - {race.date} ({race.distance}km)": race.id for race in races}
            selected_race = st.selectbox("Select Race to Register", list(race_options.keys()))
            
            if st.button("Register for Race"):
                race_id = race_options[selected_race]
                if agent.register_for_race(race_id):
                    st.success(f"✅ Successfully registered for {selected_race}")
                else:
                    st.error("❌ Failed to register for race")
        else:
            st.info("No races available for registration")
    
    with tab3:
        st.subheader("🏆 Complete Run")
        
        # Get runs that can be completed
        completable_runs = [run for run in agent.current_plan.runs 
                          if run.status in [RunStatus.PLANNED, RunStatus.REGISTERED]]
        
        if completable_runs:
            run_options = {f"{run.name} - {run.date} ({run.distance}km)": run.id for run in completable_runs}
            selected_run = st.selectbox("Select Run to Complete", list(run_options.keys()))
            
            col1, col2 = st.columns(2)
            with col1:
                actual_distance = st.number_input("Actual Distance (km)", min_value=0.1, value=10.0)
            with col2:
                notes = st.text_area("Notes about the run")
            
            if st.button("Mark as Completed"):
                run_id = run_options[selected_run]
                if agent.complete_run(run_id, actual_distance, notes):
                    st.success(f"🏆 Successfully completed {selected_run}")
                else:
                    st.error("❌ Failed to complete run")
        else:
            st.info("No runs available to complete")


def show_statistics():
    """Show statistics and analytics"""
    st.header("📊 Statistics & Analytics")
    
    agent = st.session_state.agent
    stats = agent.get_statistics()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Runs", stats.get('total_runs', 0))
    
    with col2:
        st.metric("Completed Runs", stats.get('completed_runs', 0))
    
    with col3:
        st.metric("Total Distance", f"{stats.get('total_distance', 0):.1f} km")
    
    with col4:
        st.metric("Average Distance", f"{stats.get('avg_distance', 0):.1f} km")
    
    # Charts
    if agent.current_plan and agent.current_plan.runs:
        col1, col2 = st.columns(2)
        
        with col1:
            # Runs by type
            type_counts = stats.get('runs_by_type', {})
            if type_counts:
                fig_type = px.pie(
                    values=list(type_counts.values()),
                    names=list(type_counts.keys()),
                    title="Runs by Type"
                )
                st.plotly_chart(fig_type, use_container_width=True)
        
        with col2:
            # Runs by status
            status_counts = stats.get('runs_by_status', {})
            if status_counts:
                fig_status = px.pie(
                    values=list(status_counts.values()),
                    names=list(status_counts.keys()),
                    title="Runs by Status"
                )
                st.plotly_chart(fig_status, use_container_width=True)
        
        # Timeline chart
        st.subheader("📅 Run Timeline")
        runs_df = pd.DataFrame([
            {
                "Date": run.date,
                "Distance": run.distance,
                "Type": run.run_type.value.title(),
                "Status": run.status.value.title(),
                "Name": run.name
            }
            for run in sorted(agent.current_plan.runs, key=lambda x: x.date)
        ])
        
        if not runs_df.empty:
            fig_timeline = px.scatter(
                runs_df,
                x="Date",
                y="Distance",
                color="Type",
                symbol="Status",
                hover_data=["Name"],
                title="Run Distance Over Time"
            )
            st.plotly_chart(fig_timeline, use_container_width=True)
    
    # Export data
    st.subheader("📁 Export Data")
    if st.button("Export Statistics as JSON"):
        filename = f"run_statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2, default=str)
        st.success(f"📁 Statistics exported to {filename}")


def show_settings():
    """Show settings page"""
    st.header("⚙️ Settings")
    
    st.subheader("🔧 Configuration")
    
    # API Keys
    st.text("API Keys (set in .env file)")
    openai_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    
    # Google Credentials
    st.text("Google API Credentials")
    st.info("Place your credentials.json file in the project root directory for Google Calendar and Sheets integration.")
    
    # Data Management
    st.subheader("📁 Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Clear Current Plan"):
            st.session_state.agent.current_plan = None
            st.success("Plan cleared!")
    
    with col2:
        if st.button("🔄 Reset Session"):
            for key in st.session_state.keys():
                del st.session_state[key]
            st.success("Session reset!")
    
    # About
    st.subheader("ℹ️ About")
    st.info("""
    **RunScheduler Agent** is an AI-powered tool for planning, registering, and tracking 10K runs.
    
    **Features:**
    - AI-powered run planning using OpenAI/LangChain
    - Google Calendar integration for availability checking
    - Google Sheets logging for run tracking
    - Mock race data generation
    - Comprehensive statistics and analytics
    
    **Tech Stack:**
    - Python + Streamlit
    - LangChain + OpenAI
    - Google APIs (Calendar, Sheets)
    - Plotly for visualizations
    """)


if __name__ == "__main__":
    main()
