import argparse
from pathlib import Path

import numpy as np
import pandas as pd


ERROR_METRICS = ["abs_rel", "sq_rel", "rmse", "rmse_log"]
ACCURACY_METRICS = ["a1", "a2", "a3"]
ALL_METRICS = ERROR_METRICS + ACCURACY_METRICS
KEYS = ["corruption", "severity"]


def _validate_input(df: pd.DataFrame, name: str) -> None:
    required = set(KEYS + ALL_METRICS)
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"{name} is missing required columns: {sorted(missing)}")

    if df[KEYS].isna().any().any():
        raise ValueError(f"{name} contains missing corruption/severity keys.")

    duplicated = df.duplicated(KEYS, keep=False)
    if duplicated.any():
        examples = df.loc[duplicated, KEYS].head(10).to_dict("records")
        raise ValueError(
            f"{name} contains duplicate (corruption, severity) rows. "
            f"Examples: {examples}"
        )

    non_numeric = [
        metric for metric in ALL_METRICS
        if not pd.api.types.is_numeric_dtype(df[metric])
    ]
    if non_numeric:
        raise ValueError(f"{name} has non-numeric metric columns: {non_numeric}")


def _align_inputs(
    df_base: pd.DataFrame, df_model: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    _validate_input(df_base, "Baseline CSV")
    _validate_input(df_model, "Model CSV")

    base_keys = set(map(tuple, df_base[KEYS].itertuples(index=False, name=None)))
    model_keys = set(map(tuple, df_model[KEYS].itertuples(index=False, name=None)))

    missing_in_model = sorted(base_keys - model_keys)
    missing_in_base = sorted(model_keys - base_keys)
    if missing_in_model or missing_in_base:
        msg = []
        if missing_in_model:
            msg.append(
                f"{len(missing_in_model)} baseline pairs are missing in model CSV "
                f"(examples: {missing_in_model[:10]})"
            )
        if missing_in_base:
            msg.append(
                f"{len(missing_in_base)} model pairs are missing in baseline CSV "
                f"(examples: {missing_in_base[:10]})"
            )
        raise ValueError("; ".join(msg))

    merged = pd.merge(
        df_base[KEYS + ALL_METRICS],
        df_model[KEYS + ALL_METRICS],
        on=KEYS,
        how="inner",
        validate="one_to_one",
        suffixes=("_base", "_model"),
    )

    # Deterministic order; results do not depend on row order.
    merged = merged.sort_values(KEYS).reset_index(drop=True)

    base = merged[KEYS + [f"{m}_base" for m in ALL_METRICS]].copy()
    model = merged[KEYS + [f"{m}_model" for m in ALL_METRICS]].copy()
    base.columns = KEYS + ALL_METRICS
    model.columns = KEYS + ALL_METRICS
    return base, model


def compute_mce_scores(
    df_base: pd.DataFrame, df_model: pd.DataFrame
) -> dict[str, float]:
    """
    Compute per-metric mCE exactly as defined in the manuscript.

    For each corruption c:
      1) average each metric over all severity levels s;
      2) compute the model/baseline ratio for error metrics;
      3) compute the baseline/model reciprocal ratio for accuracy metrics;
    then average the corruption-wise ratios over corruptions.

    Returned values are fractions, where 1.0 = 100%.
    Lower is better for every returned metric.
    """
    base, model = _align_inputs(df_base, df_model)

    base_by_corruption = base.groupby("corruption", sort=True)[ALL_METRICS].mean()
    model_by_corruption = model.groupby("corruption", sort=True)[ALL_METRICS].mean()

    scores: dict[str, float] = {}

    for metric in ERROR_METRICS:
        denominator = base_by_corruption[metric]
        if np.isclose(denominator.to_numpy(dtype=float), 0.0).any():
            bad = denominator.index[
                np.isclose(denominator.to_numpy(dtype=float), 0.0)
            ].tolist()
            raise ValueError(
                f"Baseline mean is zero for error metric '{metric}' "
                f"in corruption(s): {bad}"
            )

        ratios = model_by_corruption[metric] / denominator
        scores[metric] = float(ratios.mean())

    for metric in ACCURACY_METRICS:
        denominator = model_by_corruption[metric]
        if np.isclose(denominator.to_numpy(dtype=float), 0.0).any():
            bad = denominator.index[
                np.isclose(denominator.to_numpy(dtype=float), 0.0)
            ].tolist()
            raise ValueError(
                f"Model mean is zero for accuracy metric '{metric}' "
                f"in corruption(s): {bad}"
            )

        # Reciprocal normalization: better model accuracy => mCE < 100%.
        ratios = base_by_corruption[metric] / denominator
        scores[metric] = float(ratios.mean())

    return scores


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Compute per-metric Mean Corruption Error (mCE) relative to a "
            "baseline. Error metrics use model/baseline; accuracy metrics "
            "(a1, a2, a3) use baseline/model so lower is always better."
        )
    )
    parser.add_argument("baseline_csv", help="Baseline model severity-level CSV.")
    parser.add_argument("model_csv", help="Model severity-level CSV.")
    parser.add_argument(
        "--output_csv",
        default=None,
        help="Optional path to save one-row mCE results as percentages.",
    )
    args = parser.parse_args()

    try:
        df_base = pd.read_csv(args.baseline_csv)
    except Exception as exc:
        raise SystemExit(f"Error reading baseline CSV: {exc}")

    try:
        df_model = pd.read_csv(args.model_csv)
    except Exception as exc:
        raise SystemExit(f"Error reading model CSV: {exc}")

    try:
        scores = compute_mce_scores(df_base, df_model)
    except ValueError as exc:
        raise SystemExit(f"mCE validation error: {exc}")

    n_pairs = len(df_base)
    n_corruptions = df_base["corruption"].nunique()
    severities = sorted(df_base["severity"].unique().tolist())

    print(
        f"Aligned benchmark structure: {n_corruptions} corruptions, "
        f"{len(severities)} severity levels, {n_pairs} pairs"
    )
    print("Convention: lower mCE is better for ALL metrics; 100% = baseline.")

    percentages = {metric: value * 100.0 for metric, value in scores.items()}
    for metric in ALL_METRICS:
        print(f"{metric}: {percentages[metric]:.2f}%")

    if args.output_csv:
        output_path = Path(args.output_csv)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([percentages]).to_csv(output_path, index=False)
        print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()