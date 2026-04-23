import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor

@st.cache_resource(show_spinner="Training ML Risk Model...")
def train_risk_model(df):
    features = df[['Severity', 'Visibility(mi)', 'Temperature(F)', 'Humidity(%)', 'Hour']].fillna(0)
    
    # Base training target on historical heuristic
    severity_weight = features["Severity"] / 4.0
    visibility_weight = 1 - (features["Visibility(mi)"] / (features["Visibility(mi)"].max() + 0.1))
    night_weight = features["Hour"].apply(lambda x: 1 if x >= 20 or x <= 5 else 0.6)
    rush_hour_weight = features["Hour"].apply(lambda x: 1 if 7 <= x <= 9 or 16 <= x <= 18 else 0.5)

    target = (0.4 * severity_weight + 0.2 * visibility_weight + 
              0.2 * night_weight + 0.2 * rush_hour_weight)

    model = RandomForestRegressor(n_estimators=30, random_state=42, max_depth=5)
    model.fit(features, target)
    return model

def compute_dynamic_risk(df, visibility_mod=1.0, temp_mod=0.0):
    df["Start_Time"] = pd.to_datetime(df["Start_Time"], format="ISO8601", errors="coerce")
    df = df.dropna(subset=["Start_Time"])
    df["Hour"] = df["Start_Time"].dt.hour

    # Apply What-If modifiers
    sim_df = df.copy()
    sim_df['Visibility(mi)'] = (sim_df['Visibility(mi)'] * visibility_mod).clip(lower=0)
    sim_df['Temperature(F)'] = sim_df['Temperature(F)'] + temp_mod

    features = sim_df[['Severity', 'Visibility(mi)', 'Temperature(F)', 'Humidity(%)', 'Hour']].fillna(0)
    
    model = train_risk_model(df)
    df["Dynamic_Risk"] = model.predict(features)

    return df