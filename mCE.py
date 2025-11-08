import argparse
import pandas as pd
import numpy as np

def compute_mce_scores(df_base: pd.DataFrame, df_model: pd.DataFrame):
    """
    Compute the Mean Corruption Error (mCE) scores for each metric by comparing a model to a baseline.
    For each metric (abs_rel, sq_rel, rmse, rmse_log, a1, a2, a3), this function computes the ratio of model vs baseline for each (corruption, severity) pair,
    then averages these ratios across all pairs:contentReference[oaicite:5]{index=5}. It returns a dictionary mapping each metric to its average ratio (as a fraction, 1.0 = 100% of baseline).
    """
    metrics = ['abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3']
    mce_ratios = {}
    for metric in metrics:
        # Compute ratio of model to baseline for each entry (assumes baseline values are non-zero)
        baseline_values = df_base[metric].values
        model_values = df_model[metric].values
        ratios = model_values / baseline_values  # element-wise ratio
        mce_ratios[metric] = ratios.mean()       # average ratio for this metric
    return mce_ratios

def main():
    parser = argparse.ArgumentParser(description="Compute Mean Corruption Error (mCE) relative scores from two results CSV files.")
    parser.add_argument("baseline_csv", help="Path to the baseline model's CSV results file.")
    parser.add_argument("model_csv", help="Path to the second model's CSV results file to compare against the baseline.")
    args = parser.parse_args()

    # Load baseline and model CSVs into DataFrames
    try:
        df_base = pd.read_csv(args.baseline_csv)
    except Exception as e:
        raise SystemExit(f"Error reading baseline CSV: {e}")
    try:
        df_model = pd.read_csv(args.model_csv)
    except Exception as e:
        raise SystemExit(f"Error reading model CSV: {e}")

    # Ensure both DataFrames have the required columns
    required_cols = {'corruption', 'severity', 'abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3'}
    if not required_cols.issubset(df_base.columns) or not required_cols.issubset(df_model.columns):
        raise SystemExit(f"Both CSV files must contain columns: {required_cols}")

    # Align the two DataFrames by corruption and severity (in case ordering differs)
    merged = pd.merge(df_base, df_model, on=['corruption', 'severity'], suffixes=('_base', '_model'))
    if merged.empty:
        raise SystemExit("No matching corruption/severity pairs found between the baseline and model CSV files.")
    # Extract aligned metric values for baseline and model
    df_base_aligned = merged[[col + "_base" for col in ['abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3']]]
    df_model_aligned = merged[[col + "_model" for col in ['abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3']]]
    # Rename columns for easier access (drop the suffixes)
    df_base_aligned.columns = ['abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3']
    df_model_aligned.columns = ['abs_rel', 'sq_rel', 'rmse', 'rmse_log', 'a1', 'a2', 'a3']

    # Compute average ratio for each metric and print results in percentage
    mce_ratios = compute_mce_scores(df_base_aligned, df_model_aligned)
    for metric, ratio in mce_ratios.items():
        percent = ratio * 100.0
        print(f"{metric}: {percent:.2f}%")

if __name__ == "__main__":
    main()
