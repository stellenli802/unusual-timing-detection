"""Command-line entry point for the study-agnostic canonical-table workflow."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .checks import canonicalize, data_check_summary, instance_completeness, instance_completeness_from_audit
from .audit import build_case_audit
from .config import load_config
from .eda import survey_eda
from .plots import save_cdf_probability_plot
from .report import write_manifest, write_tables
from .timing import fit_active_timing_model


def run(config_path: str | Path) -> Path:
    config = load_config(config_path)
    base = Path(config["_config_path"]).parent
    input_path = Path(config["input_csv"])
    if not input_path.is_absolute():
        input_path = base / input_path
    output_dir = Path(config.get("output_dir", "quality_output"))
    if not output_dir.is_absolute():
        output_dir = base / output_dir
    data = canonicalize(pd.read_csv(input_path), config["columns"])
    audit_path_value = config.get("completeness_audit_csv")
    if audit_path_value:
        audit_path = Path(audit_path_value)
        if not audit_path.is_absolute():
            audit_path = base / audit_path
        audit = instance_completeness_from_audit(
            data,
            pd.read_csv(audit_path),
            config.get("completeness_audit_columns"),
        )
    else:
        audit = instance_completeness(data, config.get("completeness"))
    complete_ids = set(audit.loc[audit["timing_complete"], "instance_id"])
    panel = data.loc[data["instance_id"].isin(complete_ids)].copy()
    overview, question = survey_eda(data, audit)
    model_items, probabilities, coefficients = fit_active_timing_model(panel)
    tail_threshold = config.get("tail_threshold", .10)
    instances, participants, item_evidence = build_case_audit(panel, model_items, probabilities, tail_threshold)
    flagged = instances.loc[instances["lower_tail_flag"]].copy()
    # Flat outputs retain a simple programmatic interface; numbered folders are
    # a human-facing view of the independent pipeline modules.
    write_tables(output_dir,
        data_checks=data_check_summary(data, audit),
        instance_completeness=audit,
        eda_overview=overview,
        question_summary=question,
        active_model_items=model_items,
        active_model_coefficients=coefficients,
        cdf_probabilities=probabilities,
        flagged_instances=flagged,
        flagged_participants=participants,
    )
    write_tables(output_dir / "01_data_checks", data_checks=data_check_summary(data, audit), instance_completeness=audit)
    write_tables(output_dir / "02_basic_eda", overview=overview, question_summary=question)
    write_tables(output_dir / "03_timing_screen", cdf_probabilities=probabilities, active_model_coefficients=coefficients)
    write_tables(
        output_dir / "04_case_audit",
        lower_tail_instances=flagged,
        lower_tail_participants=participants,
        lower_tail_item_evidence=item_evidence,
    )
    save_cdf_probability_plot(probabilities, tail_threshold, output_dir / "03_timing_screen" / "cdf_probability_fluctuations.png")
    write_manifest(output_dir, {
        "input_csv": str(input_path),
        "completeness_audit_csv": str(audit_path) if audit_path_value else None,
        "complete_timed_instances": int(len(probabilities)),
        "participants": int(probabilities["participant_id"].nunique()),
        "tail_threshold": tail_threshold,
        "flagged_instances": int(len(flagged)),
        "flagged_participants": int(participants["participant_id"].nunique()),
        "interpretation": "CDF values are lower-tail probabilities under the fitted one-state timing reference model, not probabilities of invalid responding.",
    })
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="Run EDA, data checks, and CDF timing screen")
    run_parser.add_argument("--config", required=True)
    args = parser.parse_args()
    if args.command == "run":
        print(run(args.config))


if __name__ == "__main__":
    main()
