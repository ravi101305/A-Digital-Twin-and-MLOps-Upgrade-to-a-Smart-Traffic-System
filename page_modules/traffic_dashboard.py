"""
Advanced Traffic Analytics Dashboard
Full-featured traffic monitoring and prediction system
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json

def show():
    st.markdown('<div class="main-header">📊 Advanced Traffic Analytics Dashboard</div>', unsafe_allow_html=True)
    
    st.markdown("""
    **Complete traffic monitoring, prediction, and analysis system**  
    Real-time analytics • Historical trends • Multi-sensor monitoring • ML predictions
    """)
    
    st.markdown("---")
    
    # Initialize session state
    if 'traffic_data' not in st.session_state:
        st.session_state.traffic_data = []
    
    if 'historical_data' not in st.session_state:
        st.session_state.historical_data = pd.DataFrame()
    
    # Version check - retrain if model logic changed
    MODEL_VERSION = "v2.0"  # Increment when training logic changes
    if 'model_version' not in st.session_state:
        st.session_state.model_version = None
    
    # Train models if not already trained or version mismatch
    if st.session_state.model_version != MODEL_VERSION:
        with st.spinner("🔧 Training enhanced ML models (considers speed + vehicle count)..."):
            models = train_advanced_models()
            st.session_state.rf_model = models['random_forest']
            st.session_state.gb_model = models['gradient_boosting']
            st.session_state.label_encoder = models['label_encoder']
            st.session_state.model_version = MODEL_VERSION
            st.success("✅ Models trained successfully! Now predictions consider both traffic volume AND speed.")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📡 Live Monitoring",
        "📁 Historical Analysis",
        "🔮 Predictive Analytics",
        "📊 Multi-Sensor Dashboard",
        "🎯 Traffic Optimization"
    ])
    
    with tab1:
        show_live_monitoring()
    
    with tab2:
        show_historical_analysis()
    
    with tab3:
        show_predictive_analytics()
    
    with tab4:
        show_multi_sensor_dashboard()
    
    with tab5:
        show_traffic_optimization()


def train_advanced_models():
    """Train advanced ML models with more features"""
    # Generate realistic training data
    np.random.seed(42)
    n_samples = 1000
    
    # Time-based features
    hours = np.random.randint(0, 24, n_samples)
    days = np.random.randint(0, 7, n_samples)  # Day of week
    
    # Traffic features with patterns
    vehicle_count = []
    speed = []
    
    for hour, day in zip(hours, days):
        # Morning peak (7-9 AM)
        if 7 <= hour <= 9 and day < 5:  # Weekday morning
            vc = np.random.randint(40, 60)
            spd = np.random.randint(20, 40)
        # Evening peak (5-7 PM)
        elif 17 <= hour <= 19 and day < 5:  # Weekday evening
            vc = np.random.randint(45, 65)
            spd = np.random.randint(25, 45)
        # Night (10 PM - 6 AM)
        elif hour >= 22 or hour <= 6:
            vc = np.random.randint(5, 20)
            spd = np.random.randint(50, 70)
        # Weekend
        elif day >= 5:
            vc = np.random.randint(15, 35)
            spd = np.random.randint(40, 60)
        # Regular hours
        else:
            vc = np.random.randint(20, 45)
            spd = np.random.randint(35, 55)
        
        vehicle_count.append(vc)
        speed.append(spd)
    
    # Weather impact
    weather = np.random.choice(['Clear', 'Rain', 'Cloudy'], n_samples, p=[0.6, 0.2, 0.2])
    
    # Create DataFrame
    data = pd.DataFrame({
        'vehicle_count': vehicle_count,
        'speed': speed,
        'hour': hours,
        'day_of_week': days,
        'is_weekend': [1 if d >= 5 else 0 for d in days],
        'is_peak_hour': [1 if (7 <= h <= 9 or 17 <= h <= 19) and d < 5 else 0 for h, d in zip(hours, days)],
        'weather_clear': [1 if w == 'Clear' else 0 for w in weather],
        'weather_rain': [1 if w == 'Rain' else 0 for w in weather]
    })
    
    # Create congestion labels based on BOTH vehicle count AND speed
    # High congestion: Many vehicles OR slow speed
    # Low congestion: Few vehicles AND fast speed
    # Medium: Everything else
    congestion_labels = []
    for vc, spd in zip(vehicle_count, speed):
        # High: lots of vehicles (>40) OR very slow (<35 km/h)
        if vc > 40 or spd < 35:
            congestion_labels.append("High")
        # Low: few vehicles (<20) AND fast speed (>50 km/h)
        elif vc < 20 and spd > 50:
            congestion_labels.append("Low")
        # Medium: everything else
        else:
            congestion_labels.append("Medium")
    
    data["congestion_level"] = congestion_labels
    
    le = LabelEncoder()
    data["congestion_encoded"] = le.fit_transform(data["congestion_level"])
    
    # Features for training
    feature_cols = ['vehicle_count', 'speed', 'hour', 'day_of_week', 'is_weekend', 
                   'is_peak_hour', 'weather_clear', 'weather_rain']
    X = data[feature_cols]
    y = data["congestion_encoded"]
    
    # Train Random Forest
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    rf_model.fit(X, y)
    
    # Train Gradient Boosting
    gb_model = GradientBoostingClassifier(n_estimators=100, random_state=42, max_depth=5)
    gb_model.fit(X, y)
    
    return {
        'random_forest': rf_model,
        'gradient_boosting': gb_model,
        'label_encoder': le
    }


def show_live_monitoring():
    """Live traffic monitoring interface"""
    st.subheader("📡 Real-Time Traffic Monitoring")
    
    st.markdown("""
    Monitor live traffic conditions across multiple sensors with instant ML predictions.
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        num_sensors = st.slider("Number of Sensors", 1, 5, 3, key="live_sensors")
    
    with col2:
        update_interval = st.slider("Update Interval (seconds)", 1, 10, 2, key="update_interval")
    
    with col3:
        num_readings = st.slider("Readings per Sensor", 5, 30, 10, key="num_readings")
    
    if st.button("🚀 Start Live Monitoring", type="primary", use_container_width=True):
        run_live_monitoring(num_sensors, num_readings, update_interval)


def run_live_monitoring(num_sensors, num_readings, update_interval):
    """Run live traffic monitoring simulation"""
    st.markdown("---")
    st.subheader("🎬 Live Feed")
    
    # Create placeholders
    metrics_placeholder = st.empty()
    chart_placeholder = st.empty()
    alerts_placeholder = st.empty()
    
    all_sensor_data = {f"Sensor_{i+1}": [] for i in range(num_sensors)}
    
    progress_bar = st.progress(0)
    
    for reading_idx in range(num_readings):
        current_readings = {}
        
        # Generate data for all sensors
        for sensor_id in range(num_sensors):
            sensor_name = f"Sensor_{sensor_id+1}"
            
            # Generate sensor reading
            reading = generate_advanced_traffic_data(sensor_id)
            
            # Get predictions from both models
            features = extract_features(reading)
            
            rf_pred = st.session_state.rf_model.predict([features])[0]
            gb_pred = st.session_state.gb_model.predict([features])[0]
            
            rf_label = st.session_state.label_encoder.inverse_transform([rf_pred])[0]
            gb_label = st.session_state.label_encoder.inverse_transform([gb_pred])[0]
            
            # Ensemble prediction (voting)
            if rf_label == gb_label:
                final_prediction = rf_label
                confidence = "High"
            else:
                final_prediction = rf_label  # Default to RF
                confidence = "Medium"
            
            reading['prediction'] = final_prediction
            reading['confidence'] = confidence
            reading['rf_prediction'] = rf_label
            reading['gb_prediction'] = gb_label
            
            all_sensor_data[sensor_name].append(reading)
            current_readings[sensor_name] = reading
        
        # Update metrics
        with metrics_placeholder.container():
            cols = st.columns(num_sensors)
            
            for idx, (sensor_name, reading) in enumerate(current_readings.items()):
                with cols[idx]:
                    # Color based on prediction
                    if reading['prediction'] == 'High':
                        st.error(f"**{sensor_name}**")
                        st.metric("Status", "🔴 High Congestion")
                    elif reading['prediction'] == 'Medium':
                        st.warning(f"**{sensor_name}**")
                        st.metric("Status", "🟡 Medium Traffic")
                    else:
                        st.success(f"**{sensor_name}**")
                        st.metric("Status", "🟢 Low Traffic")
                    
                    st.metric("Vehicles", reading['vehicle_count'])
                    st.metric("Speed", f"{reading['speed']} km/h")
                    st.caption(f"Confidence: {reading['confidence']}")
        
        # Update chart
        with chart_placeholder.container():
            if reading_idx >= 2:  # Need at least 3 points for a meaningful chart
                fig = make_subplots(
                    rows=2, cols=1,
                    subplot_titles=("Vehicle Count Over Time", "Speed Over Time"),
                    vertical_spacing=0.15
                )
                
                for sensor_name, data in all_sensor_data.items():
                    if len(data) > 0:
                        df = pd.DataFrame(data)
                        
                        fig.add_trace(
                            go.Scatter(x=list(range(len(df))), y=df['vehicle_count'],
                                     name=f"{sensor_name} - Vehicles",
                                     mode='lines+markers'),
                            row=1, col=1
                        )
                        
                        fig.add_trace(
                            go.Scatter(x=list(range(len(df))), y=df['speed'],
                                     name=f"{sensor_name} - Speed",
                                     mode='lines+markers'),
                            row=2, col=1
                        )
                
                fig.update_xaxes(title_text="Reading #", row=2, col=1)
                fig.update_yaxes(title_text="Vehicles", row=1, col=1)
                fig.update_yaxes(title_text="Speed (km/h)", row=2, col=1)
                fig.update_layout(height=500, showlegend=True)
                
                st.plotly_chart(fig, use_container_width=True)
        
        # Check for alerts
        with alerts_placeholder.container():
            high_congestion_sensors = [name for name, reading in current_readings.items() 
                                      if reading['prediction'] == 'High']
            
            if high_congestion_sensors:
                st.error(f"⚠️ **ALERT**: High congestion detected at: {', '.join(high_congestion_sensors)}")
                st.warning("🚨 Recommended Action: Adjust signal timing or reroute traffic")
        
        # Update progress
        progress = int(((reading_idx + 1) / num_readings) * 100)
        progress_bar.progress(progress)
        
        # Simulate real-time delay
        import time
        time.sleep(update_interval)
    
    progress_bar.progress(100)
    st.success("✅ Live monitoring session complete!")
    
    # Show summary
    st.markdown("---")
    st.subheader("📊 Session Summary")
    
    for sensor_name, data in all_sensor_data.items():
        if len(data) > 0:
            df = pd.DataFrame(data)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(f"{sensor_name} - Avg Vehicles", f"{df['vehicle_count'].mean():.1f}")
            with col2:
                st.metric(f"{sensor_name} - Avg Speed", f"{df['speed'].mean():.1f} km/h")
            with col3:
                high_count = (df['prediction'] == 'High').sum()
                st.metric(f"{sensor_name} - High Congestion", f"{high_count}/{len(df)}")
            with col4:
                st.metric(f"{sensor_name} - Weather", df['weather'].mode()[0] if len(df) > 0 else "N/A")


def show_historical_analysis():
    """Historical traffic data analysis"""
    st.subheader("📁 Historical Traffic Analysis")
    
    st.markdown("""
    Upload and analyze historical traffic data with advanced visualizations.
    """)
    
    uploaded_file = st.file_uploader("📤 Upload Traffic Data CSV", type=["csv"], key="hist_upload")
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        
        # Add time-based features if not present
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            if 'hour' not in df.columns:
                df['hour'] = df['timestamp'].dt.hour
            if 'day_of_week' not in df.columns:
                df['day_of_week'] = df['timestamp'].dt.dayofweek
        
        st.success(f"✅ Loaded {len(df)} records")
        
        # Store in session
        st.session_state.historical_data = df
        
        # Show data overview
        with st.expander("📋 Data Overview", expanded=True):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.dataframe(df.head(10), use_container_width=True)
            
            with col2:
                st.markdown("**Dataset Statistics:**")
                st.write(f"Total Records: {len(df)}")
                st.write(f"Columns: {len(df.columns)}")
                if 'sensor_id' in df.columns:
                    st.write(f"Sensors: {df['sensor_id'].nunique()}")
                if 'timestamp' in df.columns:
                    st.write(f"Date Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        # Analysis tabs
        analysis_tab1, analysis_tab2, analysis_tab3 = st.tabs([
            "📈 Trends & Patterns",
            "🔍 Statistical Analysis",
            "🎯 ML Predictions"
        ])
        
        with analysis_tab1:
            show_trend_analysis(df)
        
        with analysis_tab2:
            show_statistical_analysis(df)
        
        with analysis_tab3:
            show_batch_predictions(df)
    
    else:
        st.info("👆 Upload a CSV file to begin analysis")
        st.markdown("**Sample CSV format:**")
        st.code("""
timestamp,sensor_id,vehicle_count,speed,weather
2025-07-01 00:00:00,S1,9,51,Clear
2025-07-01 00:15:00,S1,14,55,Clear
2025-07-01 00:30:00,S1,10,53,Clear
        """)


def show_trend_analysis(df):
    """Show trend analysis visualizations"""
    st.markdown("### 📈 Traffic Trends & Patterns")
    
    # Hourly patterns
    if 'hour' in df.columns:
        st.markdown("#### Traffic by Hour of Day")
        
        hourly_stats = df.groupby('hour').agg({
            'vehicle_count': ['mean', 'max'],
            'speed': 'mean'
        }).reset_index()
        
        fig = make_subplots(rows=1, cols=2,
                           subplot_titles=("Average Vehicles by Hour", "Average Speed by Hour"))
        
        fig.add_trace(
            go.Bar(x=hourly_stats['hour'], y=hourly_stats[('vehicle_count', 'mean')],
                  name="Avg Vehicles", marker_color='indianred'),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=hourly_stats['hour'], y=hourly_stats[('speed', 'mean')],
                      name="Avg Speed", mode='lines+markers', marker_color='green'),
            row=1, col=2
        )
        
        fig.update_xaxes(title_text="Hour of Day", row=1, col=1)
        fig.update_xaxes(title_text="Hour of Day", row=1, col=2)
        fig.update_yaxes(title_text="Vehicles", row=1, col=1)
        fig.update_yaxes(title_text="Speed (km/h)", row=1, col=2)
        fig.update_layout(height=400, showlegend=False)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Identify peak hours
        peak_hours = hourly_stats.nlargest(3, ('vehicle_count', 'mean'))
        st.success(f"🚦 **Peak Traffic Hours:** {', '.join(map(str, peak_hours['hour'].values))}")
    
    # Daily patterns
    if 'day_of_week' in df.columns:
        st.markdown("#### Traffic by Day of Week")
        
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_stats = df.groupby('day_of_week').agg({
            'vehicle_count': 'mean',
            'speed': 'mean'
        }).reset_index()
        daily_stats['day_name'] = daily_stats['day_of_week'].apply(lambda x: day_names[x] if x < 7 else 'Unknown')
        
        fig = px.bar(daily_stats, x='day_name', y='vehicle_count',
                    title="Average Traffic by Day of Week",
                    color='vehicle_count',
                    color_continuous_scale='RdYlGn_r')
        fig.update_layout(height=400)
        
        st.plotly_chart(fig, use_container_width=True)


def show_statistical_analysis(df):
    """Show statistical analysis"""
    st.markdown("### 🔍 Statistical Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Vehicle Count Statistics")
        st.write(df['vehicle_count'].describe())
    
    with col2:
        st.markdown("#### Speed Statistics")
        st.write(df['speed'].describe())
    
    # Distribution plots
    fig = make_subplots(rows=1, cols=2,
                       subplot_titles=("Vehicle Count Distribution", "Speed Distribution"))
    
    fig.add_trace(
        go.Histogram(x=df['vehicle_count'], name="Vehicles", marker_color='blue'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Histogram(x=df['speed'], name="Speed", marker_color='orange'),
        row=1, col=2
    )
    
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def show_batch_predictions(df):
    """Show batch ML predictions"""
    st.markdown("### 🎯 ML Predictions on Historical Data")
    
    if st.button("🚀 Run Batch Predictions", type="primary"):
        with st.spinner("Running predictions..."):
            # Prepare features
            predictions_df = df.copy()
            
            # Add required features if missing
            if 'is_weekend' not in predictions_df.columns and 'day_of_week' in predictions_df.columns:
                predictions_df['is_weekend'] = predictions_df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
            
            if 'is_peak_hour' not in predictions_df.columns and 'hour' in predictions_df.columns:
                predictions_df['is_peak_hour'] = predictions_df['hour'].apply(lambda x: 1 if (7 <= x <= 9 or 17 <= x <= 19) else 0)
            
            if 'weather' in predictions_df.columns:
                predictions_df['weather_clear'] = predictions_df['weather'].apply(lambda x: 1 if x == 'Clear' else 0)
                predictions_df['weather_rain'] = predictions_df['weather'].apply(lambda x: 1 if x == 'Rain' else 0)
            else:
                predictions_df['weather_clear'] = 1
                predictions_df['weather_rain'] = 0
            
            # Fill missing values
            for col in ['hour', 'day_of_week', 'is_weekend', 'is_peak_hour']:
                if col not in predictions_df.columns:
                    predictions_df[col] = 0
            
            # Make predictions
            feature_cols = ['vehicle_count', 'speed', 'hour', 'day_of_week', 'is_weekend',
                          'is_peak_hour', 'weather_clear', 'weather_rain']
            
            X = predictions_df[feature_cols].fillna(0)
            
            rf_preds = st.session_state.rf_model.predict(X)
            predictions_df['Predicted_Congestion'] = st.session_state.label_encoder.inverse_transform(rf_preds)
            
            # Show results
            st.success(f"✅ Predictions complete for {len(predictions_df)} records")
            
            # Display with predictions
            display_cols = ['timestamp', 'vehicle_count', 'speed', 'Predicted_Congestion'] if 'timestamp' in predictions_df.columns else ['vehicle_count', 'speed', 'hour', 'Predicted_Congestion']
            st.dataframe(predictions_df[display_cols].head(20), use_container_width=True)
            
            # Summary
            st.markdown("#### Prediction Summary")
            col1, col2, col3 = st.columns(3)
            
            pred_counts = predictions_df['Predicted_Congestion'].value_counts()
            
            with col1:
                st.metric("Low Congestion", pred_counts.get('Low', 0))
            with col2:
                st.metric("Medium Congestion", pred_counts.get('Medium', 0))
            with col3:
                st.metric("High Congestion", pred_counts.get('High', 0))
            
            # Download predictions
            csv = predictions_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Predictions CSV",
                data=csv,
                file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )


def show_predictive_analytics():
    """Predictive analytics interface"""
    st.subheader("🔮 Predictive Analytics")
    
    st.markdown("""
    Predict future traffic conditions based on time, weather, and historical patterns.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Input Parameters")
        
        vehicle_count = st.slider("Current Vehicle Count", 0, 100, 30)
        speed = st.slider("Current Speed (km/h)", 0, 100, 50)
        hour = st.slider("Hour of Day", 0, 23, 12)
        day_of_week = st.selectbox("Day of Week", 
                                   ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 
                                    'Friday', 'Saturday', 'Sunday'])
        weather = st.selectbox("Weather", ['Clear', 'Rain', 'Cloudy'])
    
    with col2:
        st.markdown("#### Prediction")
        
        if st.button("🎯 Predict Traffic Condition", type="primary", use_container_width=True):
            # Convert inputs
            day_num = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].index(day_of_week)
            is_weekend = 1 if day_num >= 5 else 0
            # Peak hours only on weekdays!
            is_peak_hour = 1 if (7 <= hour <= 9 or 17 <= hour <= 19) and day_num < 5 else 0
            weather_clear = 1 if weather == 'Clear' else 0
            weather_rain = 1 if weather == 'Rain' else 0
            
            features = [vehicle_count, speed, hour, day_num, is_weekend, is_peak_hour, weather_clear, weather_rain]
            
            # Get predictions from both models
            rf_pred = st.session_state.rf_model.predict([features])[0]
            gb_pred = st.session_state.gb_model.predict([features])[0]
            
            rf_label = st.session_state.label_encoder.inverse_transform([rf_pred])[0]
            gb_label = st.session_state.label_encoder.inverse_transform([gb_pred])[0]
            
            # Show results
            st.markdown("---")
            
            # Add analysis context
            analysis_factors = []
            if vehicle_count > 40:
                analysis_factors.append(f"High vehicle count ({vehicle_count})")
            elif vehicle_count < 20:
                analysis_factors.append(f"Low vehicle count ({vehicle_count})")
            else:
                analysis_factors.append(f"Moderate vehicle count ({vehicle_count})")
            
            if speed < 35:
                analysis_factors.append(f"Slow speed ({speed} km/h) indicates congestion")
            elif speed > 50:
                analysis_factors.append(f"Fast speed ({speed} km/h) indicates free flow")
            else:
                analysis_factors.append(f"Moderate speed ({speed} km/h)")
            
            if is_peak_hour:
                analysis_factors.append("Weekday peak hour")
            if is_weekend:
                analysis_factors.append("Weekend traffic pattern")
            if weather == 'Rain':
                analysis_factors.append("Rainy weather (reduces capacity)")
            
            if rf_label == gb_label:
                if rf_label == 'High':
                    st.error(f"### 🔴 {rf_label} Congestion")
                    st.error("**Action:** Extend green light duration by 20-30%")
                    st.error("**Priority:** Immediate attention required")
                elif rf_label == 'Medium':
                    st.warning(f"### 🟡 {rf_label} Traffic")
                    st.warning("**Action:** Maintain normal signal timing")
                    st.warning("**Priority:** Monitor for changes")
                else:
                    st.success(f"### 🟢 {rf_label} Traffic")
                    st.success("**Action:** Consider reducing green light duration")
                    st.success("**Priority:** Optimal conditions")
                
                st.info("**Confidence:** High (Both models agree)")
            else:
                st.warning(f"### ⚠️ Mixed Predictions")
                st.write(f"Random Forest: {rf_label}")
                st.write(f"Gradient Boosting: {gb_label}")
                st.info("**Confidence:** Medium (Models disagree)")
            
            # Show analysis factors
            st.markdown("#### 📋 Analysis Factors:")
            for factor in analysis_factors:
                st.write(f"• {factor}")


def show_multi_sensor_dashboard():
    """Multi-sensor monitoring dashboard"""
    st.subheader("📊 Multi-Sensor Network Dashboard")
    
    st.markdown("""
    Monitor and compare traffic conditions across multiple sensor locations.
    """)
    
    # Generate data for multiple sensors
    num_sensors = st.slider("Number of Sensors", 2, 6, 4, key="multi_sensor_count")
    
    if st.button("📊 Generate Sensor Network View", type="primary"):
        sensor_data = {}
        
        for i in range(num_sensors):
            sensor_name = f"Sensor_{chr(65+i)}"  # A, B, C, D...
            reading = generate_advanced_traffic_data(i)
            sensor_data[sensor_name] = reading
        
        # Display in grid
        cols = st.columns(min(3, num_sensors))
        
        for idx, (sensor_name, data) in enumerate(sensor_data.items()):
            col_idx = idx % 3
            
            with cols[col_idx]:
                # Predict congestion
                features = extract_features(data)
                pred = st.session_state.rf_model.predict([features])[0]
                pred_label = st.session_state.label_encoder.inverse_transform([pred])[0]
                
                # Display card
                if pred_label == 'High':
                    st.error(f"### {sensor_name}")
                elif pred_label == 'Medium':
                    st.warning(f"### {sensor_name}")
                else:
                    st.success(f"### {sensor_name}")
                
                st.metric("Vehicles", data['vehicle_count'])
                st.metric("Speed", f"{data['speed']} km/h")
                st.metric("Status", pred_label)
                st.caption(f"Weather: {data['weather']}")
        
        # Comparison chart
        st.markdown("---")
        st.markdown("### 📊 Sensor Comparison")
        
        df = pd.DataFrame(sensor_data).T
        df.index.name = 'Sensor'
        df = df.reset_index()
        
        fig = make_subplots(rows=1, cols=2,
                           subplot_titles=("Vehicle Count Comparison", "Speed Comparison"))
        
        fig.add_trace(
            go.Bar(x=df['Sensor'], y=df['vehicle_count'], name="Vehicles", marker_color='indianred'),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(x=df['Sensor'], y=df['speed'], name="Speed", marker_color='lightseagreen'),
            row=1, col=2
        )
        
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)


def show_traffic_optimization():
    """Traffic optimization recommendations"""
    st.subheader("🎯 Traffic Optimization Recommendations")
    
    st.markdown("""
    Get AI-powered recommendations for optimal signal timing and traffic management.
    """)
    
    # Current corridor state
    st.markdown("#### Current Corridor State")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        intersection_1_queue = st.number_input("Intersection 1 Queue", 0, 100, 25, key="opt_i1")
    with col2:
        intersection_2_queue = st.number_input("Intersection 2 Queue", 0, 100, 30, key="opt_i2")
    with col3:
        intersection_3_queue = st.number_input("Intersection 3 Queue", 0, 100, 20, key="opt_i3")
    with col4:
        intersection_4_queue = st.number_input("Intersection 4 Queue", 0, 100, 35, key="opt_i4")
    
    if st.button("🎯 Generate Optimization Plan", type="primary", use_container_width=True):
        st.markdown("---")
        st.markdown("### 📋 Optimization Recommendations")
        
        queues = [intersection_1_queue, intersection_2_queue, intersection_3_queue, intersection_4_queue]
        total_queue = sum(queues)
        avg_queue = total_queue / 4
        
        # Recommendations
        st.markdown("#### Priority Actions")
        
        # Identify bottlenecks
        for idx, queue in enumerate(queues):
            if queue > avg_queue * 1.5:
                st.error(f"🔴 **Intersection {idx+1}** (Queue: {queue})")
                st.write(f"   - Extend green time by {min(20, queue // 2)} seconds")
                st.write(f"   - Consider coordinating with upstream intersection")
        
        # Show coordination strategy
        st.markdown("#### Corridor Coordination Strategy")
        
        if max(queues) / (min(queues) + 1) > 2:
            st.warning("⚠️ **Unbalanced Traffic Distribution**")
            st.write("- Implement progressive signal timing (green wave)")
            st.write(f"- Suggested wave speed: 45 km/h")
            st.write(f"- Offset between signals: {400 / 45 * 3.6:.1f} seconds")
        else:
            st.success("✅ **Balanced Traffic Distribution**")
            st.write("- Maintain current coordination")
            st.write("- Monitor for changes")
        
        # Estimated improvement
        st.markdown("#### Expected Improvements")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Queue Reduction", f"{min(30, total_queue // 10)}%", delta="Improvement")
        with col2:
            st.metric("Speed Increase", f"{min(15, total_queue // 15)}%", delta="Improvement")
        with col3:
            st.metric("Travel Time Reduction", f"{min(25, total_queue // 8)}%", delta="Improvement")


def generate_advanced_traffic_data(sensor_id=0):
    """Generate realistic traffic data with patterns"""
    current_time = datetime.now()
    hour = current_time.hour
    day = current_time.weekday()
    
    # Base values with sensor variation
    base_offset = sensor_id * 5
    
    # Time-based patterns
    if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
        vehicle_count = np.random.randint(35 + base_offset, 55 + base_offset)
        speed = np.random.randint(25, 45)
    elif hour >= 22 or hour <= 6:  # Night
        vehicle_count = np.random.randint(5 + base_offset, 15 + base_offset)
        speed = np.random.randint(50, 70)
    else:  # Regular hours
        vehicle_count = np.random.randint(15 + base_offset, 35 + base_offset)
        speed = np.random.randint(35, 55)
    
    # Weekend effect
    if day >= 5:
        vehicle_count = int(vehicle_count * 0.7)
    
    weather = np.random.choice(['Clear', 'Rain', 'Cloudy'], p=[0.7, 0.15, 0.15])
    
    return {
        'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
        'sensor_id': f'S{sensor_id+1}',
        'vehicle_count': vehicle_count,
        'speed': speed,
        'weather': weather,
        'hour': hour,
        'day_of_week': day
    }


def extract_features(data):
    """Extract features for ML prediction"""
    day = data.get('day_of_week', 0)
    hour = data.get('hour', 12)
    is_weekend = 1 if day >= 5 else 0
    # Peak hours only on weekdays!
    is_peak_hour = 1 if (7 <= hour <= 9 or 17 <= hour <= 19) and day < 5 else 0
    weather_clear = 1 if data.get('weather', 'Clear') == 'Clear' else 0
    weather_rain = 1 if data.get('weather', 'Clear') == 'Rain' else 0
    
    return [
        data['vehicle_count'],
        data['speed'],
        hour,
        day,
        is_weekend,
        is_peak_hour,
        weather_clear,
        weather_rain
    ]

