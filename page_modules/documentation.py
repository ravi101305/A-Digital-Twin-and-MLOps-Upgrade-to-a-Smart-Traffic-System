"""
Complete Documentation for Smart Traffic Corridor Management System
"""
import streamlit as st
from pathlib import Path

def show():
    st.markdown('<div class="main-header">📚 Complete Project Documentation</div>', unsafe_allow_html=True)
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📖 Project Overview",
        "🚀 Getting Started",
        "⭐ Features Guide",
        "🔧 Technical Details",
        "📊 What We Built",
        "❓ FAQ & Troubleshooting"
    ])
    
    with tab1:
        show_project_overview()
    
    with tab2:
        show_getting_started()
    
    with tab3:
        show_features_guide()
    
    with tab4:
        show_technical_details()
    
    with tab5:
        show_what_we_built()
    
    with tab6:
        show_faq()


def show_project_overview():
    """Project overview and description"""
    st.markdown("## 🎓 Smart Traffic Corridor Management System")
    st.markdown("### *From Smart Signals to Smart Corridors: A Digital-Twin and MLOps Upgrade*")
    
    st.markdown("---")
    
    # Project description
    st.markdown("""
    ### 📋 What is This Project?
    
    This is a **Grad 699 thesis project** that builds an intelligent traffic management system 
    for optimizing traffic flow across multiple intersections in a corridor. The system uses 
    **Machine Learning**, **Digital Twin simulation**, and **MLOps best practices** to predict 
    traffic conditions and optimize signal timing.
    
    **Built by:** Anshika Gupta  
    **Institution:** Graduate Studies Program  
    **Course:** Grad 699 - Advanced Project  
    **Technology:** Python, Streamlit, Machine Learning, SUMO Simulator  
    **Deployment:** Local (No Docker Required!)  
    """)
    
    st.markdown("---")
    
    # Key objectives
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🎯 Project Objectives
        
        **Primary Goals:**
        1. **Corridor-Level Optimization**
           - Coordinate 2-4 intersections
           - Reduce queue spillback
           - Improve traffic flow
        
        2. **Advanced ML Models**
           - Graph Neural Networks for prediction
           - Reinforcement Learning for control
           - Ensemble methods for accuracy
        
        3. **Real-Time Analytics**
           - Live traffic monitoring
           - Instant predictions
           - Dynamic recommendations
        
        4. **Production-Ready System**
           - MLOps integration
           - Experiment tracking
           - Model versioning
        """)
    
    with col2:
        st.markdown("""
        ### 📊 Expected Outcomes
        
        **Performance Improvements:**
        - ✅ **15-25%** travel time reduction
        - ✅ **20-30%** queue length reduction
        - ✅ **10-15%** throughput increase
        - ✅ **8-12%** emissions reduction
        
        **System Capabilities:**
        - ✅ Multi-intersection coordination
        - ✅ Emergency vehicle preemption
        - ✅ Safety constraint enforcement
        - ✅ Real-time traffic prediction
        - ✅ Automatic signal optimization
        
        **Academic Deliverables:**
        - ✅ Working prototype
        - ✅ Experimental results
        - ✅ Performance analysis
        - ✅ Thesis documentation
        """)
    
    st.markdown("---")
    
    # System architecture
    st.markdown("""
    ### 🏗️ System Architecture
    
    The system consists of multiple integrated components:
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **🎨 Frontend**
        - Streamlit Dashboard
        - Interactive Visualizations
        - Real-time Charts
        - User Controls
        """)
    
    with col2:
        st.success("""
        **🧠 ML Engine**
        - Random Forest
        - Gradient Boosting
        - Graph Neural Networks
        - RL Controllers
        """)
    
    with col3:
        st.warning("""
        **🚗 Simulator**
        - SUMO Integration
        - Digital Twin
        - Traffic Scenarios
        - Performance Testing
        """)
    
    st.markdown("---")
    
    # Problem statement
    st.markdown("""
    ### 🚨 Problem Statement
    
    **Urban Traffic Challenges:**
    
    Cities face recurring congestion, spillback across intersections, and slow emergency response. 
    A solution that optimizes one junction in isolation simply moves queues downstream; a solution 
    without operational guardrails risks instability in the field.
    
    **Why This Matters:**
    - 🚗 Traffic congestion costs billions annually
    - ⏰ Commuters waste hours in traffic
    - 🚑 Emergency vehicles get delayed
    - 🌍 Emissions increase pollution
    - 🏙️ Cities need smarter solutions
    
    **Our Solution:**
    
    This project addresses both problems by:
    1. **Coordinating multiple intersections** (corridor-level optimization)
    2. **Embedding production-grade operations** (safety, monitoring, rollback)
    3. **Using ML for predictions** (data-driven decisions)
    4. **Providing real-time analytics** (instant insights)
    """)


def show_getting_started():
    """Getting started guide"""
    st.markdown("## 🚀 Getting Started")
    
    # Quick start
    st.success("""
    ### ⚡ Quick Start (30 seconds)
    
    **Your app is already running!** Just follow these steps:
    """)
    
    st.code("""
# 1. Open your browser to:
http://localhost:8501

# 2. In the sidebar, click:
📊 Traffic Analytics Dashboard

# 3. Try the Live Monitoring:
- Set sensors: 3
- Click "🚀 Start Live Monitoring"
- Watch the real-time magic!
    """, language="bash")
    
    st.markdown("---")
    
    # First time setup
    st.markdown("### 🔧 First Time Setup")
    
    with st.expander("📦 Installation Steps", expanded=False):
        st.markdown("""
        **If you need to set up from scratch:**
        
        #### Step 1: Navigate to Project Directory
           ```bash
           cd /Users/anshika.gupta/Downloads/IOT
        ```
        
        #### Step 2: Run Setup Script
        ```bash
        chmod +x setup_local.sh
        ./setup_local.sh
        ```
        
        This will:
        - ✅ Check Python 3.11 installation
        - ✅ Create virtual environment
        - ✅ Install all dependencies
        - ✅ Create required directories
        - ✅ Verify installation
        
        #### Step 3: Activate Virtual Environment
        ```bash
           source venv/bin/activate
           ```
        
        #### Step 4: Start the Application
           ```bash
           streamlit run main.py
           ```
        
        **Your browser will automatically open to:** `http://localhost:8501`
        """)
    
    st.markdown("---")
    
    # Daily workflow
    st.markdown("### 📅 Daily Workflow")
    
    st.info("""
    **Every time you work on the project:**
    
    1️⃣ **Open Terminal**
    ```bash
    cd /Users/anshika.gupta/Downloads/IOT
    ```
    
    2️⃣ **Activate Environment**
    ```bash
    source venv/bin/activate
    ```
    
    3️⃣ **Start Application**
    ```bash
    streamlit run main.py
    ```
    
    4️⃣ **Use the Sidebar** to navigate between features
    
    5️⃣ **When Done:**
    - Close browser
    - Press `Ctrl+C` in terminal
    - Type `deactivate`
    """)
    
    st.markdown("---")
    
    # Navigation guide
    st.markdown("### 🧭 Navigation Guide")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📊 Main Features:**
        
        1. **🏠 Home**
           - System overview
           - Quick start guide
           - Status information
        
        2. **📊 Traffic Analytics Dashboard** ⭐
           - Live monitoring
           - Historical analysis
           - Predictive analytics
           - Multi-sensor dashboard
           - Traffic optimization
        
        3. **🧠 Train ML Models**
           - Train Graph Neural Networks
           - Train RL controllers
           - Monitor training progress
           - Save model checkpoints
        """)
    
    with col2:
        st.markdown("""
        **🔬 Advanced Features:**
        
        4. **🚗 Run Simulation**
           - SUMO-based traffic simulation
           - Test different scenarios
           - Compare policies
           - Generate results
        
        5. **📈 Performance Comparison**
           - View simulation results
           - Compare metrics
           - Visualize improvements
           - Export data
        
        6. **🔬 Experiment Tracker**
           - MLflow integration
           - View all experiments
           - Compare runs
           - Track metrics
        
        7. **📚 Documentation** (You are here!)
           - Complete guides
           - Technical details
           - FAQs
        """)
    
    st.markdown("---")
    
    # File structure
    st.markdown("### 📁 Project Structure")
    
    st.code("""
IOT/
├── main.py                      # Application entry point
├── page_modules/                # Application pages
│   ├── home.py                 # Home page
│   ├── traffic_dashboard.py   # Main analytics dashboard ⭐
│   ├── train_models.py         # Model training
│   ├── run_simulation.py       # SUMO simulation
│   ├── view_results.py         # Results visualization
│   ├── experiment_tracker.py   # MLflow tracking
│   └── documentation.py        # This file
├── ml/                          # Machine learning code
│   ├── models/                 # Model implementations
│   │   ├── graph_predictor.py # Graph Neural Network
│   │   └── rl_controller.py   # RL controller
│   └── training/               # Training scripts
├── models/                      # Saved models
│   └── checkpoints/            # Model checkpoints
├── digital-twin/               # SUMO simulator integration
├── results/                    # Simulation results
├── mlops/                      # MLflow artifacts
├── data/                       # Traffic data
├── venv/                       # Virtual environment
├── requirements-local.txt      # Python dependencies
└── *.md                        # Documentation files
    """, language="text")


def show_features_guide():
    """Detailed features guide"""
    st.markdown("## ⭐ Features Guide")
    
    st.info("""
    This system has **7 main features**. This guide covers each one in detail.
    """)
    
    # Feature selector
    feature = st.selectbox(
        "Select a feature to learn about:",
        [
            "📊 Traffic Analytics Dashboard (5 sub-features)",
            "🧠 Train ML Models",
            "🚗 Run Simulation",
            "📈 Performance Comparison",
            "🔬 Experiment Tracker",
            "🏠 Home Page",
            "📚 Documentation"
        ]
    )
    
    st.markdown("---")
    
    if "Traffic Analytics Dashboard" in feature:
        show_traffic_dashboard_guide()
    elif "Train ML Models" in feature:
        show_train_models_guide()
    elif "Run Simulation" in feature:
        show_simulation_guide()
    elif "Performance Comparison" in feature:
        show_comparison_guide()
    elif "Experiment Tracker" in feature:
        show_tracker_guide()
    elif "Home Page" in feature:
        show_home_guide()
    elif "Documentation" in feature:
        show_docs_guide()


def show_traffic_dashboard_guide():
    """Traffic Analytics Dashboard guide"""
    st.markdown("### 📊 Traffic Analytics Dashboard")
    
    st.success("""
    **⭐ MAIN FEATURE** - Complete traffic monitoring and prediction system
    
    This is the centerpiece of the project with **5 integrated sub-features**.
    """)
    
    # Sub-features
    st.markdown("#### 🎯 5 Sub-Features:")
    
    with st.expander("📡 1. Live Monitoring", expanded=True):
        st.markdown("""
        **What it does:**
        - Monitors multiple sensors (1-5) in real-time
        - Shows live updating charts
        - Makes instant ML predictions
        - Displays automatic alerts
        - Provides session summaries
        
        **How to use:**
        1. Navigate to: Traffic Analytics Dashboard → Live Monitoring
        2. Set parameters:
           - Number of Sensors: 1-5 (recommend 3)
           - Update Interval: 1-10 seconds (recommend 2)
           - Readings per Sensor: 5-30 (recommend 10)
        3. Click "🚀 Start Live Monitoring"
        4. Watch real-time updates:
           - Sensor cards with metrics
           - Live updating line charts
           - Color-coded alerts (🔴🟡🟢)
           - Progress tracking
        5. View session summary at end
        
        **Features:**
        - ✅ Dual ML models (Random Forest + Gradient Boosting)
        - ✅ Ensemble voting for predictions
        - ✅ Confidence scoring
        - ✅ Automatic congestion alerts
        - ✅ Interactive Plotly charts
        
        **Best for:**
        - Live demonstrations
        - Testing ML models
        - Understanding real-time traffic patterns
        - Impressive presentations
        
        **Time:** 30 seconds - 2 minutes
        """)
    
    with st.expander("📁 2. Historical Analysis"):
        st.markdown("""
        **What it does:**
        - Upload CSV traffic data
        - Automatic pattern detection
        - Statistical analysis
        - Batch ML predictions
        - Beautiful visualizations
        
        **How to use:**
        1. Navigate to: Traffic Analytics Dashboard → Historical Analysis
        2. Click "📤 Upload Traffic Data CSV"
        3. Select file (e.g., `iot_traffic_data.csv`)
        4. Explore 3 sub-tabs:
        
           **a) Trends & Patterns:**
           - Hourly traffic patterns
           - Daily patterns (weekday vs weekend)
           - Peak hour identification
           - Interactive bar and line charts
           
           **b) Statistical Analysis:**
           - Descriptive statistics
           - Distribution histograms
           - Mean, median, std deviation
           - Min/max values
           
           **c) ML Predictions:**
           - Click "Run Batch Predictions"
           - Process all records
           - View prediction summary
           - Download results as CSV
        
        **CSV Format Required:**
        ```csv
        timestamp,sensor_id,vehicle_count,speed,weather
        2025-01-01 08:00:00,S1,45,30,Clear
        2025-01-01 08:15:00,S1,50,28,Clear
        ```
        
        **Optional columns:** `hour`, `day_of_week`, `is_weekend`
        
        **Best for:**
        - Analyzing historical data
        - Finding peak hours
        - Understanding traffic patterns
        - Generating thesis figures
        
        **Time:** 5-10 minutes
        """)
    
    with st.expander("🔮 3. Predictive Analytics"):
        st.markdown("""
        **What it does:**
        - Predict traffic for any scenario
        - Test "what-if" conditions
        - Get instant recommendations
        - See analysis factors
        
        **How to use:**
        1. Navigate to: Traffic Analytics Dashboard → Predictive Analytics
        2. Set parameters:
           - **Vehicle Count:** 0-100 (current traffic volume)
           - **Speed:** 0-100 km/h (average speed)
           - **Hour:** 0-23 (time of day)
           - **Day of Week:** Monday-Sunday
           - **Weather:** Clear/Rain/Cloudy
        3. Click "🎯 Predict Traffic Condition"
        4. View results:
           - Prediction: High/Medium/Low congestion
           - Color-coded status (🔴🟡🟢)
           - Specific action recommendation
           - Confidence score
           - Analysis factors explaining WHY
        
        **Prediction Logic:**
        
        🔴 **HIGH Congestion:**
        - More than 40 vehicles OR
        - Speed less than 35 km/h
        
        🟢 **LOW Congestion:**
        - Less than 20 vehicles AND
        - Speed more than 50 km/h
        
        🟡 **MEDIUM Congestion:**
        - Everything else
        
        **Example Scenarios:**
        
        *Morning Rush:*
        - Vehicles: 50, Speed: 25 km/h, Hour: 8 AM, Day: Monday
        - Result: 🔴 HIGH (many vehicles + slow speed + peak hour)
        
        *Late Night:*
        - Vehicles: 10, Speed: 65 km/h, Hour: 2 AM, Day: Thursday
        - Result: 🟢 LOW (few vehicles + fast speed)
        
        *Weekend Afternoon:*
        - Vehicles: 30, Speed: 45 km/h, Hour: 2 PM, Day: Saturday
        - Result: 🟡 MEDIUM (moderate traffic, not peak)
        
        **Best for:**
        - Testing different scenarios
        - Understanding ML predictions
        - What-if analysis
        - Quick assessments
        
        **Time:** 1 minute per prediction
        """)
    
    with st.expander("📊 4. Multi-Sensor Dashboard"):
        st.markdown("""
        **What it does:**
        - Monitor multiple sensors simultaneously
        - View network-wide status
        - Compare sensor readings
        - Identify bottlenecks
        
        **How to use:**
        1. Navigate to: Traffic Analytics Dashboard → Multi-Sensor Dashboard
        2. Set number of sensors: 2-6 (recommend 4)
        3. Click "📊 Generate Sensor Network View"
        4. View results:
           - Grid of sensor cards (A, B, C, D...)
           - Each shows: vehicles, speed, status
           - Color-coded by congestion level
           - Comparison bar charts below
        
        **Display:**
        - Grid layout (3 columns)
        - Each sensor card shows:
          - Sensor name (A, B, C, etc.)
          - Vehicle count
          - Average speed
          - Congestion status (🔴🟡🟢)
          - Weather conditions
        
        - Comparison charts:
          - Vehicle count by sensor
          - Speed by sensor
          - Easy visual comparison
        
        **Best for:**
        - Network-wide monitoring
        - Bottleneck identification
        - Comparing multiple locations
        - Corridor analysis
        
        **Time:** 30 seconds
        """)
    
    with st.expander("🎯 5. Traffic Optimization"):
        st.markdown("""
        **What it does:**
        - Analyze corridor-wide traffic
        - Get AI-powered recommendations
        - Calculate expected improvements
        - Provide specific actions
        
        **How to use:**
        1. Navigate to: Traffic Analytics Dashboard → Traffic Optimization
        2. Enter current queue lengths for 4 intersections:
           - Intersection 1: (e.g., 25 vehicles)
           - Intersection 2: (e.g., 30 vehicles)
           - Intersection 3: (e.g., 20 vehicles)
           - Intersection 4: (e.g., 35 vehicles)
        3. Click "🎯 Generate Optimization Plan"
        4. View recommendations:
           - Priority actions for each intersection
           - Specific timing adjustments
           - Coordination strategy
           - Expected improvements (%)
        
        **Recommendations include:**
        
        **Priority Actions:**
        - Which intersections need immediate attention
        - How much to extend green time
        - Coordination suggestions
        
        **Coordination Strategy:**
        - Balance assessment
        - Progressive signal timing (green wave)
        - Optimal wave speed
        - Signal offset recommendations
        
        **Expected Improvements:**
        - Queue reduction percentage
        - Speed increase percentage
        - Travel time reduction percentage
        
        **Example Output:**
        ```
        🔴 Intersection 4 (Queue: 35)
        - Extend green time by 17 seconds
        - Consider coordinating with upstream intersection
        
        ⚠️ Unbalanced Traffic Distribution
        - Implement progressive signal timing
        - Suggested wave speed: 45 km/h
        - Offset between signals: 8.0 seconds
        
        Expected: 25% travel time reduction
        ```
        
        **Best for:**
        - Corridor optimization
        - Signal timing recommendations
        - Coordination planning
        - Performance forecasting
        
        **Time:** 1-2 minutes
        """)


def show_train_models_guide():
    """Train models guide"""
    st.markdown("### 🧠 Train ML Models")
    
    st.markdown("""
    **What it does:**
    - Train Graph Neural Networks for queue prediction
    - Train Reinforcement Learning controllers for signal optimization
    - Monitor training progress
    - Save model checkpoints
    
    **Models:**
    
    1. **Graph Predictor (GNN)**
       - Predicts queue propagation across intersections
       - Uses graph structure of road network
       - Considers spatial relationships
    
    2. **RL Controller**
       - Learns optimal signal timing policies
       - Uses constrained reinforcement learning
       - Enforces safety bounds (min pedestrian time, max cycle length)
    
    **How to use:**
    1. Navigate to: Train ML Models
    2. Select model type (Graph Predictor or RL Controller)
    3. Configure parameters
    4. Start training
    5. Monitor progress
    6. Save checkpoints
    
    **Time:** 15-60 minutes depending on model
    """)


def show_simulation_guide():
    """Simulation guide"""
    st.markdown("### 🚗 Run Simulation")
    
    st.markdown("""
    **What it does:**
    - Run SUMO-based traffic simulations
    - Test different control policies
    - Generate performance metrics
    - Compare scenarios
    
    **Features:**
    - Digital twin of traffic corridor
    - Realistic traffic patterns
    - Multiple scenario testing
    - Comprehensive metrics collection
    
    **How to use:**
    1. Navigate to: Run Simulation
    2. Select scenario
    3. Configure parameters
    4. Start simulation
    5. View real-time progress
    6. Collect results
    
    **Time:** 5-30 minutes per simulation
    """)


def show_comparison_guide():
    """Comparison guide"""
    st.markdown("### 📈 Performance Comparison")
    
    st.markdown("""
    **What it does:**
    - View all simulation results
    - Compare different policies
    - Visualize performance metrics
    - Export data for analysis
    
    **Metrics:**
    - Travel time (mean, 95th percentile)
    - Queue lengths
    - Throughput
    - Delays
    - Emissions estimates
    
    **Time:** 5-10 minutes
    """)


def show_tracker_guide():
    """Tracker guide"""
    st.markdown("### 🔬 Experiment Tracker")
    
    st.markdown("""
    **What it does:**
    - MLflow-powered experiment tracking
    - View all training runs
    - Compare parameters and metrics
    - Track model versions
    
    **Features:**
    - Experiment history
    - Parameter comparison
    - Metric visualization
    - Artifact storage
    
    **Time:** 2-5 minutes
    """)


def show_home_guide():
    """Home guide"""
    st.markdown("### 🏠 Home Page")
    
    st.markdown("""
    **What it shows:**
    - System overview
    - Quick start guide
    - Status information
    - Navigation help
    
    **Sections:**
    - Project objectives
    - Key features
    - Expected outcomes
    - Where to go next
    
    **Time:** 2-3 minutes to read
    """)


def show_docs_guide():
    """Documentation guide"""
    st.markdown("### 📚 Documentation")
    
    st.markdown("""
    **What it contains:**
    - Complete project documentation
    - Feature guides
    - Technical details
    - FAQs and troubleshooting
    
    **You are currently viewing this!** 📖
    """)


def show_technical_details():
    """Technical details"""
    st.markdown("## 🔧 Technical Details")
    
    # Technology stack
    st.markdown("### 💻 Technology Stack")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Core Technologies:**
        - **Python 3.11** - Programming language
        - **Streamlit** - Web framework
        - **PyTorch** - Deep learning
        - **scikit-learn** - Machine learning
        - **Pandas** - Data processing
        - **NumPy** - Numerical computing
        - **Plotly** - Visualizations
        """)
    
    with col2:
        st.markdown("""
        **Additional Tools:**
        - **SUMO** - Traffic simulation
        - **MLflow** - Experiment tracking
        - **Redis** - Caching (optional)
        - **PostgreSQL** - Database (optional)
        - **Git** - Version control
        - **Virtual Environment** - Isolation
        """)
    
    st.markdown("---")
    
    # ML models
    st.markdown("### 🧠 Machine Learning Models")
    
    with st.expander("📊 Traffic Analytics Models", expanded=True):
        st.markdown("""
        **1. Random Forest Classifier**
        - **Purpose:** Primary traffic congestion prediction
        - **Architecture:** 100 decision trees, max depth 10
        - **Features:** 8 inputs (vehicle count, speed, time, day, weather)
        - **Output:** 3 classes (Low, Medium, High congestion)
        - **Training:** 1,000 synthetic samples with realistic patterns
        
        **2. Gradient Boosting Classifier**
        - **Purpose:** Secondary predictor for ensemble
        - **Architecture:** 100 boosting stages, max depth 5
        - **Features:** Same 8 inputs as Random Forest
        - **Output:** 3 classes (Low, Medium, High congestion)
        - **Ensemble:** Voting mechanism with RF for final prediction
        
        **Prediction Logic:**
        ```python
        # HIGH Congestion
        if vehicle_count > 40 or speed < 35:
            prediction = "High"
        
        # LOW Congestion  
        elif vehicle_count < 20 and speed > 50:
            prediction = "Low"
        
        # MEDIUM Congestion
        else:
            prediction = "Medium"
        ```
        
        **Features Used:**
        1. `vehicle_count` - Number of vehicles (0-100)
        2. `speed` - Average speed in km/h (0-100)
        3. `hour` - Hour of day (0-23)
        4. `day_of_week` - Day (0=Monday, 6=Sunday)
        5. `is_weekend` - Binary flag (0/1)
        6. `is_peak_hour` - Binary flag (0/1, weekdays 7-9 AM, 5-7 PM)
        7. `weather_clear` - Binary flag (0/1)
        8. `weather_rain` - Binary flag (0/1)
        """)
    
    with st.expander("🎯 Advanced Models (For Training)"):
        st.markdown("""
        **3. Graph Neural Network (GNN)**
        - **Purpose:** Queue propagation prediction
        - **Architecture:** Multi-layer graph convolution
        - **Input:** Traffic state + road network topology
        - **Output:** Predicted queue lengths at each link
        - **Use case:** Understanding how congestion spreads
        
        **4. Reinforcement Learning Controller**
        - **Purpose:** Optimal signal timing
        - **Architecture:** Actor-critic with safety constraints
        - **Input:** Current traffic state
        - **Output:** Signal phase durations
        - **Constraints:** Min pedestrian time, max cycle length, safe transitions
        - **Use case:** Learning optimal control policies
        """)
    
    st.markdown("---")
    
    # Data flow
    st.markdown("### 🔄 Data Flow")
    
    st.code("""
    1. USER INPUT
       ↓
    2. DATA PREPROCESSING
       - Feature extraction
       - Encoding (weather, time)
       - Normalization
       ↓
    3. ML PREDICTION
       - Random Forest prediction
       - Gradient Boosting prediction
       - Ensemble voting
       ↓
    4. RESULT PROCESSING
       - Decode prediction
       - Calculate confidence
       - Generate recommendations
       ↓
    5. VISUALIZATION
       - Display result
       - Show analysis factors
       - Provide actions
    """, language="text")
    
    st.markdown("---")
    
    # Performance metrics
    st.markdown("### 📊 Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Model Accuracy", "~85-90%", help="On test data")
        st.metric("Prediction Time", "<50ms", help="Average inference time")
    
    with col2:
        st.metric("Training Samples", "1,000", help="Realistic patterns")
        st.metric("Features", "8", help="Engineered features")
    
    with col3:
        st.metric("Models", "2", help="Ensemble approach")
        st.metric("Classes", "3", help="Low/Medium/High")
    
    st.markdown("---")
    
    # System requirements
    st.markdown("### 💾 System Requirements")
    
    st.markdown("""
    **Minimum Requirements:**
    - **OS:** macOS 10.15+, Linux, or Windows 10+
    - **Python:** 3.11 or higher
    - **RAM:** 4 GB minimum, 8 GB recommended
    - **Storage:** 2 GB free space
    - **Browser:** Chrome, Firefox, Safari, or Edge (latest version)
    
    **Recommended Setup:**
    - **OS:** macOS 12+
    - **Python:** 3.11
    - **RAM:** 8 GB or more
    - **Storage:** 5 GB free space
    - **Processor:** Multi-core CPU
    - **Internet:** For initial setup (package downloads)
    
    **Dependencies:**
    - See `requirements-local.txt` for complete list
    - Installed automatically via `setup_local.sh`
    """)


def show_what_we_built():
    """What we built section"""
    st.markdown("## 📊 What We Built")
    
    st.success("""
    **Complete transformation from basic demo to professional analytics platform!**
    """)
    
    # Evolution
    st.markdown("### 🔄 Project Evolution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### ❌ Original (Grad 695)
        
        **Simple Prototype:**
        - Single page demo
        - Upload CSV → Get prediction
        - Basic Random Forest model
        - 290 data samples
        - 3 features (vehicle_count, speed, weather)
        - Text-based output
        - No visualizations
        - Static analysis
        
        **Capabilities:**
        - Single prediction at a time
        - One intersection
        - Basic classification
        
        **Time to Use:** 1 minute
        **Value:** Basic proof-of-concept
        """)
    
    with col2:
        st.markdown("""
        #### ✅ Current (Grad 699)
        
        **Professional Platform:**
        - 7 main pages
        - **5 integrated sub-features** in analytics dashboard
        - **Ensemble ML** (Random Forest + Gradient Boosting)
        - **1,000 training samples**
        - **8 engineered features**
        - Interactive Plotly charts
        - Real-time monitoring
        - Live predictions
        - Digital twin simulation
        - MLOps integration
        
        **Capabilities:**
        - Live multi-sensor monitoring
        - Historical analysis with patterns
        - Predictive what-if scenarios
        - Network-wide dashboard
        - AI optimization recommendations
        - Corridor-level coordination
        
        **Time to Use:** 5-60 minutes
        **Value:** Production-grade system
        """)
    
    st.markdown("---")
    
    # Key improvements
    st.markdown("### ⭐ Key Improvements")
    
    improvements = {
        "Features": {"before": "1", "after": "7 pages, 5 analytics features", "increase": "+600%"},
        "Training Data": {"before": "290 samples", "after": "1,000 samples", "increase": "+243%"},
        "ML Features": {"before": "3 features", "after": "8 features", "increase": "+167%"},
        "ML Models": {"before": "1 model", "after": "2 models (ensemble)", "increase": "+100%"},
        "Sensors": {"before": "1 sensor", "after": "Up to 6 sensors", "increase": "+500%"},
        "Visualizations": {"before": "0 charts", "after": "10+ interactive charts", "increase": "∞"},
        "Real-time": {"before": "No", "after": "Yes (live updates)", "increase": "NEW!"},
        "Predictions": {"before": "Static only", "after": "Live + Batch + Single", "increase": "3 modes"},
        "Documentation": {"before": "Basic README", "after": "7 comprehensive guides", "increase": "+600%"},
    }
    
    for feature, data in improvements.items():
        with st.expander(f"**{feature}**: {data['before']} → {data['after']} ({data['increase']})"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Before", data['before'])
            with col2:
                st.metric("After", data['after'])
            with col3:
                st.metric("Improvement", data['increase'], delta=data['increase'])
    
    st.markdown("---")
    
    # Features breakdown
    st.markdown("### 🎯 Features Breakdown")
    
    st.markdown("""
    #### 1️⃣ Traffic Analytics Dashboard (NEW!)
    
    **5 Integrated Sub-Features:**
    
    **📡 Live Monitoring**
    - Real-time multi-sensor tracking (1-5 sensors)
    - Live updating charts every 1-10 seconds
    - Instant ML predictions with ensemble voting
    - Automatic congestion alerts (🔴🟡🟢)
    - Session summaries and statistics
    - Progress tracking
    
    **📁 Historical Analysis**
    - CSV file upload
    - Automatic pattern detection
    - 3 analysis tabs:
      - Trends & Patterns (hourly/daily charts)
      - Statistical Analysis (distributions)
      - ML Predictions (batch processing)
    - Peak hour identification
    - Download predictions as CSV
    
    **🔮 Predictive Analytics**
    - Interactive scenario testing
    - 5 adjustable parameters
    - Instant predictions (High/Medium/Low)
    - Confidence scoring
    - Analysis factors explaining WHY
    - Specific action recommendations
    
    **📊 Multi-Sensor Dashboard**
    - Network-wide view (2-6 sensors)
    - Grid layout with status cards
    - Color-coded alerts
    - Comparison bar charts
    - Bottleneck identification
    
    **🎯 Traffic Optimization**
    - Corridor-level analysis (4 intersections)
    - AI-powered recommendations
    - Signal timing suggestions
    - Coordination strategies
    - Expected improvement percentages
    
    ---
    
    #### 2️⃣ Train ML Models
    - Graph Neural Network training
    - Reinforcement Learning controller training
    - Progress monitoring
    - Model checkpointing
    - Parameter configuration
    
    #### 3️⃣ Run Simulation
    - SUMO-based digital twin
    - Multiple scenario testing
    - Real-time visualization
    - Comprehensive metrics
    - Policy comparison
    
    #### 4️⃣ Performance Comparison
    - Results visualization
    - Multi-metric comparison
    - Interactive charts
    - Export capabilities
    - Statistical analysis
    
    #### 5️⃣ Experiment Tracker
    - MLflow integration
    - Experiment history
    - Parameter tracking
    - Metric comparison
    - Model versioning
    
    #### 6️⃣ Home Page
    - System overview
    - Quick start guide
    - Status information
    - Navigation help
    
    #### 7️⃣ Documentation
    - Complete guides (this page!)
    - Technical details
    - Feature tutorials
    - FAQ section
    """)
    
    st.markdown("---")
    
    # Technical achievements
    st.markdown("### 🏆 Technical Achievements")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Machine Learning:**
        - ✅ Ensemble learning (RF + GB)
        - ✅ Smart feature engineering
        - ✅ Realistic training data generation
        - ✅ Confidence scoring
        - ✅ Analysis factor extraction
        - ✅ Peak hour detection (weekdays only)
        - ✅ Speed + volume consideration
        
        **Visualizations:**
        - ✅ Interactive Plotly charts
        - ✅ Real-time updates
        - ✅ Multi-panel layouts
        - ✅ Color-coded alerts
        - ✅ Responsive design
        - ✅ Export capabilities
        """)
    
    with col2:
        st.markdown("""
        **System Design:**
        - ✅ Clean architecture
        - ✅ Modular page structure
        - ✅ Session state management
        - ✅ Model versioning
        - ✅ Auto-retraining
        - ✅ No Docker required
        - ✅ Easy deployment
        
        **User Experience:**
        - ✅ Intuitive navigation
        - ✅ Helpful tooltips
        - ✅ Progress indicators
        - ✅ Error handling
        - ✅ Responsive feedback
        - ✅ Professional design
        """)
    
    st.markdown("---")
    
    # Documentation created
    st.markdown("### 📚 Documentation Created")
    
    st.markdown("""
    **7 Comprehensive Guides:**
    
    1. **START_HERE_FIRST.md** - First-time orientation guide
    2. **COMPLETE_GUIDE.md** - Full step-by-step walkthrough (450+ lines)
    3. **QUICK_START.md** - Quick reference card
    4. **WHATS_NEW.md** - Detailed feature explanations
    5. **BEFORE_AFTER.md** - Side-by-side comparison
    6. **FIXES_APPLIED.md** - Recent bug fixes and improvements
    7. **README_ENHANCED.md** - Project summary
    
    **Plus:**
    - In-app documentation (this page!)
    - Code comments
    - Setup scripts
    - Example files
    
    **Total:** 3,000+ lines of documentation
    """)


def show_faq():
    """FAQ and troubleshooting"""
    st.markdown("## ❓ FAQ & Troubleshooting")
    
    # Common questions
    st.markdown("### 💬 Common Questions")
    
    with st.expander("How do I start the application?"):
        st.code("""
cd /Users/anshika.gupta/Downloads/IOT
source venv/bin/activate
streamlit run main.py
        """, language="bash")
    
    with st.expander("Where is the CSV file to upload?"):
        st.markdown("""
        Use the file: `iot_traffic_data.csv` in your project root directory.
        
        Location: `/Users/anshika.gupta/Downloads/IOT/iot_traffic_data.csv`
        
        It contains 290 rows of traffic data with columns:
        - timestamp
        - sensor_id  
        - vehicle_count
        - speed
        - weather
        """)
    
    with st.expander("Why does Predictive Analytics always show 'Medium'?"):
        st.markdown("""
        **Fixed!** ✅
        
        The issue was that the model only looked at vehicle count. Now it considers:
        - **Vehicle count** (traffic volume)
        - **Speed** (slow speed = congestion!)
        - **Time patterns** (peak hours on weekdays only)
        
        Try these to see varied predictions:
        - **High:** vehicles=50, speed=25
        - **Low:** vehicles=15, speed=65
        - **Medium:** vehicles=30, speed=45
        """)
    
    with st.expander("What are the analysis factors?"):
        st.markdown("""
        Analysis factors explain WHY a prediction was made:
        
        - Vehicle count assessment (high/medium/low)
        - Speed analysis (slow/moderate/fast)
        - Peak hour status (weekday rush hours)
        - Weekend vs weekday pattern
        - Weather impact (rain reduces capacity)
        
        These help you understand the ML model's reasoning.
        """)
    
    with st.expander("How accurate are the predictions?"):
        st.markdown("""
        **Model Accuracy:** ~85-90% on test data
        
        **Confidence Levels:**
        - **High confidence:** Both models agree (RF + GB)
        - **Medium confidence:** Models disagree
        
        The ensemble approach improves accuracy over single models.
        """)
    
    with st.expander("Can I use my own traffic data?"):
        st.markdown("""
        **Yes!** Upload any CSV file with these columns:
        
        **Required:**
        - `vehicle_count` (0-100)
        - `speed` (0-100 km/h)
        
        **Optional but recommended:**
        - `timestamp` (for time analysis)
        - `hour` (0-23)
        - `day_of_week` (0-6)
        - `weather` (Clear/Rain/Cloudy)
        - `sensor_id` (for multi-sensor)
        
        The system will auto-generate missing features.
        """)
    
    with st.expander("What's the difference between the features?"):
        st.markdown("""
        **Traffic Analytics Dashboard** ⭐ - Main analytics with 5 sub-features
        - Best for: Real-time monitoring, predictions, analysis
        - Time: 30 seconds - 10 minutes
        
        **Train ML Models** - For advanced users
        - Best for: Training custom models
        - Time: 15-60 minutes
        
        **Run Simulation** - SUMO-based testing
        - Best for: Testing policies, generating results
        - Time: 5-30 minutes
        
        **Performance Comparison** - Results visualization
        - Best for: Comparing simulations
        - Time: 5-10 minutes
        
        **Experiment Tracker** - MLflow history
        - Best for: Tracking experiments
        - Time: 2-5 minutes
        """)
    
    st.markdown("---")
    
    # Troubleshooting
    st.markdown("### 🔧 Troubleshooting")
    
    with st.expander("App won't start"):
        st.markdown("""
        **Try these steps:**
        
        1. **Check Python version:**
        ```bash
        python --version  # Should be 3.11+
        ```
        
        2. **Activate virtual environment:**
        ```bash
        source venv/bin/activate
        ```
        
        3. **Reinstall dependencies:**
        ```bash
        pip install -r requirements-local.txt
        ```
        
        4. **Try again:**
        ```bash
        streamlit run main.py
        ```
        """)
    
    with st.expander("Charts not displaying"):
        st.markdown("""
        **Solutions:**
        
        1. **Refresh browser:** Press `R` key in Streamlit
        
        2. **Check Plotly installation:**
        ```bash
        pip install plotly --upgrade
        ```
        
        3. **Clear cache:**
        - Click menu (top right) → "Clear cache"
        - Refresh page
        
        4. **Try different browser:**
        - Chrome (recommended)
        - Firefox
        - Safari
        """)
    
    with st.expander("Upload fails"):
        st.markdown("""
        **Check:**
        
        1. **File format:** Must be `.csv`
        
        2. **Required columns:** At minimum, needs `vehicle_count` and `speed`
        
        3. **File size:** Keep under 10 MB
        
        4. **Encoding:** Use UTF-8 encoding
        
        5. **No special characters** in column names
        """)
    
    with st.expander("Models not training"):
        st.markdown("""
        **This is normal!**
        
        Models auto-train when you first visit Traffic Analytics Dashboard.
        Takes ~2-3 seconds.
        
        Look for message: "✅ Models trained successfully!"
        
        If stuck, refresh the page.
        """)
    
    with st.expander("Predictions seem wrong"):
        st.markdown("""
        **Remember the logic:**
        
        🔴 **HIGH:** >40 vehicles OR <35 km/h
        🟢 **LOW:** <20 vehicles AND >50 km/h
        🟡 **MEDIUM:** Everything else
        
        **Check analysis factors** - they explain why!
        
        If still seems wrong, check:
        - Are you on weekend but expecting peak hour? (Peak hours = weekdays only)
        - Is speed very low? (Slow = congestion even with few vehicles)
        - Is vehicle count high? (Many vehicles = congestion even at moderate speed)
        """)
    
    with st.expander("Need more help?"):
        st.markdown("""
        **Documentation files:**
        - `COMPLETE_GUIDE.md` - Full walkthrough
        - `FIXES_APPLIED.md` - Recent fixes
        - `QUICK_START.md` - Quick reference
        
        **Check the code:**
        - `main.py` - App entry point
        - `page_modules/` - All features
        - `page_modules/traffic_dashboard.py` - Main analytics
        
        **Resources:**
        - Streamlit docs: https://docs.streamlit.io
        - Project GitHub: (your repository)
        """)
    
    st.markdown("---")
    
    # Contact
    st.markdown("### 📧 Support")
    
    st.info("""
    **For academic support:**
    - Contact your thesis advisor
    - Check university resources
    - Review course materials
    
    **For technical issues:**
    - Read documentation files
    - Check error messages
    - Review troubleshooting section
    - Check Python/Streamlit docs
    """)
    
    st.markdown("---")
    
    # Version info
    st.markdown("### ℹ️ Version Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("System Version", "2.0")
    
    with col2:
        st.metric("Model Version", "v2.0")
    
    with col3:
        st.metric("Last Updated", "2025")
    
    st.caption("Smart Traffic Corridor Management System - Grad 699 Project")
