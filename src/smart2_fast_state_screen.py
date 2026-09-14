#!/usr/bin/env python3
"""Provisional wave-level fast-state screen for complete SMART 2.0 ALSFRS-R timing.

This is a model-development diagnostic, not a validity classifier.  A robust
active reference model removes stable participant and item timing differences.
The remaining wave-average residual is then fit with a two-state Gaussian HMM:
one lower-mean (candidate fast) state and one higher-mean (candidate active)
state.  State probabilities are conditional on that model and are exported for
case audit and future refinement.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from smart2_active_timing_feasibility import ITEM_POSITION, fit_ols


PALETTE = {"iOS": "#2A6F97", "Android": "#BB3E03"}
FAST = 0
ACTIVE = 1


def design_matrix(data: pd.DataFrame) -> tuple[np.ndarray, list[str], dict[str, str]]:
    """Build the transparent treatment-coded reference-model design matrix."""
    columns: list[np.ndarray] = [np.ones(len(data), dtype=float)]
    names = ["intercept"]
    references: dict[str, str] = {}
    for variable, prefix in [("user_id", "participant"), ("question_id", "question")]:
        values = data[variable].astype(str)
        categories = sorted(values.unique())
        references[variable] = categories[0]
        for category in categories[1:]:
            columns.append((values.to_numpy() == category).astype(float))
            names.append(f"{prefix}[{category}]")
    columns.append(np.log2(data["alsfrs_instance"].to_numpy(dtype=float)))
    names.append("log2_alsfrs_instance")
    return np.column_stack(columns), names, references


def fit_huber_reference(data: pd.DataFrame, max_iter: int = 100, tuning: float = 1.345) -> dict[str, object]:
    """Fit an item-level active reference with Huber IRLS.

    Long interruptions should not pull the expected active duration upward.  The
    model is deliberately simple and transparent: participant + item + repeated
    instance, with no use of a future fast-state label.
    """
    x, names, references = design_matrix(data)
    y = data["log10_duration"].to_numpy(dtype=float)
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    for _ in range(max_iter):
        residual = y - x @ beta
        scale = max(1.4826 * np.median(np.abs(residual - np.median(residual))), 1e-4)
        weights = np.minimum(1.0, tuning * scale / np.maximum(np.abs(residual), 1e-12))
        weighted_x = x * np.sqrt(weights)[:, None]
        weighted_y = y * np.sqrt(weights)
        updated, *_ = np.linalg.lstsq(weighted_x, weighted_y, rcond=None)
        if np.max(np.abs(updated - beta)) < 1e-9:
            beta = updated
            break
        beta = updated
    predicted = x @ beta
    residual = y - predicted
    return {
        "predicted": predicted,
        "residual": residual,
        "coefficients": pd.DataFrame({"term": names, "estimate_log10_seconds": beta}),
        "references": references,
        "robust_scale": float(1.4826 * np.median(np.abs(residual - np.median(residual)))),
    }


def normal_logpdf(values: np.ndarray, means: np.ndarray, sigmas: np.ndarray) -> np.ndarray:
    """Return log emission probabilities, with platform-specific SDs."""
    result = np.empty((len(values), 2), dtype=float)
    for state in (FAST, ACTIVE):
        result[:, state] = -0.5 * ((values - means[state]) / sigmas) ** 2 - np.log(sigmas) - 0.5 * np.log(2 * np.pi)
    return result


def forward_backward(log_emission: np.ndarray, starts: list[np.ndarray], initial: np.ndarray, transition: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Run scaled forward-backward for independent participant sequences."""
    gamma = np.zeros_like(log_emission)
    expected_transitions = np.zeros((2, 2), dtype=float)
    total_loglik = 0.0
    log_initial = np.log(np.clip(initial, 1e-12, 1.0))
    log_transition = np.log(np.clip(transition, 1e-12, 1.0))
    for indices in starts:
        emissions = log_emission[indices]
        n = len(indices)
        alpha = np.empty((n, 2), dtype=float)
        alpha[0] = log_initial + emissions[0]
        for row in range(1, n):
            alpha[row] = emissions[row] + np.logaddexp.reduce(alpha[row - 1][:, None] + log_transition, axis=0)
        loglik = np.logaddexp.reduce(alpha[-1])
        beta = np.zeros((n, 2), dtype=float)
        for row in range(n - 2, -1, -1):
            beta[row] = np.logaddexp.reduce(log_transition + emissions[row + 1][None, :] + beta[row + 1][None, :], axis=1)
        local_gamma = np.exp(alpha + beta - loglik)
        gamma[indices] = local_gamma
        for row in range(n - 1):
            local_xi = np.exp(alpha[row][:, None] + log_transition + emissions[row + 1][None, :] + beta[row + 1][None, :] - loglik)
            expected_transitions += local_xi
        total_loglik += float(loglik)
    return gamma, expected_transitions, total_loglik


def fit_two_state_hmm(wave: pd.DataFrame, platform_specific_variance: bool, max_iter: int = 250) -> dict[str, object]:
    """Fit a small platform-aware HMM to ordered wave-average residuals by EM."""
    ordered = wave.sort_values(["user_id", "alsfrs_instance", "wave_id"]).reset_index(drop=True).copy()
    platforms = sorted(ordered["platform"].unique())
    platform_index = {platform: index for index, platform in enumerate(platforms)}
    ordered["platform_index"] = ordered["platform"].map(platform_index).astype(int)
    values = ordered["wave_mean_calibrated_residual"].to_numpy(float)
    codes = ordered["platform_index"].to_numpy(int)
    starts = [group.index.to_numpy() for _, group in ordered.groupby("user_id", sort=False)]
    n_platforms = len(platforms)

    initializations = [
        (np.quantile(values, .15), np.quantile(values, .65)),
        (np.quantile(values, .25), np.quantile(values, .75)),
        (np.quantile(values, .05), np.quantile(values, .55)),
    ]
    best: dict[str, object] | None = None
    for fast_start, active_start in initializations:
        means = np.array([fast_start, active_start], dtype=float)
        base_sigma = max(np.std(values), .03)
        sigmas = np.repeat(base_sigma, n_platforms)
        initial = np.array([.12, .88], dtype=float)
        transition = np.array([[.82, .18], [.06, .94]], dtype=float)
        prior_loglik = -np.inf
        for _ in range(max_iter):
            log_emission = normal_logpdf(values, means, sigmas[codes])
            gamma, expected_transitions, loglik = forward_backward(log_emission, starts, initial, transition)
            initial = np.mean([gamma[indices[0]] for indices in starts], axis=0)
            transition = expected_transitions + .5
            transition /= transition.sum(axis=1, keepdims=True)
            for state in (FAST, ACTIVE):
                total_weight = gamma[:, state].sum()
                means[state] = np.sum(gamma[:, state] * values) / total_weight
            if means[FAST] > means[ACTIVE]:
                means = means[::-1]
                gamma = gamma[:, ::-1]
                initial = initial[::-1]
                transition = transition[::-1, ::-1]
            for platform_code in range(n_platforms):
                use = codes == platform_code
                numerator = sum(np.sum(gamma[use, state] * (values[use] - means[state]) ** 2) for state in (FAST, ACTIVE))
                denominator = gamma[use].sum()
                sigmas[platform_code] = max(np.sqrt(numerator / max(denominator, 1e-12)), .015)
            if not platform_specific_variance:
                pooled = np.sqrt(np.sum((sigmas[codes]) ** 2) / len(sigmas[codes]))
                sigmas[:] = max(pooled, .015)
            if abs(loglik - prior_loglik) < 1e-7:
                break
            prior_loglik = loglik
        log_emission = normal_logpdf(values, means, sigmas[codes])
        gamma, expected_transitions, loglik = forward_backward(log_emission, starts, initial, transition)
        candidate = {"ordered": ordered, "gamma": gamma, "loglik": loglik, "means": means, "sigmas": sigmas, "platforms": platforms, "initial": initial, "transition": transition, "expected_transitions": expected_transitions}
        if best is None or candidate["loglik"] > best["loglik"]:
            best = candidate
    assert best is not None
    posterior = best["ordered"][["wave_id", "user_id", "platform", "alsfrs_instance", "wave_mean_calibrated_residual", "n_items"]].copy()
    posterior["p_fast"] = best["gamma"][:, FAST]
    posterior["p_active"] = best["gamma"][:, ACTIVE]
    posterior["most_likely_state"] = np.where(posterior["p_fast"] >= .5, "candidate_fast", "candidate_active")
    best["posterior"] = posterior
    return best


def one_state_loglik(values: np.ndarray, codes: np.ndarray, n_platforms: int) -> tuple[float, float, np.ndarray]:
    """One-state comparison using a shared mean and platform-specific dispersion."""
    mean = float(np.mean(values))
    sigma = np.array([max(np.std(values[codes == code], ddof=0), .015) for code in range(n_platforms)])
    loglik = float(normal_logpdf(values, np.array([mean, mean]), sigma[codes])[:, 0].sum())
    return loglik, mean, sigma


def make_wave_panel(data: pd.DataFrame, robust: bool) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    """Fit a reference model and create one calibrated residual summary per wave."""
    if robust:
        model = fit_huber_reference(data)
        kind = "Huber robust"
    else:
        model = fit_ols(data, include_participant=True, include_platform=False)
        kind = "ordinary least squares"
    item = data.copy()
    item["reference_predicted_log10_duration"] = model["predicted"]
    item["reference_residual"] = model["residual"]
    # Participant effects absorb stable platform differences.  This median calibration
    # prevents a remaining platform offset from being mistaken for a fast state.
    platform_offset = item.groupby("platform")["reference_residual"].median()
    item["platform_residual_offset"] = item["platform"].map(platform_offset)
    item["calibrated_residual"] = item["reference_residual"] - item["platform_residual_offset"]
    wave = item.groupby(["wave_id", "user_id", "platform", "alsfrs_instance"], as_index=False).agg(
        wave_mean_calibrated_residual=("calibrated_residual", "mean"),
        wave_median_calibrated_residual=("calibrated_residual", "median"),
        n_items=("question_id", "nunique"),
    )
    return item, wave, {"model": model, "kind": kind, "platform_offset": platform_offset}


def density_grid(values: np.ndarray, means: np.ndarray, sigmas: np.ndarray, codes: np.ndarray, posterior: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    grid = np.linspace(np.quantile(values, .005) - .08, np.quantile(values, .995) + .08, 300)
    weights = posterior.mean(axis=0)
    average_sigma = np.mean(sigmas[codes])
    components = np.array([weights[state] * np.exp(normal_logpdf(grid, np.array([means[state], means[state]]), np.repeat(average_sigma, len(grid)))[:, 0]) for state in (FAST, ACTIVE)])
    return grid, components[FAST], components[ACTIVE]


def save_figures(output_dir: Path, item: pd.DataFrame, posterior: pd.DataFrame, fitted: dict[str, object], sensitivity: pd.DataFrame) -> dict[str, object]:
    """Save five direct diagnostic figures for the candidate fast-state model."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    merged = item.merge(posterior[["wave_id", "p_fast"]], on="wave_id", how="left", validate="many_to_one")
    means = fitted["means"]
    sigmas = fitted["sigmas"]
    platforms = fitted["platforms"]
    platform_index = {platform: index for index, platform in enumerate(platforms)}
    values = posterior["wave_mean_calibrated_residual"].to_numpy(float)
    codes = posterior["platform"].map(platform_index).to_numpy(int)
    posterior_array = np.column_stack([posterior["p_fast"], posterior["p_active"]])
    separation = float((means[ACTIVE] - means[FAST]) / np.sqrt(np.mean(sigmas**2)))
    grid, fast_density, active_density = density_grid(values, means, sigmas, codes, posterior_array)

    # 1. State separation.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), constrained_layout=True)
    axes[0].hist(values, bins=28, density=True, color="#C9D7DD", edgecolor="white", label="Wave residual")
    axes[0].plot(grid, fast_density, color="#BB3E03", linewidth=2.4, label="Candidate fast component")
    axes[0].plot(grid, active_density, color="#174A63", linewidth=2.4, label="Candidate active component")
    axes[0].axvline(means[FAST], color="#BB3E03", linestyle="--", linewidth=1)
    axes[0].axvline(means[ACTIVE], color="#174A63", linestyle="--", linewidth=1)
    axes[0].set(title="Wave-level residual distribution", xlabel="Calibrated mean residual (log10 seconds)", ylabel="Density")
    axes[0].legend(frameon=False, fontsize=8)
    for platform, group in posterior.groupby("platform"):
        axes[1].scatter(group["wave_mean_calibrated_residual"], group["p_fast"], s=22, alpha=.55, color=PALETTE[platform], label=platform)
    axes[1].axvline(means[FAST], color="#BB3E03", linestyle="--", linewidth=1)
    axes[1].axvline(means[ACTIVE], color="#174A63", linestyle="--", linewidth=1)
    axes[1].set(title="Probability follows residual evidence", xlabel="Calibrated mean residual (log10 seconds)", ylabel="P(candidate fast | model)", ylim=(-.03, 1.03))
    axes[1].legend(frameon=False)
    fig.suptitle(f"Provisional two-state separation (mean separation = {separation:.2f} pooled SD)", fontsize=15)
    fig.savefig(output_dir / "fast_state_distribution_separation.png", dpi=220)
    plt.close(fig)

    # 2. Posterior trajectories: all repeated participants as a heatmap plus four candidates.
    repeated = posterior.groupby("user_id").filter(lambda group: len(group) >= 4)
    order = repeated.groupby("user_id")["p_fast"].max().sort_values(ascending=False).index.tolist()
    max_instance = int(posterior["alsfrs_instance"].max())
    matrix = np.full((len(order), max_instance), np.nan)
    for row, user in enumerate(order):
        group = repeated.loc[repeated["user_id"].eq(user)]
        matrix[row, group["alsfrs_instance"].astype(int).to_numpy() - 1] = group["p_fast"].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.1), constrained_layout=True, gridspec_kw={"width_ratios": [1.08, .92]})
    image = axes[0].imshow(matrix, aspect="auto", interpolation="nearest", cmap="YlOrRd", vmin=0, vmax=1)
    axes[0].set(title="Repeated participants, ordered by maximum P(fast)", xlabel="ALSFRS-R instance", ylabel="Participant (anonymized row)")
    axes[0].set_xticks(np.arange(0, max_instance, 2))
    axes[0].set_xticklabels(np.arange(1, max_instance + 1, 2))
    fig.colorbar(image, ax=axes[0], label="P(candidate fast)")
    candidates = repeated.groupby("user_id")["p_fast"].max().sort_values(ascending=False).head(4).index
    for user in candidates:
        group = posterior.loc[posterior["user_id"].eq(user)].sort_values("alsfrs_instance")
        axes[1].plot(group["alsfrs_instance"], group["p_fast"], marker="o", linewidth=1.7, label=user)
    axes[1].axhline(.5, color="#555555", linewidth=.8, linestyle="--")
    axes[1].set(title="Four highest-evidence candidate trajectories", xlabel="ALSFRS-R instance", ylabel="P(candidate fast)", ylim=(-.03, 1.03))
    axes[1].legend(frameon=False, fontsize=8, title="participant")
    fig.savefig(output_dir / "fast_state_posterior_trajectories.png", dpi=220)
    plt.close(fig)

    # 3. Case audit: high-probability wave beside a personal low-probability comparator.
    eligible = posterior.groupby("user_id").filter(lambda group: len(group) >= 2)
    selected_users = eligible.groupby("user_id")["p_fast"].max().sort_values(ascending=False).head(2).index.tolist()
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True, sharey=True, constrained_layout=True)
    cases: list[dict[str, object]] = []
    for row, user in enumerate(selected_users):
        user_waves = posterior.loc[posterior["user_id"].eq(user)]
        high = user_waves.loc[user_waves["p_fast"].idxmax()]
        low = user_waves.loc[user_waves["p_fast"].idxmin()]
        for col, (label, wave_row) in enumerate([("Highest P(fast)", high), ("Lowest P(fast)", low)]):
            axis = axes[row, col]
            curve = merged.loc[merged["wave_id"].eq(wave_row.wave_id)].copy()
            curve["item_position"] = curve["question_id"].map(ITEM_POSITION)
            curve = curve.dropna(subset=["item_position"]).sort_values("item_position")
            axis.plot(curve["item_position"], curve["calibrated_residual"], marker="o", color=PALETTE[wave_row.platform], linewidth=2)
            axis.axhline(0, color="#555555", linewidth=.8)
            axis.set_title(f"{user} | Inst. {wave_row.alsfrs_instance} | {label}\nP(fast) = {wave_row.p_fast:.2f}", fontsize=10)
            axis.set_xticks(range(1, 14))
            cases.append({"user_id": user, "comparison": label, "wave_id": wave_row.wave_id, "alsfrs_instance": int(wave_row.alsfrs_instance), "p_fast": float(wave_row.p_fast)})
    for axis in axes[:, 0]:
        axis.set_ylabel("Calibrated item residual\n(log10 seconds)")
    for axis in axes[-1, :]:
        axis.set_xlabel("ALSFRS-R item order")
    fig.suptitle("Case audit: item-level evidence within selected waves", fontsize=15)
    fig.savefig(output_dir / "fast_state_case_audit.png", dpi=220)
    plt.close(fig)
    pd.DataFrame(cases).to_csv(output_dir / "fast_state_case_audit_selection.csv", index=False)

    # 4. Transition persistence and posterior state prevalence by instance.
    transition = fitted["transition"]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5), constrained_layout=True)
    heat = axes[0].imshow(transition, cmap="Blues", vmin=0, vmax=1)
    axes[0].set(xticks=[0, 1], yticks=[0, 1], xticklabels=["Fast next", "Active next"], yticklabels=["Fast now", "Active now"], title="Estimated next-wave persistence")
    for i in range(2):
        for j in range(2):
            axes[0].text(j, i, f"{transition[i, j]:.2f}", ha="center", va="center", color="white" if transition[i, j] > .5 else "#222222", fontsize=15, fontweight="bold")
    fig.colorbar(heat, ax=axes[0], label="Transition probability")
    by_instance = posterior.groupby("alsfrs_instance", as_index=False).agg(mean_p_fast=("p_fast", "mean"), n_waves=("wave_id", "nunique"))
    axes[1].plot(by_instance["alsfrs_instance"], by_instance["mean_p_fast"], marker="o", color="#BB3E03", linewidth=2)
    axes[1].set(title="Mean conditional P(fast) by instance", xlabel="ALSFRS-R instance", ylabel="Mean P(candidate fast)", ylim=(0, min(1, max(.15, by_instance["mean_p_fast"].max() * 1.25))))
    for row in by_instance.itertuples(index=False):
        axes[1].annotate(f"n={row.n_waves}", (row.alsfrs_instance, row.mean_p_fast), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=7)
    fig.savefig(output_dir / "fast_state_transitions.png", dpi=220)
    plt.close(fig)

    # 5. Structural sensitivity: alternate specification probability versus main probability.
    alternatives = [column for column in sensitivity.columns if column.startswith("p_fast_") and column != "p_fast_main"]
    fig, axes = plt.subplots(1, len(alternatives), figsize=(6.1 * len(alternatives), 4.8), constrained_layout=True)
    if len(alternatives) == 1:
        axes = [axes]
    for axis, column in zip(axes, alternatives, strict=True):
        for platform, group in sensitivity.groupby("platform"):
            axis.scatter(group["p_fast_main"], group[column], color=PALETTE[platform], alpha=.52, s=20, label=platform)
        correlation = sensitivity[["p_fast_main", column]].corr().iloc[0, 1]
        axis.plot([0, 1], [0, 1], color="#555555", linewidth=.8, linestyle="--")
        axis.set(title=f"{column.replace('p_fast_', '').replace('_', ' ')}\nr = {correlation:.2f}", xlabel="Main model P(fast)", ylabel="Alternative P(fast)", xlim=(-.03, 1.03), ylim=(-.03, 1.03))
        axis.legend(frameon=False)
    fig.savefig(output_dir / "fast_state_sensitivity.png", dpi=220)
    plt.close(fig)
    return {"separation_pooled_sd": separation, "selected_case_users": selected_users}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(args.panel)
    data = data.loc[data["response_duration_seconds"].gt(0)].copy()
    data["log10_duration"] = np.log10(data["response_duration_seconds"])
    main_item, main_wave, reference = make_wave_panel(data, robust=True)
    main_fit = fit_two_state_hmm(main_wave, platform_specific_variance=True)
    posterior = main_fit["posterior"].copy()
    posterior.to_csv(output_dir / "fast_state_wave_probabilities.csv", index=False)
    main_item.to_csv(output_dir / "fast_state_item_reference_panel.csv", index=False)
    reference["model"]["coefficients"].to_csv(output_dir / "fast_state_robust_reference_coefficients.csv", index=False)

    # Two intentionally limited sensitivity checks: platform-specific vs pooled
    # emission variance, and robust vs OLS active reference.
    pooled_fit = fit_two_state_hmm(main_wave, platform_specific_variance=False)
    _, ols_wave, _ = make_wave_panel(data, robust=False)
    ols_fit = fit_two_state_hmm(ols_wave, platform_specific_variance=True)
    sensitivity = posterior[["wave_id", "user_id", "platform", "alsfrs_instance", "p_fast"]].rename(columns={"p_fast": "p_fast_main"})
    sensitivity = sensitivity.merge(pooled_fit["posterior"][["wave_id", "p_fast"]].rename(columns={"p_fast": "p_fast_pooled_variance"}), on="wave_id", validate="one_to_one")
    sensitivity = sensitivity.merge(ols_fit["posterior"][["wave_id", "p_fast"]].rename(columns={"p_fast": "p_fast_ols_reference"}), on="wave_id", validate="one_to_one")
    sensitivity.to_csv(output_dir / "fast_state_sensitivity_probabilities.csv", index=False)

    figure_summary = save_figures(output_dir, main_item, posterior, main_fit, sensitivity)
    values = main_fit["ordered"]["wave_mean_calibrated_residual"].to_numpy(float)
    codes = main_fit["ordered"]["platform_index"].to_numpy(int)
    one_loglik, one_mean, one_sigma = one_state_loglik(values, codes, len(main_fit["platforms"]))
    n = len(values)
    one_bic = -2 * one_loglik + 3 * np.log(n)
    two_bic = -2 * main_fit["loglik"] + 7 * np.log(n)
    model_comparison = pd.DataFrame([
        {"model": "one-state Gaussian wave residual", "log_likelihood": one_loglik, "n_parameters": 3, "bic": one_bic},
        {"model": "two-state HMM candidate-fast screen", "log_likelihood": main_fit["loglik"], "n_parameters": 7, "bic": two_bic},
    ])
    model_comparison.to_csv(output_dir / "fast_state_model_comparison.csv", index=False)
    transition_table = pd.DataFrame(main_fit["transition"], index=["fast_now", "active_now"], columns=["fast_next", "active_next"])
    transition_table.to_csv(output_dir / "fast_state_transition_matrix.csv")
    parameter_rows = [
        {"parameter": "fast_state_mean_log10_seconds", "value": float(main_fit["means"][FAST])},
        {"parameter": "active_state_mean_log10_seconds", "value": float(main_fit["means"][ACTIVE])},
        {"parameter": "mean_separation_pooled_sd", "value": figure_summary["separation_pooled_sd"]},
        {"parameter": "two_minus_one_state_BIC", "value": float(two_bic - one_bic)},
        {"parameter": "waves_with_P_fast_ge_0.80", "value": int((posterior["p_fast"] >= .8).sum())},
        {"parameter": "participants_with_any_P_fast_ge_0.80", "value": int(posterior.loc[posterior["p_fast"] >= .8, "user_id"].nunique())},
    ]
    for platform, sigma in zip(main_fit["platforms"], main_fit["sigmas"], strict=True):
        parameter_rows.append({"parameter": f"emission_sd_{platform}_log10_seconds", "value": float(sigma)})
    pd.DataFrame(parameter_rows).to_csv(output_dir / "fast_state_model_parameters.csv", index=False)
    summary = {
        "analysis_type": "Provisional two-state wave HMM screen; probabilities are conditional model outputs, not validity labels.",
        "reference_model": "Huber robust log10-duration model with participant, item, and log2(instance) effects; residuals median-calibrated by platform.",
        "n_complete_timed_waves": int(len(posterior)),
        "n_participants": int(posterior["user_id"].nunique()),
        "candidate_fast_mean_log10_seconds": float(main_fit["means"][FAST]),
        "candidate_active_mean_log10_seconds": float(main_fit["means"][ACTIVE]),
        "mean_separation_pooled_sd": figure_summary["separation_pooled_sd"],
        "two_minus_one_state_BIC": float(two_bic - one_bic),
        "candidate_fast_probability_ge_0_80_waves": int((posterior["p_fast"] >= .8).sum()),
        "candidate_fast_probability_ge_0_80_participants": int(posterior.loc[posterior["p_fast"] >= .8, "user_id"].nunique()),
        "caution": "A two-state model is only useful if state separation and sensitivity are adequate. It cannot by itself establish that fast timing is invalid or passive responding.",
    }
    (output_dir / "fast_state_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
