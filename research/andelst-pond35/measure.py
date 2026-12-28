"""Measure reference sensitivity in the event directories produced by events.py."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def read_run(directory):
    p = directory / 'obs_water'
    data = (p/'daily34.txt').read_bytes()
    daily = np.loadtxt(p/'daily34.txt')
    steps = np.loadtxt(p/'steps34.txt')
    if daily.shape != (482,480) or steps.shape[1]!=18 or not np.isfinite(steps).all():
        raise ValueError('Incomplete trace')
    if np.max(abs(daily[:,1]-35795-np.arange(482)))>1e-6 or not np.isfinite(daily).all():
        raise ValueError('Daily clock or data error')
    return daily, steps, data.splitlines()


def measure(run, day, cap):
    daily, steps, lines = run
    x = steps[(steps[:,0]>=day-1) & (steps[:,0]<day)]
    delta = daily[day]-daily[day-1]
    if day==366:
        raise ValueError('Annual reset')
    if (x[0,0]!=day-1 or np.min(x[:,1])<=0 or np.max(x[:,1])>cap+1e-12
            or abs(sum(x[:,1])-1)>1e-9 or np.max(abs(np.diff(x[:,0])-x[:-1,1]))>1e-9
            or x[-1,2]!=daily[day,2]):
        raise ValueError(f'Inconsistent time or state on day {day}')
    changes = np.diff(np.r_[daily[day-1,2],x[:,2]])
    j = int(np.argmax(abs(changes)))
    jump = dict(start=x[j,0],duration_s=86400*x[j,1],change_cm=changes[j],
                end_gwl_cm=x[j,2],matrix_change_cm=x[j,3]-(x[j-1,3] if j else daily[day-1,3]),
                qbot_cm_per_day=x[j,9],matrix_exchange_cm_per_day=x[j,12])
    return dict(day=day,previous_sha256=hashlib.sha256(lines[day-1]).hexdigest(),
                count=len(x),max_dt_day=max(x[:,1]),gwl_cm=daily[day,2],time_weighted_step_end_gwl_cm=float(x[:,1]@x[:,2]),
                matrix_cm=daily[day,3],macro_cm=sum(daily[day,4:6]),rain_cm=delta[8],
                bottom_cm=delta[12],drainage_cm=delta[13]+delta[19],
                jumps_above_30_cm=int(sum(abs(changes)>30)),largest_jump=jump)


def results(root, targets):
    reference = read_run(root/'event0')
    prior = (root.parent/'b34/O2fixedwater/obs_water/daily34.txt').read_bytes().splitlines()
    if prior!=reference[2]:
        raise ValueError('Observer changed reference')
    data = {}
    for i in targets:
        changed = read_run(root/f'event{i}')
        if changed[2][:i]!=prior[:i]:
            raise ValueError('History mismatch')
        a = measure(reference,i,.002)
        b = measure(changed,i,.001)
        data[i] = dict(reference=a,limited=b,change={k:b[k]-a[k] for k in
            ('gwl_cm','time_weighted_step_end_gwl_cm','matrix_cm','macro_cm','rain_cm','bottom_cm','drainage_cm')})
    if 410 in targets:
        quarter = read_run(root/'event410quarter')
        if quarter[2][:410]!=prior[:410]:
            raise ValueError('History mismatch for second refinement')
        data[410]['quarter'] = measure(quarter,410,.0005)
    if 300 in targets:
        raise ValueError('Use --pair for day 300')
    return data


def pair(root):
    a = read_run(root/'event0')
    b = read_run(root/'event300')
    if a[2][:300]!=b[2][:300]:
        raise ValueError('Paired run has a different start')
    results = {}
    for i in [300,301]:
        limited = measure(b,i,.001)
        results[i]=dict(reference_gwl_cm=a[0][i,2],limited=limited,
                        reference_rain_cm=a[0][i,8]-a[0][i-1,8],
                        change_cm=limited['gwl_cm']-a[0][i,2])
    return results


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--root',type=Path,default=Path('../b35'))
    parser.add_argument('--days',type=int,nargs='+',default=[104,301,410,438])
    parser.add_argument('--pair',action='store_true')
    args = parser.parse_args()
    observed=results(args.root,args.days)
    if args.pair:
        observed['paired_days']=pair(args.root)
    args.output.write_text(json.dumps(observed,indent=2,allow_nan=False)+'\n')
