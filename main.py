"""
Smart Traffic Corridor Management System
Grad 699 - Complete Streamlit Application
All-in-one interface for training, simulation, and analysis
"""
import streamlit as st
import sys
from pathlib import Path

# Set page config
st.set_page_config(
    page_title="Smart Traffic Corridor System",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.markdown("# 🚦 Navigation")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Select Page:",
    [
        "🏠 Home",
        "📊 Traffic Analytics Dashboard",
        "🧠 Train ML Models",
        "🚗 Run Simulation",
        "📈 Performance Comparison",
        "🔬 Experiment Tracker",
        "📚 Documentation"
    ]
)


# Route to different pages
if page == "🏠 Home":
    from page_modules import home
    home.show()
elif page == "📊 Traffic Analytics Dashboard":
    from page_modules import traffic_dashboard
    traffic_dashboard.show()
elif page == "🧠 Train ML Models":
    from page_modules import train_models
    train_models.show()
elif page == "🚗 Run Simulation":
    from page_modules import run_simulation
    run_simulation.show()
elif page == "📈 Performance Comparison":
    from page_modules import view_results
    view_results.show()
elif page == "🔬 Experiment Tracker":
    from page_modules import experiment_tracker
    experiment_tracker.show()
elif page == "📚 Documentation":
    from page_modules import documentation
    documentation.show()

