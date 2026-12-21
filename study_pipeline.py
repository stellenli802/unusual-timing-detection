"""Single-survey Beiwe analysis for repeated surveys."""
import csv
import json
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
import re
from codex_beiwe.timing_reconstruction import (
    NONANSWER_SENTINELS, read_timing_events, parse_beiwe_filename_timestamp, match_answer_submit_anchors,
    active_intervals, _aggregate_items, _unique_submit_events)
from full_study_timing_shifts import fit_reference, residuals, reference_cutoff, path


def normalized_text(value):
    """Normalize whitespace and exported commas before comparing question text."""
    # Beiwe CSV exports replace embedded commas with semicolons.
    return re.sub(r'\s+', ' ', str(value).replace(',', ';').strip())


def has_answer(value):
    """Check for a recorded response using the shared missing-answer codes."""
    return str(value).strip().upper() not in NONANSWER_SENTINELS


def close_event_adapter(events):
    """Map question dismissal to the interval closing event on a copy."""
    result = events.copy()
    result['raw_event'] = result.event
    result.loc[result.event.eq('dismissing question'), 'event'] = 'unpresent'
    return result


def configure(config, schedule, history, survey_id):
    """Inputs: three Beiwe JSON files and one survey ID.
    Outputs: selected settings, common questions and participant anchor dates.
    Behavior: match current content to history and reject ambiguous schedules.
    """
    settings, dates, archive = [json.loads(Path(f).expanduser().read_text()) for f in (config,schedule,history)]
    if not survey_id or survey_id not in archive or not survey_id.isalnum():
        raise ValueError("Choose a survey ID from the history file: " + ", ".join(archive))
    versions = [v['survey_json'] for v in archive[survey_id] if v['survey_json']]
    matches = [s for s in settings['surveys'] if s['content'] in versions]
    if len(matches)!=1:
        raise ValueError("Expected one settings entry matching this survey history. Check the exports and form versions.")
    survey = matches[0]
    forms = [{q['question_id']:normalized_text(q['question_text']) for q in form
              if q['question_type']!='info_text_box' and q.get('display_if') is None} for form in versions]
    if any(f!=forms[0] for f in forms) or not forms[0]:
        raise ValueError("The unconditional questions vary across forms or are empty. Review the survey versions before pooling.")
    relative = survey.get('relative_timings',[])
    weekly = survey.get('timings',[])
    absolute = survey.get('absolute_timings',[])
    if sum(map(bool,[relative,any(weekly),absolute]))!=1:
        raise ValueError("A single relative, weekly or absolute schedule is required. Mixed and unscheduled forms need review.")
    enrolled = {}
    if relative:
        anchors = {e[0] for e in relative}
        if len(anchors)!=1:
            raise ValueError("Multiple intervention anchors require schedule review.")
        anchor = anchors.pop()
        for person,records in dates.items():
            values = {v[anchor] for v in records.values() if v.get(anchor)}
            if len(values)==1:
                enrolled[person] = next(iter(values))
        if not enrolled:
            raise ValueError("No unique participant dates for "+anchor)
    return dict(survey_id=survey_id,name=survey['name'],core=forms[0],timezone=settings['study_time_zone'],
                relative=relative,weekly=weekly,absolute=absolute,enrolled=enrolled)


def windows(spec, person, times):
    """Inputs: selected survey, participant and answer timestamps.
    Outputs: delivery windows in UTC with scheduled burst numbers.
    Behavior: apply the local schedule and close each window after 24 hours or at the next delivery.
    """
    tz=spec['timezone']
    if spec['relative']:
        if person not in spec['enrolled']:
            return None
        start=pd.Timestamp(spec['enrolled'][person]).normalize()
        slots=[(start+pd.Timedelta(days=int(day)),sec) for _,day,sec in spec['relative']]
    elif spec['absolute']:
        slots=[(pd.Timestamp(year=y,month=m,day=d),sec) for y,m,d,sec in spec['absolute']]
    else:
        if len(spec['weekly'])!=7 or len({tuple(sorted(x)) for x in spec['weekly']})!=1:
            raise ValueError("Unequal weekday schedules require a verified weekday convention.")
        days=pd.DatetimeIndex(times).tz_convert(tz).tz_localize(None).normalize()
        slots=[(day,sec) for day in pd.date_range(days.min()-pd.Timedelta(days=1),days.max()+pd.Timedelta(days=1))
               for sec in spec['weekly'][0]]
    slots=sorted(slots)
    if len(set(slots))!=len(slots):
        raise ValueError("Duplicate scheduled deliveries require review.")
    starts=pd.DatetimeIndex([day+pd.Timedelta(seconds=int(sec)) for day,sec in slots]).tz_localize(tz).tz_convert('UTC')
    days=pd.Series([day for day,_ in slots])
    gaps=days.diff().dt.days
    # Isolated weekly/monthly visits need only a cumulative exposure term.
    bursts=gaps.gt(1).cumsum()+1 if (gaps==1).any() else np.ones(len(days),int)
    result=pd.DataFrame(dict(window=range(len(days)),burst=bursts,delivery_utc=starts))
    result['window_end_utc']=pd.concat([result.delivery_utc+pd.Timedelta(hours=24),result.delivery_utc.shift(-1)],axis=1).min(axis=1)
    return result


def reconstruct_person(anchors, events, expected, survey_id):
    """Reconstruct intervals since the prior submission, up to 12 hours."""
    events = events[events.survey_id.eq(survey_id)].copy()
    submits = _unique_submit_events(events)
    all_rows, item_frames = [], []
    for anchor in anchors[anchors.survey_id.eq(survey_id)].to_dict('records'):
        row = dict(anchor)
        row.update(recorded_answered_seconds=np.nan, n_positive_timed_answers=0,
                   n_censored_intervals=0, timing_platform='', timing_sources='',
                   timing_window_start=pd.NaT, n_intervals=0)
        submit = row['chosen_submit_time']
        if pd.isna(submit):
            all_rows.append(row)
            continue
        start = submit - pd.Timedelta(hours=12)
        previous = submits.loc[submits.event_time.lt(submit), 'event_time']
        if len(previous):
            start = max(start, previous.max())
        bundle = events[events.event_time.gt(start) & events.event_time.le(submit)]
        intervals = active_intervals(close_event_adapter(bundle))
        items = _aggregate_items(intervals, row['instance_id'])
        if len(items):
            items['has_final_answer'] = items.question_id.isin(expected[row['instance_id']])
            items['beiwe_id'] = row['beiwe_id']
            item_frames.append(items)
            answered = items[items.has_final_answer & items.displayed_seconds.gt(0)]
            row['n_positive_timed_answers'] = len(answered)
            row['recorded_answered_seconds'] = float(answered.displayed_seconds.sum())
        row.update(
            n_censored_intervals=int((~intervals.interval_closed).sum()) if len(intervals) else 0,
            timing_platform='|'.join(sorted(bundle.platform.unique())),
            timing_sources='|'.join(sorted(bundle.timing_filepath.unique())),
            timing_window_start=start, n_intervals=len(intervals),
        )
        all_rows.append(row)
    return pd.DataFrame(all_rows), pd.concat(item_frames, ignore_index=True) if item_frames else pd.DataFrame()


def locate_window(t, schedule):
    """Return the scheduled window containing the supplied UTC timestamp."""
    if pd.isna(t): return None
    i=schedule.delivery_utc.searchsorted(t,side='right')-1
    if i<0 or t>=schedule.iloc[i].window_end_utc: return None
    return schedule.iloc[i]


def assign_windows(roster, spec):
    """Assign submissions to windows and count exposures before timing exclusions."""
    assigned=[]
    for person,g in roster.groupby("beiwe_id",sort=True):
        schedule=windows(spec,person,g.submitted_at_utc)
        for row in g.to_dict('records'):
            row.update(window_status='missing_enrollment',window=np.nan,burst=np.nan,
                       scheduled_offset_day=np.nan,delivery_utc=pd.NaT,
                       window_end_utc=pd.NaT,burst_end_utc=pd.NaT)
            if schedule is not None:
                answer=pd.to_datetime(row['submitted_at_utc'],utc=True)
                submit=pd.to_datetime(row['chosen_submit_time'],utc=True)
                chosen=locate_window(submit if pd.notna(submit) else answer,schedule)
                answer_window=locate_window(answer,schedule)
                row['window_status']='outside_survey_window'
                if chosen is not None:
                    row.update(chosen.to_dict());row['window_status']='in_window'
                if pd.notna(submit):
                    a=None if answer_window is None else int(answer_window.window)
                    b=None if chosen is None else int(chosen.window)
                    if a!=b: row['window_status']='ambiguous_boundary'
            assigned.append(row)
    a=pd.DataFrame(assigned)
    a['submissions_in_window']=0
    inside=a.window_status.eq('in_window')
    a.loc[inside,'submissions_in_window']=a[inside].groupby(['beiwe_id','window']).instance_id.transform('size')
    a['double_window']=a.submissions_in_window.gt(1)
    a['valid_exposure_submission']=(a.window_status.eq('in_window') & ~a.double_window &
        a.submit_anchor_status.eq('matched_submit_event') & a.duplicate_question_rows.eq(0))
    # Exposure counts precede core-item timing selection; missing timing does
    # not erase a uniquely anchored submitted survey from exposure history.
    valid=a[a.valid_exposure_submission].sort_values(['beiwe_id','chosen_submit_time'])
    a['overall_order']=np.nan;a['within_burst_order']=np.nan;a['first_observed_in_burst']=False
    a.loc[valid.index,'overall_order']=valid.groupby('beiwe_id').cumcount()+1
    a.loc[valid.index,'within_burst_order']=valid.groupby(['beiwe_id','burst']).cumcount()+1
    a.loc[valid.index,'first_observed_in_burst']=a.loc[valid.index,'within_burst_order'].eq(1)
    a['previous_submission_gap_days']=np.nan
    times=pd.to_datetime(valid.chosen_submit_time,utc=True)
    a.loc[valid.index,'previous_submission_gap_days']=times.groupby(valid.beiwe_id).diff().dt.total_seconds()/86400
    return a


def prepare(spec, answer_root, timing_root, run):
    """Inputs: survey metadata, two Beiwe export roots and private output directory.
    Outputs: eligible submissions, per-answer audit and selected survey file counts.
    Behavior: reconstruct only the requested survey, retaining reasons for missing timing.
    """
    sid=spec['survey_id']
    core=set(spec['core'])
    roots=[Path(x).expanduser().resolve(strict=True) for x in (answer_root,timing_root)]
    paths=sorted(roots[0].glob(f'*/survey_answers/{sid}/*.csv'))
    timing_count=sum(1 for _ in roots[1].glob(f'*/survey_timings/{sid}/*.csv'))
    if not paths or not timing_count:
        raise ValueError("Check the export roots and survey ID. Expected participant/survey_answers or survey_timings/survey_id/*.csv.")
    records=[]
    expected={}
    for file in paths:
        with file.open(encoding='utf-8-sig') as handle:
            rows=list(csv.DictReader(handle))
        iid=str(file.relative_to(roots[0]))
        ids=[r['question id'] for r in rows]
        expected[iid]={r['question id'] for r in rows if has_answer(r['answer'])}
        stamp=parse_beiwe_filename_timestamp(file)
        if pd.isna(stamp):
            raise ValueError("Unrecognized answer timestamp. Check Beiwe filenames.")
        mismatch=any(normalized_text(r['question text'])!=spec['core'][r['question id']] for r in rows if r['question id'] in core)
        records.append(dict(instance_id=iid,beiwe_id=file.parents[2].name,survey_id=sid,
            submitted_at_utc=stamp,duplicate_question_rows=len(ids)-len(set(ids)),
            core_complete=core<=expected[iid],content_mismatch=mismatch))
    parts=[]
    for number,(person,answers) in enumerate(pd.DataFrame(records).groupby('beiwe_id'),1):
        # Process one participant at a time to bound memory for long studies.
        with TemporaryDirectory(dir=run) as tmp:
            source=roots[1]/person
            if source.is_dir():
                Path(tmp,person).symlink_to(source,target_is_directory=True)
            events,_=read_timing_events(Path(tmp),{sid})
            if not events.empty:
                events['timing_filepath']=events.timing_filepath.map(lambda f:str(Path(f).relative_to(tmp)))
        if events.empty:
            parts.append(answers.assign(submit_anchor_status='missing_timing',chosen_submit_time=pd.NaT,
                                        timing_sources='',core_sum_seconds=np.nan,log_item_seconds=np.nan))
            continue
        anchors=match_answer_submit_anchors(answers,events,tolerance_seconds=5)
        reconstructed,items=reconstruct_person(anchors,events,expected,sid)
        if items.empty:
            reconstructed=reconstructed.assign(core_sum_seconds=np.nan,log_item_seconds=np.nan)
        else:
            data=items[items.question_id.isin(core)&items.displayed_seconds.gt(0)&items.has_final_answer].copy()
            data['log_seconds']=np.log10(data.displayed_seconds)
            totals=data.groupby('instance_id').agg(n=('question_id','nunique'),core_sum_seconds=('displayed_seconds','sum'),
                                                   log_item_seconds=('log_seconds','mean'))
            reconstructed=reconstructed.join(totals[totals.n==len(core)],on='instance_id')
        parts.append(reconstructed)
        if number%25==0:
            print(number,"participants processed",flush=True)
    audit=assign_windows(pd.concat(parts,ignore_index=True),spec)
    audit['eligible']=audit.valid_exposure_submission & audit.core_complete & ~audit.content_mismatch & audit.core_sum_seconds.notna()
    audit.to_csv(run/'private_audit.csv',index=False)
    visits=audit[audit.eligible].sort_values(['beiwe_id','chosen_submit_time']).copy()
    if visits.empty:
        raise ValueError("No eligible submissions. Inspect private_audit.csv for timing, schedule and completion checks.")
    visits['usable_index']=visits.groupby('beiwe_id').cumcount()+1
    return visits,audit,timing_count


def screen(visits,run):
    """Inputs: one study's eligible submissions and output directory.
    Outputs: participant aliases, scores and adjusted trajectories for each design.
    Behavior: rotate development, calibration and evaluation roles at the participant level.
    """
    people=sorted(visits.beiwe_id.unique(),key=lambda p:hashlib.sha256(f"EXP050_full_study_roles_v1|{p}".encode()).hexdigest())
    aliases={p:f"P{i:03}" for i,p in enumerate(people,1)}
    groups={p:i for i,part in enumerate(np.array_split(people,5)) for p in part}
    data=visits.assign(group=visits.beiwe_id.map(groups))
    sizes=data.groupby('beiwe_id').beiwe_id.transform('size')
    model='burst' if data.groupby('beiwe_id').burst.nunique().max()>1 else 'common'
    print("Reference:",model)
    rows=[]
    traces={}
    for fold in range(5):
        cal=(fold-1)%5
        train=data[~data.group.isin([fold,cal]) & sizes.ge(6)]
        batch=data[data.group.isin([fold,cal])].copy()
        if batch.empty:
            continue
        try:
            if train.empty:
                raise ValueError("No eligible development participants")
            ref=fit_reference(train,model)
            batch['z']=residuals(batch,ref)/ref['scale']
        except ValueError as error:
            print("Rotation",fold+1,str(error))
            batch['z']=np.nan
        candidates=[]
        for person,g in batch.groupby('beiwe_id'):
            pid=aliases[person]
            z=g.z.to_numpy()
            held=groups[person]==fold
            if held:
                traces[pid]=(z,g.burst.to_numpy(),g.core_sum_seconds.to_numpy())
            for design,start in [('Full history',0),('Matched target',6)]:
                if len(z)<start+6 or not np.isfinite(z).all():
                    continue
                target=z[6:]-np.median(z[:6]) if start else z
                candidates.append(dict(participant=pid,design=design,held=held,
                    change=path(target)['score'],tail=-target.min() if start else np.nan))
        for row in candidates:
            if not row['held']:
                continue
            calibration=[x for x in candidates if not x['held'] and x['design']==row['design']]
            result=dict(participant=row['participant'],design=row['design'],rotation=fold+1,calibration=len(calibration))
            for method in ['change','tail']:
                if pd.isna(row[method]):
                    continue
                cutoff=reference_cutoff([x[method] for x in calibration])[int(method=='change')]
                result[method+'_score']=row[method]
                result[method+'_cutoff']=cutoff
                result[method+'_flag']=bool(row[method]>cutoff+1e-10) if np.isfinite(cutoff) else None
            rows.append(result)
    columns=['participant','design','rotation','calibration','change_score','change_cutoff','change_flag','tail_score','tail_cutoff','tail_flag']
    scores=pd.DataFrame(rows,columns=columns)
    scores.to_csv(run/'private_scores.csv',index=False)
    return scores,traces,model


def summarize(visits):
    """Inputs: eligible submissions. Outputs: duration statistics in seconds.
    Behavior: resample participants with all their submissions to estimate the mean SE.
    """
    seconds=visits.core_sum_seconds
    clusters=visits.groupby('beiwe_id').core_sum_seconds.agg(['sum','size']).to_numpy()
    rng=np.random.default_rng(20261216)
    means=[]
    if len(clusters)>1:
        for _ in range(2000):
            total,count=clusters[rng.integers(len(clusters),size=len(clusters))].sum(axis=0)
            means.append(total/count)
    return pd.DataFrame([{'Participants':len(clusters),'Submissions':len(seconds),'Mean':seconds.mean(),
        'SD':seconds.std(),'SE of mean':np.std(means,ddof=1) if means else np.nan,
        '25th':seconds.quantile(.25),'Median':seconds.median(),'75th':seconds.quantile(.75)}])
