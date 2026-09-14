"""Standard plots produced by the timing-screen module."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def save_cdf_probability_plot(
    probabilities: pd.DataFrame, tail_threshold: float, output_path: str | Path, max_cases: int = 4
) -> None:
    """Plot probability fluctuation over repeated survey instances.

    The vertical scale is the directly interpretable lower-tail CDF (0 to 1),
    rather than a residual/log-duration scale. Lower values mean an instance
    was faster relative to its fitted active-timing reference.
    """
    probability = "cdf_probability_this_fast_or_faster"
    selected = (
        probabilities.groupby("participant_id", as_index=False)
        .agg(minimum_probability=(probability, "min"), n_instances=("instance_id", "size"))
        .query("minimum_probability <= @tail_threshold")
        .sort_values(["minimum_probability", "n_instances", "participant_id"], ascending=[True, False, True])
        .head(max_cases)
    )
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    figure, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), constrained_layout=True)

    cohort = probabilities.groupby("instance_number", as_index=False).agg(
        median_probability=(probability, "median"),
        q25=(probability, lambda values: values.quantile(.25)),
        q75=(probability, lambda values: values.quantile(.75)),
        n_instances=("instance_id", "size"),
    )
    axes[0].fill_between(cohort["instance_number"], cohort["q25"], cohort["q75"], color="#8AA6A3", alpha=.35, label="Cohort IQR")
    axes[0].plot(cohort["instance_number"], cohort["median_probability"], marker="o", color="#174A63", label="Cohort median")
    axes[0].axhline(tail_threshold, color="#BB3E03", linestyle="--", label=f"Lower-tail screen: p ≤ {tail_threshold:g}")
    axes[0].set(
        title="CDF probability by completed instance",
        xlabel="Survey instance (1 = first complete timed response)",
        ylabel="P(active timing this fast or faster)",
        ylim=(0, 1.02),
    )
    axes[0].legend(frameon=False, fontsize=8)

    for row in selected.itertuples(index=False):
        person = probabilities.loc[probabilities["participant_id"].eq(row.participant_id)].sort_values("instance_number")
        axes[1].plot(person["instance_number"], person[probability], marker="o", linewidth=1.7, label=row.participant_id)
    axes[1].axhline(tail_threshold, color="#BB3E03", linestyle="--", linewidth=1)
    axes[1].set(
        title="Case-level probability fluctuations",
        xlabel="Survey instance",
        ylabel="P(active timing this fast or faster)",
        ylim=(0, 1.02),
    )
    if not selected.empty:
        axes[1].legend(title="Lowest-probability cases", frameon=False, fontsize=8, title_fontsize=8)
    figure.suptitle("One-state active timing screen: direct lower-tail probability scale", fontsize=14)
    figure.savefig(output_path, dpi=220)
    plt.close(figure)
