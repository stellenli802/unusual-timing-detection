# Beiwe Quality

`beiwe_quality` is a configuration-driven, study-agnostic screening package
for item-level survey timing data. It is deliberately modular:

1. **Data checks** validate the canonical table and assess answer/timing
   completeness.
2. **Basic EDA** reports participant, instance, item, and timing coverage.
3. **Timing screen** fits a one-state participant + item + exposure reference
   model and converts each instance's mean residual to a lower-tail CDF.
4. **Case audit** lists each lower-tail instance, participant, raw-file context,
   and item-level evidence for review.

Run:

```bash
python -m beiwe_quality run --config path/to/study_quality.json
```

The required canonical fields are `instance_id`, `participant_id`,
`question_id`, and `duration_seconds`. Map a study's input columns in the JSON
configuration. Optional fields (`instance_number`, `instance_time`, `platform`,
and raw file identifiers) are retained in case-review tables.

When a configuration-aware answer audit has already been generated, set
`completeness_audit_csv` in the run configuration. The timing pipeline will use
only rows whose upstream `completion_status` is `complete`; indeterminate or
configuration-mismatched responses are retained in data-check outputs and are
not silently promoted into the timing model.

The CDF is `P(reference timing <= observed timing)` after the fitted model has
accounted for participant baseline, question, and repeat exposure. It is a
ranking/screening quantity—not a probability that a participant was inattentive
or that their response is invalid.
