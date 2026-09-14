#!/usr/bin/env python3
"""Create a transparent case-level audit for lower-tail CDF probabilities.

The input probability is an instance-level CDF value from the one-state active
timing reference model. It is deliberately labelled as *lower-tail evidence*,
not as a probability of speeding through or invalid responding.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROBABILITY = "p_active_timing_this_fast_or_faster"


def write_rosters(probability: pd.DataFrame, threshold: float, output: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    flagged = probability.loc[probability[PROBABILITY].le(threshold)].copy()
    flagged = flagged.sort_values([PROBABILITY, "user_id", "alsfrs_instance"])
    flagged["cdf_percentile"] = 100 * flagged[PROBABILITY]
    flagged["interpretation"] = (
        "Lower-tail CDF under the fitted active timing reference model; not a probability of invalid responding."
    )
    flagged.to_csv(output / "flagged_instances_p_le_010.csv", index=False)

    participant = flagged.groupby(["user_id", "platform"], as_index=False).agg(
        flagged_instance_count=("wave_id", "size"),
        first_flagged_instance=("alsfrs_instance", "min"),
        lowest_cdf_probability=(PROBABILITY, "min"),
        highest_cdf_probability=(PROBABILITY, "max"),
    ).sort_values(["lowest_cdf_probability", "user_id"])
    total = probability.groupby("user_id", as_index=False).agg(total_timed_instances=("wave_id", "size"))
    participant = participant.merge(total, on="user_id", how="left", validate="one_to_one")
    participant["flagged_instance_share"] = participant["flagged_instance_count"] / participant["total_timed_instances"]
    participant.to_csv(output / "flagged_participant_summary_p_le_010.csv", index=False)
    return flagged, participant


def save_cdf_trajectory_atlas(probability: pd.DataFrame, flagged: pd.DataFrame, output: Path) -> None:
    users = flagged.groupby("user_id")[PROBABILITY].min().sort_values().index.tolist()
    rows, columns = 7, 4
    fig, axes = plt.subplots(rows, columns, figsize=(15, 18), sharex=False, sharey=True, constrained_layout=True)
    for axis, user in zip(axes.flat, users, strict=False):
        values = probability.loc[probability["user_id"].eq(user)].sort_values("alsfrs_instance")
        points = values[PROBABILITY].to_numpy(float)
        instances = values["alsfrs_instance"].to_numpy(int)
        axis.plot(instances, points, color="#2A6F97", linewidth=1.35, marker="o", markersize=3.8)
        flagged_values = values.loc[values[PROBABILITY].le(.10)]
        axis.scatter(flagged_values["alsfrs_instance"], flagged_values[PROBABILITY], color="#BB3E03", s=34, zorder=3)
        axis.axhline(.10, color="#777777", linestyle=":", linewidth=.8)
        axis.axhline(.05, color="#777777", linestyle="--", linewidth=.8)
        platform = values["platform"].iloc[0]
        axis.set_title(f"{user} | {platform} | n={len(values)}", fontsize=9)
        axis.set_ylim(-.02, 1.02)
        axis.set_xlabel("Instance", fontsize=8)
        axis.tick_params(labelsize=8)
    for axis in axes.flat[len(users):]:
        axis.axis("off")
    for axis in axes[:, 0]:
        axis.set_ylabel("Lower-tail CDF\n(probability)", fontsize=8)
    fig.suptitle(
        "CDF probability trajectories for every participant with an instance at p ≤ .10\n"
        "Orange = flagged instance; lower values = unusually fast under the active timing reference model",
        fontsize=15,
    )
    fig.savefig(output / "flagged_participant_cdf_trajectories_p_le_010.png", dpi=220)
    plt.close(fig)


def save_case_summary_figure(probability: pd.DataFrame, flagged: pd.DataFrame, participants: pd.DataFrame, output: Path) -> None:
    ordered = participants.sort_values("lowest_cdf_probability").copy()
    matrix = np.full((len(ordered), int(probability["alsfrs_instance"].max())), np.nan)
    for row, user in enumerate(ordered["user_id"]):
        values = probability.loc[probability["user_id"].eq(user)]
        matrix[row, values["alsfrs_instance"].to_numpy(int) - 1] = values[PROBABILITY].to_numpy(float)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 7.2), constrained_layout=True, gridspec_kw={"width_ratios": [1.15, .85]})
    image = axes[0].imshow(matrix, aspect="auto", interpolation="nearest", cmap="RdYlBu", vmin=0, vmax=1)
    axes[0].set(
        title="Each flagged participant’s CDF probability across completed instances",
        xlabel="ALSFRS-R instance",
        ylabel="Participants ordered by their lowest probability",
    )
    axes[0].set_yticks(np.arange(len(ordered)))
    axes[0].set_yticklabels(ordered["user_id"], fontsize=7)
    fig.colorbar(image, ax=axes[0], label="P(active timing this fast or faster)")

    counts = ordered["flagged_instance_count"].value_counts().sort_index()
    axes[1].bar(counts.index.astype(str), counts.values, color="#2A6F97")
    axes[1].set(title="Most flagged participants have one flagged instance", xlabel="Flagged instances for participant", ylabel="Participants")
    for index, count in zip(counts.index, counts.values, strict=False):
        axes[1].text(str(index), count + .25, str(count), ha="center", fontsize=10)
    axes[1].set_ylim(0, max(counts.values) + 4)
    fig.suptitle(
        f"Case-level audit roster: {len(flagged)} flagged instances from {len(ordered)} participants (p ≤ .10)",
        fontsize=16,
    )
    fig.savefig(output / "flagged_case_audit_overview_p_le_010.png", dpi=220)
    plt.close(fig)


def save_selected_cdf_trajectories(probability: pd.DataFrame, flagged: pd.DataFrame, output: Path) -> None:
    """Make a readable, live-presentation companion to the full 28-person atlas."""
    selected = flagged.groupby("user_id")[PROBABILITY].min().sort_values().head(4).index.tolist()
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 7.6), sharey=True, constrained_layout=True)
    for axis, user in zip(axes.flat, selected, strict=False):
        values = probability.loc[probability["user_id"].eq(user)].sort_values("alsfrs_instance")
        flagged_values = values.loc[values[PROBABILITY].le(.10)]
        axis.plot(values["alsfrs_instance"], values[PROBABILITY], color="#2A6F97", linewidth=2, marker="o")
        axis.scatter(flagged_values["alsfrs_instance"], flagged_values[PROBABILITY], color="#BB3E03", s=52, zorder=3)
        axis.axhline(.10, color="#777777", linestyle=":", linewidth=.9, label="p = .10")
        axis.axhline(.05, color="#777777", linestyle="--", linewidth=.9, label="p = .05")
        axis.set_ylim(-.02, 1.02)
        axis.set_title(f"{user} | {values['platform'].iloc[0]} | {len(values)} timed instances", fontsize=11)
        axis.set_xlabel("Completed ALSFRS-R instance")
        axis.set_ylabel("Lower-tail CDF probability")
    axes[0, 1].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Direct CDF probability trajectories: four lowest-probability participants", fontsize=16)
    fig.savefig(output / "selected_cdf_probability_trajectories_p_le_010.png", dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probabilities", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--threshold", type=float, default=.10)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    probability = pd.read_csv(args.probabilities)
    flagged, participants = write_rosters(probability, args.threshold, output)
    save_cdf_trajectory_atlas(probability, flagged, output)
    save_case_summary_figure(probability, flagged, participants, output)
    save_selected_cdf_trajectories(probability, flagged, output)
    summary = {
        "threshold": args.threshold,
        "flagged_instances": int(len(flagged)),
        "flagged_participants": int(participants["user_id"].nunique()),
        "interpretation": "Lower-tail CDF values measure unusual fast timing under the fitted reference model. They are not probabilities of speeding through or invalid responding.",
    }
    (output / "case_audit_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
