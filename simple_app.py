"""
Simplified Streamlit Web UI for RunScheduler Agent (without pandas dependency)
"""
import streamlit as st
import json
from datetime import datetime, date, timedelta

# Simplified imports without pandas dependency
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
        ["Dashboard", "Create Plan", "Manage Runs", "Statistics"]
    )
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Create Plan":
        show_create_plan()
    elif page == "Manage Runs":
        show_manage_runs()
    elif page == "Statistics":
        show_statistics()


def show_dashboard():
    """Show main dashboard"""
    st.header("📊 Dashboard")
    
    agent = st.session_state.agent
    
    if not agent.current_plan:
        st.warning("No active plan found. Please create a plan first!")
        if st.button("Create New Plan"):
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
            agent.current_plan.completed_runs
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
        for run in upcoming_runs:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 2, 2])
                with col1:
                    st.write(f"**{run.name}**")
                with col2:
                    st.write(f"{run.date}")
                with col3:
                    st.write(f"{run.time}")
                with col4:
                    st.write(f"{run.distance} km")
                with col5:
                    status_emoji = "📝" if run.status == RunStatus.PLANNED else "✅"
                    type_emoji = "🏃" if run.run_type == RunType.TRAINING else "🏁"
                    st.write(f"{status_emoji} {type_emoji} {run.status.value.title()}")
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
            for i, run in enumerate(sorted(plan.runs, key=lambda x: x.date)):
                with st.expander(f"{run.name} - {run.date} ({run.distance}km)"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Time:** {run.time}")
                        st.write(f"**Location:** {run.location}")
                        st.write(f"**Type:** {run.run_type.value.title()}")
                    with col2:
                        st.write(f"**Status:** {run.status.value.title()}")
                        st.write(f"**Distance:** {run.distance} km")
                        if run.notes:
                            st.write(f"**Notes:** {run.notes}")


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
        
        for run in sorted(agent.current_plan.runs, key=lambda x: x.date):
            with st.container():
                col1, col2, col3, col4, col5, col6 = st.columns([2, 1, 1, 1, 1, 1])
                with col1:
                    st.write(f"**{run.name}**")
                with col2:
                    st.write(f"{run.date}")
                with col3:
                    st.write(f"{run.time}")
                with col4:
                    st.write(f"{run.distance}km")
                with col5:
                    st.write(f"{run.run_type.value.title()}")
                with col6:
                    status_color = {"planned": "🟡", "registered": "🟢", "completed": "🔵", "cancelled": "🔴"}
                    st.write(f"{status_color.get(run.status.value, '⚪')} {run.status.value.title()}")
                
                if run.notes:
                    st.caption(f"Notes: {run.notes}")
                st.divider()
    
    with tab2:
        st.subheader("✅ Register for Race")
        
        races = [run for run in agent.current_plan.runs 
                if run.run_type == RunType.RACE and run.status == RunStatus.PLANNED]
        
        if races:
            for race in races:
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**{race.name}** - {race.date} ({race.distance}km)")
                        st.write(f"Location: {race.location}")
                    with col2:
                        if st.button(f"Register", key=f"reg_{race.id}"):
                            if agent.register_for_race(race.id):
                                st.success(f"✅ Registered for {race.name}")
                                st.rerun()
                    st.divider()
        else:
            st.info("No races available for registration")
    
    with tab3:
        st.subheader("🏆 Complete Run")
        
        completable_runs = [run for run in agent.current_plan.runs 
                          if run.status in [RunStatus.PLANNED, RunStatus.REGISTERED]]
        
        if completable_runs:
            selected_run = st.selectbox(
                "Select Run to Complete", 
                completable_runs,
                format_func=lambda x: f"{x.name} - {x.date} ({x.distance}km)"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                actual_distance = st.number_input("Actual Distance (km)", min_value=0.1, value=float(selected_run.distance))
            with col2:
                notes = st.text_area("Notes about the run")
            
            if st.button("Mark as Completed"):
                if agent.complete_run(selected_run.id, actual_distance, notes):
                    st.success(f"🏆 Successfully completed {selected_run.name}")
                    st.rerun()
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
    
    # Simple charts using text
    if agent.current_plan and agent.current_plan.runs:
        st.subheader("📈 Run Breakdown")
        
        # Count by type
        type_counts = {}
        status_counts = {}
        
        for run in agent.current_plan.runs:
            type_counts[run.run_type.value] = type_counts.get(run.run_type.value, 0) + 1
            status_counts[run.status.value] = status_counts.get(run.status.value, 0) + 1
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Runs by Type:**")
            for run_type, count in type_counts.items():
                st.write(f"• {run_type.title()}: {count}")
        
        with col2:
            st.write("**Runs by Status:**")
            for status, count in status_counts.items():
                st.write(f"• {status.title()}: {count}")
        
        # Timeline
        st.subheader("📅 Run Timeline")
        for run in sorted(agent.current_plan.runs, key=lambda x: x.date):
            emoji = "🏁" if run.run_type == RunType.RACE else "🏃"
            status_emoji = {"planned": "📝", "registered": "✅", "completed": "🏆", "cancelled": "❌"}
            st.write(f"{emoji} {run.date} - {run.name} ({run.distance}km) {status_emoji.get(run.status.value, '❓')}")
    
    # Export data
    st.subheader("📁 Export Data")
    if st.button("Export Statistics as JSON"):
        filename = f"run_statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2, default=str)
        st.success(f"📁 Statistics exported to {filename}")


if __name__ == "__main__":
    main()
