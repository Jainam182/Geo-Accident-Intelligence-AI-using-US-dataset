import pandas as pd
import folium

df = pd.read_csv("data/accidents_sampled.csv")

# Create base map centered roughly in US
m = folium.Map(location=[39.5, -98.35], zoom_start=4)

# Plot first 1000 points (avoid overload)
for _, row in df.head(1000).iterrows():
    folium.CircleMarker(
        location=[row["Start_Lat"], row["Start_Lng"]],
        radius=2
    ).add_to(m)

m.save("accident_map_preview.html")
print("Map saved as accident_map_preview.html")