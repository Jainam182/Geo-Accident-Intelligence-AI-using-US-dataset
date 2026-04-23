import pandas as pd

CLUSTERED_DATA_PATH = "data/accidents_clustered.csv"
CLUSTER_SUMMARY_PATH = "data/cluster_summary.csv"


def compute_cluster_statistics(path):
    print("Loading clustered dataset...")
    df = pd.read_csv(path)

    print("Computing cluster statistics...")

    cluster_summary = []

    for cluster_id in sorted(df['Cluster'].unique()):
        cluster_df = df[df['Cluster'] == cluster_id]

        total_accidents = len(cluster_df)
        avg_severity = cluster_df['Severity'].mean()
        avg_visibility = cluster_df['Visibility(mi)'].mean()

        # Most common weather
        dominant_weather = cluster_df['Weather_Condition'].mode()[0]

        # Custom Risk Score (you can tweak this formula)
        risk_score = (avg_severity * total_accidents) / 1000

        cluster_summary.append({
            "Cluster": cluster_id,
            "Total_Accidents": total_accidents,
            "Average_Severity": round(avg_severity, 2),
            "Average_Visibility": round(avg_visibility, 2),
            "Dominant_Weather": dominant_weather,
            "Risk_Score": round(risk_score, 2)
        })

    summary_df = pd.DataFrame(cluster_summary)

    # Rank clusters by risk
    summary_df = summary_df.sort_values(by="Risk_Score", ascending=False)

    summary_df.to_csv(CLUSTER_SUMMARY_PATH, index=False)

    print("Cluster statistics saved!")
    print(summary_df)

    return summary_df


if __name__ == "__main__":
    compute_cluster_statistics(CLUSTERED_DATA_PATH)