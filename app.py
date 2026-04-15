import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="IoT Sensor Dashboard",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .device-status {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }
    .online { background-color: #00cc66; color: white; }
    .warning { background-color: #ff9900; color: white; }
    .offline { background-color: #ff4444; color: white; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_history' not in st.session_state:
    st.session_state.data_history = {
        'Device_A': {'timestamps': [], 'temperature': [], 'humidity': [], 'air_quality': [], 'light': []},
        'Device_B': {'timestamps': [], 'temperature': [], 'humidity': [], 'air_quality': [], 'light': []},
        'Device_C': {'timestamps': [], 'temperature': [], 'humidity': [], 'air_quality': [], 'light': []}
    }

if 'running' not in st.session_state:
    st.session_state.running = True

# Sidebar controls
st.sidebar.header("⚙️ Dashboard Controls")

devices = ['Device_A', 'Device_B', 'Device_C']
selected_devices = st.sidebar.multiselect(
    "Select Devices to Monitor",
    devices,
    default=devices
)

update_interval = st.sidebar.slider("Update Interval (seconds)", 1, 10, 2)
max_points = st.sidebar.slider("Chart History (points)", 10, 100, 50)

col1, col2 = st.sidebar.columns(2)
if col1.button("▶️ Start", use_container_width=True):
    st.session_state.running = True
if col2.button("⏸️ Pause", use_container_width=True):
    st.session_state.running = False

st.sidebar.markdown("---")
st.sidebar.info("💡 Data simulates in real-time. Charts auto-update.")

# Title
st.markdown('<div class="main-header">📡 IoT Sensor Dashboard</div>', unsafe_allow_html=True)

# Generate simulated sensor data
def generate_sensor_data(device_id):
    # FIX: Use hash of device_id instead of trying to convert 'A' to int
    device_hash = hash(device_id) % 1000
    np.random.seed(device_hash + int(datetime.now().timestamp()) % 1000)
    
    # Base values with some randomness
    temp = 20 + 10 * np.sin(datetime.now().timestamp() / 100) + np.random.normal(0, 2)
    humidity = 50 + 20 * np.sin(datetime.now().timestamp() / 150) + np.random.normal(0, 5)
    air_quality = 100 + 50 * np.sin(datetime.now().timestamp() / 200) + np.random.normal(0, 10)
    light = 500 + 300 * np.sin(datetime.now().timestamp() / 50) + np.random.normal(0, 50)
    
    return {
        'temperature': round(temp, 1),
        'humidity': round(humidity, 1),
        'air_quality': max(0, round(air_quality, 0)),
        'light': max(0, round(light, 0))
    }

# Update data for all devices
def update_data():
    current_time = datetime.now()
    
    for device in devices:
        data = generate_sensor_data(device)
        history = st.session_state.data_history[device]
        
        history['timestamps'].append(current_time)
        history['temperature'].append(data['temperature'])
        history['humidity'].append(data['humidity'])
        history['air_quality'].append(data['air_quality'])
        history['light'].append(data['light'])
        
        # Keep only last max_points
        if len(history['timestamps']) > max_points:
            for key in history:
                history[key] = history[key][-max_points:]

# Main dashboard
if st.session_state.running:
    update_data()

# Display metrics for selected devices
if selected_devices:
    cols = st.columns(len(selected_devices))
    
    for idx, device in enumerate(selected_devices):
        with cols[idx]:
            history = st.session_state.data_history[device]
            if history['timestamps']:
                latest_temp = history['temperature'][-1]
                latest_humidity = history['humidity'][-1]
                
                # Status indicator
                status = "online"
                if latest_temp > 35 or latest_temp < 5:
                    status = "warning"
                
                st.markdown(f"""
                <div style="text-align: center; margin-bottom: 1rem;">
                    <span class="device-status {status}">● {device}</span>
                </div>
                """, unsafe_allow_html=True)
                
                # Metrics
                m1, m2 = st.columns(2)
                with m1:
                    st.metric("🌡️ Temp", f"{latest_temp}°C", 
                             f"{latest_temp - history['temperature'][-2]:+.1f}°" if len(history['temperature']) > 1 else None)
                with m2:
                    st.metric("💧 Humidity", f"{latest_humidity}%",
                             f"{latest_humidity - history['humidity'][-2]:+.1f}%" if len(history['humidity']) > 1 else None)
                
                m3, m4 = st.columns(2)
                with m3:
                    st.metric("🌬️ Air Quality", f"{history['air_quality'][-1]} AQI")
                with m4:
                    st.metric("💡 Light", f"{history['light'][-1]} lux")

# Charts
st.markdown("---")

if selected_devices:
    # Temperature Chart
    fig_temp = go.Figure()
    for device in selected_devices:
        history = st.session_state.data_history[device]
        if history['timestamps']:
            fig_temp.add_trace(go.Scatter(
                x=history['timestamps'],
                y=history['temperature'],
                mode='lines+markers',
                name=device,
                line=dict(width=3)
            ))
    
    fig_temp.update_layout(
        title="🌡️ Temperature Over Time",
        xaxis_title="Time",
        yaxis_title="Temperature (°C)",
        height=400,
        template="plotly_white",
        hovermode="x unified"
    )
    st.plotly_chart(fig_temp, use_container_width=True)

    # Humidity Chart
    fig_humidity = go.Figure()
    for device in selected_devices:
        history = st.session_state.data_history[device]
        if history['timestamps']:
            fig_humidity.add_trace(go.Scatter(
                x=history['timestamps'],
                y=history['humidity'],
                mode='lines+markers',
                name=device,
                line=dict(width=3, dash='dash')
            ))
    
    fig_humidity.update_layout(
        title="💧 Humidity Over Time",
        xaxis_title="Time",
        yaxis_title="Humidity (%)",
        height=400,
        template="plotly_white"
    )
    st.plotly_chart(fig_humidity, use_container_width=True)

    # Combined Air Quality & Light
    fig_combined = make_subplots(specs=[[{"secondary_y": True}]])
    
    for device in selected_devices:
        history = st.session_state.data_history[device]
        if history['timestamps']:
            fig_combined.add_trace(
                go.Scatter(
                    x=history['timestamps'],
                    y=history['air_quality'],
                    mode='lines',
                    name=f"{device} - Air Quality",
                    line=dict(width=2)
                ),
                secondary_y=False
            )
            fig_combined.add_trace(
                go.Scatter(
                    x=history['timestamps'],
                    y=history['light'],
                    mode='lines',
                    name=f"{device} - Light",
                    line=dict(width=2, dash='dot')
                ),
                secondary_y=True
            )
    
    fig_combined.update_layout(
        title="🌬️ Air Quality & 💡 Light Intensity",
        height=400,
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    fig_combined.update_yaxes(title_text="Air Quality (AQI)", secondary_y=False)
    fig_combined.update_yaxes(title_text="Light (lux)", secondary_y=True)
    
    st.plotly_chart(fig_combined, use_container_width=True)

# Data table
with st.expander("📊 View Raw Data"):
    for device in selected_devices:
        history = st.session_state.data_history[device]
        if history['timestamps']:
            df = pd.DataFrame({
                'Timestamp': history['timestamps'],
                'Temperature (°C)': history['temperature'],
                'Humidity (%)': history['humidity'],
                'Air Quality (AQI)': history['air_quality'],
                'Light (lux)': history['light']
            })
            st.subheader(f"{device} Data")
            st.dataframe(df.tail(10), use_container_width=True)

# Auto-refresh
if st.session_state.running:
    time.sleep(update_interval)
    st.rerun()

# Footer
st.markdown("---")
st.caption("🔧 Built with Streamlit | Simulated IoT Sensor Data")