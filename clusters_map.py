import pandas as pd
import folium

CLUSTERED_DATA_PATH = "data/accidents_clustered.csv"
CLUSTER_SUMMARY_PATH = "data/cluster_summary.csv"

def generate_cluster_map():
    print("Loading clustered data...")
    df = pd.read_csv(CLUSTERED_DATA_PATH)
    summary_df = pd.read_csv(CLUSTER_SUMMARY_PATH)

    # Identify highest risk cluster
    highest_risk_cluster = summary_df.iloc[0]["Cluster"]

    print(f"Highest Risk Cluster: {highest_risk_cluster}")

    # Create base map (centered in US)
    m = folium.Map(location=[39.5, -98.35], zoom_start=4)

    # Color palette
    colors = ["red", "blue", "green", "purple", "orange", "darkred"]

    # Plot only first 3000 points to avoid overload
    for _, row in df.head(3000).iterrows():

        cluster_id = row["Cluster"]

        # Highlight highest risk cluster
        if cluster_id == highest_risk_cluster:
            color = "black"
            radius = 4
        else:
            color = colors[int(cluster_id) % len(colors)]
            radius = 2

        folium.CircleMarker(
            location=[row["Start_Lat"], row["Start_Lng"]],
            radius=radius,
            color=color,
            fill=True,
            fill_opacity=0.6
        ).add_to(m)

    m.save("cluster_hotspot_map.html")
    print("Map saved as cluster_hotspot_map.html")


if __name__ == "__main__":
    generate_cluster_map()