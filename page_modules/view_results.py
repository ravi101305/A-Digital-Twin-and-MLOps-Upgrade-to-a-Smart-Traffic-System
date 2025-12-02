"""View Results page"""
import streamlit as st
import json
import pandas as pd
from pathlib import Path
import plotly.graph_objects as go

def show():
    st.markdown('<div class="main-header">📊 View Results</div>', unsafe_allow_html=True)
    
    st.markdown("View and analyze your simulation and training results.")
    
    st.markdown("---")
    
    # Check for results
    results_dir = Path("results/simulations")
    
    if not results_dir.exists() or not list(results_dir.glob("*.json")):
        st.warning("⚠️ No simulation results found. Run a simulation first!")
        st.info("Go to **🚗 Run Simulation** page to generate results.")
        return
    
    # Load results
    result_files = sorted(list(results_dir.glob("*.json")), reverse=True)
    
    st.subheader("📁 Available Results")
    
    selected_file = st.selectbox(
        "Select result file:",
        result_files,
        format_func=lambda x: x.name
    )
    
    if selected_file:
        with open(selected_file) as f:
            results = json.load(f)
        
        st.markdown("---")
        
        # Display results
        st.subheader("📈 Performance Metrics")
        
        # Create comparison table
        data = []
        for controller, metrics_data in results.items():
            final_metrics = metrics_data['final_metrics']
            data.append({
                'Controller': controller,
                'Avg Queue (vehicles)': f"{final_metrics['avg_queue']:.1f}",
                'Max Queue (vehicles)': f"{final_metrics['max_queue']:.0f}",
                'Avg Speed (km/h)': f"{final_metrics['avg_speed']:.1f}",
                'Throughput (veh/h)': f"{final_metrics['throughput']:.0f}"
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        
        # Visualizations
        st.markdown("---")
        st.subheader("📊 Visual Comparison")
        
        tab1, tab2, tab3 = st.tabs(["Queue Length", "Speed", "Throughput"])
        
        with tab1:
            fig = go.Figure()
            controllers_list = list(results.keys())
            avg_queues = [results[c]['final_metrics']['avg_queue'] for c in controllers_list]
            
            fig.add_trace(go.Bar(
                x=controllers_list,
                y=avg_queues,
                marker_color=['red' if 'Fixed' in c else 'green' for c in controllers_list]
            ))
            
            fig.update_layout(
                title="Average Queue Length Comparison",
                xaxis_title="Controller",
                yaxis_title="Average Queue Length (vehicles)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            fig = go.Figure()
            avg_speeds = [results[c]['final_metrics']['avg_speed'] for c in controllers_list]
            
            fig.add_trace(go.Bar(
                x=controllers_list,
                y=avg_speeds,
                marker_color=['red' if 'Fixed' in c else 'green' for c in controllers_list]
            ))
            
            fig.update_layout(
                title="Average Speed Comparison",
                xaxis_title="Controller",
                yaxis_title="Average Speed (km/h)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            fig = go.Figure()
            throughputs = [results[c]['final_metrics']['throughput'] for c in controllers_list]
            
            fig.add_trace(go.Bar(
                x=controllers_list,
                y=throughputs,
                marker_color=['red' if 'Fixed' in c else 'green' for c in controllers_list]
            ))
            
            fig.update_layout(
                title="Throughput Comparison",
                xaxis_title="Controller",
                yaxis_title="Throughput (vehicles/hour)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Download option
        st.markdown("---")
        st.subheader("💾 Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📥 Download JSON",
                data=json.dumps(results, indent=2),
                file_name=f"results_{selected_file.stem}.json",
                mime="application/json"
            )
        
        with col2:
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"results_{selected_file.stem}.csv",
                mime="text/csv"
            )

