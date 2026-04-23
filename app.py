import streamlit as st
import pandas as pd
import pydeck as pdk

from clustering import smart_clustering
from risk_model import compute_dynamic_risk
from nl_filter import convert_nl_to_filter
from ai_insights import generate_ai_report
import routing
import live_data



DATA_PATH = "data/accidents_sampled.csv"
if "filters" not in st.session_state:
    st.session_state.filters = {}

st.set_page_config(
    page_title="Geo Accident Intelligence AI",
    layout="wide"
)

st.markdown("""
# 🚨 Geo Accident Intelligence AI
### Real-Time Hotspot Detection & Risk Analysis
""")

# ------------------------
# Sidebar Controls
# ------------------------
st.sidebar.header("Filters")

nl_query = st.sidebar.text_input(
    "Natural Language Filter",
    placeholder="Example: High severity rainy accidents at night"
)

st.sidebar.header("🧪 Policy & Env Simulation")
visibility_mod = st.sidebar.slider("Visibility Modifier (Simulation)", 0.1, 2.0, 1.0, 0.1)
temp_mod = st.sidebar.slider("Temperature Modifier (°F)", -20.0, 20.0, 0.0, 1.0)


# ------------------------
# Load Data
# ------------------------
df = pd.read_csv(DATA_PATH)

df["Start_Time"] = pd.to_datetime(
    df["Start_Time"],
    format="ISO8601",
    errors="coerce"
)
df["Hour"] = df["Start_Time"].dt.hour

# ------------------------
# Apply Natural Language Filter
# ------------------------
if nl_query:

    filters = convert_nl_to_filter(nl_query)

    if filters:

        if filters.get("severity_min"):
            df = df[df["Severity"] >= filters["severity_min"]]

        if filters.get("weather_contains"):
            df = df[df["Weather_Condition"].str.contains(
                filters["weather_contains"],
                case=False,
                na=False
            )]

        if filters.get("hour_range"):
            start, end = filters["hour_range"]
            df = df[(df["Hour"] >= start) & (df["Hour"] <= end)]

        st.success(f"Applied Filters: {filters}")
    else:
        st.session_state.filters = {}
        st.warning("No valid filters found in the query. Showing all data.")

# ------------------------
# Compute Dynamic Risk
# ------------------------
df = compute_dynamic_risk(df, visibility_mod, temp_mod)

# ------------------------
# Clustering
# ------------------------
df, optimal_k = smart_clustering(df)
col1, col2, col3 = st.columns(3)

col1.metric("Total Accidents", len(df))
col2.metric("Average Risk Score", round(df["Dynamic_Risk"].mean(), 2))
col3.metric("Optimal Clusters Found", optimal_k)

cluster_stats = (
    df.groupby("Cluster")
    .agg(
        total_accidents=("Severity", "count"),
        avg_risk=("Dynamic_Risk", "mean"),
        avg_severity=("Severity", "mean")
    )
    .sort_values("avg_risk", ascending=False)
)

st.subheader("📊 Cluster Intelligence")
st.dataframe(cluster_stats)

# ------------------------
# Live Data Ingestion
# ------------------------
if st.button("📡 Fetch Live Weather Data (Top Hotspot)"):
    with st.spinner("Fetching Live Open-Meteo Data..."):
        df, live_temp = live_data.update_df_with_live_data(df, cluster_stats)
        if live_temp:
            st.success(f"Live Weather Injected! Current Temp at Hotspot: {live_temp:.1f}°F")
            df = compute_dynamic_risk(df, visibility_mod, temp_mod)

# ------------------------
# Safe-Route Engine
# ------------------------
st.subheader("🛣️ Safe-Route Engine")
col_start, col_end = st.columns(2)
start_cluster = col_start.selectbox("Start Cluster", cluster_stats.index)
end_cluster = col_end.selectbox("Destination Cluster", cluster_stats.index[::-1])

if "safe_route_path" not in st.session_state:
    st.session_state.safe_route_path = None
if "route_start" not in st.session_state:
    st.session_state.route_start = None
if "route_end" not in st.session_state:
    st.session_state.route_end = None

if st.button("Calculate Safe Route"):
    start_point = df[df["Cluster"] == start_cluster][["Start_Lat", "Start_Lng"]].mean()
    end_point = df[df["Cluster"] == end_cluster][["Start_Lat", "Start_Lng"]].mean()
    
    with st.spinner("Calculating route bypassing high-risk zones via OSRM..."):
        path = routing.get_safe_route(start_point["Start_Lat"], start_point["Start_Lng"], 
                                      end_point["Start_Lat"], end_point["Start_Lng"])
        if path:
            st.session_state.safe_route_path = path
            st.session_state.route_start = [start_point["Start_Lng"], start_point["Start_Lat"]]
            st.session_state.route_end = [end_point["Start_Lng"], end_point["Start_Lat"]]
            st.success("Safe Route calculated successfully!")
        else:
            st.error("Could not calculate route.")

# ------------------------
# Map Visualization
# ------------------------
st.subheader("🗺️ Accident Hotspot Map (3D Hexbin)")

map_df = df.head(5000).copy()

def get_color(risk):
    if risk > 0.75: return [139, 0, 0, 160]
    elif risk > 0.6: return [255, 0, 0, 160]
    elif risk > 0.4: return [255, 165, 0, 160]
    return [0, 0, 255, 160]

map_df['color'] = map_df['Dynamic_Risk'].apply(get_color)

layer = pdk.Layer(
    "HexagonLayer",
    data=map_df,
    get_position=["Start_Lng", "Start_Lat"],
    radius=15000,
    elevation_scale=50,
    elevation_range=[0, 3000],
    pickable=True,
    extruded=True,
)

scatter = pdk.Layer(
    "ScatterplotLayer",
    data=map_df,
    get_position=["Start_Lng", "Start_Lat"],
    get_color="color",
    get_radius=8000,
    pickable=True,
)

view_state = pdk.ViewState(
    latitude=st.session_state.get("route_start")[1] if st.session_state.get("route_start") else 39.5,
    longitude=st.session_state.get("route_start")[0] if st.session_state.get("route_start") else -98.35,
    zoom=7 if st.session_state.get("route_start") else 3.5,
    pitch=45,
)

layers = [layer, scatter]

if st.session_state.safe_route_path:
    route_layer = pdk.Layer(
        "PathLayer",
        data=[{"path": st.session_state.safe_route_path}],
        get_path="path",
        width_scale=20,
        width_min_pixels=5,
        get_color=[0, 255, 0, 255], # Green route
        pickable=True,
    )
    
    markers_data = [
        {"coordinates": st.session_state.route_start, "name": "Start", "color": [0, 128, 255, 255]},
        {"coordinates": st.session_state.route_end, "name": "End", "color": [255, 0, 0, 255]}
    ]
    
    marker_layer = pdk.Layer(
        "ScatterplotLayer",
        data=markers_data,
        get_position="coordinates",
        get_color="color",
        get_radius=12000,
        pickable=True,
    )
    
    text_layer = pdk.Layer(
        "TextLayer",
        data=markers_data,
        get_position="coordinates",
        get_text="name",
        get_size=24,
        get_color=[255, 255, 255, 255],
        get_alignment_baseline="'bottom'",
    )
    
    layers.extend([route_layer, marker_layer, text_layer])

st.pydeck_chart(pdk.Deck(
    layers=layers,
    initial_view_state=view_state,
    tooltip={"text": "{name}"}
))

# ------------------------
# AI Report
# ------------------------
if st.button("Generate AI Safety Report"):
    weather_counts = df["Weather_Condition"].value_counts().head(3)
    report = generate_ai_report(
    cluster_stats,
    st.session_state.filters,
    df
)
    st.subheader("🤖 AI Safety Analysis")
    st.write(report)