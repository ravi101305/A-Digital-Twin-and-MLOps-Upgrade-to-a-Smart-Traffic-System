"""Train ML Models page"""
import streamlit as st
import sys
from pathlib import Path

def show():
    st.markdown('<div class="main-header">🧠 Train ML Models</div>', unsafe_allow_html=True)
    
    st.markdown("""
    Train your Graph Neural Network and RL Controller models.  
    **No command line needed - just click and wait!**
    """)
    
    st.markdown("---")
    
    # Check model status
    models_path = Path("models/checkpoints")
    models_path.mkdir(parents=True, exist_ok=True)
    
    graph_exists = (models_path / "graph_predictor.pt").exists()
    rl_exists = (models_path / "rl_controller.pt").exists()
    
    # Status
    col1, col2 = st.columns(2)
    
    with col1:
        if graph_exists:
            st.success("✅ Graph Model: Trained")
        else:
            st.warning("⚠️ Graph Model: Not Trained")
    
    with col2:
        if rl_exists:
            st.success("✅ RL Model: Trained")
        else:
            st.warning("⚠️ RL Model: Not Trained")
    
    st.markdown("---")
    
    # Training options
    st.subheader("⚙️ Training Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Graph Neural Network**")
        graph_epochs = st.slider("Training Epochs", 10, 100, 20, key="graph_epochs")
        st.caption(f"Will train for {graph_epochs} epochs (~{graph_epochs*5} seconds)")
    
    with col2:
        st.markdown("**RL Controller**")
        rl_episodes = st.slider("Training Episodes", 20, 200, 50, key="rl_episodes")
        st.caption(f"Will train for {rl_episodes} episodes (~{rl_episodes*2} seconds)")
    
    st.markdown("---")
    
    # Training buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🧠 Train Graph Model", type="primary", use_container_width=True):
            train_graph_model(graph_epochs)
    
    with col2:
        if st.button("🤖 Train RL Controller", type="primary", use_container_width=True):
            train_rl_model(rl_episodes)
    
    with col3:
        if st.button("🚀 Train Both Models", type="secondary", use_container_width=True):
            train_both_models(graph_epochs, rl_episodes)
    
    st.markdown("---")
    
    # Help section
    with st.expander("ℹ️ What do these models do?"):
        st.markdown("""
        **Graph Neural Network (GNN)**
        - Predicts how traffic queues propagate through the corridor
        - Uses spatial relationships between intersections
        - Helps coordinate signal timing
        
        **RL Controller (Reinforcement Learning)**
        - Learns optimal signal timing policies
        - Includes safety constraints (min pedestrian time, max cycle length)
        - Trained using Proximal Policy Optimization (PPO)
        
        **Training Time:**
        - Graph Model: ~1-2 minutes for 20 epochs
        - RL Controller: ~2-5 minutes for 50 episodes
        - Both models save automatically after training
        """)


def train_graph_model(epochs):
    """Train graph neural network"""
    st.info("🚀 Training Graph Neural Network...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Import training function
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ml.training.train_models_local import train_graph_predictor
        
        # Train with progress updates
        status_text.text("Initializing model...")
        progress_bar.progress(10)
        
        status_text.text(f"Training for {epochs} epochs...")
        progress_bar.progress(30)
        
        # Actually train
        model, loss = train_graph_predictor(num_epochs=epochs)
        
        progress_bar.progress(100)
        status_text.text("Training complete!")
        
        st.success(f"✅ Graph Model trained successfully! Final loss: {loss:.4f}")
        st.balloons()
        
    except Exception as e:
        st.error(f"❌ Training failed: {str(e)}")
        st.exception(e)


def train_rl_model(episodes):
    """Train RL controller"""
    st.info("🚀 Training RL Controller...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Import training function
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ml.training.train_models_local import train_rl_controller
        
        # Train with progress updates
        status_text.text("Creating environment...")
        progress_bar.progress(10)
        
        status_text.text(f"Training for {episodes} episodes...")
        progress_bar.progress(30)
        
        # Actually train
        policy, reward = train_rl_controller(num_episodes=episodes)
        
        progress_bar.progress(100)
        status_text.text("Training complete!")
        
        st.success(f"✅ RL Controller trained successfully! Best reward: {reward:.2f}")
        st.balloons()
        
    except Exception as e:
        st.error(f"❌ Training failed: {str(e)}")
        st.exception(e)


def train_both_models(graph_epochs, rl_episodes):
    """Train both models"""
    st.info("🚀 Training both models... This will take a few minutes.")
    
    # Train graph model
    st.markdown("### Step 1: Training Graph Model")
    train_graph_model(graph_epochs)
    
    st.markdown("---")
    
    # Train RL model
    st.markdown("### Step 2: Training RL Controller")
    train_rl_model(rl_episodes)
    
    st.markdown("---")
    st.success("🎉 All models trained successfully!")
    st.snow()

