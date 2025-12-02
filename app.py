import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import json

st.set_page_config(page_title="Smart Traffic IoT + ML", layout="wide")
st.title("🚦 Smart Traffic Management System (CSV Upload + Live IoT Simulation)")

# ----------------------------- Initialization -----------------------------
if 'traffic_data' not in st.session_state:
    st.session_state.traffic_data = []

if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False

# ----------------------------- Helper Functions -----------------------------
def generate_traffic_data():
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "vehicle_count": np.random.randint(5, 60),
        "speed": np.random.randint(20, 70),
        "weather": np.random.choice(["Clear", "Rain", "Cloudy"]),
        "hour": datetime.now().hour
    }

def train_dummy_model():
    data = {
        "vehicle_count": np.random.randint(5, 60, 100),
        "speed": np.random.randint(20, 70, 100),
        "hour": np.random.randint(0, 24, 100),
    }
    df = pd.DataFrame(data)
    bins = [0, 20, 40, 100]
    labels = ["Low", "Medium", "High"]
    df["congestion_level"] = pd.cut(df["vehicle_count"], bins=bins, labels=labels)
    le = LabelEncoder()
    df["congestion_encoded"] = le.fit_transform(df["congestion_level"])
    X = df[["vehicle_count", "speed", "hour"]]
    y = df["congestion_encoded"]
    model = RandomForestClassifier()
    model.fit(X, y)
    return model, le

def predict_and_act(entry):
    model = st.session_state.model
    le = st.session_state.label_encoder
    input_df = pd.DataFrame([entry])[["vehicle_count", "speed", "hour"]]
    pred = model.predict(input_df)[0]
    congestion_label = le.inverse_transform([pred])[0]

    # System Response
    if congestion_label == "High":
        action = "🔴 High Congestion → Extending green light by 20s"
    elif congestion_label == "Medium":
        action = "🟠 Medium Congestion → Normal signal cycle"
    else:
        action = "🟢 Low Congestion → Reducing green light by 10s"

    return congestion_label, action

# ----------------------------- User Option -----------------------------
option = st.radio("Choose Input Method:", ["📁 Upload CSV File", "📡 Simulate Live IoT Data"])

if not st.session_state.model_trained:
    st.session_state.model, st.session_state.label_encoder = train_dummy_model()
    st.session_state.model_trained = True

# ----------------------------- CSV Upload Section -----------------------------
if option == "📁 Upload CSV File":
    uploaded_file = st.file_uploader("Upload Traffic Data CSV", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        if 'hour' not in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
        st.write("✅ CSV Data Loaded:")
        st.dataframe(df.head())

        # Predict for all rows
        predictions = []
        for _, row in df.iterrows():
            entry = {
                "vehicle_count": row["vehicle_count"],
                "speed": row["speed"],
                "hour": row["hour"]
            }
            label, action = predict_and_act(entry)
            predictions.append((label, action))

        df["Predicted Congestion"] = [x[0] for x in predictions]
        df["System Action"] = [x[1] for x in predictions]

        st.subheader("📈 Predictions and System Response")
        st.dataframe(df[["timestamp", "vehicle_count", "speed", "Predicted Congestion", "System Action"]])

# ----------------------------- Live IoT Simulation Section -----------------------------
elif option == "📡 Simulate Live IoT Data":
    if st.button("▶️ Start Live Stream"):
        st.success("Streaming IoT sensor data...")
        for _ in range(10):  # simulate 10 entries
            new_entry = generate_traffic_data()
            st.session_state.traffic_data.append(new_entry)
            label, action = predict_and_act(new_entry)

            # Display
            st.markdown(f"**New Sensor Data Received at {new_entry['timestamp']}**")
            st.code(json.dumps(new_entry, indent=2), language='json')
            st.success(f"Predicted Congestion Level: **{label}**")
            st.info(f"System Action: {action}")
            st.divider()
            time.sleep(1)

        st.subheader("📊 Recent Live Traffic Data")
        st.dataframe(pd.DataFrame(st.session_state.traffic_data).tail(10))
