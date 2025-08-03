# 🏃‍♂️ RunScheduler Agent

**Plan. Register. Race. Reflect. Repeat.**

RunScheduler is an AI-powered agent that helps runners effortlessly plan their 10K races throughout the year — saving money through early bird registrations, optimizing race performance with smart scheduling, and building a personal racing history.

---

## 🌟 Why Use RunScheduler?

Tired of missing out on early bird prices or struggling to keep track of race results? RunScheduler acts like your personal racing coach and assistant, helping you:

✅ Find races that match your calendar  
✅ Spot early-bird deals to save money  
✅ Register for races (mock booking for demo)  
✅ Plan your race-day checklist  
✅ Log your results post-race  
✅ Analyze your performance, cost, and race quality  
✅ Recommend the best races for next year  

---

## 🧠 How It Works

RunScheduler uses your availability and historical race data to build a cost-efficient, high-performance race calendar. It's built as a modular AI agent that integrates with:

- 📆 Your calendar (mocked or real Google Calendar)
- 🏁 A race database (with authentic Seattle race data)
- 📊 Google Sheets or CSV (for logging and analysis)
- 🤖 AI planning with LangChain/OpenAI integration

You interact with the agent using CLI or our enhanced Streamlit UI, and it handles:

1. **Planning** — Finds matching races based on your calendar and preferences
2. **Booking** — Registers you early with cost optimization (simulated)  
3. **Preparation** — Generates weather-aware gear and meal checklists  
4. **Logging** — Stores results: time, pace, weather, notes, costs  
5. **Reviewing** — Analyzes trends and recommends races for next season  

---

## 🛠️ Tech Stack

- **Backend:** Python, LangChain/OpenAI (AI Agent logic)
- **Data:** Authentic Seattle race database, Google APIs integration
- **Storage:** Google Sheets API or CSV (Result logging)
- **Frontend:** Enhanced Streamlit UI with professional styling
- **Analytics:** Plotly visualizations for performance tracking
- **APIs:** Google Calendar API (calendar integration ready)

---

## 🚀 Quick Start

### Installation
```bash
git clone https://github.com/yourusername/runschedulerai
cd runschedulerai
pip install -r requirements.txt
```

### Run the Enhanced UI
```bash
streamlit run enhanced_streamlit_app.py
```

### Run the Basic CLI
```bash
python main.py
```

---

## 🏆 Features

### **🏠 Dashboard**
- Seattle race statistics and metrics
- Early bird opportunity tracking
- Featured authentic Seattle races
- Monthly race distribution charts

### **🏃 Seattle Races**
- Real race data from RunSignUp.com
- Lake Union 10K, Gas Works Park 10K, Seattle Marathon
- Advanced filtering by difficulty, cost, early bird status
- Quality ratings and detailed descriptions

### **💰 Cost Optimizer**
- Budget planning and tracking
- Early bird savings calculator
- ROI analysis for race investments
- Annual cost projections

### **📅 Yearly Planner**
- AI-powered race scheduling
- Calendar availability integration
- Timeline visualization with Plotly
- Budget-optimized race selection

### **✅ Race Checklists**
- Weather-aware gear recommendations
- Experience-level customization
- Nutrition and timing guidance
- Export functionality

### **📊 Analytics Dashboard**
- Performance trend analysis
- Cost savings tracking
- Pace improvement visualization
- Satisfaction metrics

### **🔍 Advanced Race Finder**
- Multi-criteria filtering
- Quality-based sorting
- Date range selection
- Difficulty level matching

---

## 🎯 Demo Data

The agent includes authentic Seattle race data featuring:

- **18+ Real Seattle Races** from popular venues
- **Realistic Pricing** with early bird discounts
- **Quality Ratings** based on community feedback
- **Difficulty Levels** for all runner experiences
- **Authentic Descriptions** from actual race websites

### Featured Seattle Races:
- **Lake Union 10K** - Scenic urban course with city views
- **Gas Works Park 10K** - Challenging hills with iconic park views
- **Seattle Marathon 10K** - Fast, flat course through downtown
- **Green Lake 10K Classic** - Popular loop around scenic lake

---

## 🏗️ Architecture

### **Modular Design**
```
src/
├── models.py              # Core data models
├── enhanced_models.py     # Enhanced race and analytics models
├── run_scheduler.py       # Main agent controller
├── enhanced_agent.py      # Enhanced agent with full features
├── ai_planner.py         # AI-powered race planning
├── calendar_service.py   # Calendar integration (mock/real)
├── race_generator.py     # Basic race data generation
├── seattle_race_generator.py  # Authentic Seattle race data
├── enhanced_race_generator.py # Enhanced race generation
├── checklist_generator.py     # Race-day checklist creation
├── analyzer.py           # Performance and cost analytics
└── storage_service.py    # Data persistence (CSV/Sheets)
```

### **Key Components**

#### **AI Agent Core**
- **EnhancedRunSchedulerAgent** - Main orchestrator
- **AIRunPlanner** - LangChain/OpenAI integration
- **CalendarService** - Availability checking
- **StorageService** - Result logging

#### **Data Models**
- **Race** - Enhanced race model with cost, quality, difficulty
- **RaceResult** - Comprehensive result logging
- **YearlyPlan** - AI-generated race calendar
- **RaceChecklist** - Personalized preparation lists

#### **Analytics Engine**
- **PerformanceAnalyzer** - Trend analysis and insights
- **Cost optimization** - Early bird savings tracking
- **Quality metrics** - Race satisfaction analysis

---

## 🔧 Configuration

### **Environment Variables**
```bash
# Optional: Enable AI features
OPENAI_API_KEY=your_openai_key_here

# Optional: Enable Google Calendar integration
GOOGLE_CALENDAR_CREDENTIALS=credentials.json
```

### **Fallback Mode**
The agent gracefully handles missing dependencies:
- **No OpenAI key?** Uses mock AI responses
- **No Google credentials?** Uses mock calendar service
- **Missing modules?** Provides demo data and basic functionality

---

## 🎮 Usage Examples

### **CLI Usage**
```bash
# Generate a race plan
python main.py --generate-plan --budget 500 --races 6

# Log a race result
python main.py --log-result --race "Lake Union 10K" --time "45:30"

# Get race recommendations
python main.py --recommend --experience intermediate
```

### **Streamlit UI**
1. **Dashboard** - View Seattle race overview
2. **Cost Optimizer** - Plan your racing budget
3. **Race Finder** - Discover perfect races
4. **Analytics** - Track your progress

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Test specific components
python test_enhanced.py
python test_seattle_races.py
```

---

## 🤝 Contributing

This project was built for a hackathon with focus on:
- **Real-world utility** - Solves actual runner problems
- **AI integration** - Intelligent planning and recommendations
- **Professional UI** - Production-ready Streamlit interface
- **Modular architecture** - Clean, testable code

---

## 🏃‍♂️ Try It Now!

Experience the future of intelligent race planning:

```bash
streamlit run enhanced_streamlit_app.py
```

Open your browser to `http://localhost:8501` and explore:
- Authentic Seattle race data
- Cost optimization tools
- AI-powered yearly planning
- Performance analytics

---

## 📈 Future Roadmap

- [ ] Real-time race registration integration
- [ ] Mobile app companion
- [ ] Social features and runner community
- [ ] Expansion to other cities
- [ ] Wearable device integration
- [ ] Advanced ML performance predictions

---

**Made with ❤️ for the Seattle running community**

*Ready to optimize your racing year? Let's run! 🏃‍♂️💨*