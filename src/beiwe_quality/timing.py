"""Transparent one-state active timing reference model and CDF tail screen."""

from __future__ import annotations

from math import erf, sqrt

import numpy as np
import pandas as pd


def _cdf(z: np.ndarray) -> np.ndarray:
    return .5 * (1 + np.vectorize(erf)(z / sqrt(2)))


def _rank_instances(data: pd.DataFrame) -> pd.DataFrame:
    result = data.copy()
    if "instance_number" not in result:
        ordering = result[["instance_id", "participant_id"]].drop_duplicates().copy()
        if "instance_time" in result:
            ordering["instance_time"] = result.groupby("instance_id")["instance_time"].first().values
            ordering = ordering.sort_values(["participant_id", "instance_time", "instance_id"])
        else:
            ordering = ordering.sort_values(["participant_id", "instance_id"])
        ordering["instance_number"] = ordering.groupby("participant_id").cumcount() + 1
        result = result.merge(ordering[["instance_id", "instance_number"]], on="instance_id", how="left")
    return result


def _design_matrix(data: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    columns = [np.ones(len(data))]
    names = ["intercept"]
    for field in ("participant_id", "question_id"):
        values = data[field].astype(str)
        categories = sorted(values.unique())
        for category in categories[1:]:
            columns.append((values.to_numpy() == category).astype(float))
            names.append(f"{field}[{category}]")
    columns.append(np.log2(data["instance_number"].to_numpy(float)))
    names.append("log2_instance_number")
    return np.column_stack(columns), names


def fit_active_timing_model(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Fit participant + item + learning OLS and convert instance residuals to CDF values.

    This is a screening model: lower-tail probabilities quantify unusual timing
    under a single fitted reference distribution; they are not probabilities of
    inattention or invalid responses.
    """
    clean = data.loc[data["duration_seconds"].gt(0)].copy()
    clean = _rank_instances(clean)
    clean["log10_duration"] = np.log10(clean["duration_seconds"].to_numpy(float))
    if "reference_residual" in clean.columns:
        # A study may already have a deliberately fitted reference model (for
        # example a robust/H-uber fit). Reuse it rather than silently replacing
        # that study decision with the portable OLS fallback.
        clean["item_residual"] = pd.to_numeric(clean["reference_residual"], errors="coerce")
        clean = clean.dropna(subset=["item_residual"])
        coefficients = pd.DataFrame({"term": ["precomputed_reference_residual"], "estimate_log10_seconds": [np.nan]})
        coefficients.attrs.update({"fit_type": "precomputed_reference_residual"})
    else:
        design, names = _design_matrix(clean)
        beta, _, rank, _ = np.linalg.lstsq(design, clean["log10_duration"].to_numpy(float), rcond=None)
        clean["predicted_log10_duration"] = design @ beta
        clean["item_residual"] = clean["log10_duration"] - clean["predicted_log10_duration"]
        coefficients = pd.DataFrame({"term": names, "estimate_log10_seconds": beta})
        coefficients.attrs.update({"fit_type": "ols_fallback", "rank": int(rank)})
    instance = clean.groupby(["instance_id", "participant_id", "instance_number"], as_index=False).agg(
        mean_item_residual=("item_residual", "mean"), n_items=("question_id", "nunique")
    )
    mean = float(instance["mean_item_residual"].mean())
    sigma = max(float(instance["mean_item_residual"].std(ddof=0)), .015)
    instance["cdf_probability_this_fast_or_faster"] = np.clip(
        _cdf((instance["mean_item_residual"].to_numpy(float) - mean) / sigma), 1e-12, 1.0
    )
    coefficients.attrs.update({"mean": mean, "sigma": sigma})
    return clean, instance, coefficients
