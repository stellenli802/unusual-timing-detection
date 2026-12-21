"""Exact capped-L1 multiple change segmentation, retrospective and bidirectional.

No behavior labels. Whole-trajectory calibration is external to segmentation.
"""
import math
import numpy as np


def segment_costs(values, cap=3.):
    y=np.asarray(values,float)
    if y.ndim!=1 or not len(y) or not np.isfinite(y).all() or cap<=0:
        raise ValueError('Finite nonempty sequence and positive cap required')
    n=len(y)
    distances=np.minimum(np.abs(y[:,None]-y[None,:]),cap)
    prefix=np.column_stack([np.zeros(n),np.cumsum(distances,axis=1)])
    cost=np.full((n+1,n+1),np.inf);center=np.full_like(cost,np.nan)
    for a in range(n):
        for b in range(a+1,n+1):
            losses=prefix[a:b,b]-prefix[a:b,a]
            best=np.min(losses)
            tied=np.flatnonzero(np.isclose(losses,best,atol=1e-12,rtol=0))
            # Deterministic tie nearest segment median, then earliest candidate.
            q=tied[np.argmin(np.abs(y[a:b][tied]-np.median(y[a:b])))]
            cost[a,b]=best;center[a,b]=y[a+q]
    return cost,center


def path(values, minimum=3, cap=3.):
    y=np.asarray(values,float);n=len(y)
    if not isinstance(minimum,int) or minimum<1 or n<minimum:raise ValueError('Insufficient segment support')
    cost,centers=segment_costs(y,cap);kmax=n//minimum
    dp=np.full((kmax+1,n+1),np.inf);prev=np.full((kmax+1,n+1),-1,int);dp[0,0]=0.
    for k in range(1,kmax+1):
        for end in range(k*minimum,n+1):
            starts=np.arange((k-1)*minimum,end-minimum+1)
            vals=dp[k-1,starts]+cost[starts,end]
            q=int(np.argmin(vals));dp[k,end]=vals[q];prev[k,end]=starts[q]
    costs=dp[1:,n]
    gains=(costs[0]-costs[1:])/np.arange(1,kmax) if kmax>1 else np.array([])
    score=max(0.,float(np.max(gains))) if len(gains) else np.nan
    return dict(values=y,cost=cost,centers=centers,dp=dp,prev=prev,costs=costs,score=score,minimum=minimum,cap=cap)


def select(result, penalty):
    if not np.isfinite(penalty) or penalty<0:raise ValueError('Finite nonnegative penalty required')
    objectives=result['costs']+penalty*np.arange(len(result['costs']))
    best=np.min(objectives);k=int(np.flatnonzero(objectives<=best+1e-10)[0])+1
    end=len(result['values']);segments=[]
    for count in range(k,0,-1):
        start=int(result['prev'][count,end]);assert start>=0
        segments.append(dict(start=start,end=end,center=float(result['centers'][start,end]),cost=float(result['cost'][start,end])))
        end=start
    segments.reverse();assert end==0
    return segments


def reference_cutoff(values, alpha=.05, cap=3.):
    a=np.sort(np.asarray(values,float))
    if not np.isfinite(a).all() or not 0<alpha<1:raise ValueError('Invalid calibration')
    rank=math.ceil((len(a)+1)*(1-alpha))
    cut=float(a[rank-1]) if 0<rank<=len(a) else np.nan
    return cut, max(cut,cap+1e-9) if np.isfinite(cut) else np.nan


def features(frame, model):
    cols=[np.log2(frame.overall_order.to_numpy(float))]
    names=['log2_overall_order']
    if model=='burst':
        cols += [np.log2(frame.within_burst_order.to_numpy(float)),frame.first_observed_in_burst.to_numpy(float)]
        names += ['log2_within_burst_order','first_observed_in_burst']
    elif model!='common':raise ValueError('Unknown reference')
    return np.column_stack(cols),names


def fit_reference(frame, model):
    """Huber IRLS with exact weighted absorption of person fixed intercepts."""
    x,names=features(frame,model);y=frame.log_item_seconds.to_numpy(float)
    people,group=np.unique(frame.beiwe_id.to_numpy(),return_inverse=True);n=len(people)
    def solve(weights):
        sw=np.bincount(group,weights,minlength=n)
        my=np.bincount(group,weights*y,minlength=n)/sw
        mx=np.column_stack([np.bincount(group,weights*x[:,j],minlength=n)/sw for j in range(x.shape[1])])
        xx=x-mx[group];yy=y-my[group]
        a=xx*np.sqrt(weights[:,None]);b=yy*np.sqrt(weights)
        rank=np.linalg.matrix_rank(a)
        if rank!=x.shape[1]:raise ValueError('Rank deficient within-person reference')
        beta=np.linalg.lstsq(a,b,rcond=None)[0];intercept=my-mx@beta
        return beta,intercept,int(rank),float(np.linalg.cond(a))
    weights=np.ones(len(y));beta,intercept,rank,cond=solve(weights);converged=False
    for iteration in range(200):
        residual=y-x@beta-intercept[group]
        scale=max(float(1.4826*np.median(abs(residual-np.median(residual)))),1e-4)
        weights=np.minimum(1,1.345*scale/np.maximum(abs(residual),1e-12))
        new,alpha,rank,cond=solve(weights)
        delta=max(np.max(abs(new-beta)),np.max(abs(alpha-intercept)))
        beta,intercept=new,alpha
        if delta<1e-9:converged=True;break
    if not converged:raise ValueError('Huber reference did not converge')
    residual=y-x@beta-intercept[group]
    scale=max(float(1.4826*np.median(abs(residual-np.median(residual)))),.03)
    return dict(model=model,terms=names,beta=beta.tolist(),scale=scale,converged=True,iterations=iteration+1,rank=rank,parameters=len(beta),condition=cond,training_people=len(people),training_diaries=len(frame),person_intercepts=dict(zip(people,intercept.tolist())))


def residuals(frame, reference):
    x,names=features(frame,reference['model']);assert names==reference['terms']
    # No evaluation-person intercept is estimated or needed for a shift statistic.
    return frame.log_item_seconds.to_numpy(float)-x@np.array(reference['beta'])
