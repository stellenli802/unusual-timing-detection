# Multi-study Beiwe download workspace

This folder isolates configuration exports, raw survey data, and Forest survey-stat outputs for studies selected from the Beiwe Data Access website.

## Per-study layout

```text
studies/<study_slug>/
  manifest.json
  config/
    study_settings.json
    interventions.json
    survey_edits_history.json
  raw_data/
  survey_output/
  logs/
```

Only `survey_answers` and `survey_timings` are downloaded. GPS and communication summaries are intentionally out of scope.

## Batch manifest

`manifests/studies.csv` records the human-readable study name, Beiwe study ID, timezone, date range, and run status. It is the audit record for every download.

## Current status

The workspace is prepared, but no study configuration or participant data has been downloaded yet. The selected five study IDs must be obtained from the authenticated Beiwe browser session before a download can begin.
