import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import numpy as np

def smart_clustering(df):

    print("Running fast automatic clustering...")

    features = df[["Start_Lat", "Start_Lng", "Dynamic_Risk"]].dropna()
    n_samples = len(features)

    if n_samples < 3:
        df["Cluster"] = 0
        return df, 1

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    # ---- SAMPLE for silhouette (speed boost) ----
    if n_samples > 2000:
        sample_idx = np.random.choice(n_samples, 2000, replace=False)
        sample_features = scaled_features[sample_idx]
    else:
        sample_features = scaled_features

    best_score = -1
    best_k = 2
    best_model = None

    max_k = min(6, n_samples - 1)  # reduced range for speed

    for k in range(2, max_k + 1):

        model = MiniBatchKMeans(
            n_clusters=k,
            random_state=42,
            batch_size=1024
        )

        labels = model.fit_predict(sample_features)

        if len(set(labels)) > 1:
            score = silhouette_score(sample_features, labels)

            if score > best_score:
                best_score = score
                best_k = k
                best_model = model

    # Fit final model on full dataset
    final_model = MiniBatchKMeans(
        n_clusters=best_k,
        random_state=42,
        batch_size=1024
    )

    df.loc[features.index, "Cluster"] = final_model.fit_predict(scaled_features)

    print(f"Optimal clusters selected: {best_k}")

    return df, best_k