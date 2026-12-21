# Screening repeated survey times
Use the notebook to screen repeated Beiwe survey timings, or run the synthetic demo without study data. Fast-tail scores the fastest target epoch relative to the median of six prior epochs. The robust multiple change-point method scores the improvement from dividing the target sequence into segments. Larger scores provide a reason to review a participant's timing. They do not identify response validity.

## Run
Use Python 3.12 on macOS or Linux. The benchmark uses POSIX timers. Create a fresh environment:
```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
python benchmark.py benchmark_output
```
The demo takes seconds and prints expected rows recorded in example_output.csv. The benchmark requires a new output directory and produces summary.csv (flag rates), calibration.csv, paired comparisons, and synthetic replicate-level results. It uses seed 515106, six prior epochs, 12 or 42 target epochs, 400 null calibration participants and 300 evaluation participants per scenario. It includes the historical single-change comparator. benchmark.py retains the scoring and simulation functions from the specified-pattern EXP051 benchmark. Some thesis table rows came from a separate study-informed simulation. This benchmark reproduces its own frozen results.

## Analysis workflow

Open `Thesis_pipeline.ipynb` with `jupyter lab` from the repository root. Fill in the first code cell with your Beiwe settings, intervention dates, survey history, export roots and survey ID. Use an authorized export restricted to the intended population and period. Both export roots should contain participant folders with `survey_answers/<survey_id>/` or `survey_timings/<survey_id>/`. Review the schedule assumptions in Section 1 before interpreting results.

Run all cells to write the dashboard and analysis files under `private/runs/`. Keep these files and executed notebook copies private. The tracked notebook must have cleared outputs and placeholder paths before sharing.

```text
Thesis_pipeline.ipynb
│
├── Part 1: Reconstruct eligible submissions
│   ├── study_pipeline.py → configure() · survey settings, history and schedule
│   ├── Saved audit → recorded item times and scheduled windows
│   ├── Raw export → prepare() → reconstruct_person() and assign_windows()
│   │   └── codex_beiwe/timing_reconstruction.py → match submissions and time items
│   └── Outputs: visits (in memory), private_audit.csv
│
├── Part 2: Describe survey durations
│   ├── study_pipeline.py → summarize()
│   ├── pandas, NumPy and Matplotlib
│   └── Outputs: duration_summary.csv, duration.png
│
├── Part 3: Fit, calibrate and screen
│   ├── study_pipeline.py → screen()
│   ├── full_study_timing_shifts.py
│   │   ├── fit_reference() and residuals() → adjust timing
│   │   ├── path() → score multiple change-points
│   │   └── reference_cutoff() → calibrate each method
│   └── Output: private_scores.csv
│
├── Part 4: Build the offline dashboard
│   ├── Notebook → render_plot(), timeline(), save_review()
│   ├── full_study_timing_shifts.py → path() and select()
│   └── Outputs: file_counts.csv, participant_review.html
│
└── Part 5: Run the optional synthetic benchmark
    ├── Default → read benchmark_summary.csv
    └── Rerun → benchmark.py
        ├── summary.csv, calibration.csv, replicates.csv
        └── paired_differences.csv, config.json, frozen_source.py
```

Parts 2 and 3 use the eligible submissions from Part 1. Part 4 combines the file counts, duration summaries and screening results. Part 5 runs independently of the study data. Application background logs are used only in a separate sensitivity analysis.

## Input and access
The demo creates all inputs in memory. Rows are simulated participants and columns are sequential epochs. Entries are standardized, learning-adjusted timing values; negative values indicate faster responding. The first six columns provide baseline observations. The demo uses 40 simulated calibration participants for speed. No participant data are distributed.

Reproducing empirical results requires separately authorized access to the SMART and HDYA records, including the study roster, survey definitions, and answer and timing exports. Requests should go to the relevant study custodians. Possession of this code does not grant data access. Exact cohort reconstruction additionally requires the frozen eligibility, linkage, and scheduling definitions. Schedule-conditioned simulations require private development data. This package demonstrates the methods and reproduces the specified-pattern benchmark without those materials.
