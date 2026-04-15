import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

# ── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IoT Sensor Dashboard",
    page_icon="📡",
    layout="wide"
)

# ── Styling ────────────────────────────────────────────────────────────────
st.markdown("""
    <style>
    .metric-card {
        background: #1e1e2e;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #333;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #a78bfa;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #888;
        margin-top: 4px;
    }
    .status-ok   { color: #34d399; font-weight: 600; }
    .status-warn { color: #f59e0b; font-weight: 600; }
    .status-crit { color: #f87171; font-weight: 600; }
    </style>
""", unsafe_allow_html=True)

# ── Sensor Simulation ──────────────────────────────────────────────────────
DEVICES = ["Device A", "Device B", "Device C"]

def generate_reading(device_index, timestamp):
    base_temp     = 24 + device_index * 2
    base_humidity = 55 + device_index * 5
    base_aqi      = 40 + device_index * 10
    base_light    = 300 + device_index * 100

    return {
        "timestamp":   timestamp,
        "device":      DEVICES[device_index],
        "temperature": round(base_temp     + np.random.normal(0, 1.5), 1),
        "humidity":    round(base_humidity + np.random.normal(0, 3.0), 1),
        "aqi":         round(base_aqi      + np.random.normal(0, 5.0), 1),
        "light":       round(base_light    + np.random.normal(0, 40),  1),
    }

def generate_history(n=30):
    rows = []
    now  = datetime.now()
    for i in range(n):
        ts = now - timedelta(seconds=(n - i) * 2)
        for d in range(len(DEVICES)):
            rows.append(generate_reading(d, ts))
    return pd.DataFrame(rows)

def get_status(value, warn, crit):
    if value >= crit:  return "🔴 Critical", "status-crit"
    if value >= warn:  return "🟡 Warning",  "status-warn"
    return "🟢 Normal", "status-ok"

# ── Session State ──────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history  = generate_history()
if "running" not in st.session_state:
    st.session_state.running  = False

# ── Header ─────────────────────────────────────────────────────────────────
st.title("📡 IoT Sensor Dashboard")
st.markdown("Real-time monitoring of simulated IoT sensor nodes across multiple devices.")
st.markdown("---")

# ── Sidebar ────────────────────────────────────────────────────────────────
st.sidebar.header("⚙️ Settings")
selected_device = st.sidebar.selectbox("Select Device", ["All Devices"] + DEVICES)
refresh_rate    = st.sidebar.slider("Refresh Rate (seconds)", 1, 5, 2)
show_raw        = st.sidebar.checkbox("Show Raw Data Table", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🚨 Alert Thresholds")
temp_warn  = st.sidebar.slider("Temp Warning (°C)",  25, 35, 28)
temp_crit  = st.sidebar.slider("Temp Critical (°C)", 30, 45, 35)
hum_warn   = st.sidebar.slider("Humidity Warning (%)", 60, 80, 70)
aqi_warn   = st.sidebar.slider("AQI Warning",  50, 100, 70)
aqi_crit   = st.sidebar.slider("AQI Critical", 80, 150, 100)

# ── Controls ───────────────────────────────────────────────────────────────
col_btn1, col_btn2, _ = st.columns([1, 1, 6])
with col_btn1:
    if st.button("▶ Start Live Feed"):
        st.session_state.running = True
with col_btn2:
    if st.button("⏹ Stop"):
        st.session_state.running = False

# ── Filter Data ────────────────────────────────────────────────────────────
df = st.session_state.history.copy()
if selected_device != "All Devices":
    df = df[df["device"] == selected_device]

latest = df.sort_values("timestamp").groupby("device").last().reset_index()

# ── Metric Cards ───────────────────────────────────────────────────────────
st.subheader("📊 Latest Readings")
for _, row in latest.iterrows():
    st.markdown(f"**{row['device']}**")
    c1, c2, c3, c4 = st.columns(4)

    t_status, t_class = get_status(row["temperature"], temp_warn, temp_crit)
    h_status, h_class = get_status(row["humidity"],    hum_warn,  hum_warn + 15)
    a_status, a_class = get_status(row["aqi"],         aqi_warn,  aqi_crit)

    with c1:
        st.metric("🌡️ Temperature", f"{row['temperature']} °C")
        st.markdown(f"<span class='{t_class}'>{t_status}</span>", unsafe_allow_html=True)
    with c2:
        st.metric("💧 Humidity", f"{row['humidity']} %")
        st.markdown(f"<span class='{h_class}'>{h_status}</span>", unsafe_allow_html=True)
    with c3:
        st.metric("🌫️ Air Quality (AQI)", f"{row['aqi']}")
        st.markdown(f"<span class='{a_class}'>{a_status}</span>", unsafe_allow_html=True)
    with c4:
        st.metric("💡 Light Intensity", f"{row['light']} lx")
        st.markdown("<span class='status-ok'>🟢 Normal</span>", unsafe_allow_html=True)
    st.markdown("---")

# ── Charts ─────────────────────────────────────────────────────────────────
st.subheader("📈 Sensor History")

def make_chart(df, column, title, unit, color):
    fig = go.Figure()
    for device in df["device"].unique():
        d = df[df["device"] == device].sort_values("timestamp")
        fig.add_trace(go.Scatter(
            x=d["timestamp"], y=d[column],
            mode="lines+markers", name=device,
            line=dict(width=2)
        ))
    fig.update_layout(
        title=f"{title} ({unit})",
        plot_bgcolor="#0f0f1a",
        paper_bgcolor="#0f0f1a",
        font_color="#ccc",
        height=280,
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(orientation="h", y=-0.2)
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#222")
    return fig

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(make_chart(df, "temperature", "Temperature", "°C",  "#a78bfa"), use_container_width=True)
    st.plotly_chart(make_chart(df, "aqi",         "Air Quality", "AQI", "#f87171"), use_container_width=True)
with col2:
    st.plotly_chart(make_chart(df, "humidity", "Humidity",        "%",  "#34d399"), use_container_width=True)
    st.plotly_chart(make_chart(df, "light",    "Light Intensity", "lx", "#f59e0b"), use_container_width=True)

# ── Raw Data ───────────────────────────────────────────────────────────────
if show_raw:
    st.subheader("🗃️ Raw Sensor Data")
    st.dataframe(df.sort_values("timestamp", ascending=False).head(50), use_container_width=True)

# ── Live Feed Loop ─────────────────────────────────────────────────────────
if st.session_state.running:
    now = datetime.now()
    new_rows = [generate_reading(d, now) for d in range(len(DEVICES))]
    st.session_state.history = pd.concat(
        [st.session_state.history, pd.DataFrame(new_rows)],
        ignore_index=True
    ).tail(300)
    time.sleep(refresh_rate)
    st.rerun()
