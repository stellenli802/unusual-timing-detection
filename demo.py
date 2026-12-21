"""Run the two participant-level screens on generated standardized epoch timings."""
import csv
import sys
import numpy as np
from full_study_timing_shifts import path, reference_cutoff

def scores(epochs):
    target = epochs[6:] - np.median(epochs[:6])
    return -target.min(), path(target, minimum=3, cap=3.)['score']

def main():
    rng = np.random.default_rng(515106)
    calibration = np.array([scores(rng.normal(size=18)) for _ in range(40)])
    ft, _ = reference_cutoff(calibration[:, 0])
    _, cp = reference_cutoff(calibration[:, 1])
    writer = csv.writer(sys.stdout)
    writer.writerow(['scenario','fast_tail_score','change_point_score','fast_tail_flag','change_point_flag'])
    base = rng.normal(size=18)
    for scenario in ['no change','one fast epoch','sustained speeding']:
        epochs = base.copy()
        if scenario == 'one fast epoch':
            epochs[12] -= 10
        elif scenario == 'sustained speeding':
            epochs[12:] -= 2
        fast, change = scores(epochs)
        writer.writerow([scenario,round(fast,6),round(change,6),fast>ft,change>cp+1e-10])

if __name__ == '__main__':
    main()
