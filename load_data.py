import pandas as pd
import os

# -----------------------------
# Default file paths (can be overridden via command line)
# -----------------------------
RAW_DATA_PATH = "datasets/US_Accidents_March23.csv"   # change if filename differs
CLEANED_DATA_PATH = "data/accidents_cleaned.csv"


def load_data(path):
    print("Loading dataset...")
    df = pd.read_csv(path)
    print(f"Original shape: {df.shape}")
    return df


def select_required_columns(df):
    print("Selecting required columns...")

    required_columns = [
        'Start_Lat',
        'Start_Lng',
        'Severity',
        'Weather_Condition',
        'Temperature(F)',
        'Humidity(%)',
        'Visibility(mi)',
        'Start_Time'
    ]

    df = df[required_columns]
    print(f"After selecting columns: {df.shape}")
    return df


def clean_data(df):
    print("Cleaning data...")

    # Remove rows with missing latitude or longitude
    df = df.dropna(subset=['Start_Lat', 'Start_Lng'])

    # Remove rows with missing severity
    df = df.dropna(subset=['Severity'])

    # Optional: Fill missing weather with "Unknown"
    df['Weather_Condition'] = df['Weather_Condition'].fillna("Unknown")

    print(f"After cleaning: {df.shape}")
    return df


def save_cleaned_data(df, path):
    print("Saving cleaned dataset...")
    # make sure the directory exists
    dirname = os.path.dirname(path)
    if dirname and not os.path.isdir(dirname):
        os.makedirs(dirname, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved to: {path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Load and preprocess accident data.")
    parser.add_argument(
        "--input",
        default=RAW_DATA_PATH,
        help="Path to the raw CSV file (default: %(default)s)",
    )
    parser.add_argument(
        "--output",
        default=CLEANED_DATA_PATH,
        help="Path where cleaned CSV will be written (default: %(default)s)",
    )
    args = parser.parse_args()

    df = load_data(args.input)
    df = select_required_columns(df)
    df = clean_data(df)
    save_cleaned_data(df, args.output)

    print("✅ Data preprocessing completed successfully!")