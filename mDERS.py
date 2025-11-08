import argparse
import pandas as pd
import numpy as np

def compute_mders(df: pd.DataFrame) -> float:
    """
    Compute the mean Depth Estimation Robustness Score (mDERS) for the given DataFrame.
    mDERS is defined as the mean of accuracy metrics (a1, a2, a3) divided by (1 + mean of error metrics: abs_rel, sq_rel, rmse, rmse_log):contentReference[oaicite:3]{index=3}.
    The DataFrame is expected to have columns: 'abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3'.
    Returns:
        float: the computed mDERS value.
    """
    # Compute mean of each error metric across all corruption/severity entries
    mean_abs_rel = df['abs_rel'].mean()
    mean_sq_rel = df['sq_rel'].mean()
    mean_rmse = df['rmse'].mean()
    mean_rmse_log = df['rmse_log'].mean()
    # Compute mean of each accuracy metric across all entries
    mean_a1 = df['a1'].mean()
    mean_a2 = df['a2'].mean()
    mean_a3 = df['a3'].mean()
    # Calculate mean of accuracy metrics and mean of error metrics
    mean_accuracy = (mean_a1 + mean_a2 + mean_a3) / 3.0
    mean_error = (mean_abs_rel + mean_sq_rel + mean_rmse + mean_rmse_log) / 4.0
    # Compute mDERS according to definition: mean_accuracy / (1 + mean_error)
    mders_value = mean_accuracy / (1.0 + mean_error)
    return mders_value

def main():
    # Set up argument parsing for input CSV file
    parser = argparse.ArgumentParser(description="Compute mean Depth Estimation Robustness Score (mDERS) from a results CSV.")
    parser.add_argument("input_csv", help="Path to the CSV file containing corruption results with metrics.")
    args = parser.parse_args()

    # Read the input CSV file into a pandas DataFrame
    try:
        df = pd.read_csv(args.input_csv)
    except Exception as e:
        raise SystemExit(f"Error reading CSV file: {e}")

    # Ensure required columns are present in the DataFrame
    required_cols = {'abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3'}
    if not required_cols.issubset(df.columns):
        raise SystemExit(f"Input CSV must contain columns: {required_cols}")

    # Compute mDERS and print the result
    mders_value = compute_mders(df)
    print(f"{mders_value:.4f}")

if __name__ == "__main__":
    main()
