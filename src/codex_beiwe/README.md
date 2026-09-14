# Beiwe multi-study survey processing

`process_survey_eda.py` is the first reusable survey-quality module for this
workspace. It processes every study under `studies/` that has:

- `config/study_settings.json`
- `config/survey_edits_history.json`
- downloaded raw `survey_answers` files under `raw_data/`

Run it from `src/` with the project analysis environment:

```bash
MPLCONFIGDIR=/tmp/codex_beiwe_mpl \
  /Users/stellenshun.li/miniforge3/envs/bst261/bin/python \
  codex_beiwe/process_survey_eda.py
```

The script defines **one raw answer CSV as one survey instance**. It does not
infer submissions from Forest's question-level summary rows. For each observed
survey it matches settings/history by survey ID, response time, and question
IDs, then derives expected displayed and expected required questions:

- `complete`: every expected required question has a nonblank answer;
- `incomplete`: one or more expected required questions are unanswered;
- `indeterminate_requiredness`: a displayed question has no explicit
  `required` flag and no validated override;
- `unresolved_branch`: `display_if` cannot be evaluated for the instance;
- `branch_inconsistency` or `config_mismatch`: answered questions conflict with
  the selected configuration version.

Requiredness is three-state: explicit `true`, explicit `false`, or missing. A
missing flag is never silently interpreted as optional or required. An optional
`config/survey_rules.json` (or `--survey-rules` command-line file) can supply a
researcher-validated policy for a survey while leaving Beiwe's `display_if`
logic authoritative.

Informational screens are not treated as questions to answer, even if a raw
file retains an empty row for one. Free-response and slider items are treated
as response-bearing questions.

For every processed study the script writes `processing_output/`:

- `survey_inventory.csv` — survey-level counts of answer rows, participants,
  instances, observed questions, timing files, and completion labels;
- `survey_configuration_rules.csv` — configuration audit with `is_answerable`,
  `is_conditional`, and raw `display_if` logic;
- `raw_answer_item_panel.csv` — one raw question row per instance, with
  `has_answer` for downstream audit/timing modules;
- `instance_completeness_audit.csv` — one answer file per row, including its
  exact displayed/required/observed question sets, configuration version,
  classification, provenance, and reason;
- `participant_survey_summary.csv` — complete, incomplete, and indeterminate
  instance counts for each participant and survey;
- `survey_timing_inventory.csv`, `basic_survey_eda.png`, and
  `processing_summary.json`.

The outputs are intentionally conservative. A historical form mismatch or
missing requiredness remains unresolved rather than being silently classified.
