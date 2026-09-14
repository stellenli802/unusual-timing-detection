# Beiwe survey quality workflow

`beiwe_quality` is a first generalizable package layer for survey-data quality review. It is organized for analysts rather than for a single SMART study:

1. **EDA** — participant, instance, item, and timing coverage summaries.
2. **Data checks** — configured completeness rules, missing/non-positive timings, and an instance-level audit table.
3. **Timing screen** — participant baseline, item effects, repeated-instance learning, then an instance-level lower-tail CDF probability.
4. **Case audit inputs** — flagged instance and participant rosters for review; the probability is not a validity label.

## Canonical input contract

The CLI consumes one item-level CSV. Map source columns in the JSON configuration to:

- `instance_id`: one survey submission;
- `participant_id`;
- `question_id`;
- `duration_seconds`;
- optionally `instance_time`, `instance_number`, and `platform`.

If a validated study-specific model already supplies an item-level residual,
map it to optional `reference_residual`. The package will preserve that model
and perform only the reusable instance aggregation, CDF calibration, and audit
steps. Otherwise, it uses its portable participant + item + learning OLS
fallback.

This boundary is deliberate: Beiwe studies can differ in export layout, survey IDs, historical form versions, branch logic, and timing telemetry. A study-specific importer should first convert raw exports to this canonical table, then the reusable checks/model can run unchanged.

## Run the SMART 2.0 example

```bash
python -m beiwe_quality.cli run --config configs/smart2_alsfrs_canonical_quality.json
```

The output directory contains separate CSVs for EDA, data checks, complete-instance eligibility, model items, CDF probabilities, and the flagged instance/participant rosters.

## What is needed to onboard a new Beiwe study

1. Survey ID(s) and historical form/version IDs.
2. Question metadata, including informational versus answerable items.
3. Required items and conditional/branch rules for each form version.
4. The raw answer and timing export locations and column meanings, including the stable submission key.
5. Schedule/trigger metadata, if the study needs expected-visit or burst analysis.

The Beiwe website/configuration export is the most useful source for items 1–3. The raw file layout or a small de-identified sample is needed for item 4. This is the remaining context needed to build a universal raw-export importer; the analysis package itself is now configuration-driven once the canonical table exists.
