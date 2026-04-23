import pandas as pd

CLEANED_DATA_PATH = "data/accidents_cleaned.csv"
SAMPLED_DATA_PATH = "data/accidents_sampled.csv"

def sample_dataset(path, sample_size=100000):
    print("Loading cleaned dataset...")
    df = pd.read_csv(path)

    print(f"Original cleaned shape: {df.shape}")

    # Random sample for performance
    df_sampled = df.sample(n=sample_size, random_state=42)

    print(f"Sampled shape: {df_sampled.shape}")

    df_sampled.to_csv(SAMPLED_DATA_PATH, index=False)
    print(f"Saved sampled dataset to {SAMPLED_DATA_PATH}")


if __name__ == "__main__":
    sample_dataset(CLEANED_DATA_PATH)