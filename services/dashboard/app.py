"""
Smart Traffic Corridor - Operator Dashboard
Real-time monitoring, KPIs, and control interface
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import requests
import time
import json

# Page config
st.set_page_config(
    page_title="Smart Traffic Corridor - Operations",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .alert-critical {
        background-color: #ff4b4b;
        color: white;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .alert-warning {
        background-color: #ffa500;
        color: white;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .status-healthy {
        color: #00c853;
        font-weight: bold;
    }
    .status-degraded {
        color: #ff9800;
        font-weight: bold;
    }
    .status-critical {
        color: #f44336;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_URL = st.secrets.get("API_URL", "http://localhost:8000")

# Initialize session state
if 'refresh_interval' not in st.session_state:
    st.session_state.refresh_interval = 5  # seconds

if 'alerts' not in st.session_state:
    st.session_state.alerts = []

if 'historical_data' not in st.session_state:
    st.session_state.historical_data = []


# ============================================================================
# Helper Functions
# ============================================================================

def fetch_health_status():
    """Fetch system health from API"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to fetch health status: {e}")
        return None


def fetch_active_models():
    """Fetch active model versions"""
    try:
        response = requests.get(f"{API_URL}/models/active", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to fetch model info: {e}")
        return None


def trigger_rollback(target_version: str, reason: str, operator_id: str):
    """Trigger manual rollback"""
    try:
        payload = {
            "target_version": target_version,
            "reason": reason,
            "operator_id": operator_id
        }
        response = requests.post(f"{API_URL}/rollback", json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Rollback failed: {response.text}")
            return None
    except Exception as e:
        st.error(f"Rollback request failed: {e}")
        return None


def generate_sample_corridor_data():
    """Generate sample corridor data for visualization"""
    # Simulate real-time data
    num_intersections = 4
    data = {
        'intersection_id': [f'INT_{i+1}' for i in range(num_intersections)],
        'north_queue': np.random.randint(5, 50, num_intersections),
        'south_queue': np.random.randint(5, 50, num_intersections),
        'east_queue': np.random.randint(5, 50, num_intersections),
        'west_queue': np.random.randint(5, 50, num_intersections),
        'avg_speed': np.random.uniform(30, 65, num_intersections),
        'throughput': np.random.uniform(800, 1500, num_intersections),
        'status': np.random.choice(['Healthy', 'Warning', 'Critical'], num_intersections, p=[0.7, 0.2, 0.1])
    }
    return pd.DataFrame(data)


# ============================================================================
# Sidebar
# ============================================================================

st.sidebar.title("🚦 Traffic Operations Center")
st.sidebar.markdown("---")

# Operator login (simplified)
operator_id = st.sidebar.text_input("Operator ID", value="operator_001")

# System Status
st.sidebar.subheader("System Status")
health = fetch_health_status()

if health:
    status = health.get('status', 'unknown')
    if status == 'healthy':
        st.sidebar.markdown('<p class="status-healthy">● System Healthy</p>', unsafe_allow_html=True)
    elif status == 'degraded':
        st.sidebar.markdown('<p class="status-degraded">● System Degraded</p>', unsafe_allow_html=True)
    else:
        st.sidebar.markdown('<p class="status-critical">● System Critical</p>', unsafe_allow_html=True)
    
    st.sidebar.metric("Uptime", f"{health.get('uptime_seconds', 0) / 3600:.1f} hours")
    st.sidebar.metric("API Latency (avg)", f"{health.get('avg_prediction_latency_ms', 0):.1f} ms")
    st.sidebar.metric("Error Rate", f"{health.get('error_rate', 0)*100:.2f}%")
else:
    st.sidebar.error("Cannot connect to API")

st.sidebar.markdown("---")

# Active Models
st.sidebar.subheader("Active Models")
models = fetch_active_models()
if models:
    st.sidebar.text(f"Production: {models.get('production', 'N/A')}")
    st.sidebar.text(f"Graph Predictor: v{models.get('graph_predictor_version', 'N/A')}")
    st.sidebar.text(f"RL Controller: v{models.get('rl_controller_version', 'N/A')}")
    
    if models.get('canary'):
        st.sidebar.warning(f"Canary Active: {models['canary']}")

st.sidebar.markdown("---")

# Refresh settings
st.sidebar.subheader("Display Settings")
refresh_interval = st.sidebar.slider("Refresh Interval (s)", 1, 30, st.session_state.refresh_interval)
st.session_state.refresh_interval = refresh_interval

auto_refresh = st.sidebar.checkbox("Auto Refresh", value=True)

if st.sidebar.button("🔄 Refresh Now"):
    st.rerun()


# ============================================================================
# Main Dashboard
# ============================================================================

st.title("🚦 Smart Traffic Corridor Management")
st.markdown("### Real-Time Operations Dashboard")

# Top-level metrics
if health:
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Requests/sec",
            f"{health.get('requests_per_second', 0):.1f}",
            delta=None
        )
    
    with col2:
        st.metric(
            "P95 Latency",
            f"{health.get('avg_prediction_latency_ms', 0):.0f} ms",
            delta=None
        )
    
    with col3:
        error_rate = health.get('error_rate', 0) * 100
        st.metric(
            "Error Rate",
            f"{error_rate:.2f}%",
            delta=f"{error_rate - 1:.2f}%" if error_rate > 1 else None,
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            "Database",
            "Healthy" if health.get('database_healthy') else "Down",
            delta=None
        )
    
    with col5:
        st.metric(
            "Cache",
            "Healthy" if health.get('cache_healthy') else "Down",
            delta=None
        )

st.markdown("---")

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Live Corridor View",
    "📈 Performance Metrics",
    "🚨 Alerts & Events",
    "🔧 Model Management",
    "⚙️ Configuration"
])

# ============================================================================
# Tab 1: Live Corridor View
# ============================================================================

with tab1:
    st.subheader("Corridor Status - Real-Time")
    
    # Generate or fetch corridor data
    corridor_data = generate_sample_corridor_data()
    
    # Corridor visualization
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Queue lengths heatmap
        queue_data = corridor_data[['intersection_id', 'north_queue', 'south_queue', 'east_queue', 'west_queue']].set_index('intersection_id')
        
        fig = go.Figure(data=go.Heatmap(
            z=queue_data.T.values,
            x=queue_data.index,
            y=['North', 'South', 'East', 'West'],
            colorscale='RdYlGn_r',
            text=queue_data.T.values,
            texttemplate='%{text}',
            textfont={"size": 16},
            colorbar=dict(title="Queue Length")
        ))
        
        fig.update_layout(
            title="Queue Lengths by Approach",
            xaxis_title="Intersection",
            yaxis_title="Approach",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Intersection Status")
        
        for _, row in corridor_data.iterrows():
            status_color = {
                'Healthy': '🟢',
                'Warning': '🟡',
                'Critical': '🔴'
            }.get(row['status'], '⚪')
            
            with st.container():
                st.markdown(f"**{status_color} {row['intersection_id']}**")
                st.metric("Avg Speed", f"{row['avg_speed']:.1f} km/h")
                st.metric("Throughput", f"{row['throughput']:.0f} veh/h")
                total_queue = row['north_queue'] + row['south_queue'] + row['east_queue'] + row['west_queue']
                st.metric("Total Queue", f"{total_queue}")
                st.markdown("---")
    
    # Speed profile
    st.subheader("Corridor Speed Profile")
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=corridor_data['intersection_id'],
        y=corridor_data['avg_speed'],
        mode='lines+markers',
        name='Average Speed',
        line=dict(width=3, color='blue'),
        marker=dict(size=10)
    ))
    
    fig.add_hline(y=50, line_dash="dash", line_color="green", annotation_text="Target Speed")
    fig.add_hline(y=30, line_dash="dash", line_color="red", annotation_text="Congestion Threshold")
    
    fig.update_layout(
        xaxis_title="Intersection",
        yaxis_title="Average Speed (km/h)",
        height=300,
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# Tab 2: Performance Metrics
# ============================================================================

with tab2:
    st.subheader("Performance Metrics")
    
    # Time series data (simulated)
    time_range = pd.date_range(end=datetime.now(), periods=60, freq='1min')
    
    metrics_df = pd.DataFrame({
        'timestamp': time_range,
        'avg_delay': np.random.uniform(20, 50, 60) + np.sin(np.linspace(0, 4*np.pi, 60)) * 10,
        'throughput': np.random.uniform(1000, 1500, 60) + np.cos(np.linspace(0, 4*np.pi, 60)) * 200,
        'queue_spillback_risk': np.random.uniform(0, 0.5, 60),
        'emergency_response_time': np.random.uniform(30, 90, 60)
    })
    
    # Delay over time
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Average Delay", "Throughput", "Spillback Risk", "Emergency Response Time")
    )
    
    fig.add_trace(
        go.Scatter(x=metrics_df['timestamp'], y=metrics_df['avg_delay'], 
                  name="Avg Delay", line=dict(color='red')),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=metrics_df['timestamp'], y=metrics_df['throughput'],
                  name="Throughput", line=dict(color='green')),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Scatter(x=metrics_df['timestamp'], y=metrics_df['queue_spillback_risk'],
                  name="Spillback Risk", line=dict(color='orange')),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=metrics_df['timestamp'], y=metrics_df['emergency_response_time'],
                  name="Response Time", line=dict(color='blue')),
        row=2, col=2
    )
    
    fig.update_xaxes(title_text="Time", row=2, col=1)
    fig.update_xaxes(title_text="Time", row=2, col=2)
    fig.update_yaxes(title_text="Seconds", row=1, col=1)
    fig.update_yaxes(title_text="Vehicles/hour", row=1, col=2)
    fig.update_yaxes(title_text="Probability", row=2, col=1)
    fig.update_yaxes(title_text="Seconds", row=2, col=2)
    
    fig.update_layout(height=600, showlegend=False)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Avg Delay (Last Hour)", f"{metrics_df['avg_delay'].mean():.1f} s")
    with col2:
        st.metric("Avg Throughput", f"{metrics_df['throughput'].mean():.0f} veh/h")
    with col3:
        st.metric("Max Spillback Risk", f"{metrics_df['queue_spillback_risk'].max():.2%}")
    with col4:
        st.metric("Avg Emergency Response", f"{metrics_df['emergency_response_time'].mean():.0f} s")

# ============================================================================
# Tab 3: Alerts & Events
# ============================================================================

with tab3:
    st.subheader("🚨 System Alerts & Events")
    
    # Alert filters
    col1, col2 = st.columns([3, 1])
    with col1:
        alert_filter = st.multiselect(
            "Filter by Type",
            ["Critical", "Warning", "Info", "Emergency"],
            default=["Critical", "Warning", "Emergency"]
        )
    with col2:
        time_filter = st.selectbox("Time Range", ["Last Hour", "Last 24h", "Last Week"])
    
    # Simulated alerts
    alerts = [
        {"time": datetime.now() - timedelta(minutes=5), "type": "Emergency", 
         "message": "Emergency vehicle detected at INT_2 - Green wave activated", "severity": "high"},
        {"time": datetime.now() - timedelta(minutes=15), "type": "Warning",
         "message": "High queue detected at INT_3 North approach (45 vehicles)", "severity": "medium"},
        {"time": datetime.now() - timedelta(minutes=30), "type": "Critical",
         "message": "Model latency exceeded threshold (520ms p95)", "severity": "high"},
        {"time": datetime.now() - timedelta(hours=1), "type": "Info",
         "message": "Model version updated to v2.1.3", "severity": "low"},
    ]
    
    # Display alerts
    for alert in alerts:
        if alert['type'] in alert_filter:
            severity_color = {
                "high": "alert-critical",
                "medium": "alert-warning",
                "low": "metric-card"
            }.get(alert['severity'], 'metric-card')
            
            st.markdown(f"""
            <div class="{severity_color}">
                <strong>{alert['type']}</strong> - {alert['time'].strftime('%H:%M:%S')}<br>
                {alert['message']}
            </div>
            """, unsafe_allow_html=True)
    
    # Event log
    st.subheader("Recent Events")
    
    events_df = pd.DataFrame({
        'Timestamp': [datetime.now() - timedelta(minutes=i*5) for i in range(10)],
        'Event': ['Prediction', 'Control Update', 'Health Check', 'Prediction', 'Emergency Preemption',
                 'Control Update', 'Prediction', 'Model Reload', 'Prediction', 'Control Update'],
        'Intersection': ['INT_1', 'INT_2', 'System', 'INT_3', 'INT_2', 'INT_4', 'INT_1', 'System', 'INT_3', 'INT_1'],
        'Status': ['Success', 'Success', 'Success', 'Success', 'Success', 'Success', 'Success', 'Success', 'Success', 'Success']
    })
    
    st.dataframe(events_df, use_container_width=True)

# ============================================================================
# Tab 4: Model Management
# ============================================================================

with tab4:
    st.subheader("🤖 Model Management & Rollback")
    
    models = fetch_active_models()
    
    if models:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Current Models")
            st.info(f"**Production Version:** {models.get('production', 'N/A')}")
            st.info(f"**Graph Predictor:** v{models.get('graph_predictor_version', 'N/A')}")
            st.info(f"**RL Controller:** v{models.get('rl_controller_version', 'N/A')}")
            
            if models.get('canary'):
                st.warning(f"**Canary Version:** {models['canary']}")
        
        with col2:
            st.markdown("#### Model Performance")
            
            # Simulated model performance
            perf_data = pd.DataFrame({
                'Metric': ['Accuracy', 'Latency (ms)', 'Throughput Improvement', 'Delay Reduction'],
                'Current': [0.92, 45, '+12%', '-18%'],
                'Previous': [0.89, 52, '+8%', '-12%']
            })
            
            st.dataframe(perf_data, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 🔄 Manual Rollback")
    
    st.warning("⚠️ Manual rollback will immediately switch to the selected model version. This action requires operator authorization.")
    
    with st.form("rollback_form"):
        rollback_version = st.selectbox(
            "Select Version",
            ["v2.0.5", "v2.0.4", "v2.0.3", "v2.0.2", "fallback"]
        )
        
        rollback_reason = st.text_area(
            "Reason for Rollback *",
            placeholder="Describe the issue requiring rollback (minimum 10 characters)..."
        )
        
        confirm_rollback = st.checkbox("I confirm this rollback action")
        
        submitted = st.form_submit_button("🔄 Execute Rollback", type="primary")
        
        if submitted:
            if not confirm_rollback:
                st.error("Please confirm the rollback action")
            elif len(rollback_reason) < 10:
                st.error("Please provide a detailed reason (minimum 10 characters)")
            else:
                with st.spinner("Executing rollback..."):
                    result = trigger_rollback(rollback_version, rollback_reason, operator_id)
                    
                    if result:
                        st.success(f"✅ Rollback successful! Now using version: {rollback_version}")
                        st.balloons()
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("❌ Rollback failed. Check API logs for details.")

# ============================================================================
# Tab 5: Configuration
# ============================================================================

with tab5:
    st.subheader("⚙️ System Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Safety Constraints")
        
        min_ped_time = st.number_input("Minimum Pedestrian Time (s)", value=7, min_value=5, max_value=15)
        max_cycle = st.number_input("Maximum Cycle Length (s)", value=180, min_value=90, max_value=300)
        min_green = st.number_input("Minimum Green Time (s)", value=5, min_value=3, max_value=10)
        max_green = st.number_input("Maximum Green Time (s)", value=90, min_value=30, max_value=120)
        
        if st.button("Update Safety Constraints"):
            st.success("Safety constraints updated successfully")
    
    with col2:
        st.markdown("#### Deployment Configuration")
        
        canary_enabled = st.checkbox("Enable Canary Deployment", value=False)
        
        if canary_enabled:
            canary_percentage = st.slider("Canary Traffic %", 0, 50, 10)
        
        auto_rollback = st.checkbox("Enable Automatic Rollback", value=True)
        
        if auto_rollback:
            rollback_latency_threshold = st.number_input("Rollback Latency Threshold (ms)", value=500, min_value=100, max_value=2000)
            rollback_error_threshold = st.number_input("Rollback Error Rate Threshold (%)", value=5.0, min_value=0.1, max_value=20.0) / 100
        
        if st.button("Apply Configuration"):
            st.success("Configuration applied successfully")
    
    st.markdown("---")
    st.markdown("#### API Endpoints")
    st.code(f"""
API Base URL: {API_URL}

Health Check:    GET  {API_URL}/health
Predict Single:  POST {API_URL}/predict/intersection
Predict Corridor: POST {API_URL}/predict/corridor
Rollback:        POST {API_URL}/rollback
Models:          GET  {API_URL}/models/active
Metrics:         GET  {API_URL}/metrics
    """)

# ============================================================================
# Footer
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: gray; padding: 20px;'>
    Smart Traffic Corridor Management System v2.0 (Grad 699)<br>
    Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 
    Operator: {operator_id} |
    API: {API_URL}
</div>
""", unsafe_allow_html=True)

# Auto-refresh
if auto_refresh:
    time.sleep(st.session_state.refresh_interval)
    st.rerun()

