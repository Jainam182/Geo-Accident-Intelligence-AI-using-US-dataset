import requests
import pandas as pd

def fetch_live_weather(lat, lng):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current_weather=true"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        if "current_weather" in data:
            temp_c = data["current_weather"]["temperature"]
            temp_f = (temp_c * 9/5) + 32
            return temp_f
        return None
    except Exception as e:
        print(f"Live Data Error: {e}")
        return None

def update_df_with_live_data(df, cluster_stats):
    top_cluster = cluster_stats.index[0]
    # Get centroid of top cluster
    top_cluster_df = df[df["Cluster"] == top_cluster]
    if not top_cluster_df.empty:
        lat = top_cluster_df["Start_Lat"].mean()
        lng = top_cluster_df["Start_Lng"].mean()
        
        live_temp = fetch_live_weather(lat, lng)
        if live_temp:
            # Update entire df or just cluster to simulate live influx
            df.loc[df["Cluster"] == top_cluster, "Temperature(F)"] = live_temp
            return df, live_temp
    return df, None
