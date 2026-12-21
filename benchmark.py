"""Frozen EXP051 synthetic benchmark. Run with a new output directory."""
import argparse,json,signal,time
from pathlib import Path
import numpy as np
import pandas as pd
from full_study_timing_shifts import path,select
METHODS=["fast_tail","single_change","robust_multiple"]

def statistics(r, scale, min_segment=3):
    """Positive contrast = faster after boundary; zero-based array, 1-based onset."""
    if scale <= 0 or r.ndim != 2:
        raise ValueError("Positive scale and person x visit matrix required")
    n, length = r.shape
    observed = np.isfinite(r)
    values = np.where(observed, r, 0.)
    counts = np.cumsum(observed, axis=1)[:, :-1]
    after_counts = observed.sum(axis=1)[:, None]-counts
    sums = np.cumsum(values, axis=1)[:, :-1]
    after_sums = values.sum(axis=1)[:, None]-sums
    valid = (counts >= min_segment) & (after_counts >= min_segment)
    eligible = valid.any(axis=1)
    nl, nr = np.maximum(counts, 1), np.maximum(after_counts, 1)
    contrast = (sums/nl-after_sums/nr)/(scale*np.sqrt(1/nl+1/nr))
    contrast = np.where(valid, contrast, -np.inf)
    point = contrast.argmax(axis=1)+2
    cp = contrast.max(axis=1)
    threshold = np.max(np.where(observed, -r/scale, -np.inf), axis=1)
    cp[~eligible] = np.nan
    threshold[~eligible] = np.nan
    point[~eligible] = -1
    return {"threshold": threshold, "change_point": cp}, point, eligible

def cutoff(scores,alpha=.05):
 scores=np.sort(np.asarray(scores,float));rank=int(np.ceil((len(scores)+1)*(1-alpha)))
 return float(scores[rank-1]) if 0<rank<=len(scores) else np.nan

def score(prior,target,scale=1.):
 prior=np.asarray(prior,float);r=np.asarray(target,float)-np.median(prior)
 if len(prior)!=6 or len(r)<6 or scale<=0:raise ValueError('Requires6 priors,>=6 targets,positive scale')
 ss,onset,valid=statistics(r[None,:],scale,3);assert valid[0]
 multi=path(r/scale,3)
 return dict(fast_tail=float(ss['threshold'][0]),single_change=float(ss['change_point'][0]),robust_multiple=multi['score']),int(onset[0])-1,multi

def simulation(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);rng=np.random.default_rng(515106);start=time.monotonic();signal.alarm(1200);rows=[];cuts=[]
 for n in [12,42]:
  cal_prior=rng.normal(size=(400,6));cal_target=rng.normal(size=(400,n));cal_scores={m:[] for m in METHODS}
  for a,b in zip(cal_prior,cal_target):
   scores,_,_=score(a,b)
   for m in METHODS:cal_scores[m].append(scores[m])
  thresholds={m:cutoff(cal_scores[m]) for m in METHODS};thresholds['robust_multiple']=max(thresholds['robust_multiple'],3+1e-9)
  cuts.extend(dict(n=n,method=m,threshold=thresholds[m]) for m in METHODS)
  cases=['null','slow_spike','fast_spike','sustained_fast','sustained_slow','temporary_slow','temporary_fast','weak_temporary_fast','reset_omitted','reset_oracle','ar_null','ar_temporary_fast']
  for name in cases:
   prior=rng.normal(size=(300,6));noise=rng.normal(size=(300,n));targets=noise.copy();truth=[]
   if name.startswith('ar_'):
    # Same stationary AR law across prior and target, including the junction.
    allnoise=rng.normal(size=(300,n+6));series=allnoise.copy()
    for j in range(1,n+6):series[:,j]=.7*series[:,j-1]+np.sqrt(1-.7**2)*allnoise[:,j]
    prior=series[:,:6];targets=series[:,6:]
   if name in ['slow_spike','fast_spike']:targets[:,n//2]+=10 if name=='slow_spike' else -10
   if name in ['sustained_fast','sustained_slow']:
    targets[:,n//2:]+= -2 if name=='sustained_fast' else 2;truth=[n//2]
   if name in ['temporary_slow','temporary_fast','weak_temporary_fast','ar_temporary_fast']:
    shift=2 if name=='temporary_slow' else -1 if name=='weak_temporary_fast' else -2
    targets[:,n//3:2*n//3]+=shift;truth=[n//3,2*n//3]
   if name=='reset_omitted':targets+=2*np.exp(-(np.arange(n)%14)/3)
   for rep,(pr,tar) in enumerate(zip(prior,targets)):
    scores,onset,multi=score(pr,tar)
    for method in METHODS:
     flag=scores[method]>thresholds[method]+1e-10
     locations=[onset] if method=='single_change' and flag else [s['end'] for s in select(multi,thresholds[method])[:-1]] if method=='robust_multiple' else []
     hit=all(any(abs(t-l)<=2 for l in locations) for t in truth) if truth and method!='fast_tail' else np.nan
     # Require distinct locations when counting recovery of multiple boundaries.
     if len(truth)==2 and method!='fast_tail':hit=bool(len(locations)>=2 and any(abs(truth[0]-a)<=2 and abs(truth[1]-b)<=2 for a in locations for b in locations if a!=b))
     rows.append(dict(n=n,scenario=name,replicate=rep,method=method,flag=flag,score=scores[method],threshold=thresholds[method],localized_all_boundaries=hit,reported_boundaries=len(locations),true_boundaries=len(truth)))
   print(f'n={n} {name}: all3 methods on300 paired sequences; elapsed={time.monotonic()-start:.1f}s',flush=True)
 data=pd.DataFrame(rows);summary=data.groupby(['n','scenario','method']).agg(sequences=('flag','size'),flag_rate=('flag','mean'),all_boundaries_within2=('localized_all_boundaries','mean'),mean_reported_boundaries=('reported_boundaries','mean')).reset_index();summary['mc_se']=np.sqrt(summary.flag_rate*(1-summary.flag_rate)/summary.sequences)
 data.to_csv(out/'replicates.csv',index=False);summary.to_csv(out/'summary.csv',index=False);pd.DataFrame(cuts).to_csv(out/'calibration.csv',index=False)
 paired=[]
 for (n,scenario),g in data.groupby(['n','scenario']):
  wide=g.pivot(index='replicate',columns='method',values='flag').astype(float)
  for other in ['fast_tail','single_change']:
   d=wide.robust_multiple-wide[other];paired.append(dict(n=n,scenario=scenario,comparison='robust_multiple minus '+other,difference=float(d.mean()),paired_mc_se=float(d.std(ddof=1)/np.sqrt(len(d)))))
 pd.DataFrame(paired).to_csv(out/'paired_differences.csv',index=False)
 (out/'config.json').write_text(json.dumps(dict(seed=515106,n=[12,42],prior=6,calibration=400,evaluation=300,minimum=3,cap=3,alpha=.05,scale=1,elapsed_seconds=time.monotonic()-start),indent=2));(out/'frozen_source.py').write_text(Path(__file__).read_text());signal.alarm(0)
 print('matched simulation complete',flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory")
    simulation(parser.parse_args().output_directory)
