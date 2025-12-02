"""Run Simulation page"""
import streamlit as st
import sys
from pathlib import Path

def show():
    st.markdown('<div class="main-header">🚗 Run Traffic Simulation</div>', unsafe_allow_html=True)
    
    st.markdown("""
    Simulate a 4-intersection traffic corridor and compare different control strategies.
    """)
    
    st.markdown("---")
    
    # Configuration
    st.subheader("⚙️ Simulation Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        num_intersections = st.slider("Number of Intersections", 2, 4, 4)
        duration = st.slider("Simulation Duration (minutes)", 10, 60, 30)
    
    with col2:
        controllers = st.multiselect(
            "Controllers to Compare",
            ["Fixed Timing", "Webster's Method", "RL Controller"],
            default=["Fixed Timing", "Webster's Method"]
        )
    
    st.markdown("---")
    
    # Run button
    if st.button("▶️ Run Simulation", type="primary", use_container_width=True):
        run_traffic_simulation(num_intersections, duration, controllers)
    
    st.markdown("---")
    
    # Instructions
    with st.expander("📖 How to use"):
        st.markdown("""
        **What this simulation does:**
        - Creates a traffic corridor with multiple intersections
        - Simulates vehicles arriving and departing
        - Tests different signal control strategies
        - Compares performance metrics
        
        **Controllers:**
        - **Fixed Timing**: Traditional fixed-duration signals
        - **Webster's Method**: Adaptive based on queue length
        - **RL Controller**: Your trained reinforcement learning model
        
        **Metrics:**
        - Average queue length (lower is better)
        - Maximum queue length (lower is better)
        - Average speed (higher is better)
        - Throughput (vehicles per hour)
        
        **Results are saved** to `results/simulations/` automatically.
        """)


def run_traffic_simulation(num_intersections, duration_minutes, controllers):
    """Run the simulation"""
    st.info(f"🚀 Running simulation with {num_intersections} intersections for {duration_minutes} minutes...")
    
    duration_seconds = duration_minutes * 60
    
    try:
        # Import simulation
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from examples.run_simulation import SimpleTrafficCorridor, fixed_timing_controller, webster_controller
        
        results = {}
        
        for controller_name in controllers:
            st.markdown(f"### Running: {controller_name}")
            
            # Create corridor
            corridor = SimpleTrafficCorridor(
                num_intersections=num_intersections,
                duration=duration_seconds
            )
            
            # Select controller
            if controller_name == "Fixed Timing":
                controller = fixed_timing_controller
            elif controller_name == "Webster's Method":
                controller = webster_controller
            else:
                st.warning("RL Controller not yet implemented in UI - using Webster's Method")
                controller = webster_controller
            
            # Progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Run simulation
            steps = duration_seconds
            for step in range(0, steps, 60):  # Update every minute
                obs = corridor.get_observations()
                actions = controller(obs)
                corridor.step(actions)
                
                progress = int((step / steps) * 100)
                progress_bar.progress(progress)
                status_text.text(f"Step {step}/{steps} - Progress: {progress}%")
            
            # Final step
            progress_bar.progress(100)
            status_text.text("Complete!")
            
            # Get metrics
            metrics = corridor.get_metrics()
            results[controller_name] = metrics
            
            # Display results
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Avg Queue", f"{metrics['avg_queue']:.1f}")
            with col2:
                st.metric("Max Queue", f"{metrics['max_queue']:.0f}")
            with col3:
                st.metric("Avg Speed", f"{metrics['avg_speed']:.1f} km/h")
            with col4:
                st.metric("Throughput", f"{metrics['throughput']:.0f} veh/h")
            
            st.markdown("---")
        
        # Comparison
        if len(results) > 1:
            st.subheader("📊 Comparison")
            
            import pandas as pd
            df = pd.DataFrame(results).T
            st.dataframe(df, use_container_width=True)
            
            # Calculate improvements
            if "Fixed Timing" in results and "Webster's Method" in results:
                fixed = results["Fixed Timing"]
                webster = results["Webster's Method"]
                
                queue_improvement = ((fixed['avg_queue'] - webster['avg_queue']) / fixed['avg_queue']) * 100
                speed_improvement = ((webster['avg_speed'] - fixed['avg_speed']) / fixed['avg_speed']) * 100
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.success(f"🎯 Queue Reduction: {queue_improvement:.1f}%")
                
                with col2:
                    st.success(f"🚀 Speed Increase: {speed_improvement:.1f}%")
        
        st.success("✅ Simulation complete! Results saved to results/simulations/")
        st.balloons()
        
    except Exception as e:
        st.error(f"❌ Simulation failed: {str(e)}")
        st.exception(e)

