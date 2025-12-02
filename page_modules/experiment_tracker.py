"""Experiment Tracker page"""
import streamlit as st
from pathlib import Path

def show():
    st.markdown('<div class="main-header">📈 Experiment Tracker</div>', unsafe_allow_html=True)
    
    st.markdown("Track and compare your ML training experiments.")
    
    st.markdown("---")
    
    mlruns_path = Path("mlops/mlruns")
    
    if not mlruns_path.exists():
        st.warning("⚠️ No experiments found. Train models first!")
        st.info("Go to **🧠 Train ML Models** page to start training.")
        return
    
    st.markdown("""
    ### 🚀 View in MLflow UI
    
    To see detailed experiment tracking, run this command in your terminal:
    
    ```bash
    mlflow ui --backend-store-uri mlops/mlruns
    ```
    
    Then open: **http://localhost:5000**
    
    You'll see:
    - 📈 Training loss curves
    - 📊 Episode rewards
    - 🔍 Model parameters
    - 💾 Saved artifacts
    """)
    
    st.markdown("---")
    
    # Show experiment directories
    st.subheader("📁 Experiment Folders")
    
    experiments = list(mlruns_path.glob("[0-9]*"))
    
    if experiments:
        st.success(f"Found {len(experiments)} experiment(s)")
        
        for exp in experiments:
            runs = list(exp.glob("*"))
            st.info(f"**Experiment {exp.name}**: {len(runs)} run(s)")
    else:
        st.warning("No experiments yet. Train some models!")

