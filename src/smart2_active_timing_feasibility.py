#!/usr/bin/env python3
"""Descriptive active-state timing analysis for complete SMART 2.0 ALSFRS-R waves.

This is deliberately a feasibility model, not a fast-responder classifier. It
uses participant fixed effects, item effects, and an instance-learning term to
separate the timing components described in the June 24 framework. Android and
iOS are both retained; their raw timing difference is reported as a platform
association, not attributed to participant behavior.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


PALETTE = {"iOS": "#2A6F97", "Android": "#BB3E03"}
ITEM_POSITION = {
    "3f610689-5a1b-4312-acdf-3cf674bfdb84": 1,  # Speech
    "e137e172-2fcd-4f93-c343-f864ba40addf": 2,  # Salivation
    "2ad0f5b8-23f2-4134-994e-e87f35adedf0": 3,  # Swallowing
    "990fe6fc-597e-4384-9707-a34480b9ff35": 4,  # Handwriting
    "ea1cf865-4b5d-43c7-a4c2-d7b1472cda5c": 5,  # Feeding-tube screen
    "42d7b79c-4792-4724-a3b7-b9b768f13a0f": 6,  # Cutting food (no tube)
    "587cf99d-33bb-450a-9671-ac184f3fc9c4": 6,  # Cutting food (tube)
    "a6e7fc0b-fc77-4b06-c01d-d9c43b7f45f7": 7,
    "2f8616ec-fca0-4e69-d457-79e2a5bc1585": 8,
    "7206fbe8-52dd-409a-d135-1162eabc9f74": 9,
    "8e26e6e7-3bbf-45e9-9762-6cdfda335f05": 10,
    "88c4d271-40f7-4fb5-fb2a-15bf601c0956": 11,
    "18889087-d590-49e4-95af-8a1ef46df742": 12,
    "33b3f3a1-814e-4403-b2cd-cd380e7df299": 13,
}


def add_one_hot(
    columns: list[np.ndarray], names: list[str], values: pd.Series, prefix: str, drop_first: bool = True
) -> tuple[list[str], str]:
    """Append stable treatment-coded columns and return the reference category."""
    categories = sorted(values.astype(str).unique())
    reference = categories[0]
    for category in categories[1 if drop_first else 0 :]:
        columns.append((values.astype(str).to_numpy() == category).astype(float))
        names.append(f"{prefix}[{category}]")
    return names, reference


def fit_ols(data: pd.DataFrame, include_participant: bool, include_platform: bool) -> dict[str, object]:
    """Fit a transparent least-squares active timing model on log10 seconds."""
    y = data["log10_duration"].to_numpy(dtype=float)
    columns: list[np.ndarray] = [np.ones(len(data), dtype=float)]
    names = ["intercept"]
    references: dict[str, str] = {}

    if include_participant:
        _, references["participant"] = add_one_hot(columns, names, data["user_id"], "participant")
    _, references["question"] = add_one_hot(columns, names, data["question_id"], "question")
    if include_platform:
        _, references["platform"] = add_one_hot(columns, names, data["platform"], "platform")
    columns.append(np.log2(data["alsfrs_instance"].to_numpy(dtype=float)))
    names.append("log2_alsfrs_instance")

    x = np.column_stack(columns)
    coefficient, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    predicted = x @ coefficient
    residual = y - predicted
    dof = max(len(y) - rank, 1)
    sigma2 = float(np.sum(residual**2) / dof)
    covariance = sigma2 * np.linalg.pinv(x.T @ x)
    standard_error = np.sqrt(np.clip(np.diag(covariance), 0, None))
    r_squared = 1 - float(np.sum(residual**2) / np.sum((y - y.mean()) ** 2))
    coefficients = pd.DataFrame(
        {
            "term": names,
            "estimate_log10_seconds": coefficient,
            "model_based_se": standard_error,
            "ci95_low": coefficient - 1.96 * standard_error,
            "ci95_high": coefficient + 1.96 * standard_error,
        }
    )
    return {
        "coefficients": coefficients,
        "predicted": predicted,
        "residual": residual,
        "r_squared": r_squared,
        "residual_sd": sigma2**0.5,
        "references": references,
    }


def coefficient_lookup(model: dict[str, object]) -> dict[str, float]:
    table = model["coefficients"]
    return dict(zip(table["term"], table["estimate_log10_seconds"], strict=True))


def smart1_comparison(smart1_outputs: Path, smart2_panel: pd.DataFrame, smart2_answers: pd.DataFrame) -> pd.DataFrame:
    instances = pd.read_csv(smart1_outputs / "survey_instances_df.csv")
    questions = pd.read_csv(smart1_outputs / "question_user_survey_df.csv")
    smart1_complete = instances.loc[instances["completion_status"].eq("complete_valid")].copy()
    smart1_keys = smart1_complete.rename(columns={"beiwe_id": "user_id", "answers_file": "survey_instance"})[
        ["user_id", "survey_instance"]
    ]
    smart1_items = questions.merge(smart1_keys, on=["user_id", "survey_instance"], how="inner", validate="many_to_one")
    smart1_positive_items = smart1_items.loc[
        smart1_items["response_duration_seconds"].notna() & smart1_items["response_duration_seconds"].gt(0)
    ].copy()
    smart1_strict_items = smart1_positive_items.loc[
        smart1_items["completion_rate"].eq(1)
    ].copy()
    rows = [
        {"metric": "ALSFRS-R answer files", "SMART_1_0": len(instances), "SMART_2_0": len(smart2_answers)},
        {"metric": "Participants with any ALSFRS-R answer file", "SMART_1_0": instances["beiwe_id"].nunique(), "SMART_2_0": smart2_answers["user_id"].nunique()},
        {"metric": "Complete timed survey instances", "SMART_1_0": len(smart1_complete), "SMART_2_0": smart2_panel["wave_id"].nunique()},
        {"metric": "Participants in complete timed panel", "SMART_1_0": smart1_complete["beiwe_id"].nunique(), "SMART_2_0": smart2_panel["user_id"].nunique()},
        {"metric": "Original-notebook positive item timing observations", "SMART_1_0": len(smart1_positive_items), "SMART_2_0": len(smart2_panel)},
        {"metric": "Strict item timing observations (per-question completion_rate = 1 in SMART 1.0)", "SMART_1_0": len(smart1_strict_items), "SMART_2_0": len(smart2_panel)},
    ]
    result = pd.DataFrame(rows)
    result["SMART_2_0_minus_SMART_1_0"] = result["SMART_2_0"] - result["SMART_1_0"]
    return result


def save_figures(output_dir: Path, data: pd.DataFrame, learning: dict[str, object], baseline: pd.DataFrame) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    coefficients = coefficient_lookup(learning)
    learning_slope = coefficients["log2_alsfrs_instance"]
    participant_reference = learning["references"]["participant"]
    question_reference = learning["references"]["question"]
    intercept = coefficients["intercept"]

    # Removing participant and item effects makes the within-person learning pattern visible.
    participant_effect = data["user_id"].map(
        lambda value: coefficients.get(f"participant[{value}]", 0.0 if value == participant_reference else np.nan)
    )
    question_effect = data["question_id"].map(
        lambda value: coefficients.get(f"question[{value}]", 0.0 if value == question_reference else np.nan)
    )
    data["learning_adjusted_log10"] = data["log10_duration"] - participant_effect - question_effect - intercept
    learning_summary = data.groupby("alsfrs_instance", as_index=False).agg(
        median_adjusted_log10=("learning_adjusted_log10", "median"),
        q25=("learning_adjusted_log10", lambda values: values.quantile(.25)),
        q75=("learning_adjusted_log10", lambda values: values.quantile(.75)),
        n_waves=("wave_id", "nunique"),
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    axes[0].fill_between(learning_summary["alsfrs_instance"], learning_summary["q25"], learning_summary["q75"], color="#8AA6A3", alpha=.35)
    axes[0].plot(learning_summary["alsfrs_instance"], learning_summary["median_adjusted_log10"], marker="o", color="#174A63", label="Observed median")
    grid = np.arange(1, int(learning_summary["alsfrs_instance"].max()) + 1)
    axes[0].plot(grid, learning_slope * np.log2(grid), color="#BB3E03", linestyle="--", label="Active-model learning term")
    axes[0].axhline(0, color="#666666", linewidth=.8)
    axes[0].set(title="Within-person timing by ALSFRS-R instance", xlabel="Instance (1 = first complete ALSFRS-R response)", ylabel="Adjusted log10(seconds)")
    axes[0].legend(frameon=False, fontsize=8)
    for row in learning_summary.itertuples(index=False):
        axes[0].annotate(f"n={row.n_waves}", (row.alsfrs_instance, row.median_adjusted_log10), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7)

    for platform, group in baseline.groupby("platform"):
        axes[1].scatter(group["baseline_effect_log10_seconds"], group["n_timed_waves"], color=PALETTE.get(platform, "#555555"), label=platform, s=38)
    axes[1].axvline(0, color="#666666", linewidth=.8)
    axes[1].set(title="Participant baseline timing effects", xlabel="Adjusted baseline effect (log10 seconds)", ylabel="Complete timed instances")
    axes[1].legend(frameon=False)
    fig.savefig(output_dir / "learning_and_baseline_effects.png", dpi=220)
    plt.close(fig)

    # Standalone learning figure for the report-style narrative.
    fig, ax = plt.subplots(figsize=(12.5, 5.2), constrained_layout=True)
    ax.fill_between(
        learning_summary["alsfrs_instance"], learning_summary["q25"], learning_summary["q75"],
        color="#8AA6A3", alpha=.35, label="Observed IQR"
    )
    ax.plot(
        learning_summary["alsfrs_instance"], learning_summary["median_adjusted_log10"],
        marker="o", color="#174A63", linewidth=2.2, label="Observed median"
    )
    ax.plot(
        grid, learning_slope * np.log2(grid), color="#BB3E03", linestyle="--",
        linewidth=2, label="Active-model learning term"
    )
    ax.axhline(0, color="#666666", linewidth=.8)
    ax.set(
        title="Repeated exposure is associated with modest expected speed-up",
        xlabel="Completed ALSFRS-R instance (1 = first complete response)",
        ylabel="Participant- and item-adjusted log10(seconds)",
    )
    ax.legend(frameon=False, ncol=3)
    for row in learning_summary.itertuples(index=False):
        ax.annotate(
            f"n={row.n_waves}", (row.alsfrs_instance, row.median_adjusted_log10),
            xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7
        )
    fig.savefig(output_dir / "learning_effect_analysis.png", dpi=220)
    plt.close(fig)

    # Standalone participant-baseline figure. The left panel shows the distribution;
    # the right panel checks whether baseline estimates are driven by wave count.
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), constrained_layout=True)
    for platform, group in baseline.groupby("platform"):
        axes[0].hist(
            group["baseline_duration_multiplier"], bins=14, alpha=.58,
            color=PALETTE.get(platform, "#555555"), label=platform
        )
    axes[0].axvline(1, color="#555555", linewidth=.8, linestyle="--")
    axes[0].set(
        title="Distribution of participant baseline speed",
        xlabel="Duration multiplier relative to the average participant",
        ylabel="Participants",
    )
    axes[0].legend(frameon=False)
    for platform, group in baseline.groupby("platform"):
        axes[1].scatter(
            group["n_timed_waves"], group["baseline_effect_log10_seconds"],
            color=PALETTE.get(platform, "#555555"), label=platform, s=40, alpha=.78
        )
    axes[1].axhline(0, color="#555555", linewidth=.8)
    axes[1].set(
        title="Baseline effect versus available timed instances",
        xlabel="Complete timed ALSFRS-R instances",
        ylabel="Participant baseline effect (log10 seconds)",
    )
    axes[1].legend(frameon=False)
    fig.savefig(output_dir / "participant_baseline_analysis.png", dpi=220)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for platform, group in data.groupby("platform"):
        axes[0].hist(group["active_model_residual"], bins=25, alpha=.55, density=True, color=PALETTE.get(platform, "#555555"), label=platform)
    axes[0].axvline(0, color="#222222", linewidth=.8)
    axes[0].set(title="Active-model residual distribution", xlabel="Residual log10(seconds)", ylabel="Density")
    axes[0].legend(frameon=False)
    for platform, group in data.groupby("platform"):
        axes[1].scatter(group["predicted_log10_duration"], group["active_model_residual"], alpha=.25, s=12, color=PALETTE.get(platform, "#555555"), label=platform)
    axes[1].axhline(0, color="#222222", linewidth=.8)
    axes[1].set(title="Residuals versus fitted timing", xlabel="Predicted log10(seconds)", ylabel="Residual log10(seconds)")
    fig.savefig(output_dir / "active_model_residual_diagnostics.png", dpi=220)
    plt.close(fig)


def save_participant_atlas(output_dir: Path, data: pd.DataFrame) -> pd.DataFrame:
    wave = data.groupby(["wave_id", "user_id", "platform", "alsfrs_instance"], as_index=False).agg(
        wave_median_seconds=("response_duration_seconds", "median"),
        wave_median_residual=("active_model_residual", "median"),
        n_items=("question_id", "nunique"),
    )
    with PdfPages(output_dir / "participant_timing_audit_atlas.pdf") as pdf:
        for user_id, group in wave.groupby("user_id", sort=True):
            group = group.sort_values("alsfrs_instance")
            platform = group["platform"].iloc[0]
            color = PALETTE.get(platform, "#555555")
            fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), constrained_layout=True)
            axes[0].plot(group["alsfrs_instance"], group["wave_median_seconds"], marker="o", color=color)
            axes[0].set(title="Raw wave median", xlabel="ALSFRS-R instance", ylabel="Median item duration (seconds)")
            axes[1].plot(group["alsfrs_instance"], group["wave_median_residual"], marker="o", color=color)
            axes[1].axhline(0, color="#222222", linewidth=.8)
            axes[1].set(title="Active-model residual median", xlabel="ALSFRS-R instance", ylabel="Residual log10(seconds)")
            fig.suptitle(f"{user_id} | {platform} | {len(group)} complete timed instance(s)", fontsize=13)
            pdf.savefig(fig)
            plt.close(fig)
    return wave


def save_within_person_item_profiles(output_dir: Path, data: pd.DataFrame) -> pd.DataFrame:
    """Show how item-level timing profiles change across waves for the same person.

    Four examples are selected deterministically: the two participants with the
    most timed waves on each platform. This is an exploratory display, not a
    case-selection rule or a validity classification.
    """
    profile = data.copy()
    profile["item_position"] = profile["question_id"].map(ITEM_POSITION)
    profile = profile.dropna(subset=["item_position"]).copy()
    profile["item_position"] = profile["item_position"].astype(int)
    reference = profile.groupby("item_position")["log10_duration"].transform("median")
    profile["item_relative_log10_seconds"] = profile["log10_duration"] - reference
    counts = profile.groupby(["platform", "user_id"], as_index=False).agg(n_timed_waves=("wave_id", "nunique"))
    selected = (
        counts.sort_values(["platform", "n_timed_waves", "user_id"], ascending=[True, False, True])
        .groupby("platform", as_index=False)
        .head(2)
        .sort_values(["platform", "n_timed_waves"], ascending=[True, False])
        .reset_index(drop=True)
    )
    selected.to_csv(output_dir / "within_person_item_profile_selection.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(14, 9), sharex=True, sharey=True, constrained_layout=True)
    for axis, selected_row in zip(axes.flat, selected.itertuples(index=False), strict=False):
        person = profile.loc[profile["user_id"].eq(selected_row.user_id)].copy()
        waves = person[["wave_id", "alsfrs_instance"]].drop_duplicates().sort_values("alsfrs_instance")
        keep = np.unique(np.round(np.linspace(0, len(waves) - 1, min(6, len(waves)))).astype(int))
        chosen = waves.iloc[keep]
        colors = plt.cm.viridis(np.linspace(.15, .9, len(chosen)))
        for color, wave in zip(colors, chosen.itertuples(index=False), strict=False):
            curve = person.loc[person["wave_id"].eq(wave.wave_id)].sort_values("item_position")
            axis.plot(curve["item_position"], curve["item_relative_log10_seconds"], marker="o", markersize=3.5, linewidth=1.6, color=color, label=f"Inst. {wave.alsfrs_instance}")
        axis.axhline(0, color="#555555", linewidth=.8)
        axis.set_title(f"{selected_row.user_id} | {selected_row.platform} | {selected_row.n_timed_waves} timed waves", fontsize=12)
        axis.legend(frameon=False, fontsize=8, ncol=2, loc="upper right")
        axis.set_xticks(range(1, 14))
        axis.set_xticklabels([f"Q{i}" for i in range(1, 14)], fontsize=8)
    for axis in axes[:, 0]:
        axis.set_ylabel("log10(seconds) − overall item median")
    for axis in axes[-1, :]:
        axis.set_xlabel("ALSFRS-R item order (Q6 = displayed cutting-food branch)")
    fig.suptitle("Within-person item-timing profiles across completed ALSFRS-R instances", fontsize=16)
    fig.savefig(output_dir / "within_person_item_profile_examples.png", dpi=220)
    plt.close(fig)
    return profile


def slope(values_x: pd.Series, values_y: pd.Series) -> float:
    """Return a simple descriptive linear slope when at least two values exist."""
    valid = pd.DataFrame({"x": values_x, "y": values_y}).dropna()
    if len(valid) < 2 or valid["x"].nunique() < 2:
        return np.nan
    return float(np.polyfit(valid["x"], valid["y"], deg=1)[0])


def save_speed_change_screens(output_dir: Path, data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create exploratory graphs for across-wave speed-up and mid-survey acceleration."""
    screen = data.copy()
    screen["item_position"] = screen["question_id"].map(ITEM_POSITION)
    screen = screen.dropna(subset=["item_position"]).copy()
    screen["item_position"] = screen["item_position"].astype(int)
    wave = screen.groupby(["wave_id", "user_id", "platform", "alsfrs_instance"], as_index=False).agg(
        wave_median_active_residual=("active_model_residual", "median"),
        n_items=("item_position", "nunique"),
    )
    within_slope = (
        screen.groupby(["wave_id", "user_id", "platform", "alsfrs_instance"], as_index=False)
        .apply(lambda group: slope(group["item_position"], group["active_model_residual"]), include_groups=False)
        .rename(columns={None: "within_wave_item_order_slope"})
    )
    wave = wave.merge(within_slope, on=["wave_id", "user_id", "platform", "alsfrs_instance"], how="left", validate="one_to_one")
    wave["log2_instance"] = np.log2(wave["alsfrs_instance"])
    participant = (
        wave.groupby(["user_id", "platform"], as_index=False)
        .agg(n_timed_waves=("wave_id", "nunique"), first_instance=("alsfrs_instance", "min"), last_instance=("alsfrs_instance", "max"))
    )
    across_slope = wave.groupby("user_id").apply(lambda group: slope(group["log2_instance"], group["wave_median_active_residual"]), include_groups=False)
    item_slope_trend = wave.groupby("user_id").apply(lambda group: slope(group["log2_instance"], group["within_wave_item_order_slope"]), include_groups=False)
    participant = participant.merge(across_slope.rename("across_instance_residual_slope"), on="user_id", how="left")
    participant = participant.merge(item_slope_trend.rename("change_in_within_wave_slope"), on="user_id", how="left")
    participant["eligible_for_slope_screen"] = participant["n_timed_waves"] >= 4
    wave.to_csv(output_dir / "wave_speed_change_screen.csv", index=False)
    participant.to_csv(output_dir / "participant_speed_change_screen.csv", index=False)

    # Candidate 1: overall timing evolution across completed instances.
    repeated_ids = participant.loc[participant["eligible_for_slope_screen"], "user_id"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), constrained_layout=True)
    for platform, group in wave.loc[wave["user_id"].isin(repeated_ids)].groupby("platform"):
        for _, person in group.groupby("user_id"):
            person = person.sort_values("alsfrs_instance")
            axes[0].plot(person["alsfrs_instance"], person["wave_median_active_residual"], color=PALETTE.get(platform, "#555555"), alpha=.12, linewidth=.8)
    summary = wave.groupby("alsfrs_instance", as_index=False).agg(
        median=("wave_median_active_residual", "median"), q25=("wave_median_active_residual", lambda values: values.quantile(.25)), q75=("wave_median_active_residual", lambda values: values.quantile(.75)), n_waves=("wave_id", "nunique"),
    )
    axes[0].fill_between(summary["alsfrs_instance"], summary["q25"], summary["q75"], color=C if False else "#8AA6A3", alpha=.32)
    axes[0].plot(summary["alsfrs_instance"], summary["median"], color="#174A63", marker="o", linewidth=2, label="Cohort median")
    axes[0].axhline(0, color="#555555", linewidth=.8)
    axes[0].set(title="Across-instance adjusted timing", xlabel="ALSFRS-R instance", ylabel="Wave median active-model residual")
    axes[0].legend(frameon=False)
    for row in summary.itertuples(index=False):
        axes[0].annotate(f"n={row.n_waves}", (row.alsfrs_instance, row.median), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=7)
    eligible = participant.loc[participant["eligible_for_slope_screen"]].copy()
    for platform, group in eligible.groupby("platform"):
        axes[1].scatter(group["n_timed_waves"], group["across_instance_residual_slope"], color=PALETTE.get(platform, "#555555"), label=platform, s=35, alpha=.8)
    axes[1].axhline(0, color="#555555", linewidth=.8)
    axes[1].set(title="Participant-specific across-instance slopes", xlabel="Complete timed instances", ylabel="Residual slope per log2(instance)")
    axes[1].legend(frameon=False)
    fig.savefig(output_dir / "across_instance_speed_change_screen.png", dpi=220)
    plt.close(fig)

    # Candidate 2: whether a person becomes progressively faster from early to late items within a survey.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), constrained_layout=True)
    for platform, group in wave.groupby("platform"):
        axes[0].scatter(group["alsfrs_instance"], group["within_wave_item_order_slope"], color=PALETTE.get(platform, "#555555"), alpha=.16, s=14, label=platform)
    mid = wave.groupby("alsfrs_instance", as_index=False)["within_wave_item_order_slope"].median()
    axes[0].plot(mid["alsfrs_instance"], mid["within_wave_item_order_slope"], color="#174A63", marker="o", linewidth=2, label="Median")
    axes[0].axhline(0, color="#555555", linewidth=.8)
    axes[0].set(title="Mid-survey acceleration by instance", xlabel="ALSFRS-R instance", ylabel="Item-order slope of active residual")
    axes[0].legend(frameon=False, ncol=3, fontsize=8)
    for platform, group in eligible.groupby("platform"):
        axes[1].scatter(group["n_timed_waves"], group["change_in_within_wave_slope"], color=PALETTE.get(platform, "#555555"), label=platform, s=35, alpha=.8)
    axes[1].axhline(0, color="#555555", linewidth=.8)
    axes[1].set(title="Do within-survey slopes become more negative?", xlabel="Complete timed instances", ylabel="Change in item-order slope per log2(instance)")
    axes[1].legend(frameon=False)
    fig.savefig(output_dir / "within_survey_acceleration_screen.png", dpi=220)
    plt.close(fig)
    return wave, participant


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--smart1-outputs", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(args.panel)
    data = data.loc[data["response_duration_seconds"].gt(0)].copy()
    data["log10_duration"] = np.log10(data["response_duration_seconds"])
    answers = pd.read_csv(args.answers)

    comparison = smart1_comparison(args.smart1_outputs.resolve(), data, answers)
    comparison.to_csv(output_dir / "smart1_vs_smart2_timing_comparison.csv", index=False)

    platform_model = fit_ols(data, include_participant=False, include_platform=True)
    active_model = fit_ols(data, include_participant=True, include_platform=False)
    data["predicted_log10_duration"] = active_model["predicted"]
    data["active_model_residual"] = active_model["residual"]
    data.to_csv(output_dir / "active_model_item_panel.csv", index=False)
    active_model["coefficients"].to_csv(output_dir / "active_model_coefficients.csv", index=False)
    platform_model["coefficients"].to_csv(output_dir / "platform_association_coefficients.csv", index=False)

    coefficients = coefficient_lookup(active_model)
    participant_reference = active_model["references"]["participant"]
    participant_effects = pd.DataFrame({"user_id": sorted(data["user_id"].unique())})
    participant_effects["baseline_effect_log10_seconds"] = participant_effects["user_id"].map(
        lambda value: coefficients.get(f"participant[{value}]", 0.0 if value == participant_reference else np.nan)
    )
    participant_effects["baseline_effect_log10_seconds"] -= participant_effects["baseline_effect_log10_seconds"].mean()
    wave_counts = data.groupby("user_id", as_index=False).agg(n_timed_waves=("wave_id", "nunique"), platform=("platform", "first"))
    baseline = participant_effects.merge(wave_counts, on="user_id", how="left", validate="one_to_one")
    baseline["baseline_duration_multiplier"] = 10 ** baseline["baseline_effect_log10_seconds"]
    baseline.to_csv(output_dir / "participant_baseline_effects.csv", index=False)

    learning_slope = coefficients["log2_alsfrs_instance"]
    platform_coefficients = coefficient_lookup(platform_model)
    platform_reference = platform_model["references"]["platform"]
    android_association = platform_coefficients.get("platform[iOS]", 0.0) if platform_reference == "Android" else platform_coefficients.get("platform[Android]", 0.0)
    variance = pd.DataFrame(
        [
            {"component": "participant baseline effects", "metric": "SD (log10 seconds)", "value": baseline["baseline_effect_log10_seconds"].std(ddof=1)},
            {"component": "participant baseline effects", "metric": "90th/10th percentile duration ratio", "value": 10 ** (baseline["baseline_effect_log10_seconds"].quantile(.9) - baseline["baseline_effect_log10_seconds"].quantile(.1))},
            {"component": "active-model residual", "metric": "SD (log10 seconds)", "value": active_model["residual_sd"]},
            {"component": "within-person learning", "metric": "log10-second change per doubling of instance", "value": learning_slope},
            {"component": "within-person learning", "metric": "duration ratio per doubling of instance", "value": 10 ** learning_slope},
            {"component": "platform association", "metric": f"log10-second difference: non-reference platform vs {platform_reference}", "value": android_association},
        ]
    )
    variance.to_csv(output_dir / "active_model_component_summary.csv", index=False)

    wave_audit = save_participant_atlas(output_dir, data)
    wave_audit.to_csv(output_dir / "participant_wave_audit.csv", index=False)
    save_figures(output_dir, data, active_model, baseline)
    profile = save_within_person_item_profiles(output_dir, data)
    speed_wave, speed_participant = save_speed_change_screens(output_dir, data)

    summary = {
        "analysis_type": "Descriptive active-state feasibility model; no fast/passive labels are assigned.",
        "n_item_observations": int(len(data)),
        "n_complete_timed_waves": int(data["wave_id"].nunique()),
        "n_participants": int(data["user_id"].nunique()),
        "platform_counts": data.groupby("platform")["wave_id"].nunique().to_dict(),
        "within_person_item_profile_examples": "Two highest-coverage participants per platform; each line is one selected ALSFRS-R instance, centered on the overall item median with no platform adjustment.",
        "speed_change_screens": "Exploratory screens: negative across-instance residual slope suggests faster later waves; negative within-wave item-order slope suggests faster later items within a wave.",
        "active_model_r_squared": active_model["r_squared"],
        "active_model_residual_sd_log10_seconds": active_model["residual_sd"],
        "learning_log10_seconds_per_doubling_of_instance": learning_slope,
        "learning_duration_ratio_per_doubling_of_instance": float(10 ** learning_slope),
        "comparison_note": "SMART 1.0 and SMART 2.0 are different studies and use different timing instrumentation; counts are a feasibility comparison, not a formal cross-study effect estimate.",
    }
    (output_dir / "analysis_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
