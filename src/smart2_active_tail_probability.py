#!/usr/bin/env python3
"""Active-model lower-tail probability screen for SMART 2.0 ALSFRS-R timing.

This analysis deliberately avoids a latent fast state.  It fits one Gaussian
distribution to the complete-instance mean residuals from the robust active
timing reference model, without platform centering or platform-specific
dispersion.
For each instance it reports the probability that an active-model draw would
be at least as fast (have a residual at least as low) as the observation.
"""

from __future__ import annotations

import argparse
import json
from math import erf, pi, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from smart2_active_timing_feasibility import ITEM_POSITION


PALETTE = {"iOS": "#2A6F97", "Android": "#BB3E03"}


def normal_cdf(values: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.vectorize(erf)(values / sqrt(2.0)))


def normal_pdf(values: np.ndarray, mean: float, sigma: float) -> np.ndarray:
    return np.exp(-0.5 * ((values - mean) / sigma) ** 2) / (sigma * sqrt(2.0 * pi))


def make_unadjusted_wave_panel(item: pd.DataFrame) -> pd.DataFrame:
    """Average active-reference residuals without platform recentering."""
    return item.groupby(["wave_id", "user_id", "platform", "alsfrs_instance"], as_index=False).agg(
        wave_mean_residual=("reference_residual", "mean"),
        wave_median_residual=("reference_residual", "median"),
        n_items=("question_id", "nunique"),
    )


def calculate_probabilities(wave: pd.DataFrame) -> tuple[pd.DataFrame, float, float]:
    result = wave[["wave_id", "user_id", "platform", "alsfrs_instance", "wave_mean_residual", "n_items"]].copy()
    mean = float(result["wave_mean_residual"].mean())
    sigma = max(float(result["wave_mean_residual"].std(ddof=0)), 0.015)
    result["active_model_mean"] = mean
    result["active_model_sigma"] = sigma
    result["active_model_z"] = (result["wave_mean_residual"] - mean) / sigma
    result["p_active_timing_this_fast_or_faster"] = np.clip(normal_cdf(result["active_model_z"].to_numpy(float)), 1e-12, 1.0)
    result["fast_tail_evidence"] = -np.log10(result["p_active_timing_this_fast_or_faster"])
    return result, mean, sigma


def save_result_figure(output_dir: Path, probability: pd.DataFrame, mean: float, sigma: float) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    values = probability["wave_mean_residual"].to_numpy(float)
    grid = np.linspace(np.quantile(values, .005) - .06, np.quantile(values, .995) + .06, 400)
    density = normal_pdf(grid, mean, sigma)
    threshold_05 = mean - 1.6448536269514722 * sigma

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), constrained_layout=True)
    axes[0].hist(values, bins=28, density=True, color="#C9D7DD", edgecolor="white", label="Observed instance residual")
    axes[0].plot(grid, density, color="#174A63", linewidth=2.5, label="One-state active model")
    tail_grid = grid[grid <= threshold_05]
    axes[0].fill_between(tail_grid, 0, np.interp(tail_grid, grid, density), color="#BB3E03", alpha=.28, label="Model lower 5% tail")
    axes[0].axvline(mean, color="#174A63", linestyle="--", linewidth=1)
    axes[0].set(title="Observed residuals versus the active model", xlabel="Adjusted mean residual (log10 seconds)", ylabel="Density")
    axes[0].legend(frameon=False, fontsize=8)

    axes[1].scatter(probability["wave_mean_residual"], probability["p_active_timing_this_fast_or_faster"], s=24, alpha=.55, color="#2A6F97")
    for cutoff, style in [(.10, ":"), (.05, "--"), (.01, "-")]:
        axes[1].axhline(cutoff, color="#666666", linestyle=style, linewidth=.9)
        axes[1].text(values.max() + .006, cutoff, f"{cutoff:.2f}", va="center", fontsize=8, color="#555555")
    axes[1].set_yscale("log")
    axes[1].set(title="Every instance receives a lower-tail probability", xlabel="Adjusted mean residual (log10 seconds)", ylabel="P(active timing this fast or faster)", ylim=(1e-5, 1.05))
    counts = {cutoff: int((probability["p_active_timing_this_fast_or_faster"] <= cutoff).sum()) for cutoff in (.10, .05, .01)}
    axes[1].text(.02, .04, f"p ≤ .10: {counts[.10]}\np ≤ .05: {counts[.05]}\np ≤ .01: {counts[.01]}", transform=axes[1].transAxes, fontsize=9, va="bottom")
    fig.suptitle("Active-model lower-tail probability screen without platform adjustment (475 instances)", fontsize=15)
    fig.savefig(output_dir / "active_tail_probability_result.png", dpi=220)
    plt.close(fig)


def save_trajectory_figure(output_dir: Path, probability: pd.DataFrame) -> None:
    repeated = probability.groupby("user_id").filter(lambda group: len(group) >= 4)
    order = repeated.groupby("user_id")["p_active_timing_this_fast_or_faster"].min().sort_values().index.tolist()
    max_instance = int(probability["alsfrs_instance"].max())
    matrix = np.full((len(order), max_instance), np.nan)
    for row, user in enumerate(order):
        group = repeated.loc[repeated["user_id"].eq(user)]
        matrix[row, group["alsfrs_instance"].astype(int).to_numpy() - 1] = group["fast_tail_evidence"].to_numpy()

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.1), constrained_layout=True, gridspec_kw={"width_ratios": [1.08, .92]})
    image = axes[0].imshow(matrix, aspect="auto", interpolation="nearest", cmap="YlOrRd", vmin=0, vmax=max(2, np.nanquantile(matrix, .99)))
    axes[0].set(title="Repeated participants, ordered by lowest tail probability", xlabel="ALSFRS-R instance", ylabel="Participant (anonymized row)")
    axes[0].set_xticks(np.arange(0, max_instance, 2))
    axes[0].set_xticklabels(np.arange(1, max_instance + 1, 2))
    fig.colorbar(image, ax=axes[0], label="Fast-tail evidence = −log10(probability)")

    candidates = repeated.groupby("user_id")["p_active_timing_this_fast_or_faster"].min().sort_values().head(4).index
    for user in candidates:
        group = probability.loc[probability["user_id"].eq(user)].sort_values("alsfrs_instance")
        axes[1].plot(group["alsfrs_instance"], group["p_active_timing_this_fast_or_faster"], marker="o", linewidth=1.7, label=user)
    axes[1].axhline(.05, color="#555555", linewidth=.8, linestyle="--")
    axes[1].axhline(.01, color="#555555", linewidth=.8, linestyle=":")
    axes[1].set_yscale("log")
    axes[1].set(title="Four lowest-probability participant trajectories", xlabel="ALSFRS-R instance", ylabel="P(active timing this fast or faster)", ylim=(1e-5, 1.05))
    axes[1].legend(frameon=False, fontsize=8, title="participant")
    fig.savefig(output_dir / "active_tail_probability_trajectories.png", dpi=220)
    plt.close(fig)


def save_case_audit(output_dir: Path, item: pd.DataFrame, probability: pd.DataFrame) -> None:
    merged = item.merge(probability[["wave_id", "p_active_timing_this_fast_or_faster"]], on="wave_id", how="left", validate="many_to_one")
    eligible = probability.groupby("user_id").filter(lambda group: len(group) >= 2)
    selected_users = eligible.groupby("user_id")["p_active_timing_this_fast_or_faster"].min().sort_values().head(2).index.tolist()
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True, sharey=True, constrained_layout=True)
    cases: list[dict[str, object]] = []
    for row, user in enumerate(selected_users):
        user_waves = probability.loc[probability["user_id"].eq(user)].copy()
        unusual = user_waves.loc[user_waves["p_active_timing_this_fast_or_faster"].idxmin()]
        typical = user_waves.loc[(user_waves["p_active_timing_this_fast_or_faster"] - .5).abs().idxmin()]
        for col, (label, wave_row) in enumerate([("Lowest tail probability", unusual), ("Closest to typical", typical)]):
            axis = axes[row, col]
            curve = merged.loc[merged["wave_id"].eq(wave_row.wave_id)].copy()
            curve["item_position"] = curve["question_id"].map(ITEM_POSITION)
            curve = curve.dropna(subset=["item_position"]).sort_values("item_position")
            axis.plot(curve["item_position"], curve["reference_residual"], marker="o", color="#2A6F97", linewidth=2)
            axis.axhline(0, color="#555555", linewidth=.8)
            probability_value = float(wave_row.p_active_timing_this_fast_or_faster)
            axis.set_title(f"{user} | Inst. {wave_row.alsfrs_instance} | {label}\nP(active timing this fast or faster) = {probability_value:.3g}", fontsize=9.5)
            axis.set_xticks(range(1, 14))
            cases.append({"user_id": user, "comparison": label, "wave_id": wave_row.wave_id, "alsfrs_instance": int(wave_row.alsfrs_instance), "tail_probability": probability_value})
    for axis in axes[:, 0]:
        axis.set_ylabel("Adjusted item residual\n(log10 seconds)")
    for axis in axes[-1, :]:
        axis.set_xlabel("ALSFRS-R item order")
    fig.suptitle("Case audit: item-level evidence for the lowest tail probabilities", fontsize=15)
    fig.savefig(output_dir / "active_tail_probability_case_audit.png", dpi=220)
    plt.close(fig)
    pd.DataFrame(cases).to_csv(output_dir / "active_tail_probability_case_selection.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--item-panel", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    item = pd.read_csv(args.item_panel)
    wave = make_unadjusted_wave_panel(item)
    probability, mean, sigma = calculate_probabilities(wave)
    probability.to_csv(output_dir / "active_tail_probabilities.csv", index=False)
    save_result_figure(output_dir, probability, mean, sigma)
    save_trajectory_figure(output_dir, probability)
    save_case_audit(output_dir, item, probability)

    summary = {
        "analysis_type": "One-state active-model lower-tail probability screen; no latent fast component and no platform adjustment.",
        "n_complete_timed_instances": int(len(probability)),
        "n_participants": int(probability["user_id"].nunique()),
        "active_model_mean_log10_seconds": mean,
        "common_sigma_log10_seconds": sigma,
        "instances_p_le_0_10": int((probability["p_active_timing_this_fast_or_faster"] <= .10).sum()),
        "instances_p_le_0_05": int((probability["p_active_timing_this_fast_or_faster"] <= .05).sum()),
        "instances_p_le_0_01": int((probability["p_active_timing_this_fast_or_faster"] <= .01).sum()),
        "minimum_tail_probability": float(probability["p_active_timing_this_fast_or_faster"].min()),
        "interpretation": "A small value means timing this fast or faster is rare under the common fitted active model; it is not the probability that a response is invalid.",
    }
    (output_dir / "active_tail_probability_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
